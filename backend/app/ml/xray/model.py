import torch
import torch.nn as nn
from torchvision.models import densenet121, DenseNet121_Weights


NUM_CLASSES = 4


def create_model(weights=DenseNet121_Weights.DEFAULT):

    print("Creating DenseNet121 architecture...")

    # Create the DenseNet121 architecture only.
    # The trained MediDetect AI checkpoint is loaded separately
    # by xray_predict.py.
    model = densenet121(weights=weights)

    # Freeze feature extractor by default.
    # xray_predict.py enables gradients when Grad-CAM is needed.
    for parameter in model.features.parameters():
        parameter.requires_grad = False

    # Get classifier input size.
    input_features = model.classifier.in_features

    # Replace ImageNet classifier with our 4-class classifier.
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.3),
        nn.Linear(
            input_features,
            NUM_CLASSES
        )
    )

    return model


if __name__ == "__main__":

    print("=" * 70)
    print("MediDetect AI - DenseNet121 Model Test")
    print("=" * 70)

    device = torch.device(
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    print("\nDevice:")
    print(device)

    model = create_model()

    model = model.to(device)

    print("\nModel created successfully.")

    print("\nClassifier:")
    print(model.classifier)

    dummy_input = torch.randn(
        1,
        3,
        224,
        224
    ).to(device)

    with torch.no_grad():

        output = model(
            dummy_input
        )

    print("\nOutput shape:")
    print(output.shape)

    print("\nExpected:")
    print("(1, 4)")

    print("\nDenseNet121 model test completed.")