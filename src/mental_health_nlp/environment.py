"""Collect diagnostic information about the runtime environment.

Every check here is informational only: a missing tool (uv, git,
nvidia-smi, nvcc, ...) or an unsupported platform must never raise — it is
recorded as `None` instead.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
from dataclasses import asdict, dataclass
from importlib import metadata
from pathlib import Path


def _run(command: list[str]) -> str | None:
    """Run `command` and return its stripped stdout, or None if it fails or is unavailable."""
    if shutil.which(command[0]) is None:
        return None
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
    except (subprocess.SubprocessError, OSError):
        return None
    return result.stdout.strip() or None


def get_os_info() -> str:
    return f"{platform.system()} {platform.release()} ({platform.version()})"


def get_python_version() -> str:
    return platform.python_version()


def get_uv_version() -> str | None:
    return _run(["uv", "--version"])


def get_git_version() -> str | None:
    return _run(["git", "--version"])


def get_cpu_info() -> str | None:
    system = platform.system()
    if system == "Darwin":
        return _run(["sysctl", "-n", "machdep.cpu.brand_string"])
    if system == "Linux":
        try:
            with Path("/proc/cpuinfo").open(encoding="utf-8") as handle:
                for line in handle:
                    if line.lower().startswith("model name"):
                        return line.split(":", 1)[1].strip()
        except OSError:
            return None
        return None
    return platform.processor() or None


def get_logical_cpu_count() -> int | None:
    return os.cpu_count()


def get_total_memory_bytes() -> int | None:
    system = platform.system()
    if system == "Darwin":
        output = _run(["sysctl", "-n", "hw.memsize"])
        return int(output) if output and output.isdigit() else None
    if system == "Linux":
        try:
            with Path("/proc/meminfo").open(encoding="utf-8") as handle:
                for line in handle:
                    if line.startswith("MemTotal:"):
                        parts = line.split()
                        if len(parts) >= 2 and parts[1].isdigit():
                            return int(parts[1]) * 1024
        except OSError:
            return None
        return None
    if system == "Windows":
        output = _run(["wmic", "computersystem", "get", "TotalPhysicalMemory"])
        if output:
            digits = "".join(ch for ch in output if ch.isdigit())
            return int(digits) if digits else None
        return None
    return None


def get_gpu_info() -> dict[str, str | None]:
    output = _run(["nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader"])
    if not output:
        return {"gpu_model": None, "nvidia_driver_version": None}
    first_line = output.splitlines()[0]
    parts = [part.strip() for part in first_line.split(",")]
    gpu_model = parts[0] if len(parts) > 0 and parts[0] else None
    driver_version = parts[1] if len(parts) > 1 and parts[1] else None
    return {"gpu_model": gpu_model, "nvidia_driver_version": driver_version}


def get_cuda_version() -> str | None:
    output = _run(["nvcc", "--version"])
    if not output:
        return None
    for line in output.splitlines():
        if "release" in line.lower():
            return line.strip()
    return None


def get_git_branch(repo_root: Path) -> str | None:
    return _run(["git", "-C", str(repo_root), "rev-parse", "--abbrev-ref", "HEAD"])


def get_git_commit(repo_root: Path) -> str | None:
    return _run(["git", "-C", str(repo_root), "rev-parse", "HEAD"])


def get_project_version() -> str | None:
    try:
        return metadata.version("mental-health-nlp")
    except metadata.PackageNotFoundError:
        return None


@dataclass(frozen=True)
class EnvironmentReport:
    operating_system: str
    python_version: str
    uv_version: str | None
    git_version: str | None
    cpu_info: str | None
    logical_cpu_count: int | None
    total_memory_bytes: int | None
    gpu_model: str | None
    nvidia_driver_version: str | None
    cuda_version: str | None
    git_branch: str | None
    git_commit: str | None
    project_version: str | None

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def collect_environment_report(repo_root: Path) -> EnvironmentReport:
    gpu_info = get_gpu_info()
    return EnvironmentReport(
        operating_system=get_os_info(),
        python_version=get_python_version(),
        uv_version=get_uv_version(),
        git_version=get_git_version(),
        cpu_info=get_cpu_info(),
        logical_cpu_count=get_logical_cpu_count(),
        total_memory_bytes=get_total_memory_bytes(),
        gpu_model=gpu_info["gpu_model"],
        nvidia_driver_version=gpu_info["nvidia_driver_version"],
        cuda_version=get_cuda_version(),
        git_branch=get_git_branch(repo_root),
        git_commit=get_git_commit(repo_root),
        project_version=get_project_version(),
    )
