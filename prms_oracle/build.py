"""Locate or compile the PRMS / GSFLOW executable for a control file.

PRMS is compiled from ``prms_src/<version>/`` with the double-precision
makelist (``make DBL_PREC=true FC=gfortran CC=gcc``), as pywatershed's
``utils/prms_exe_utils.compile_prms`` does. GSFLOW has no source here;
its 2.4.0 binaries are checked in under ``bin/`` (see bin/README.md).
"""

import os
import pathlib as pl
import platform
import shutil
import subprocess
import sys

REPO_ROOT = pl.Path(__file__).parents[1]
BIN_DIR = REPO_ROOT / "bin"
SRC_DIR = REPO_ROOT / "prms_src"

#: PRMS versions with source in prms_src/, by source directory name
SOURCES = {
    "5.2.1": "prms5.2.1",
    "5.2.1.1": "prms5.2.1.1",
    "5.3.0": "prms5.3.0",
}
DEFAULT_SOURCE = "5.2.1"

GSFLOW_BINARIES = {
    "linux": "gsflow_2.4.0_gfortran_linux_dbl_prec",
    "macos": "gsflow_2.4.0_gfortran_mac_arm_dbl_prec",
    "windows": "gsflow_2.4.0_gfortran_windows_dbl_prec.exe",
}


def platform_tag() -> str:
    """``linux-x86_64`` / ``macos-arm64`` / ``windows-x86_64`` -- part of
    the artifact key and of the compiled binary's name."""
    system = {"linux": "linux", "darwin": "macos", "win32": "windows"}[
        sys.platform
    ]
    machine = platform.machine().lower()
    arch = {"x86_64": "x86_64", "amd64": "x86_64", "arm64": "arm64"}.get(
        machine, machine
    )
    return f"{system}-{arch}"


def source_for(exe_desc: str) -> str | None:
    """PRMS source version for a control file's ``executable_desc``;
    None for GSFLOW."""
    exe_desc = exe_desc.lower()
    if "gsflow" in exe_desc:
        return None
    if "5.3" in exe_desc:
        return "5.3.0"
    if "5.2.1.1" in exe_desc:
        return "5.2.1.1"
    return DEFAULT_SOURCE


def exe_path(exe_desc: str) -> pl.Path:
    tag = platform_tag()
    if source_for(exe_desc) is None:
        return BIN_DIR / GSFLOW_BINARIES[tag.split("-")[0]]
    suffix = ".exe" if tag.startswith("windows") else ""
    return BIN_DIR / f"prms_{source_for(exe_desc)}_{tag}_dbl_prec{suffix}"


def compile_prms(version: str, force: bool = False) -> pl.Path:
    """Compile ``prms_src/<version>`` and install it under bin/."""
    binary = exe_path(version)
    if binary.exists() and not force:
        return binary
    src = SRC_DIR / SOURCES[version]
    env = os.environ.copy()
    # prefer the active environment's toolchain (conda-forge gfortran)
    env_bin = pl.Path(sys.prefix) / "bin"
    if (env_bin / "gfortran").exists():
        env["PATH"] = str(env_bin) + os.pathsep + env["PATH"]
    missing = [
        tt
        for tt in ("make", "gcc", "gfortran")
        if not shutil.which(tt, path=env["PATH"])
    ]
    if missing:
        raise FileNotFoundError(f"cannot compile PRMS: {missing} not on PATH")
    print(f"compiling PRMS {version} in {src}", flush=True)
    subprocess.run(
        ["make", "clean", "MAKE=make"], cwd=src, env=env, check=True
    )
    subprocess.run(
        ["make", "DBL_PREC=true", "FC=gfortran", "CC=gcc", "MAKE=make"],
        cwd=src,
        env=env,
        check=True,
    )
    suffix = ".exe" if platform_tag().startswith("windows") else ""
    built = src / "bin" / f"prms{suffix}"
    if not built.exists():
        raise RuntimeError(f"make succeeded but {built} is missing")
    BIN_DIR.mkdir(exist_ok=True)
    shutil.copy(built, binary)
    return binary


def ensure_exe(exe_desc: str) -> pl.Path:
    """Return the executable for ``exe_desc``, compiling PRMS if needed."""
    path = exe_path(exe_desc)
    if path.exists():
        return path
    version = source_for(exe_desc)
    if version is None:
        raise FileNotFoundError(
            f"GSFLOW binary {path} is missing (no source in this repo)"
        )
    return compile_prms(version)
