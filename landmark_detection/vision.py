"""Vision API helpers for landmark detection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from google.cloud import vision


@dataclass
class Landmark:
    """A single landmark detected in an image."""

    description: str
    score: float
    locations: List[Tuple[float, float]]  # (latitude, longitude) pairs


def detect_landmarks(image_uri: str) -> List[Landmark]:
    """Run landmark detection on a single ``gs://`` image URI."""
    client = vision.ImageAnnotatorClient()
    image = vision.Image()
    image.source.image_uri = image_uri

    response = client.landmark_detection(image=image)

    if response.error.message:
        raise RuntimeError(
            f"Vision API error for {image_uri}: {response.error.message}"
        )

    landmarks = []
    for annotation in response.landmark_annotations:
        locations = [
            (loc.lat_lng.latitude, loc.lat_lng.longitude)
            for loc in annotation.locations
        ]
        landmarks.append(
            Landmark(
                description=annotation.description,
                score=annotation.score,
                locations=locations,
            )
        )

    return landmarks


def detect_landmarks_batch(image_uris: List[str]) -> Dict[str, List[Landmark]]:
    """Run landmark detection on multiple images, keyed by image URI."""
    return {uri: detect_landmarks(uri) for uri in image_uris}
