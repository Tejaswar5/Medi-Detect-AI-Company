from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim

from app.ml.xray.dataset import create_dataloaders
from app.ml.xray.model import create_model


BASE_DIR = Path(__file__).resolve().parents[3]

MODEL_DIR = (
    BASE_DIR
    / "app"
    / "ml"
    / "xray"
    / "artifacts"
)

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True
)


MODEL_PATH = (
    MODEL_DIR
    / "densenet121_xray_best.pth"
)


DEVICE = torch.device(
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)


NUM_EPOCHS = 5

LEARNING_RATE = 0.001


def evaluate(
    model,
    data_loader,
    criterion
):

    model.eval()

    total_loss = 0.0
    correct = 0
    total = 0

    with torch.no_grad():

        for images, labels in data_loader:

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

            _, predictions = torch.max(
                outputs,
                1
            )

            total += labels.size(0)

            correct += (
                predictions == labels
            ).sum().item()

    average_loss = (
        total_loss / total
    )

    accuracy = (
        correct / total
    )

    return average_loss, accuracy


def main():

    print("=" * 70)
    print("MediDetect AI - DenseNet121 Training")
    print("=" * 70)

    print("\nDevice:")
    print(DEVICE)

    print("\nLoading datasets...")

    (
        train_loader,
        validation_loader,
        test_loader,
        class_names
    ) = create_dataloaders()

    print("\nClasses:")

    for index, class_name in enumerate(
        class_names
    ):
        print(
            f"{index}: {class_name}"
        )


    print("\nCreating DenseNet121...")

    model = create_model()

    model = model.to(DEVICE)


    # Cross entropy loss
    criterion = nn.CrossEntropyLoss()


    # Only the classifier is trainable
    trainable_parameters = (
        parameter
        for parameter in model.parameters()
        if parameter.requires_grad
    )


    optimizer = optim.Adam(
        trainable_parameters,
        lr=LEARNING_RATE
    )


    best_validation_accuracy = 0.0


    print("\nStarting training...")

    for epoch in range(
        NUM_EPOCHS
    ):

        model.train()

        running_loss = 0.0
        correct = 0
        total = 0


        for batch_index, (
            images,
            labels
        ) in enumerate(
            train_loader
        ):

            images = images.to(
                DEVICE
            )

            labels = labels.to(
                DEVICE
            )


            optimizer.zero_grad()


            outputs = model(
                images
            )


            loss = criterion(
                outputs,
                labels
            )


            loss.backward()

            optimizer.step()


            running_loss += (
                loss.item()
                * images.size(0)
            )


            _, predictions = torch.max(
                outputs,
                1
            )


            total += labels.size(0)

            correct += (
                predictions == labels
            ).sum().item()


        train_loss = (
            running_loss / total
        )

        train_accuracy = (
            correct / total
        )


        validation_loss, validation_accuracy = (
            evaluate(
                model,
                validation_loader,
                criterion
            )
        )


        print(
            f"\nEpoch "
            f"{epoch + 1}/{NUM_EPOCHS}"
        )

        print(
            f"Train Loss: "
            f"{train_loss:.4f}"
        )

        print(
            f"Train Accuracy: "
            f"{train_accuracy * 100:.2f}%"
        )

        print(
            f"Validation Loss: "
            f"{validation_loss:.4f}"
        )

        print(
            f"Validation Accuracy: "
            f"{validation_accuracy * 100:.2f}%"
        )


        # Save best model
        if (
            validation_accuracy
            > best_validation_accuracy
        ):

            best_validation_accuracy = (
                validation_accuracy
            )

            torch.save(
                {
                    "model_state_dict":
                        model.state_dict(),

                    "class_names":
                        class_names,

                    "validation_accuracy":
                        validation_accuracy
                },
                MODEL_PATH
            )

            print(
                "\nBest model saved:"
            )

            print(
                MODEL_PATH
            )


    print("\nTraining completed.")

    print(
        f"Best validation accuracy: "
        f"{best_validation_accuracy * 100:.2f}%"
    )


if __name__ == "__main__":
    main()