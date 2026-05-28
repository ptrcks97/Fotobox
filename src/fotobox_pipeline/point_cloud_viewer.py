import struct
from pathlib import Path

import numpy as np
import open3d as o3d

from fotobox_pipeline.config import PipelineConfig


def choose_sparse_model(config: PipelineConfig) -> Path | None:
    sparse_dir = config.data_directories.sparse
    if not sparse_dir.exists():
        raise FileNotFoundError(f"Sparse-Ordner nicht gefunden: {sparse_dir}")

    models = sorted(
        item for item in sparse_dir.iterdir() if item.is_dir() and (item / "points3D.bin").exists()
    )
    if not models:
        print("Keine Sparse Modelle gefunden.")
        return None

    print("\nVerfügbare Sparse Modelle:\n")
    for index, model in enumerate(models, start=1):
        print(f"  {index}) {model.name}")

    while True:
        choice = input("\nWelche Nummer möchtest du öffnen? ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(models):
            return models[int(choice) - 1]
        print("Ungültige Auswahl.")


def show_point_cloud(selected_model: Path) -> None:
    points_file = selected_model / "points3D.bin"
    print(f"Lade Modell: {selected_model.name}")
    print(f"Datei: {points_file}")

    points, colors = read_points3d_binary(points_file)
    print(f"Geladene Punkte: {len(points)}")
    if len(points) == 0:
        print("Keine Punkte gefunden.")
        return

    cloud = o3d.geometry.PointCloud()
    cloud.points = o3d.utility.Vector3dVector(points)
    cloud.colors = o3d.utility.Vector3dVector(colors)
    o3d.visualization.draw_geometries(
        [cloud],
        window_name=f"COLMAP Sparse Model {selected_model.name}",
        width=1400,
        height=900,
    )


def read_points3d_binary(path: Path) -> tuple[np.ndarray, np.ndarray]:
    points = []
    colors = []

    with path.open("rb") as points_file:
        for _ in range(struct.unpack("<Q", points_file.read(8))[0]):
            data = struct.unpack("<QdddBBBd", points_file.read(43))
            track_length = struct.unpack("<Q", points_file.read(8))[0]
            points_file.read(track_length * 8)
            points.append([data[1], data[2], data[3]])
            colors.append([data[4] / 255.0, data[5] / 255.0, data[6] / 255.0])

    return np.array(points), np.array(colors)
