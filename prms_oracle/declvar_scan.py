"""Derive the PRMS output-variable table from the Fortran source.

Every PRMS variable is declared with a ``declvar`` call carrying its
name, dimension, type, description and units::

    IF ( declvar(MODNAME, 'gw_upslope', 'ngw', Ngw, 'double', &
 &       'Groundwater flow received from upslope GWRs for each GWR', &
 &       'acre-inches', Gw_upslope)/=0 ) CALL read_error(3, 'gw_upslope')

PRMS 5.3 adds typed wrappers (``declvar_dble`` / ``declvar_real`` /
``declvar_int``) without the type argument. This module scans a source
tree for both forms and writes ``{name: {dim, type, desc, units}}`` as
JSON. The table has the same provenance as the binary, so it is covered
by the artifact key; pywatershed's metadata never enters the oracle.

Usage::

    python -m prms_oracle.declvar_scan prms_src/prms5.2.1 \
        -o prms_oracle/variables_5.2.1.json
"""

import argparse
import json
import pathlib as pl
import re

# a Fortran string literal, '' escapes an apostrophe
_STR = r"'((?:[^']|'')*)'"
_ARG = r"\s*,\s*"
# the module-name argument is a variable (MODNAME, Soilzone_module) or a
# literal ('gwflow')
_MOD = r"(?:\w+|'[^']*')"
_RE_TYPED = re.compile(
    r"declvar\s*\(\s*"
    + _MOD
    + _ARG
    + _STR
    + _ARG
    + _STR
    + _ARG
    + r"[^,]+"
    + _ARG
    + _STR
    + _ARG
    + _STR
    + _ARG
    + _STR,
    re.IGNORECASE,
)
_RE_WRAPPED = re.compile(
    r"declvar_(dble|real|int)\s*\(\s*"
    + _MOD
    + _ARG
    + _STR
    + _ARG
    + _STR
    + _ARG
    + r"[^,]+"
    + _ARG
    + _STR
    + _ARG
    + _STR,
    re.IGNORECASE,
)
_WRAPPED_TYPES = {"dble": "double", "real": "real", "int": "integer"}


def _join_continuations(text: str) -> str:
    # "&\n     &" (or "&\n") continues a statement onto the next line
    text = re.sub(r"&[ \t]*\n[ \t]*&?", " ", text)
    # 'abc'// 'def' concatenates literals: merge them into one literal
    return re.sub(r"'\s*//\s*'", "", text)


def _unescape(ss: str) -> str:
    return ss.replace("''", "'")


def scan_source(src_dir: pl.Path) -> dict[str, dict[str, str]]:
    """Scan ``src_dir`` recursively for declvar calls."""
    table: dict[str, dict[str, str]] = {}
    for path in sorted(pl.Path(src_dir).rglob("*.f90")):
        text = _join_continuations(path.read_text(errors="replace"))
        found = []
        for mm in _RE_TYPED.finditer(text):
            name, dim, typ, desc, units = mm.groups()
            found.append((name, dim, typ.lower(), desc, units))
        for mm in _RE_WRAPPED.finditer(text):
            kind, name, dim, desc, units = mm.groups()
            found.append(
                (name, dim, _WRAPPED_TYPES[kind.lower()], desc, units)
            )
        for name, dim, typ, desc, units in found:
            entry = {
                "dim": dim,
                "type": typ,
                "desc": _unescape(desc),
                "units": _unescape(units),
            }
            if name in table and table[name] != entry:
                raise ValueError(
                    f"{name} declared twice with different metadata:\n"
                    f"  {table[name]}\n  {entry}  ({path})"
                )
            table[name] = entry
    if not table:
        raise ValueError(f"no declvar calls found under {src_dir}")
    return table


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("src_dir", type=pl.Path)
    parser.add_argument("-o", "--output", type=pl.Path, required=True)
    args = parser.parse_args(argv)
    table = scan_source(args.src_dir)
    args.output.write_text(json.dumps(table, indent=1, sort_keys=True) + "\n")
    print(f"{len(table)} variables -> {args.output}")


if __name__ == "__main__":
    main()
