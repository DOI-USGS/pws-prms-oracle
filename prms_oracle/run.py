"""Run PRMS / GSFLOW for one control file (replaces flopy.run_model)."""

import pathlib as pl
import shutil
import subprocess

from .prms_file import ControlFile

MAXDATALNLEN = "60000"
READ_ONLY = 0o444
WRITABLE = 0o644


def protect(paths) -> None:
    """generate write-protects an answer set once it is checked, so a
    consumer writing through a symlink into it fails instead of racing."""
    for path in paths:
        pl.Path(path).chmod(READ_ONLY)


def make_writable(path: pl.Path) -> None:
    """A file, or every file under a directory; nothing if absent.
    Windows will not unlink or overwrite a read-only file."""
    path = pl.Path(path)
    if path.is_dir():
        for pp in path.rglob("*"):
            if pp.is_file():
                pp.chmod(WRITABLE)
    elif path.exists():
        path.chmod(WRITABLE)


def run_model(exe: pl.Path, control: ControlFile, log: bool = False) -> None:
    """``exe <control> -MAXDATALNLEN 60000`` in the domain directory.

    The output directory is removed and recreated first; success is the
    model's own "Normal completion" line, as in pywatershed's runner.
    """
    workspace = control.path.parent
    output_dir = control.output_dir
    if output_dir.exists():
        make_writable(output_dir)
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    is_gsflow = "gsflow" in exe.name.lower()
    normal_msg = (
        "Normal completion of GSFLOW"
        if is_gsflow
        else "Normal completion of PRMS"
    )
    cmd = [
        str(exe.resolve()),
        control.path.name,
        "-MAXDATALNLEN",
        MAXDATALNLEN,
    ]
    print(f"running {' '.join(cmd)} in {workspace}", flush=True)
    proc = subprocess.run(
        cmd, cwd=workspace, capture_output=True, text=True, check=False
    )
    if log:
        control.path.with_suffix(".control.log").write_text(
            proc.stdout + proc.stderr
        )
    if proc.returncode != 0 or normal_msg not in proc.stdout:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-30:])
        raise RuntimeError(
            f"{exe.name} failed for {control.path} "
            f"(returncode {proc.returncode}):\n{tail}"
        )
