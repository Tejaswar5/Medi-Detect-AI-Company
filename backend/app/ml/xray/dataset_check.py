from pathlib import Path
from PIL import Image


BASE_DIR = Path(__file__).resolve().parents[3]
DATASET_DIR = BASE_DIR / "data" / "xray"


CLASS_NAMES = [
    "COVID-19",
    "Normal",
    "Tuberculosis",
    "Viral_Pneumonia"
]


IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".webp"
}


def check_dataset():

    print("=" * 70)
    print("MediDetect AI - X-Ray Dataset Verification")
    print("=" * 70)

    total_images = 0

    for class_name in CLASS_NAMES:

        class_dir = DATASET_DIR / class_name

        if not class_dir.exists():
            print(f"\nERROR: Missing folder: {class_name}")
            continue

        image_files = [
            file
            for file in class_dir.rglob("*")
            if file.is_file()
            and file.suffix.lower() in IMAGE_EXTENSIONS
        ]

        print(f"\nClass: {class_name}")
        print(f"Images: {len(image_files)}")

        valid_images = 0
        invalid_images = 0

        widths = []
        heights = []
        formats = set()

        for image_path in image_files:

            try:

                with Image.open(image_path) as image:

                    image.verify()

                with Image.open(image_path) as image:

                    width, height = image.size

                    widths.append(width)
                    heights.append(height)

                    formats.add(image.format)

                valid_images += 1

            except Exception as error:

                invalid_images += 1

                print(
                    f"Invalid image: {image_path}"
                )
                print(f"Reason: {error}")

        print(f"Valid images: {valid_images}")
        print(f"Invalid images: {invalid_images}")

        if widths:

            print(
                f"Width range: "
                f"{min(widths)} - {max(widths)}"
            )

            print(
                f"Height range: "
                f"{min(heights)} - {max(heights)}"
            )

            print(
                f"Formats: "
                f"{sorted(formats)}"
            )

        total_images += len(image_files)

    print("\n" + "=" * 70)
    print(f"Total images found: {total_images}")
    print("=" * 70)


if __name__ == "__main__":
    check_dataset()