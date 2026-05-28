import os
import subprocess
from collections.abc import Mapping
from pathlib import Path


UTF8_ENV = {
    "PYTHONUTF8": "1",
    "PYTHONIOENCODING": "utf-8",
    "TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD": "1",
}


def run_logged(command: list[str], label: str) -> subprocess.CompletedProcess[str]:
    print(f"\n{label}")
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    print("STDOUT")
    print(result.stdout or "<leer>")
    print("STDERR")
    print(result.stderr or "<leer>")
    print("Return Code")
    print(result.returncode)
    return result


def stream_command(
    command: list[str],
    cwd: Path,
    error_label: str,
    env: Mapping[str, str] | None = None,
) -> None:
    print(f"Befehl: {' '.join(command)}")
    process = subprocess.Popen(
        command,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
        env=dict(os.environ, **env) if env else None,
    )
    assert process.stdout is not None
    output = []
    for line in process.stdout:
        print(line, end="")
        output.append(line)

    return_code = process.wait()
    print(f"\n{error_label} Return Code: {return_code}")
    if return_code:
        raise RuntimeError(
            f"{error_label} fehlgeschlagen.\n"
            f"Befehl: {command}\n"
            f"Return Code: {return_code}\n"
            f"Output:\n{''.join(output) or '<leer>'}"
        )
