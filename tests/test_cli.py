from unittest.mock import patch

from landmark_detection import cli
from landmark_detection.vision import Landmark


def test_main_runs_end_to_end(tmp_path, capsys):
    (tmp_path / "taj_mahal.jpg").write_bytes(b"fake-image-bytes")

    with patch(
        "landmark_detection.cli.upload_images",
        return_value=["gs://my-bucket/taj_mahal.jpg"],
    ) as mock_upload, patch(
        "landmark_detection.cli.detect_landmarks",
        return_value=[Landmark("Taj Mahal", 0.8424, [(27.1747, 78.0421)])],
    ) as mock_detect:
        exit_code = cli.main([str(tmp_path), "my-bucket"])

    assert exit_code == 0
    mock_upload.assert_called_once()
    mock_detect.assert_called_once_with("gs://my-bucket/taj_mahal.jpg")

    out = capsys.readouterr().out
    assert "Found 1 image(s)." in out
    assert "gs://my-bucket/taj_mahal.jpg" in out
    assert "Taj Mahal" in out
    assert "0.8424" in out


def test_main_returns_error_for_empty_directory(tmp_path, capsys):
    exit_code = cli.main([str(tmp_path), "my-bucket"])

    assert exit_code == 1
    assert "No images found" in capsys.readouterr().out
