from unittest.mock import patch

import pytest

from landmark_detection.storage import get_image_paths, upload_images


def test_get_image_paths_filters_hidden_and_non_image_files(tmp_path):
    (tmp_path / "a.jpg").write_bytes(b"fake-jpg")
    (tmp_path / "b.PNG").write_bytes(b"fake-png")
    (tmp_path / ".hidden.jpg").write_bytes(b"fake-hidden")
    (tmp_path / "README.md").write_text("not an image")
    (tmp_path / "subdir").mkdir()

    paths = get_image_paths(str(tmp_path))

    assert sorted(p.name for p in paths) == ["a.jpg", "b.PNG"]


def test_get_image_paths_missing_directory():
    with pytest.raises(FileNotFoundError):
        get_image_paths("/no/such/directory")


@patch("landmark_detection.storage.storage.Client")
def test_upload_images_returns_gs_uris(mock_client_cls, tmp_path):
    image_path = tmp_path / "taj_mahal.jpg"
    image_path.write_bytes(b"fake-image-bytes")

    mock_bucket = mock_client_cls.return_value.bucket.return_value
    mock_blob = mock_bucket.blob.return_value

    uris = upload_images("my-bucket", [image_path])

    mock_client_cls.return_value.bucket.assert_called_once_with("my-bucket")
    mock_bucket.blob.assert_called_once_with("taj_mahal.jpg")
    mock_blob.upload_from_filename.assert_called_once_with(str(image_path))
    assert uris == ["gs://my-bucket/taj_mahal.jpg"]
