#!/usr/bin/env bash
set -euo pipefail

COLMAP="${FOTOBOX_COLMAP_BIN:-colmap}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="$(cd "$SCRIPT_DIR/.." && pwd)"
DATA="$BASE/data"
DB="$DATA/database.db"
IMAGES="$DATA/images"
MASKS="$DATA/masks"
SPARSE="$DATA/sparse"

if ! command -v "$COLMAP" >/dev/null 2>&1; then
  echo "COLMAP nicht gefunden. Prüfe, ob 'colmap' im PATH ist."
  exit 1
fi

if [ ! -d "$IMAGES" ]; then
  echo "Image-Ordner nicht gefunden: $IMAGES"
  exit 1
fi

IMAGE_COUNT=$(find "$IMAGES" -type f \( \
  -iname "*.jpg" -o \
  -iname "*.jpeg" -o \
  -iname "*.png" \
\) | wc -l | tr -d ' ')

if [ "$IMAGE_COUNT" -eq 0 ]; then
  echo "Keine Bilder im Image-Ordner gefunden: $IMAGES"
  exit 1
fi

rm -f "$DB"
rm -rf "$SPARSE"
mkdir -p "$SPARSE"

FEATURE_ARGS=(
  feature_extractor
  --database_path "$DB"
  --image_path "$IMAGES"
  --ImageReader.camera_model SIMPLE_RADIAL
  --ImageReader.single_camera 1
  --FeatureExtraction.use_gpu 0
)

if [ -d "$MASKS" ]; then
  FEATURE_ARGS+=(--ImageReader.mask_path "$MASKS")
fi

"$COLMAP" "${FEATURE_ARGS[@]}"

"$COLMAP" exhaustive_matcher \
  --database_path "$DB" \
  --FeatureMatching.use_gpu 0

"$COLMAP" mapper \
  --database_path "$DB" \
  --image_path "$IMAGES" \
  --output_path "$SPARSE"

echo "Fertig. Sparse Output: $SPARSE"
