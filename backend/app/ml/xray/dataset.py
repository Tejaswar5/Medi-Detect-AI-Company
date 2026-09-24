from pathlib import Path

import torch
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms


BASE_DIR = Path(__file__).resolve().parents[3]
DATASET_DIR = BASE_DIR / "data" / "xray"


IMAGE_SIZE = 224
BATCH_SIZE = 16


CLASS_NAMES = [
    "COVID-19",
    "Normal",
    "Tuberculosis",
    "Viral_Pneumonia"
]


def get_transforms():

    train_transform = transforms.Compose([
        transforms.Resize(
            (IMAGE_SIZE, IMAGE_SIZE)
        ),

        transforms.RandomHorizontalFlip(
            p=0.5
        ),

        transforms.RandomRotation(
            degrees=5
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


    evaluation_transform = transforms.Compose([
        transforms.Resize(
            (IMAGE_SIZE, IMAGE_SIZE)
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


    return train_transform, evaluation_transform


def create_datasets():

    train_transform, evaluation_transform = (
        get_transforms()
    )


    # First create the complete dataset
    base_dataset = datasets.ImageFolder(
        root=str(DATASET_DIR)
    )


    print("\nDetected classes:")
    print(base_dataset.class_to_idx)


    total_size = len(base_dataset)

    train_size = int(
        0.70 * total_size
    )

    validation_size = int(
        0.15 * total_size
    )

    test_size = (
        total_size
        - train_size
        - validation_size
    )


    generator = torch.Generator().manual_seed(42)


    train_subset, validation_subset, test_subset = (
        random_split(
            base_dataset,
            [
                train_size,
                validation_size,
                test_size
            ],
            generator=generator
        )
    )


    # Create separate datasets so each split
    # gets the appropriate transform.
    train_dataset = datasets.ImageFolder(
        root=str(DATASET_DIR),
        transform=train_transform
    )

    evaluation_dataset = datasets.ImageFolder(
        root=str(DATASET_DIR),
        transform=evaluation_transform
    )


    train_subset.dataset = train_dataset
    validation_subset.dataset = evaluation_dataset
    test_subset.dataset = evaluation_dataset


    print("\nDataset split:")
    print(f"Total:      {total_size}")
    print(f"Training:   {len(train_subset)}")
    print(f"Validation: {len(validation_subset)}")
    print(f"Test:       {len(test_subset)}")


    return (
        train_subset,
        validation_subset,
        test_subset,
        base_dataset.classes
    )


def create_dataloaders():

    (
        train_dataset,
        validation_dataset,
        test_dataset,
        class_names
    ) = create_datasets()


    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=0
    )


    validation_loader = DataLoader(
        validation_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0
    )


    test_loader = DataLoader(
        test_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0
    )


    return (
        train_loader,
        validation_loader,
        test_loader,
        class_names
    )


if __name__ == "__main__":

    print("=" * 70)
    print("MediDetect AI - X-Ray Dataset Loader")
    print("=" * 70)

    (
        train_loader,
        validation_loader,
        test_loader,
        class_names
    ) = create_dataloaders()


    print("\nClass names:")
    for index, name in enumerate(class_names):
        print(f"{index}: {name}")


    images, labels = next(
        iter(train_loader)
    )


    print("\nFirst batch:")
    print("Image tensor shape:", images.shape)
    print("Labels shape:", labels.shape)

    print("\nDataset loader test completed.")