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
``manifest_<domain>.json`` -- the record of keys consumers may pin
(PLAN.md "Updating the oracle").
"""

import argparse
import json
import os
import pathlib as pl
import subprocess
import tarfile
import tempfile

from .oracle_key import (
    GENERATED_CBH,
    GENERATED_PATTERNS,
    _excluded,
    asset_names,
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


def release_assets(domain: str) -> set[str]:
    proc = _gh("release", "view", domain, "--json", "assets", check=False)
    if proc.returncode != 0:
        return set()
    return {aa["name"] for aa in json.loads(proc.stdout)["assets"]}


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
            "assets are content-keyed (see PLAN.md).",
        )


def pack_inputs(domain: str, dest: pl.Path) -> pl.Path:
    domain_dir = DOMAINS_DIR / domain
    generated = GENERATED_CBH if makes_cbh(domain_dir) else ()
    with tarfile.open(dest, "w:gz") as tar:
        for path in sorted(domain_dir.rglob("*")):
            rel = path.relative_to(domain_dir)
            if not path.is_file() or _excluded(rel, GENERATED_PATTERNS):
                continue
            if rel.name in generated:
                continue
            tar.add(path, arcname=str(pl.Path(domain) / rel))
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
            for name in GENERATED_CBH:
                tar.add(domain_dir / name, arcname=str(pl.Path(domain) / name))
        else:
            out = control.output_dir
            for path in sorted(out.glob("*.nc")):
                tar.add(
                    path, arcname=str(pl.Path(domain) / out.name / path.name)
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
    path = tmp / name
    path.write_text(json.dumps(fragment, indent=1, sort_keys=True) + "\n")
    _gh("release", "upload", domain, str(path), "--clobber")
    print(f"fragment uploaded: {name}")


def merge_manifest(domain: str) -> dict:
    """Fold every fragment into ``manifest_<domain>.json`` (keys
    accumulate: the manifest lists all keys main ever produced)."""
    manifest_name = f"manifest_{domain}.json"
    present = release_assets(domain)
    fragments = sorted(
        aa
        for aa in present
        if aa.startswith(f"manifest_{domain}_") and aa.endswith(".json")
    )
    manifest = {"inputs": {}, "outputs": {}}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pl.Path(tmp)
        for name in (
            [manifest_name] if manifest_name in present else []
        ) + fragments:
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
        path = tmp / manifest_name
        path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
        _gh("release", "upload", domain, str(path), "--clobber")
    print(f"{manifest_name}: {len(fragments)} fragments merged")
    return manifest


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
    args = parser.parse_args(argv)
    if args.merge_manifest:
        merge_manifest(args.domain)
        return
    if args.control is None:
        parser.error("CONTROL is required unless --merge-manifest")
    if args.exists:
        names = asset_names(args.domain, args.control)
        present = names["outputs_asset"] in release_assets(args.domain)
        print(json.dumps({**names, "present": present}))
        raise SystemExit(0 if present else 1)
    publish(args.domain, args.control, args.update_manifest)


if __name__ == "__main__":
    main()
