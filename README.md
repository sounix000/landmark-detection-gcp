# Landmark Detection with Google Cloud Storage & Vision API

Upload a directory of images to a Google Cloud Storage bucket, then use the
Cloud Vision API to detect well-known landmarks — name, GPS coordinates, and
confidence score — for each image.

> **Note**: This project is a modified and hopefully better version of a [tutorial/article](https://cuimri.com/notes/src/google-cloud-vision-api.pdf) I wrote in late 2020 for my technical writing interview at Google.  

## Project layout

```
landmark-detection-gcp/
├── landmark_detection/
│   ├── __init__.py
│   ├── storage.py   # upload images to a GCS bucket
│   ├── vision.py    # run landmark detection via the Vision API
│   └── cli.py       # command-line entry point
├── tests/            # unit tests (GCP clients mocked — no creds/network needed)
├── sample_images/    # put your landmark images here
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

## 1. Prerequisites

- Python 3.9+
- A Google Cloud project with:
  - A Cloud Storage bucket
  - The Vision API enabled
  - A service account key (JSON) with `roles/storage.objectAdmin` and
    `roles/cloudvision` (or `roles/editor` for quick testing)

## 2. Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Point the Google client libraries at your service account key:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/absolute/path/to/key.json"
```

> **Warning**: Never commit the key file — `.gitignore` already excludes
> `*-key.json` / `service-account*.json`.

## 3. Run

```bash
landmark-detect sample_images my-bucket-name
# equivalent to:
python -m landmark_detection.cli sample_images my-bucket-name
```

Example output:

```
Reading image directory...
Found 1 image(s).

Uploading images to Cloud Storage...
Done.

Detecting landmarks...

++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
IMAGE: gs://my-bucket-name/taj_mahal.jpg

----------------------------------------
Name:       Taj Mahal
Confidence: 0.8424
Locations:  [(27.1747, 78.0421)]

++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
All done.
```

## 4. Tests

```bash
pip install -r requirements-dev.txt
pytest
```

All Google Cloud clients are mocked in `tests/`, so the suite runs without
any GCP credentials, billing account, or network access.

## Design notes

- Refactored from a single tutorial `main.py` (which used `input()` and
  print-only output) into three testable units: `storage.py` (I/O with GCS),
  `vision.py` (Vision API + result parsing into a `Landmark` dataclass), and
  `cli.py` (argument parsing + orchestration).
- `detect_landmarks` raises `RuntimeError` on a Vision API error response
  instead of failing silently.

## Possible extensions

- Reverse-geocode landmark coordinates with the Maps API.
- Persist results to Cloud SQL or Firestore.
- Trigger detection automatically via a Cloud Function on bucket upload.
