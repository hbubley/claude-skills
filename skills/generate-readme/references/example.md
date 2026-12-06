# Example README in the house format

An illustration of tone and length for a small-to-medium project. Adapt section contents to the real repo; don't copy the wording.

````markdown
# trailcam-sorter

**TL;DR:** Sorts trail-camera photos into folders by animal using an on-device image model, so you can skip the 400 empty frames a night.

## Overview

Trail cameras fire on wind, shadows and passing cars, so most images are empty. trailcam-sorter watches an SD card folder, classifies each new photo, and files it under `deer/`, `fox/`, `empty/` and so on, with a daily summary of what visited.

- Classifies photos locally (no cloud upload) with a bundled ONNX model
- Watches a folder and sorts new images as they arrive
- Writes a daily CSV and HTML summary of sightings
- Lets you add your own labels by dropping examples into `training/`

## Screenshots

![Daily summary page with counts per animal](docs/screenshots/summary.png)

## Install

Requires Python 3.11+.

```bash
git clone https://github.com/example/trailcam-sorter.git
cd trailcam-sorter
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

## Usage

```bash
trailcam-sorter watch /Volumes/SDCARD/DCIM --out ~/Pictures/trailcam
```

New photos are moved into `~/Pictures/trailcam/<label>/`. Open `~/Pictures/trailcam/summary.html` for the daily report.

| Command | What it does |
|---|---|
| `trailcam-sorter watch <dir>` | Sort new photos as they appear |
| `trailcam-sorter sort <dir>` | Sort an existing folder once |
| `trailcam-sorter report` | Rebuild the summary |

## Configuration

Copy `config.example.toml` to `config.toml`:

```toml
min_confidence = 0.6   # below this, photos go to "unsure/"
keep_empty = false     # delete empty frames instead of filing them
```

## Tech stack

- Python 3.11, watchdog, onnxruntime
- MobileNetV3 model fine-tuned on public camera-trap datasets

## Data flow

```mermaid
flowchart LR
  SD[SD card folder] -->|new JPEG| W[watcher]
  W -->|image| C[classifier.py]
  C -->|label + confidence| F[filer]
  F -->|moved file| OUT[label folders]
  F -->|sighting row| R[report.py]
  R -->|CSV + HTML| S[summary]
```

## License

MIT
````
