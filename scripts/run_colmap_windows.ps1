$ErrorActionPreference = "Stop"

$DefaultColmap = "C:\Users\schoe\Documents\Official_Repos\COLMAP\bin\colmap.exe"
$COLMAP = if ($env:FOTOBOX_COLMAP_EXE) { $env:FOTOBOX_COLMAP_EXE } else { $DefaultColmap }

$BASE = Split-Path -Parent $PSScriptRoot
$DATA = Join-Path $BASE "data"
$DB = Join-Path $DATA "database.db"
$IMAGES = Join-Path $DATA "images"
$MASKS = Join-Path $DATA "masks"
$SPARSE = Join-Path $DATA "sparse"

if (!(Test-Path $COLMAP)) { throw "COLMAP nicht gefunden: $COLMAP" }
if (!(Test-Path $IMAGES)) { throw "Image-Ordner nicht gefunden: $IMAGES" }

$imageCount = (Get-ChildItem $IMAGES -File -Include *.jpg,*.jpeg,*.png,*.JPG,*.JPEG,*.PNG -Recurse).Count
if ($imageCount -eq 0) {
    throw "Keine Bilder im Image-Ordner gefunden: $IMAGES"
}

Write-Host "Gefundene Bilder: $imageCount"

if (Test-Path $DB) {
    Remove-Item $DB -Force
}

if (Test-Path $SPARSE) {
    Remove-Item $SPARSE -Recurse -Force
}
New-Item -ItemType Directory -Path $SPARSE | Out-Null

$featureArgs = @(
    "feature_extractor",
    "--database_path", $DB,
    "--image_path", $IMAGES,
    "--ImageReader.camera_model", "SIMPLE_RADIAL",
    "--ImageReader.single_camera", "1",
    "--FeatureExtraction.use_gpu", "1"
)

if (Test-Path $MASKS) {
    $featureArgs += @("--ImageReader.mask_path", $MASKS)
}

& $COLMAP @featureArgs

& $COLMAP exhaustive_matcher @(
    "--database_path", $DB,
    "--FeatureMatching.use_gpu", "1"
)

& $COLMAP mapper @(
    "--database_path", $DB,
    "--image_path", $IMAGES,
    "--output_path", $SPARSE
)

Write-Host "Fertig. Sparse Output: $SPARSE"
