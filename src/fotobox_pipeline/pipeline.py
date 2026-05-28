from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar

from fotobox_pipeline.config import PipelineConfig
from fotobox_pipeline.operating_system import OperatingSystem
from fotobox_pipeline.results import clean_working_directories

T = TypeVar("T")


class PipelineAborted(RuntimeError):
    pass


@dataclass(frozen=True)
class Pipeline:
    config: PipelineConfig
    operating_system: OperatingSystem

    def run(self) -> None:
        print("\n========== Fotobox Pipeline gestartet ==========")
        print(f"Betriebssystem: {self.operating_system.value}")

        self.run_video_capture("1/6")
        self.run_masking("2/6")
        self.run_colmap("3/6")

        print("Punktwolke erstellt")
        sparse_model = self.choose_sparse_model("4/6")

        if sparse_model is None:
            print("Pipeline beendet: Kein Sparse Modell vorhanden.")
            return

        self.show_point_cloud(sparse_model, "5/6")
        self.run_gaussian_splatting(sparse_model, "6/6")

        print("\n========== Fotobox Pipeline abgeschlossen ==========")

    def run_video_capture(self, prefix: str = "") -> None:
        from fotobox_pipeline.video_capture import run_video_capture

        _run_step(
            _step_label(prefix, "Video aufnehmen und Frames extrahieren"),
            lambda: run_video_capture(self.config),
            self.config,
        )

    def run_masking(self, prefix: str = "") -> None:
        from fotobox_pipeline.image_masking import run_masking

        _run_step(
            _step_label(prefix, "Masken fuer COLMAP erstellen"),
            lambda: run_masking(self.config),
            self.config,
        )

    def run_colmap(self, prefix: str = "") -> None:
        from fotobox_pipeline.colmap_runner import run_colmap

        _run_step(
            _step_label(prefix, "COLMAP sparse Rekonstruktion starten"),
            lambda: run_colmap(self.config, self.operating_system),
            self.config,
        )

    def choose_sparse_model(self, prefix: str = "") -> Path | None:
        from fotobox_pipeline.point_cloud_viewer import choose_sparse_model

        return _run_step(
            _step_label(prefix, "Sparse Modell auswaehlen"),
            lambda: choose_sparse_model(self.config),
            self.config,
        )

    def show_point_cloud(self, sparse_model: Path, prefix: str = "") -> None:
        from fotobox_pipeline.point_cloud_viewer import show_point_cloud

        _run_step(
            _step_label(prefix, "Punktwolke anzeigen"),
            lambda: show_point_cloud(sparse_model),
            self.config,
        )

    def run_gaussian_splatting(self, sparse_model: Path, prefix: str = "") -> None:
        from fotobox_pipeline.gaussian_splatting_runner import run_gaussian_splatting

        if self.operating_system != OperatingSystem.WINDOWS:
            print(
                f"\n[SKIP] {_step_label(prefix, 'Gaussian Splatting starten')} "
                "wird nur unter Windows ausgefuehrt."
            )
            return

        _run_step(
            _step_label(prefix, "Gaussian Splatting starten"),
            lambda: run_gaussian_splatting(self.config, sparse_model),
            self.config,
        )

    def run_video_to_colmap(self) -> None:
        print("\n========== Fotobox Pipeline bis COLMAP gestartet ==========")
        print(f"Betriebssystem: {self.operating_system.value}")
        self.run_video_capture("1/3")
        self.run_masking("2/3")
        self.run_colmap("3/3")
        print("\n========== Fotobox Pipeline bis COLMAP abgeschlossen ==========")

    def run_existing_data_to_colmap(self) -> None:
        print("\n========== Fotobox COLMAP aus vorhandenen Daten gestartet ==========")
        print(f"Betriebssystem: {self.operating_system.value}")
        self.run_masking("1/2")
        self.run_colmap("2/2")
        print("\n========== Fotobox COLMAP aus vorhandenen Daten abgeschlossen ==========")

    def run_existing_colmap_to_gaussian(self, sparse_model: Path | None = None) -> None:
        print("\n========== Fotobox Gaussian Splatting aus vorhandenen Daten gestartet ==========")
        print(f"Betriebssystem: {self.operating_system.value}")

        if sparse_model is None:
            sparse_model = self.choose_sparse_model("1/2")

        if sparse_model is None:
            print("Pipeline beendet: Kein Sparse Modell vorhanden.")
            return

        self.run_gaussian_splatting(sparse_model, "2/2")
        print("\n========== Fotobox Gaussian Splatting abgeschlossen ==========")

    def run_viewer(self, sparse_model: Path | None = None) -> None:
        print("\n========== Fotobox Pointcloud Viewer gestartet ==========")

        if sparse_model is None:
            sparse_model = self.choose_sparse_model("1/2")

        if sparse_model is None:
            print("Viewer beendet: Kein Sparse Modell vorhanden.")
            return

        self.show_point_cloud(sparse_model, "2/2")
        print("\n========== Fotobox Pointcloud Viewer beendet ==========")

    def export_gaussian_splat(self, load_config: Path, output_dir: Path) -> None:
        from fotobox_pipeline.gaussian_export_runner import export_gaussian_splat

        print("\n========== Fotobox Gaussian Export gestartet ==========")
        _run_step(
            "Gaussian Splat exportieren",
            lambda: export_gaussian_splat(self.config, load_config, output_dir),
            self.config,
        )
        print("\n========== Fotobox Gaussian Export abgeschlossen ==========")


def _step_label(prefix: str, label: str) -> str:
    return f"{prefix} {label}" if prefix else label


def _run_step(label: str, action: Callable[[], T], config: PipelineConfig) -> T:
    _confirm_step_or_abort(label, config)
    print(f"\n[START] {label}")

    try:
        result = action()
    except Exception:
        print(f"[FEHLER] {label}")
        raise

    print(f"[OK] {label}")
    return result


def _confirm_step_or_abort(label: str, config: PipelineConfig) -> None:
    while True:
        match input(f"\nMoechtest du '{label}' jetzt ausfuehren? [y/n]: ").strip().casefold():
            case "y":
                return
            case "n":
                _handle_step_abort(config)
                raise PipelineAborted(f"Pipeline vor Schritt abgebrochen: {label}")
        print("Ungueltige Auswahl. Bitte y oder n eingeben.")


def _handle_step_abort(config: PipelineConfig) -> None:
    while True:
        match input("Moechtest du den Fortschritt beibehalten? [y/n]: ").strip().casefold():
            case "y":
                print("Programm abgebrochen. Fortschritt bleibt erhalten.")
                return
            case "n":
                clean_working_directories(config)
                print("Programm abgebrochen. Arbeitsordner wurden bereinigt.")
                return
        print("Ungueltige Auswahl. Bitte y oder n eingeben.")
