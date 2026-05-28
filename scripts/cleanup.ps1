$dirs = @(
  "data/images",
  "data/masks",
  "data/raw_images",
  "data/sparse",
  "data/videos",
  "data/database.db",
  "exports/splat",
  "ns-data",
  "outputs"
)

foreach ($dir in $dirs) {
  if (Test-Path $dir) {
    Get-ChildItem -LiteralPath $dir -Force | Remove-Item -Recurse -Force
  }
}
