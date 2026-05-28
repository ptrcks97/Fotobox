import subprocess
from pathlib import Path

from fotobox_pipeline.config import PipelineConfig
from fotobox_pipeline.operating_system import OperatingSystem


def run_colmap(config: PipelineConfig, operating_system: OperatingSystem) -> None:
    script_path = (
        config.scripts.windows_colmap
        if operating_system == OperatingSystem.WINDOWS
        else config.scripts.apple_colmap
    )
    if not script_path.exists():
        raise FileNotFoundError(f"COLMAP-Skript nicht gefunden: {script_path}")

    print(f"Starte COLMAP: {script_path.name}")
    subprocess.run(_command_for(operating_system, script_path), cwd=config.project_dir, check=True)


def _command_for(operating_system: OperatingSystem, script_path: Path) -> list[str]:
    if operating_system == OperatingSystem.WINDOWS:
        return ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(script_path)]

    return ["bash", str(script_path)]
