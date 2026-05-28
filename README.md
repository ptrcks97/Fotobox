# Photobox - CVAI

## Description

Pipeline for the Fotobox project. It can record a video from the Raspberry Pi, extract frames, create masks, run COLMAP, preview the sparse point cloud, and run Gaussian Splatting on Windows.

Short pipeline documentation: [docs/pipeline.md](docs/pipeline.md)

## Box Assembly

The box was built using wood, custom 3D models, and electronic components.
These include:
- Raspberry 3B
- Raspberry Camera v2
- NanoPixel 8x8 LED Board Matrix
- 2x wooden panel, 24 x 24 cm
- 2x wooden panel, 24.6 x 24 cm
- 2x wooden panel, 24.6 x 24.6 cm
- Various 3D models for the gears and turntable: [drehteller.stl](drehteller.stl), [gears.stl](gears.stl), [halterung_aussen.stl](halterung_aussen.stl), [kurbel.stl](kurbel.stl), [stand_wheel.stl](stand_wheel.stl), [stange.stl](stange.stl)
- One sheet of foam rubber
- Depending on the setup, Velcro and/or magnets for attaching the elements

Make sure the individual wooden panels are cut to fit the components.

From the front, the box should look like this:
![Camera mount](images/camera_mount.png)

Inside the box, the foam rubber is mounted behind the turntable to create a clean background.

![Inside view of the box](images/inside.png)

The light must be attached to the lid:

![Light in the lid](images/light.png)

Afterward, the finished box can be used.

![Finished box](images/box.png)


## Setup

Install the Python dependencies for your operating system.

On Apple/macOS, use `requirements_apple.txt`. CUDA is not supported there, so Gaussian Splatting is not available:

```powershell
pip install -r requirements_apple.txt
```

On Windows, use `requirements_windows.txt`:

```powershell
pip install -r requirements_windows.txt
```

Project settings are stored in:

```text
config/pipeline_config.json
```

Local environment values are stored in `.env`, for example:

```env
FOTOBOX_REMOTE_HOST=usr@127.0.0.1
FOTOBOX_SSH_IDENTITY_FILE=C:\Users\user_local\.ssh\fotobox
```

### Raspberry Pi

The following script must be placed on the Raspberry Pi to run the workflow:
[video_record.py](external_scripts/video_record.py)


## Windows vs Mac

Windows uses `scripts/run_colmap_windows.ps1` and can also run Gaussian Splatting.

Mac uses `scripts/run_colmap_apple.bash` for COLMAP. Gaussian Splatting is skipped because of missing CUDA.

## Example Commands

Run the full pipeline:

```powershell
python Pipeline.py
```

Run individual steps:

```powershell
python Pipeline.py video
python Pipeline.py masks
python Pipeline.py colmap --os windows
python Pipeline.py view
python Pipeline.py gaussian --os windows
```

Run combined steps:

```powershell
python Pipeline.py video-to-colmap --os windows
python Pipeline.py existing-to-colmap --os windows
```

Export a Gaussian Splat:

```powershell
python Pipeline.py export --load-config outputs/0/splatfacto/<run>/config.yml --output-dir exports/splat
```


## Use Of Generative-AI

All ideas, the concept, the assembly, and the implementation were created by me. Generative AI was used as a supporting tool. In some cases, coding agents were used, for example to structure and clean up the project, implement helper methods, or create PowerShell and Bash scripts. However, all code was reviewed, adapted, extended, or replaced by me where necessary.

The documentation and the README were also created with the help of AI and then revised by me. Since these mainly serve to complete and document the project, they were not the focus of the actual assessment.

AI was therefore used as a modern tool, but not to blindly copy content or solutions.
