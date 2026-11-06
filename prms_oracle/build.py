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
}
#: a control file's executable_desc (lowercased) -> PRMS source version;
#: None is GSFLOW. The control file is the one record of what ran.
MODELS = {
    "prms 5.2.1": "5.2.1",
    "prms 5.2.1.1": "5.2.1.1",
    "gsflow 2.4.0": None,
}

GSFLOW_BINARIES = {
    "linux": "gsflow_2.4.0_gfortran_linux_dbl_prec",
    "macos": "gsflow_2.4.0_gfortran_mac_arm_dbl_prec",
    "windows": "gsflow_2.4.0_gfortran_windows_dbl_prec.exe",
}
#: how the checked-in GSFLOW binaries were built (bin/README.md)
GSFLOW_BUILD = (
    "gsflow_v2.4.0 branch rebase_output_precision_pws commit 7f61c53c, "
    "gfortran 15 (conda-forge), double precision (-freal-4-real-8)"
)
#: the PRMS build: makelist_double_precision promotes every real
PRMS_BUILD = "make DBL_PREC=true, double precision (-freal-4-real-8)"

# conda-lock platform names, by platform_tag(); CI installs from these
# files (oracle.yaml) and the outputs key hashes them
LOCK_PLATFORM = {
    "linux-x86_64": "linux-64",
    "macos-arm64": "osx-arm64",
    "windows-x86_64": "win-64",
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


def lock_platform(tag: str | None = None) -> str:
    """conda-lock's name for a platform tag (default: this machine's);
    the three supported ones are LOCK_PLATFORM's keys. On the path of
    every key and every netCDF write, so an unsupported platform fails
    here with its name."""
    tag = tag or platform_tag()
    if tag not in LOCK_PLATFORM:
        raise ValueError(
            f"platform {tag}: no lock file; supported: "
            f"{', '.join(LOCK_PLATFORM)} (README 'Compilers and platforms')"
        )
    return LOCK_PLATFORM[tag]


def lock_file(tag: str | None = None) -> pl.Path:
    """The resolved environment for a platform (default: this machine's),
    solved from environment.yaml by ``conda-lock`` (README
    "Installation")."""
    return REPO_ROOT / "envs" / f"conda-{lock_platform(tag)}.lock"


def gfortran_version() -> str:
    """The gfortran the lock file pins (what CI compiles PRMS with)."""
    name = lock_platform()
    for line in lock_file().read_text().splitlines():
        if f"/{name}/gfortran-" in line:
            return line.rsplit("/", 1)[1].split("-")[1]
    raise ValueError(f"{lock_file()}: no gfortran package")


def source_for(exe_desc: str) -> str | None:
    """PRMS source version for a control file's ``executable_desc``;
    None for GSFLOW. Exact match, no default."""
    if exe_desc.lower() not in MODELS:
        raise ValueError(
            f"executable_desc {exe_desc!r}: expected one of {list(MODELS)}"
        )
    return MODELS[exe_desc.lower()]


def exe_path(exe_desc: str, tag: str | None = None) -> pl.Path:
    return _exe_path(source_for(exe_desc), tag)


def _exe_path(version: str | None, tag: str | None = None) -> pl.Path:
    """bin/ path of the PRMS build for ``version``, or of the GSFLOW
    binary for None, on a platform (default: this machine's)."""
    tag = tag or platform_tag()
    if version is None:
        return BIN_DIR / GSFLOW_BINARIES[tag.split("-")[0]]
    return BIN_DIR / f"prms_{version}_{tag}_dbl_prec{exe_suffix(tag)}"


def exe_suffix(tag: str | None = None) -> str:
    """``.exe`` on Windows, where CreateProcess will not find an
    extensionless binary; empty elsewhere."""
    return ".exe" if (tag or platform_tag()).startswith("windows") else ""


def compile_prms(version: str, force: bool = False) -> pl.Path:
    """Compile ``prms_src/<version>`` (double precision) and install it
    under bin/."""
    binary = _exe_path(version)
    if binary.exists() and not force:
        return binary
    print(f"compiling PRMS {version}", flush=True)
    compile_tree(SRC_DIR / SOURCES[version], binary, dbl=True)
    return binary


def compile_tree(src: pl.Path, binary: pl.Path, dbl: bool = True) -> pl.Path:
    """``make`` in ``src`` and copy the result to ``binary``. ``dbl``
    selects makelist_double_precision (every real promoted to double);
    False builds single precision as USGS ships PRMS (released.py)."""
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
    print(f"make {'DBL_PREC=true ' if dbl else ''}in {src}", flush=True)
    subprocess.run(
        ["make", "clean", "MAKE=make"], cwd=src, env=env, check=True
    )
    flags = ["DBL_PREC=true"] if dbl else []
    subprocess.run(
        ["make", *flags, "FC=gfortran", "CC=gcc", "MAKE=make"],
        cwd=src,
        env=env,
        check=True,
    )
    suffix = ".exe" if platform_tag().startswith("windows") else ""
    built = src / "bin" / f"prms{suffix}"
    if not built.exists():
        raise RuntimeError(f"make succeeded but {built} is missing")
    binary.parent.mkdir(exist_ok=True)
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
