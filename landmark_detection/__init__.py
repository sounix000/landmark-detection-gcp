"""Landmark detection using Google Cloud Storage and the Vision API."""

from .storage import get_image_paths, upload_images
from .vision import Landmark, detect_landmarks, detect_landmarks_batch

__version__ = "0.1.0"

__all__ = [
    "get_image_paths",
    "upload_images",
    "Landmark",
    "detect_landmarks",
    "detect_landmarks_batch",
]
