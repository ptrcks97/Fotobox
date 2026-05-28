from pathlib import Path

from fotobox_pipeline.config import PipelineConfig
from fotobox_pipeline.process import UTF8_ENV, stream_command


def export_gaussian_splat(config: PipelineConfig, load_config: Path, output_dir: Path) -> None:
    if not load_config.exists():
        raise FileNotFoundError(f"Nerfstudio config.yml nicht gefunden: {load_config}")

    print(f"Exportiere Gaussian Splat nach: {output_dir}")
    stream_command(
        [
            "ns-export",
            "gaussian-splat",
            "--load-config",
            str(load_config),
            "--output-dir",
            str(output_dir),
        ],
        cwd=config.project_dir,
        error_label="Gaussian Export",
        env=UTF8_ENV,
    )
