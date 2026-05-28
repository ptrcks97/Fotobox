import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ScriptConfig:
    windows_colmap: Path
    apple_colmap: Path
    gaussian_splatting: Path


@dataclass(frozen=True)
class DataDirectoryConfig:
    videos: Path
    raw_images: Path
    images: Path
    masks: Path
    sparse: Path


@dataclass(frozen=True)
class OutputConfig:
    database: Path


@dataclass(frozen=True)
class PipelineConfig:
    scripts: ScriptConfig
    data_directories: DataDirectoryConfig
    outputs: OutputConfig
    project_dir: Path
    remote_host_env: str
    ssh_identity_file_env: str
    frame_interval: int
    mask_crop_percent: float

    @classmethod
    def load(cls, pipeline_project_dir: Path) -> "PipelineConfig":
        with (pipeline_project_dir / "config" / "pipeline_config.json").open(
            "r",
            encoding="utf-8",
        ) as config_file:
            raw = json.load(config_file)

        return cls(
            project_dir=pipeline_project_dir,
            remote_host_env=raw["remote_host_env"],
            ssh_identity_file_env=raw["ssh_identity_file_env"],
            frame_interval=int(raw["frame_interval"]),
            mask_crop_percent=float(raw["mask_crop_percent"]),
            scripts=ScriptConfig(**_resolve_paths(raw["scripts"], pipeline_project_dir)),
            data_directories=DataDirectoryConfig(
                **_resolve_paths(raw["data_directories"], pipeline_project_dir)
            ),
            outputs=OutputConfig(_resolve(raw["outputs"]["database"], pipeline_project_dir)),
        )

    def resolve_path(self, path_value: str | Path) -> Path:
        return _resolve(path_value, self.project_dir)


def _resolve_paths(paths: dict[str, str], base_dir: Path) -> dict[str, Path]:
    return {key: _resolve(value, base_dir) for key, value in paths.items()}


def _resolve(path_value: str | Path, base_dir: Path) -> Path:
    path = Path(path_value)
    return path.resolve() if path.is_absolute() else (base_dir / path).resolve()
