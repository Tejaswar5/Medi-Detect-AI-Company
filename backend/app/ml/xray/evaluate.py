from pathlib import Path

import torch
import torch.nn as nn
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from app.ml.xray.dataset import create_dataloaders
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

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


def main():

    print("=" * 70)
    print("MediDetect AI - X-Ray Model Evaluation")
    print("=" * 70)

    print("\nDevice:")
    print(DEVICE)

    # --------------------------------------------------
    # Load test dataset
    # --------------------------------------------------

    print("\nLoading test dataset...")

    _, _, test_loader, class_names = create_dataloaders()

    print("\nClasses:")

    for index, class_name in enumerate(class_names):
        print(f"{index}: {class_name}")

    # --------------------------------------------------
    # Create model
    # --------------------------------------------------

    print("\nCreating DenseNet121...")

    model = create_model()

    # --------------------------------------------------
    # Load trained model
    # --------------------------------------------------

    print("\nLoading trained model...")

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE
    )

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    model = model.to(DEVICE)

    model.eval()

    print("Model loaded successfully.")

    # --------------------------------------------------
    # Evaluate
    # --------------------------------------------------

    all_labels = []
    all_predictions = []

    total_loss = 0.0
    total_samples = 0

    criterion = nn.CrossEntropyLoss()

    print("\nRunning evaluation...")

    with torch.no_grad():

        for batch_index, (images, labels) in enumerate(test_loader):

            images = images.to(DEVICE)
            labels = labels.to(DEVICE)

            outputs = model(images)

            loss = criterion(
                outputs,
                labels
            )

            total_loss += (
                loss.item()
                * images.size(0)
            )

            total_samples += images.size(0)

            _, predictions = torch.max(
                outputs,
                1
            )

            all_labels.extend(
                labels.cpu().numpy()
            )

            all_predictions.extend(
                predictions.cpu().numpy()
            )

            if (batch_index + 1) % 20 == 0:
                print(
                    f"Processed batches: "
                    f"{batch_index + 1}"
                )

    # --------------------------------------------------
    # Metrics
    # --------------------------------------------------

    average_loss = (
        total_loss / total_samples
    )

    accuracy = accuracy_score(
        all_labels,
        all_predictions
    )

    print("\n" + "=" * 70)
    print("TEST RESULTS")
    print("=" * 70)

    print(
        f"\nTest Loss: "
        f"{average_loss:.4f}"
    )

    print(
        f"Test Accuracy: "
        f"{accuracy * 100:.2f}%"
    )

    # --------------------------------------------------
    # Classification report
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("CLASSIFICATION REPORT")
    print("=" * 70)

    report = classification_report(
        all_labels,
        all_predictions,
        target_names=class_names,
        digits=4,
        zero_division=0
    )

    print(report)

    # --------------------------------------------------
    # Confusion matrix
    # --------------------------------------------------

    print("=" * 70)
    print("CONFUSION MATRIX")
    print("=" * 70)

    matrix = confusion_matrix(
        all_labels,
        all_predictions
    )

    print("\nRows = Actual")
    print("Columns = Predicted\n")

    print(matrix)

    # --------------------------------------------------
    # Per-class summary
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("PER-CLASS SUMMARY")
    print("=" * 70)

    for index, class_name in enumerate(class_names):

        actual_count = sum(
            1
            for label in all_labels
            if label == index
        )

        correct_count = sum(
            1
            for label, prediction
            in zip(
                all_labels,
                all_predictions
            )
            if label == index
            and prediction == index
        )

        class_accuracy = (
            correct_count / actual_count
            if actual_count > 0
            else 0
        )

        print(
            f"{class_name}: "
            f"{class_accuracy * 100:.2f}% "
            f"({correct_count}/{actual_count})"
        )

    print("\n" + "=" * 70)
    print("X-ray model evaluation completed.")
    print("=" * 70)


if __name__ == "__main__":
    main()