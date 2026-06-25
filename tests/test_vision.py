from types import SimpleNamespace
from unittest.mock import patch

from landmark_detection.vision import Landmark, detect_landmarks


def _fake_response(error_message="", annotations=None):
    return SimpleNamespace(
        error=SimpleNamespace(message=error_message),
        landmark_annotations=annotations or [],
    )


def _fake_annotation(description, score, locations):
    return SimpleNamespace(
        description=description,
        score=score,
        locations=[
            SimpleNamespace(lat_lng=SimpleNamespace(latitude=lat, longitude=lng))
            for lat, lng in locations
        ],
    )


@patch("landmark_detection.vision.vision.ImageAnnotatorClient")
def test_detect_landmarks_parses_annotations(mock_client_cls):
    mock_client = mock_client_cls.return_value
    mock_client.landmark_detection.return_value = _fake_response(
        annotations=[
            _fake_annotation("Taj Mahal", 0.8424, [(27.1747, 78.0421)]),
            _fake_annotation("Taj Mahal Garden", 0.7699, [(27.1732, 78.0421)]),
        ]
    )

    landmarks = detect_landmarks("gs://bucket/taj_mahal.jpg")

    assert landmarks == [
        Landmark("Taj Mahal", 0.8424, [(27.1747, 78.0421)]),
        Landmark("Taj Mahal Garden", 0.7699, [(27.1732, 78.0421)]),
    ]
    mock_client.landmark_detection.assert_called_once()


@patch("landmark_detection.vision.vision.ImageAnnotatorClient")
def test_detect_landmarks_returns_empty_list_when_none_found(mock_client_cls):
    mock_client = mock_client_cls.return_value
    mock_client.landmark_detection.return_value = _fake_response(annotations=[])

    assert detect_landmarks("gs://bucket/empty.jpg") == []


@patch("landmark_detection.vision.vision.ImageAnnotatorClient")
def test_detect_landmarks_raises_on_api_error(mock_client_cls):
    mock_client = mock_client_cls.return_value
    mock_client.landmark_detection.return_value = _fake_response(
        error_message="Permission denied"
    )

    try:
        detect_landmarks("gs://bucket/broken.jpg")
        assert False, "expected RuntimeError"
    except RuntimeError as exc:
        assert "Permission denied" in str(exc)
