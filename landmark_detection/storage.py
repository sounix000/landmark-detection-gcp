"""Cloud Storage helpers for uploading landmark images."""

from __future__ import annotations

from pathlib import Path
from typing import List

from google.cloud import storage

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tif", ".tiff", ".webp"}


def get_image_paths(image_dir: str) -> List[Path]:
    """Return absolute paths of image files found in ``image_dir``.

    Only files with an extension in ``IMAGE_EXTENSIONS`` (case-insensitive)
    are returned; subdirectories, hidden files, and non-image files (e.g.
    a README) are skipped. Raises ``FileNotFoundError`` if ``image_dir``
    does not exist or is not a directory.
    """
    directory = Path(image_dir)

    if not directory.is_dir():
        raise FileNotFoundError(f"Image directory not found: {image_dir}")

    return sorted(
        path.resolve()
        for path in directory.iterdir()
        if path.is_file()
        and not path.name.startswith(".")
        and path.suffix.lower() in IMAGE_EXTENSIONS
    )


def upload_images(bucket_name: str, image_paths: List[Path]) -> List[str]:
    """Upload local images to a Cloud Storage bucket.

    Returns the ``gs://`` URI of each uploaded object, in the same
    order as ``image_paths``.
    """
    client = storage.Client()
    bucket = client.bucket(bucket_name)

    uris = []
    for image_path in image_paths:
        blob = bucket.blob(image_path.name)
        blob.upload_from_filename(str(image_path))
        uris.append(f"gs://{bucket_name}/{image_path.name}")

    return uris
