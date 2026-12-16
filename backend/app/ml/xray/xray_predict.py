from pathlib import Path
import gc

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms

from app.ml.xray.model import create_model


# ------------------------------------------------------
# Paths
# ------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    BASE_DIR
    / "app"
    / "ml"
    / "xray"
    / "artifacts"
    / "densenet121_xray_best.pth"
)


# ------------------------------------------------------
# Configuration
# ------------------------------------------------------

IMAGE_SIZE = 224

CLASS_NAMES = [
    "COVID-19",
    "Normal",
    "Tuberculosis",
    "Viral_Pneumonia"
]

DEVICE = torch.device(
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)


# ------------------------------------------------------
# X-Ray Prediction Engine
# ------------------------------------------------------

class XRayPredictionEngine:

    def __init__(self):

        print("Loading X-ray prediction model...")

        # Create architecture without downloading
        # ImageNet pretrained weights.
        self.model = create_model()

        # Load our trained MediDetect AI checkpoint.
        checkpoint = torch.load(
            MODEL_PATH,
            map_location=DEVICE
        )

        self.model.load_state_dict(
            checkpoint["model_state_dict"]
        )

        self.model = self.model.to(DEVICE)

        self.model.eval()

        # --------------------------------------------------
        # IMPORTANT MEMORY OPTIMIZATION
        # --------------------------------------------------
        #
        # Grad-CAM does NOT require gradients for all
        # DenseNet parameters.
        #
        # We only need gradients with respect to the
        # feature activation.
        #
        # Therefore all model parameters remain frozen.
        # The input tensor will require gradients during
        # Grad-CAM generation.
        # --------------------------------------------------

        for parameter in self.model.parameters():
            parameter.requires_grad = False

        self.activations = None
        self.gradients = None

        # Target layer for Grad-CAM.
        self.target_layer = self.model.features

        self.forward_hook = (
            self.target_layer.register_forward_hook(
                self._save_activation
            )
        )

        print("X-ray model loaded successfully.")

    # --------------------------------------------------
    # Grad-CAM hooks
    # --------------------------------------------------

    def _save_activation(
        self,
        module,
        input_data,
        output
    ):

        self.activations = output

        # Register a gradient hook only when the
        # activation participates in autograd.
        if output.requires_grad:

            output.register_hook(
                self._save_gradient
            )

    def _save_gradient(
        self,
        gradient
    ):

        self.gradients = gradient

    # --------------------------------------------------
    # Image preprocessing
    # --------------------------------------------------

    def preprocess_image(
        self,
        image_path
    ):

        image = Image.open(
            image_path
        ).convert("RGB")

        original_image = np.array(
            image
        )

        transform = transforms.Compose([
            transforms.Resize(
                (
                    IMAGE_SIZE,
                    IMAGE_SIZE
                )
            ),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[
                    0.485,
                    0.456,
                    0.406
                ],
                std=[
                    0.229,
                    0.224,
                    0.225
                ]
            )
        ])

        input_tensor = transform(
            image
        ).unsqueeze(0)

        return (
            original_image,
            input_tensor
        )

    # --------------------------------------------------
    # Grad-CAM generation
    # --------------------------------------------------

    def generate_gradcam(
        self,
        input_tensor,
        target_class
    ):

        # Clear previous Grad-CAM references.
        self.activations = None
        self.gradients = None

        # Make a detached tensor that requires gradients.
        #
        # This allows Grad-CAM to calculate:
        #
        # d(target_score) / d(feature_activation)
        #
        # without calculating gradients for all
        # DenseNet parameters.
        input_tensor = (
            input_tensor
            .detach()
            .requires_grad_(True)
        )

        # Clear model gradients efficiently.
        self.model.zero_grad(
            set_to_none=True
        )

        # Forward pass for Grad-CAM.
        output = self.model(
            input_tensor
        )

        target_score = output[
            0,
            target_class
        ]

        # Backward pass.
        target_score.backward()

        if self.activations is None:

            raise RuntimeError(
                "Grad-CAM activation was not captured."
            )

        if self.gradients is None:

            raise RuntimeError(
                "Grad-CAM gradient was not captured."
            )

        # Detach immediately so the computational graph
        # can be released.
        gradients = self.gradients.detach()
        activations = self.activations.detach()

        # Global average pooling of gradients.
        weights = gradients.mean(
            dim=(2, 3),
            keepdim=True
        )

        # Weighted feature maps.
        cam_tensor = (
            weights * activations
        ).sum(
            dim=1,
            keepdim=True
        )

        cam_tensor = F.relu(
            cam_tensor
        )

        cam_tensor = F.interpolate(
            cam_tensor,
            size=(
                IMAGE_SIZE,
                IMAGE_SIZE
            ),
            mode="bilinear",
            align_corners=False
        )

        # Move only the small final CAM to CPU.
        cam = (
            cam_tensor
            .squeeze()
            .detach()
            .cpu()
            .numpy()
        )

        # Normalize CAM.
        cam_min = cam.min()
        cam_max = cam.max()

        if cam_max - cam_min > 1e-8:

            cam = (
                cam - cam_min
            ) / (
                cam_max - cam_min
            )

        else:

            cam = np.zeros_like(
                cam
            )

        # --------------------------------------------------
        # Explicitly release Grad-CAM tensors
        # --------------------------------------------------

        del output
        del target_score
        del gradients
        del activations
        del weights
        del cam_tensor
        del input_tensor

        self.activations = None
        self.gradients = None

        self.model.zero_grad(
            set_to_none=True
        )

        gc.collect()

        if DEVICE.type == "cuda":
            torch.cuda.empty_cache()

        return cam

    # --------------------------------------------------
    # Heatmap
    # --------------------------------------------------

    def create_heatmap(
        self,
        cam
    ):

        heatmap = np.uint8(
            255 * cam
        )

        heatmap = cv2.applyColorMap(
            heatmap,
            cv2.COLORMAP_JET
        )

        heatmap = cv2.cvtColor(
            heatmap,
            cv2.COLOR_BGR2RGB
        )

        return heatmap

    # --------------------------------------------------
    # Overlay
    # --------------------------------------------------

    def create_overlay(
        self,
        original_image,
        heatmap,
        opacity=0.4,
        threshold=0.0
    ):

        original_resized = cv2.resize(
            original_image,
            (
                IMAGE_SIZE,
                IMAGE_SIZE
            )
        )

        if threshold > 0:

            gray_heatmap = cv2.cvtColor(
                heatmap,
                cv2.COLOR_RGB2GRAY
            )

            mask = (
                gray_heatmap
                >= int(threshold * 255)
            )

            mask = mask.astype(
                np.uint8
            ) * 255

            masked_heatmap = np.zeros_like(
                heatmap
            )

            masked_heatmap[mask > 0] = (
                heatmap[mask > 0]
            )

            heatmap = masked_heatmap

        overlay = cv2.addWeighted(
            original_resized,
            1 - opacity,
            heatmap,
            opacity,
            0
        )

        return overlay

    # --------------------------------------------------
    # Complete prediction
    # --------------------------------------------------

    def predict(
        self,
        image_path,
        opacity=0.4,
        threshold=0.0
    ):

        (
            original_image,
            input_tensor
        ) = self.preprocess_image(
            image_path
        )

        input_tensor = input_tensor.to(
            DEVICE
        )

        # --------------------------------------------------
        # CLASSIFICATION
        # --------------------------------------------------
        #
        # No gradients are needed for normal prediction.
        # This significantly reduces memory usage.
        # --------------------------------------------------

        with torch.no_grad():

            output = self.model(
                input_tensor
            )

            probabilities = F.softmax(
                output,
                dim=1
            )

            predicted_class = torch.argmax(
                probabilities,
                dim=1
            ).item()

            confidence = probabilities[
                0,
                predicted_class
            ].item()

            # Copy probabilities to Python floats now.
            class_probabilities = {}

            for index, class_name in enumerate(
                CLASS_NAMES
            ):

                class_probabilities[
                    class_name
                ] = float(
                    probabilities[
                        0,
                        index
                    ].item()
                )

        disease = CLASS_NAMES[
            predicted_class
        ]

        # --------------------------------------------------
        # Release classification tensors BEFORE Grad-CAM
        # --------------------------------------------------

        del output
        del probabilities
        del input_tensor

        gc.collect()

        if DEVICE.type == "cuda":
            torch.cuda.empty_cache()

        # --------------------------------------------------
        # GRAD-CAM
        # --------------------------------------------------

        # Recreate only the small input tensor needed
        # for the Grad-CAM backward pass.
        _, gradcam_input = (
            self.preprocess_image(
                image_path
            )
        )

        gradcam_input = gradcam_input.to(
            DEVICE
        )

        cam = self.generate_gradcam(
            gradcam_input,
            predicted_class
        )

        # --------------------------------------------------
        # Visualization
        # --------------------------------------------------

        heatmap = self.create_heatmap(
            cam
        )

        overlay = self.create_overlay(
            original_image,
            heatmap,
            opacity=opacity,
            threshold=threshold
        )

        # --------------------------------------------------
        # Final cleanup
        # --------------------------------------------------

        del gradcam_input

        gc.collect()

        if DEVICE.type == "cuda":
            torch.cuda.empty_cache()

        return {
            "disease": disease,
            "predicted_class": predicted_class,
            "confidence": float(confidence),
            "class_probabilities": class_probabilities,
            "original_image": original_image,
            "heatmap": heatmap,
            "overlay": overlay,
            "cam": cam
        }

    # --------------------------------------------------
    # Cleanup
    # --------------------------------------------------

    def close(self):

        if self.forward_hook is not None:

            self.forward_hook.remove()

            self.forward_hook = None

        self.activations = None
        self.gradients = None

        gc.collect()

        if DEVICE.type == "cuda":
            torch.cuda.empty_cache()


# ------------------------------------------------------
# Test reusable engine
# ------------------------------------------------------

if __name__ == "__main__":

    print("=" * 70)
    print("MediDetect AI - X-ray Prediction Engine Test")
    print("=" * 70)

    engine = XRayPredictionEngine()

    test_directory = (
        BASE_DIR
        / "data"
        / "xray"
        / "COVID-19"
    )

    image_files = list(
        test_directory.glob("*.png")
    )

    if not image_files:

        print(
            "\nNo PNG test image found."
        )

        engine.close()

        raise SystemExit

    test_image = image_files[0]

    print("\nTest image:")
    print(test_image)

    print(
        "\nRunning prediction..."
    )

    result = engine.predict(
        test_image,
        opacity=0.4,
        threshold=0.0
    )

    print(
        "\n" + "=" * 70
    )

    print(
        "X-RAY PREDICTION RESULT"
    )

    print(
        "=" * 70
    )

    print(
        f"\nDisease: "
        f"{result['disease']}"
    )

    print(
        f"Confidence: "
        f"{result['confidence'] * 100:.2f}%"
    )

    print(
        "\nClass probabilities:"
    )

    for class_name, probability in (
        result["class_probabilities"].items()
    ):

        print(
            f"{class_name}: "
            f"{probability * 100:.2f}%"
        )

    # --------------------------------------------------
    # Save output
    # --------------------------------------------------

    output_directory = (
        BASE_DIR
        / "app"
        / "ml"
        / "xray"
        / "artifacts"
        / "prediction_test"
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    original_path = (
        output_directory
        / "original.png"
    )

    heatmap_path = (
        output_directory
        / "heatmap.png"
    )

    overlay_path = (
        output_directory
        / "overlay.png"
    )

    Image.fromarray(
        result["original_image"]
    ).save(
        original_path
    )

    Image.fromarray(
        result["heatmap"]
    ).save(
        heatmap_path
    )

    Image.fromarray(
        result["overlay"]
    ).save(
        overlay_path
    )

    print(
        "\nGenerated files:"
    )

    print(
        f"Original: {original_path}"
    )

    print(
        f"Heatmap: {heatmap_path}"
    )

    print(
        f"Overlay: {overlay_path}"
    )

    engine.close()

    print(
        "\nX-ray prediction engine test completed."
    )