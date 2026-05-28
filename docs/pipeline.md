# Pipeline

This project runs the Fotobox reconstruction pipeline from one command line entry point:

```powershell
python Pipeline.py
```

## Flow

1. Record a video on the Raspberry Pi.
2. Copy the video to the local machine.
3. Extract frames into `data/raw_images`.
4. Create cropped images and masks in `data/images` and `data/masks`.
5. Run COLMAP and write sparse models to `data/sparse`.
6. Open the sparse point cloud viewer.
7. Run Gaussian Splatting on Windows and export to `exports/splat`.

## Main Folders

```text
data/raw_images   extracted frames
data/images       images for COLMAP
data/masks        masks for COLMAP
data/sparse       COLMAP output
ns-data           Nerfstudio input data
outputs           Nerfstudio training output
exports/splat     exported Gaussian Splat
saved_objects     saved results
```

## Useful Commands

```powershell
python Pipeline.py all
python Pipeline.py video-to-colmap --os windows
python Pipeline.py existing-to-colmap --os windows
python Pipeline.py view --sparse-model 0
python Pipeline.py gaussian --os windows --sparse-model 0
python Pipeline.py export --load-config outputs/0/splatfacto/<run>/config.yml
```
