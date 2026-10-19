"""Pack and publish assets to the per-domain GitHub release (gh CLI).

    python -m prms_oracle.publish drb_2yr nhm            # pack + upload
    python -m prms_oracle.publish drb_2yr nhm --exists   # exit 0 if the
                                                         # outputs asset
                                                         # is published

One release per domain (tag = domain name); assets are appended, never
replaced. Runs from any branch publish (keys are content-addressed, so
this is idempotent); only main-branch runs update the domain's
``manifest_<domain>.json`` asset -- the record of keys consumers may
pin (PLAN.md "Updating the oracle").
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
    return subprocess.run(
        cmd, check=check, text=True, capture_output=True, **kwargs
    )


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
            _gh("release", "upload", domain, str(path))
            print(f"uploaded: {asset} ({size_mb:.0f} MB)")
        if update_manifest:
            _update_manifest(domain, names, tmp)
    return names


def _update_manifest(domain: str, names: dict, tmp: pl.Path) -> None:
    manifest_name = f"manifest_{domain}.json"
    path = tmp / manifest_name
    manifest = {"inputs": {}, "outputs": {}}
    if manifest_name in release_assets(domain):
        _gh(
            "release",
            "download",
            domain,
            "--pattern",
            manifest_name,
            "--dir",
            str(tmp),
        )
        manifest = json.loads(path.read_text())
    manifest["inputs"][names["ikey"]] = names["inputs_asset"]
    manifest["outputs"][
        f"{names['control']}/{names['platform']}/{names['okey']}"
    ] = names["outputs_asset"]
    path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    _gh("release", "upload", domain, str(path), "--clobber")
    print(f"manifest updated: {manifest_name}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("domain")
    parser.add_argument("control")
    parser.add_argument(
        "--exists", action="store_true", help="only test presence"
    )
    parser.add_argument(
        "--update-manifest", action="store_true", help="main-branch runs only"
    )
    args = parser.parse_args(argv)
    if args.exists:
        names = asset_names(args.domain, args.control)
        present = names["outputs_asset"] in release_assets(args.domain)
        print(json.dumps({**names, "present": present}))
        raise SystemExit(0 if present else 1)
    publish(args.domain, args.control, args.update_manifest)


if __name__ == "__main__":
    main()
