"""The key's own invariants -- what the Oct 2026 Windows regressions
broke: the same files must give the same digest on every platform, in
every creation order, with run products excluded."""

import hashlib
import pathlib as pl

from prms_oracle import build, oracle_key
from prms_oracle.oracle_key import hash_tree

FILES = {
    "a.control": b"####\nmodel_mode\n1\n4\nPRMS5\n",
    "B.param": b"Written by Bandit version 0.8.1\n",
    "sub/deep/x.cbh": b"Written by Bandit\n",
    "sub/y.data": b"1 2 3\n",
}


def _write(root: pl.Path, files: dict, order=None) -> pl.Path:
    for name in order or files:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(files[name])
    return root


def test_hash_tree_independent_of_creation_order(tmp_path):
    one = _write(tmp_path / "one", FILES)
    two = _write(tmp_path / "two", FILES, order=reversed(list(FILES)))
    assert hash_tree(one) == hash_tree(two)


def test_hash_tree_matches_reference_digest(tmp_path):
    """Sorted by path parts, ASCII order (B.param before a.control),
    posix separators: a platform whose pathlib sorts case-insensitively
    or joins with backslashes (Windows did both) fails here."""
    root = _write(tmp_path, FILES)
    digest = hashlib.sha256()
    for name in sorted(FILES, key=lambda nn: pl.PurePosixPath(nn).parts):
        digest.update(name.encode())
        digest.update(b"\0")
        digest.update(FILES[name])
        digest.update(b"\0")
    assert hash_tree(root) == digest.hexdigest()


def test_hash_tree_excludes_run_products(tmp_path):
    root = _write(tmp_path, FILES)
    clean = hash_tree(root, oracle_key.GENERATED_PATTERNS)
    (root / "output").mkdir()
    (root / "output" / "v.csv").write_bytes(b"1")
    (root / "soltab_debug").write_bytes(b"x")
    (root / "run.log").write_bytes(b"x")
    (root / "cascade.msgs").write_bytes(b"x")
    (root / ".oracle_ikey").write_bytes(b"0123456789abcdef\n")
    (root / "prcp.nc").write_bytes(b"x")
    assert (
        hash_tree(root, oracle_key.GENERATED_PATTERNS, ("prcp.nc",)) == clean
    )
    assert hash_tree(root) != clean


def test_hash_tree_sees_one_changed_byte(tmp_path):
    root = _write(tmp_path, FILES)
    before = hash_tree(root)
    (root / "sub" / "y.data").write_bytes(b"1 2 4\n")
    assert hash_tree(root) != before


def test_every_platform_has_a_resolved_environment():
    """CI installs from envs/conda-<platform>.lock and the outputs key
    hashes it; all three must exist, be explicit lists, and pin the same
    gfortran, or the platforms' keys describe different toolchains."""
    gfortrans = set()
    for name in build.LOCK_PLATFORM.values():
        lines = (
            (oracle_key.REPO_ROOT / "envs" / f"conda-{name}.lock")
            .read_text()
            .splitlines()
        )
        assert "@EXPLICIT" in lines
        (gfortran,) = [ll for ll in lines if f"/{name}/gfortran-" in ll]
        gfortrans.add(gfortran.rsplit("/", 1)[1].split("-")[1])
    assert len(gfortrans) == 1, gfortrans
    assert build.lock_file().exists()
    assert build.gfortran_version() in gfortrans
