import re
import shutil
from pathlib import Path

from fotobox_pipeline.config import PipelineConfig

WORKING_DIRECTORIES = (
    "data/images",
    "data/masks",
    "data/raw_images",
    "data/sparse",
    "data/videos",
    "data/database.db",
    "exports/splat",
    "ns-data",
    "outputs",
)


def ask_and_handle_result(config: PipelineConfig) -> None:
    print("\nMoechtest du das Objekt speichern?")
    print("  f = full behalten")
    print("  r = reduziert speichern und Arbeitsdaten loeschen")
    print("  n = nicht speichern und Arbeitsdaten loeschen")

    while True:
        match input("Auswahl [f/r/n]: ").strip().casefold():
            case "f":
                print("Alle Daten bleiben im Projektordner erhalten.")
                return
            case "r":
                save_reduced_result(config, _ask_for_object_name())
                clean_working_directories(config)
                return
            case "n":
                clean_working_directories(config)
                return
        print("Ungueltige Auswahl. Bitte f, r oder n eingeben.")


def clean_working_directories(config: PipelineConfig) -> None:
    print("\nBereinige Arbeitsordner...")

    for directory in (config.resolve_path(path) for path in WORKING_DIRECTORIES):
        _clear_path(config, directory)
        print(f"  Geleert: {directory}")

    print("Arbeitsordner bereinigt.")


def save_reduced_result(config: PipelineConfig, object_name: str) -> None:
    target_dir = config.project_dir / "saved_objects" / object_name
    _assert_inside_project(config, target_dir)
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    for source, name, label in (
        (config.data_directories.sparse, "sparse", "Sparse-Ordner"),
        (config.project_dir / "exports" / "splat", "splat", "Splat-Export"),
    ):
        if source.exists():
            shutil.copytree(source, target_dir / name)
            print(f"  Gespeichert: {target_dir / name}")
        else:
            print(f"  {label} nicht gefunden: {source}")

    print(f"Reduziertes Objekt gespeichert: {target_dir}")


def _ask_for_object_name() -> str:
    while True:
        object_name = _sanitize_directory_name(input("Wie soll das Objekt heissen? "))

        if object_name:
            return object_name

        print("Bitte einen gueltigen Objektnamen eingeben.")


def _clear_path(config: PipelineConfig, path: Path) -> None:
    _assert_inside_project(config, path)

    if path.is_dir():
        for child in path.iterdir():
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    elif path.exists():
        path.unlink()
    else:
        path.mkdir(parents=True, exist_ok=True)


def _assert_inside_project(config: PipelineConfig, path: Path) -> None:
    project_dir = config.project_dir.resolve()
    resolved_path = path.resolve()

    if resolved_path != project_dir and project_dir not in resolved_path.parents:
        raise RuntimeError(f"Pfad liegt ausserhalb des Projekts: {resolved_path}")


def _sanitize_directory_name(name: str) -> str:
    name = name.strip()
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", "_", name)
    return name.strip("._ ")
