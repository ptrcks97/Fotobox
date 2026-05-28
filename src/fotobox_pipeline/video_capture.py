import os
import shutil
import subprocess
from pathlib import Path

import cv2

from fotobox_pipeline.config import PipelineConfig
from fotobox_pipeline.environment import load_dotenv
from fotobox_pipeline.process import run_logged


def run_video_capture(config: PipelineConfig) -> None:
    print("  Erstelle lokale Video- und Frame-Ordner...")
    config.data_directories.videos.mkdir(parents=True, exist_ok=True)
    config.data_directories.raw_images.mkdir(parents=True, exist_ok=True)
    load_dotenv(config.project_dir / ".env")

    remote_host = _remote_host(config)
    ssh_options = _ssh_options(config)
    print(f"  Remote-Host: {remote_host}")

    print("  Starte Remote-Videoaufnahme...")
    _run_remote(
        [
            "ssh",
            "-o",
            "BatchMode=yes",
            *ssh_options,
            remote_host,
            "sudo -n /usr/bin/python3 /home/ptrck/video/video_record2.py",
        ],
        "Videoaufnahme auf Remote-Host",
    )
    print("  Kopiere Remote-Videos lokal...")
    _sync_remote_videos(config, remote_host, ssh_options)
    print("  Loesche Remote-Videos...")
    _run_remote(
        [
            "ssh",
            "-o",
            "BatchMode=yes",
            *ssh_options,
            remote_host,
            "sudo -n /usr/bin/rm /home/ptrck/video/videos/*",
        ],
        "Remote-Videos löschen",
    )
    print("  Extrahiere Frames aus dem neuesten Video...")
    _extract_frames(config, _latest_video(config.data_directories.videos))


def _remote_host(config: PipelineConfig) -> str:
    remote_host = os.getenv(config.remote_host_env)
    if not remote_host:
        raise RuntimeError(f"{config.remote_host_env} ist nicht gesetzt.")
    return remote_host


def _ssh_options(config: PipelineConfig) -> list[str]:
    identity_file = os.getenv(config.ssh_identity_file_env)
    if not identity_file:
        print("  SSH-Key: Standard-SSH-Konfiguration")
        return []

    print(f"  SSH-Key: {identity_file}")
    return ["-i", identity_file]


def _run_remote(command: list[str], label: str) -> None:
    result = run_logged(command, label)
    if result.returncode:
        raise RuntimeError(
            "Remote-Befehl fehlgeschlagen.\n"
            f"Befehl: {command}\n"
            f"Return Code: {result.returncode}\n"
            f"STDOUT:\n{result.stdout or '<leer>'}\n"
            f"STDERR:\n{result.stderr or '<leer>'}"
        )


def _sync_remote_videos(config: PipelineConfig, remote_host: str, ssh_options: list[str]) -> None:
    if shutil.which("rsync"):
        print("  Sync-Methode: rsync")
        subprocess.run(
            [
                "rsync",
                "-avz",
                "-e",
                " ".join(["ssh", "-o", "BatchMode=yes", *ssh_options]),
                f"{remote_host}:/home/ptrck/video/videos/",
                str(config.data_directories.videos),
            ],
            check=True,
        )
        return

    print("  Sync-Methode: scp")
    subprocess.run(
        [
            "scp",
            "-o",
            "BatchMode=yes",
            *ssh_options,
            "-r",
            f"{remote_host}:/home/ptrck/video/videos/*",
            str(config.data_directories.videos),
        ],
        check=True,
    )


def _extract_frames(config: PipelineConfig, video_path: Path) -> None:
    capture = cv2.VideoCapture(str(video_path))
    frame_count = 0
    saved_count = 1

    while True:
        success, frame = capture.read()
        if not success:
            break

        if frame_count % config.frame_interval == 0:
            cv2.imwrite(
                str(config.data_directories.raw_images / f"frame_{saved_count:05d}.jpg"),
                frame,
            )
            saved_count += 1
        frame_count += 1

    capture.release()
    print(f"  Video-Frames extrahiert: {saved_count - 1}")


def _latest_video(video_dir: Path) -> Path:
    video_files = [path for path in video_dir.iterdir() if path.is_file()]
    if not video_files:
        raise FileNotFoundError(f"Keine Videos gefunden: {video_dir}")

    latest_video = max(video_files, key=lambda path: path.stat().st_mtime)
    print(f"  Neuestes Video: {latest_video}")
    return latest_video
