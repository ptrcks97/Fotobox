import argparse
from pathlib import Path

from fotobox_pipeline.config import PipelineConfig
from fotobox_pipeline.operating_system import OperatingSystem, ask_for_operating_system
from fotobox_pipeline.pipeline import Pipeline, PipelineAborted
from fotobox_pipeline.results import ask_and_handle_result

STEPS_REQUIRING_OS = {
    "all",
    "colmap",
    "video-to-colmap",
    "existing-to-colmap",
    "gaussian",
}

STEPS_WITH_RESULT_PROMPT = {
    "all",
    "video",
    "masks",
    "colmap",
    "video-to-colmap",
    "existing-to-colmap",
    "gaussian",
    "export",
}

STEPS = (
    "all",
    "video",
    "masks",
    "colmap",
    "video-to-colmap",
    "existing-to-colmap",
    "view",
    "gaussian",
    "export",
)


def main() -> None:
    args = _parse_args()
    project_dir = Path(__file__).resolve().parents[2]
    config = PipelineConfig.load(project_dir)
    operating_system = _resolve_operating_system(args.operating_system, args.step)
    pipeline = Pipeline(config=config, operating_system=operating_system)
    sparse_model = _resolve_sparse_model(config, args.sparse_model)

    try:
        match args.step:
            case "all":
                pipeline.run()
            case "video":
                pipeline.run_video_capture()
            case "masks":
                pipeline.run_masking()
            case "colmap":
                pipeline.run_colmap()
            case "video-to-colmap":
                pipeline.run_video_to_colmap()
            case "existing-to-colmap":
                pipeline.run_existing_data_to_colmap()
            case "view":
                pipeline.run_viewer(sparse_model)
            case "gaussian":
                pipeline.run_existing_colmap_to_gaussian(sparse_model)
            case "export":
                if args.load_config is None:
                    raise SystemExit("--load-config ist fuer den export Schritt erforderlich.")

                pipeline.export_gaussian_splat(
                    config.resolve_path(args.load_config),
                    config.resolve_path(args.output_dir),
                )
    except PipelineAborted:
        return

    if args.step in STEPS_WITH_RESULT_PROMPT:
        ask_and_handle_result(config)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fotobox Pipeline komplett oder schrittweise ausfuehren.",
    )
    parser.add_argument(
        "step",
        nargs="?",
        default="all",
        choices=STEPS,
    )
    parser.add_argument(
        "--os",
        dest="operating_system",
        choices=[OperatingSystem.APPLE.value, OperatingSystem.WINDOWS.value],
    )
    parser.add_argument(
        "--sparse-model",
    )
    parser.add_argument(
        "--load-config",
    )
    parser.add_argument(
        "--output-dir",
        default="exports/splat",
    )
    return parser.parse_args()


def _resolve_operating_system(
    operating_system: str | None,
    step: str,
) -> OperatingSystem:
    if operating_system is not None:
        return OperatingSystem(operating_system)

    if step in STEPS_REQUIRING_OS:
        return ask_for_operating_system()

    return OperatingSystem.WINDOWS


def _resolve_sparse_model(config: PipelineConfig, sparse_model: str | None) -> Path | None:
    if sparse_model is None:
        return None

    path = Path(sparse_model)
    if path.is_absolute():
        return path.resolve()

    sparse_dir_model = config.data_directories.sparse / sparse_model
    return (
        sparse_dir_model.resolve()
        if sparse_dir_model.exists()
        else (config.project_dir / path).resolve()
    )
