from pathlib import Path

import cv2
import numpy as np

from fotobox_pipeline.config import PipelineConfig


def run_masking(config: PipelineConfig) -> None:
    config.data_directories.images.mkdir(parents=True, exist_ok=True)
    config.data_directories.masks.mkdir(parents=True, exist_ok=True)
    images, filenames = _load_cropped_images(config)

    if not images:
        raise RuntimeError(f"Keine Bilder gefunden: {config.data_directories.raw_images}")

    height, width = images[0].shape[:2]
    _write_masks(config, [cv2.resize(image, (width, height)) for image in images], filenames)


def _load_cropped_images(config: PipelineConfig) -> tuple[list[np.ndarray], list[str]]:
    images = []
    filenames = []

    for image_path in sorted(config.data_directories.raw_images.iterdir()):
        image = cv2.imread(str(image_path))
        if image is None:
            continue

        height, width = image.shape[:2]
        crop_x = int(width * config.mask_crop_percent)
        crop_y = int(height * config.mask_crop_percent)
        image = image[crop_y : height - crop_y, crop_x : width - crop_x]
        images.append(image)
        filenames.append(image_path.name)
        cv2.imwrite(str(config.data_directories.images / image_path.name), image)

    return images, filenames


def _write_masks(config: PipelineConfig, images: list[np.ndarray], filenames: list[str]) -> None:
    for image, filename in zip(images, filenames, strict=True):
        mask_filename = f"{Path(filename).stem}.png"
        cv2.imwrite(str(config.data_directories.masks / mask_filename), _foreground_mask(image))
        print(f"Saved cropped image: {config.data_directories.images / filename}")
        print(f"Saved mask:          {config.data_directories.masks / mask_filename}")


def _foreground_mask(image: np.ndarray) -> np.ndarray:
    white = cv2.inRange(
        cv2.cvtColor(image, cv2.COLOR_BGR2HSV),
        np.array([0, 0, 130]),
        np.array([179, 120, 255]),
    )
    height, width = white.shape[:2]
    flood_mask = np.zeros((height + 2, width + 2), np.uint8)
    flooded = white.copy()

    for seed in (
        (0, 0),
        (width - 1, 0),
        (0, height - 1),
        (width - 1, height - 1),
        (width // 2, 0),
        (width // 2, height - 1),
        (0, height // 2),
        (width - 1, height // 2),
    ):
        if flooded[seed[1], seed[0]] == 255:
            cv2.floodFill(flooded, flood_mask, seed, 128)

    background = np.zeros_like(white)
    background[flooded == 128] = 255
    return cv2.bitwise_not(background)
