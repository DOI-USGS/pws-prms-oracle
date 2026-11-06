"""Pack and publish assets to the per-domain GitHub release (gh CLI).

    python -m prms_oracle.publish drb_2yr nhm            # pack + upload
    python -m prms_oracle.publish drb_2yr nhm --exists   # exit 0 if the
                                                         # outputs asset
                                                         # is published

One release per domain (tag = domain name); assets are content-keyed,
so re-uploading one rewrites identical bytes (``--clobber``: the
platform jobs of a domain run concurrently and may both upload the
inputs). Runs from any branch publish; only main-branch runs record
their keys, each job in its own fragment
``manifest_<domain>_<control>_<platform>.json`` (no concurrent writers
per name), and a single job after the matrix merges the fragments into
``manifest_<domain>.json`` -- the record of keys consumers may pin,
with ``commits``: key -> the commit (GITHUB_SHA) that published it
(README.md "Adding or changing answers").

Pruning: ``--prune-orphans`` deletes inputs/outputs assets the manifest
does not list (branch runs' keys) once they are a week old;
``--prune-superseded --keep N`` keeps the newest N outputs assets per
control x platform and the newest N inputs assets, and drops the rest
from the release and the manifest (on demand only: a consumer commit
may still pin an older key).
"""

import argparse
import datetime as dt
import json
import os
import pathlib as pl
import subprocess
import tarfile
import tempfile

from .convert import check_outputs, expected_files
from .oracle_key import (
    GENERATED_CBH,
    GENERATED_PATTERNS,
    IKEY_MARKER,
    OKEY_MARKER,
    _excluded,
    asset_names,
    inputs_key,
    makes_cbh,
)
from .prms_file import ControlFile

REPO_ROOT = pl.Path(__file__).parents[1]
DOMAINS_DIR = REPO_ROOT / "domains"


def _gh(*args, check=True, **kwargs):
    repo = os.environ.get("GITHUB_REPOSITORY")
    cmd = ["gh", *args] + (["--repo", repo] if repo else [])
    proc = subprocess.run(
        cmd, check=False, text=True, capture_output=True, **kwargs
    )
    if check and proc.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} failed:\n{proc.stderr}")
    return proc


def release_asset_dates(domain: str) -> dict[str, dt.datetime]:
    """Asset name -> upload time (empty when the release does not exist)."""
    proc = _gh("release", "view", domain, "--json", "assets", check=False)
    if proc.returncode != 0:
        if "release not found" in proc.stderr.lower():
            return {}
        # auth/network failures must not read as "no assets yet"
        raise RuntimeError(f"gh release view {domain} failed:\n{proc.stderr}")
    return {
        aa["name"]: dt.datetime.fromisoformat(aa["createdAt"])
        for aa in json.loads(proc.stdout)["assets"]
    }


def release_assets(domain: str) -> set[str]:
    return set(release_asset_dates(domain))


def _manifest(domain: str, tmp: pl.Path) -> dict | None:
    name = f"manifest_{domain}.json"
    if name not in release_assets(domain):
        return None
    _gh("release", "download", domain, "--pattern", name, "--dir", str(tmp))
    return json.loads((tmp / name).read_text())


def _upload_manifest(domain: str, manifest: dict, tmp: pl.Path) -> None:
    path = tmp / f"manifest_{domain}.json"
    path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    _gh("release", "upload", domain, str(path), "--clobber")


def ensure_release(domain: str) -> None:
    if _gh("release", "view", domain, check=False).returncode != 0:
        _gh(
            "release",
            "create",
            domain,
            "--title",
            f"{domain} answers",
            "--notes",
            f"PRMS/GSFLOW inputs and converted outputs for {domain}; "
            "assets are content-keyed (see README.md).",
        )


def _check_marker(path: pl.Path, key: str) -> pl.Path:
    """generate wrote the marker after check_outputs; a stale one would
    pack a key that is not this tree's."""
    if not path.exists():
        raise FileNotFoundError(f"{path}: not written by generate")
    if path.read_text().strip() != key:
        raise ValueError(
            f"{path} holds {path.read_text().strip()!r}, not {key}"
        )
    return path


def pack_inputs(domain: str, dest: pl.Path) -> pl.Path:
    domain_dir = DOMAINS_DIR / domain
    generated = GENERATED_CBH if makes_cbh(domain_dir) else ()
    marker = _check_marker(domain_dir / IKEY_MARKER, inputs_key(domain))
    with tarfile.open(dest, "w:gz") as tar:
        for path in sorted(domain_dir.rglob("*")):
            rel = path.relative_to(domain_dir)
            if not path.is_file() or _excluded(rel, GENERATED_PATTERNS):
                continue
            if rel.name in generated:
                continue
            tar.add(path, arcname=str(pl.Path(domain) / rel))
        # excluded above (it is not part of its own key), packed last
        tar.add(marker, arcname=str(pl.Path(domain) / marker.name))
    return dest


def fetch_outputs(domain: str, control_name: str) -> None:
    """Unpack a published outputs asset into domains/ (a skipped
    make_cbh_only control's CBH files, needed by the domain's others)."""
    asset = asset_names(domain, control_name)["outputs_asset"]
    with tempfile.TemporaryDirectory() as tmp:
        _gh("release", "download", domain, "--pattern", asset, "--dir", tmp)
        with tarfile.open(pl.Path(tmp) / asset) as tar:
            tar.extractall(DOMAINS_DIR, filter="data")
    print(f"unpacked: {asset}", flush=True)


def pack_outputs(domain: str, control_name: str, dest: pl.Path) -> pl.Path:
    control = ControlFile(DOMAINS_DIR / domain / f"{control_name}.control")
    domain_dir = control.path.parent
    with tarfile.open(dest, "w:gz") as tar:
        if "make_cbh_only" in control_name:
            okey = asset_names(domain, control_name)["okey"]
            _check_marker(domain_dir / OKEY_MARKER, okey)
            for name in GENERATED_CBH + (OKEY_MARKER,):
                tar.add(domain_dir / name, arcname=str(pl.Path(domain) / name))
        else:
            # the expected set, not a glob: nothing a consumer leaves in
            # an output directory rides into an asset
            out = control.output_dir
            check_outputs(control, out)
            okey = asset_names(domain, control_name)["okey"]
            _check_marker(out / OKEY_MARKER, okey)
            for name in sorted(expected_files(control) | {OKEY_MARKER}):
                tar.add(
                    out / name, arcname=str(pl.Path(domain) / out.name / name)
                )
    return dest


def publish(domain: str, control_name: str, update_manifest: bool) -> dict:
    names = asset_names(domain, control_name)
    ensure_release(domain)
    present = release_assets(domain)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pl.Path(tmp)
        for kind, packer in (
            ("inputs_asset", pack_inputs),
            ("outputs_asset", pack_outputs),
        ):
            asset = names[kind]
            if asset in present:
                print(f"present: {asset}")
                continue
            path = tmp / asset
            if kind == "inputs_asset":
                packer(domain, path)
            else:
                packer(domain, control_name, path)
            size_mb = path.stat().st_size / 1e6
            if size_mb > 2000:
                raise RuntimeError(
                    f"{asset} is {size_mb:.0f} MB > 2 GB release cap"
                )
            _gh("release", "upload", domain, str(path), "--clobber")
            print(f"uploaded: {asset} ({size_mb:.0f} MB)")
        if update_manifest:
            _upload_fragment(domain, names, tmp)
    return names


def _upload_fragment(domain: str, names: dict, tmp: pl.Path) -> None:
    """This job's keys, under a name only this job writes."""
    name = f"manifest_{domain}_{names['control']}_{names['platform']}.json"
    fragment = {
        "inputs": {names["ikey"]: names["inputs_asset"]},
        "outputs": {
            f"{names['control']}/{names['platform']}/{names['okey']}": names[
                "outputs_asset"
            ]
        },
    }
    commit = os.environ.get("GITHUB_SHA")
    if commit:
        fragment["commits"] = {names["ikey"]: commit, names["okey"]: commit}
    path = tmp / name
    path.write_text(json.dumps(fragment, indent=1, sort_keys=True) + "\n")
    _gh("release", "upload", domain, str(path), "--clobber")
    print(f"fragment uploaded: {name}")


def merge_manifest(domain: str) -> dict:
    """Fold every fragment into ``manifest_<domain>.json`` (keys
    accumulate: the manifest lists all keys main ever produced)."""
    fragments = sorted(
        aa
        for aa in release_assets(domain)
        if aa.startswith(f"manifest_{domain}_") and aa.endswith(".json")
    )
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pl.Path(tmp)
        manifest = _manifest(domain, tmp) or {"inputs": {}, "outputs": {}}
        manifest.setdefault("commits", {})
        for name in fragments:
            _gh(
                "release",
                "download",
                domain,
                "--pattern",
                name,
                "--dir",
                str(tmp),
            )
            part = json.loads((tmp / name).read_text())
            for section, entries in manifest.items():
                entries.update(part.get(section, {}))
        _upload_manifest(domain, manifest, tmp)
    print(f"manifest_{domain}.json: {len(fragments)} fragments merged")
    return manifest


def _delete_assets(domain: str, names: list[str], dry_run: bool) -> None:
    for name in names:
        if not dry_run:
            _gh("release", "delete-asset", domain, name, "--yes")
        print(f"{'would delete' if dry_run else 'deleted'}: {name}")


def prune_orphans(
    domain: str, min_age_days: float = 7, dry_run: bool = False
) -> list[str]:
    """Delete inputs/outputs assets the manifest does not list -- keys no
    main-branch run produced, which consumers may not pin -- once older
    than ``min_age_days`` (a branch under test keeps its assets)."""
    dates = release_asset_dates(domain)
    with tempfile.TemporaryDirectory() as tmp:
        manifest = _manifest(domain, pl.Path(tmp))
    if manifest is None:
        print(f"{domain}: no manifest, nothing pruned")
        return []
    listed = set(manifest["inputs"].values()) | set(
        manifest["outputs"].values()
    )
    cutoff = dt.datetime.now(dt.UTC) - dt.timedelta(days=min_age_days)
    orphans = sorted(
        name
        for name, created in dates.items()
        if name.startswith(("inputs_", "outputs_"))
        and name not in listed
        and created < cutoff
    )
    _delete_assets(domain, orphans, dry_run)
    return orphans


def prune_superseded(
    domain: str, keep: int = 2, dry_run: bool = False
) -> list[str]:
    """Keep the newest ``keep`` outputs assets per control x platform and
    the newest ``keep`` inputs assets (one per domain per rekey, ~20 MB
    on drb_2yr); delete the rest from the release and the manifest. The
    manifest otherwise accumulates every key main ever produced, so
    prune_orphans would never see them."""
    dates = release_asset_dates(domain)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pl.Path(tmp)
        manifest = _manifest(domain, tmp)
        if manifest is None:
            print(f"{domain}: no manifest, nothing pruned")
            return []
        # group -> [(created, manifest key, asset)]; inputs are one group
        groups: dict[str, list[tuple[dt.datetime, str, str]]] = {}
        for key, asset in manifest["outputs"].items():
            control, platform, _okey = key.split("/")
            if asset in dates:  # else: already deleted; drop the entry
                groups.setdefault(f"{control}/{platform}", []).append(
                    (dates[asset], key, asset)
                )
        for key, asset in manifest["inputs"].items():
            if asset in dates:
                groups.setdefault("inputs", []).append(
                    (dates[asset], key, asset)
                )
        doomed = []
        kept: dict[str, dict[str, str]] = {"inputs": {}, "outputs": {}}
        for group, entries in groups.items():
            section = "inputs" if group == "inputs" else "outputs"
            entries.sort(reverse=True)
            for _created, key, asset in entries[:keep]:
                kept[section][key] = asset
            doomed += [asset for _created, _key, asset in entries[keep:]]
        _delete_assets(domain, sorted(doomed), dry_run)
        if not dry_run:
            manifest.update(kept)
            live = set(kept["inputs"]) | {
                key.split("/")[-1] for key in kept["outputs"]
            }
            manifest["commits"] = {
                key: sha
                for key, sha in manifest.get("commits", {}).items()
                if key in live
            }
            _upload_manifest(domain, manifest, tmp)
    return doomed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("domain")
    parser.add_argument("control", nargs="?")
    parser.add_argument(
        "--exists", action="store_true", help="only test presence"
    )
    parser.add_argument(
        "--update-manifest",
        action="store_true",
        help="upload this job's manifest fragment (main-branch runs only)",
    )
    parser.add_argument(
        "--merge-manifest",
        action="store_true",
        help="merge the domain's fragments into manifest_<domain>.json",
    )
    parser.add_argument(
        "--prune-orphans",
        action="store_true",
        help="delete week-old assets the manifest does not list",
    )
    parser.add_argument("--min-age-days", type=float, default=7)
    parser.add_argument(
        "--prune-superseded",
        action="store_true",
        help="keep only the newest --keep outputs per control x platform "
        "and the newest --keep inputs",
    )
    parser.add_argument("--keep", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.merge_manifest:
        merge_manifest(args.domain)
        return
    if args.prune_orphans:
        prune_orphans(args.domain, args.min_age_days, args.dry_run)
        return
    if args.prune_superseded:
        prune_superseded(args.domain, args.keep, args.dry_run)
        return
    if args.control is None:
        parser.error("CONTROL is required unless --merge-manifest / --prune-*")
    if args.exists:
        names = asset_names(args.domain, args.control)
        present = names["outputs_asset"] in release_assets(args.domain)
        print(json.dumps({**names, "present": present}))
        raise SystemExit(0 if present else 1)
    publish(args.domain, args.control, args.update_manifest)


if __name__ == "__main__":
    main()
