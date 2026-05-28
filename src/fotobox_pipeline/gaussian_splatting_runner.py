from pathlib import Path

from fotobox_pipeline.config import PipelineConfig
from fotobox_pipeline.process import stream_command


def run_gaussian_splatting(config: PipelineConfig, sparse_model: Path) -> None:
    script_path = config.scripts.gaussian_splatting
    if not script_path.exists():
        raise FileNotFoundError(f"Gaussian-Splatting-Skript nicht gefunden: {script_path}")

    print(f"Starte Gaussian Splatting mit Sparse Modell: {sparse_model.name}")
    stream_command(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(script_path),
            "-SparseModelPath",
            str(sparse_model),
            "-ImagesPath",
            str(config.data_directories.images),
            "-OutputDir",
            str(config.project_dir / "ns-data" / sparse_model.name),
            "-ExportDir",
            str(config.project_dir / "exports" / "splat"),
        ],
        cwd=config.project_dir,
        error_label="Gaussian Splatting",
    )
