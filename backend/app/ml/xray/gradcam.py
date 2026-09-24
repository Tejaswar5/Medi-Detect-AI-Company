from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms

from app.ml.xray.model import create_model


BASE_DIR = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    BASE_DIR
    / "app"
    / "ml"
    / "xray"
    / "artifacts"
    / "densenet121_xray_best.pth"
)

IMAGE_SIZE = 224

CLASS_NAMES = [
    "COVID-19",
    "Normal",
    "Tuberculosis",
    "Viral_Pneumonia"
]

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


class GradCAM:

    def __init__(self, model):

        self.model = model
        self.model.eval()
        
        # Grad-CAM requires gradients through the feature extractor.
        for parameter in self.model.features.parameters():
            parameter.requires_grad = True

        self.activations = None
        self.gradients = None

        # DenseNet121 final convolutional feature output
        self.target_layer = self.model.features

        self.forward_hook = (
            self.target_layer.register_forward_hook(
                self._save_activation
            )
        )

    def _save_activation(
        self,
        module,
        input_data,
        output
    ):

        self.activations = output

        # Register a tensor-level gradient hook.
        # This is more reliable here than relying
        # on a module backward hook.
        output.register_hook(
            self._save_gradient
        )

    def _save_gradient(self, gradient):

        self.gradients = gradient

    def generate(
        self,
        input_tensor,
        target_class=None
    ):

        self.activations = None
        self.gradients = None

        self.model.zero_grad()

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

        if target_class is None:
            target_class = predicted_class

        target_score = output[
            0,
            target_class
        ]

        target_score.backward()

        if self.activations is None:
            raise RuntimeError(
                "Grad-CAM activation was not captured."
            )

        if self.gradients is None:
            raise RuntimeError(
                "Grad-CAM gradient was not captured."
            )

        gradients = self.gradients
        activations = self.activations

        # Global average pooling of gradients
        weights = gradients.mean(
            dim=(2, 3),
            keepdim=True
        )

        # Weighted feature maps
        cam = (
            weights * activations
        ).sum(
            dim=1,
            keepdim=True
        )

        # Remove negative values
        cam = F.relu(cam)

        # Resize CAM to model input size
        cam = F.interpolate(
            cam,
            size=(
                IMAGE_SIZE,
                IMAGE_SIZE
            ),
            mode="bilinear",
            align_corners=False
        )

        cam = (
            cam
            .squeeze()
            .detach()
            .cpu()
            .numpy()
        )

        # Normalize CAM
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

        confidence = probabilities[
            0,
            predicted_class
        ].item()

        return (
            cam,
            predicted_class,
            confidence
        )

    def remove_hooks(self):

        self.forward_hook.remove()


def load_model():

    model = create_model()

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE
    )

    model.load_state_dict(
        checkpoint[
            "model_state_dict"
        ]
    )

    model = model.to(
        DEVICE
    )

    model.eval()

    return model


def preprocess_image(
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


def create_heatmap(cam):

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


def create_overlay(
    original_image,
    heatmap,
    opacity=0.4
):

    original_resized = cv2.resize(
        original_image,
        (
            IMAGE_SIZE,
            IMAGE_SIZE
        )
    )

    overlay = cv2.addWeighted(
        original_resized,
        1 - opacity,
        heatmap,
        opacity,
        0
    )

    return overlay


if __name__ == "__main__":

    print("=" * 70)
    print("MediDetect AI - Grad-CAM Test")
    print("=" * 70)

    print("\nDevice:")
    print(DEVICE)

    # --------------------------------------------------
    # Load model
    # --------------------------------------------------

    print("\nLoading model...")

    model = load_model()

    print("Model loaded successfully.")

    # --------------------------------------------------
    # Select test image
    # --------------------------------------------------

    test_image = (
        BASE_DIR
        / "data"
        / "xray"
        / "COVID-19"
    )

    image_files = list(
        test_image.glob("*.png")
    )

    if not image_files:

        print(
            "\nNo PNG image found."
        )

        raise SystemExit

    image_path = image_files[0]

    print("\nTest image:")
    print(image_path)

    # --------------------------------------------------
    # Preprocess
    # --------------------------------------------------

    original_image, input_tensor = (
        preprocess_image(
            image_path
        )
    )

    input_tensor = input_tensor.to(
        DEVICE
    )

    # --------------------------------------------------
    # Grad-CAM
    # --------------------------------------------------

    print(
        "\nGenerating Grad-CAM..."
    )

    gradcam = GradCAM(
        model
    )

    cam, predicted_class, confidence = (
        gradcam.generate(
            input_tensor
        )
    )

    heatmap = create_heatmap(
        cam
    )

    overlay = create_overlay(
        original_image,
        heatmap,
        opacity=0.4
    )

    gradcam.remove_hooks()

    predicted_disease = (
        CLASS_NAMES[
            predicted_class
        ]
    )

    # --------------------------------------------------
    # Result
    # --------------------------------------------------

    print(
        "\n" + "=" * 70
    )

    print(
        "GRAD-CAM RESULT"
    )

    print(
        "=" * 70
    )

    print(
        f"\nPredicted disease: "
        f"{predicted_disease}"
    )

    print(
        f"Model confidence: "
        f"{confidence * 100:.2f}%"
    )

    # --------------------------------------------------
    # Save images
    # --------------------------------------------------

    OUTPUT_DIR = (
        BASE_DIR
        / "app"
        / "ml"
        / "xray"
        / "artifacts"
        / "gradcam"
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    original_path = (
        OUTPUT_DIR
        / "original_xray.png"
    )

    heatmap_path = (
        OUTPUT_DIR
        / "xray_heatmap.png"
    )

    overlay_path = (
        OUTPUT_DIR
        / "xray_gradcam_overlay.png"
    )

    Image.fromarray(
        original_image
    ).save(
        original_path
    )

    Image.fromarray(
        heatmap
    ).save(
        heatmap_path
    )

    Image.fromarray(
        overlay
    ).save(
        overlay_path
    )

    print(
        "\nGenerated files:"
    )

    print(
        f"Original: "
        f"{original_path}"
    )

    print(
        f"Heatmap: "
        f"{heatmap_path}"
    )

    print(
        f"Overlay: "
        f"{overlay_path}"
    )

    print(
        "\nGrad-CAM generation completed."
    )