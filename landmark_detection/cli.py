"""Command-line entry point: upload images, then report detected landmarks."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from .storage import get_image_paths, upload_images
from .vision import detect_landmarks


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Upload images to Cloud Storage and detect landmarks."
    )
    parser.add_argument("image_dir", help="Directory containing landmark images")
    parser.add_argument("bucket_name", help="Cloud Storage bucket name")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    print("\nReading image directory...")
    image_paths = get_image_paths(args.image_dir)
    if not image_paths:
        print(f"No images found in '{args.image_dir}'.")
        return 1
    print(f"Found {len(image_paths)} image(s).")

    print("\nUploading images to Cloud Storage...")
    uris = upload_images(args.bucket_name, image_paths)
    print("Done.")

    print("\nDetecting landmarks...")
    for uri in uris:
        print(f"\n{'+' * 80}")
        print(f"IMAGE: {uri}\n")

        landmarks = detect_landmarks(uri)

        if not landmarks:
            print("No landmarks detected.")
            continue

        for landmark in landmarks:
            print("-" * 40)
            print(f"Name:       {landmark.description}")
            print(f"Confidence: {landmark.score:.4f}")
            print(f"Locations:  {landmark.locations}")

    print(f"\n{'+' * 80}")
    print("All done.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
