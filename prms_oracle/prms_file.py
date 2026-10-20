"""Readers for PRMS control and parameter files.

Trimmed from pywatershed's ``utils/prms5_file_util.py``: the oracle only
needs control options and the spatial coordinates (``nhm_id``,
``nhm_seg``) from a parameter file.
"""

import pathlib as pl

import numpy as np

_INT, _FLOAT, _CHAR = 1, 2, 4


def _read_values(lines, pos, n_values, data_type):
    if data_type == _INT:
        arr = np.array(
            [int(lines[pos + ii].split()[0]) for ii in range(n_values)]
        )
    elif data_type == _FLOAT:
        arr = np.array(
            [float(lines[pos + ii].split()[0]) for ii in range(n_values)]
        )
    elif data_type == _CHAR:
        arr = np.array([lines[pos + ii] for ii in range(n_values)], dtype="O")
    else:
        raise ValueError(f"unknown PRMS data type {data_type}")
    return arr, pos + n_values


def _read_lines(path):
    with open(path) as ff:
        return [ll.rstrip("\n").rstrip() for ll in ff]


class ControlFile:
    """A PRMS control file as ``{name: np.ndarray}``, plus the few
    derived values the oracle uses."""

    def __init__(self, path: pl.Path):
        self.path = pl.Path(path)
        self.entries: dict[str, np.ndarray] = {}
        lines = _read_lines(self.path)
        pos = 0
        while pos < len(lines):
            if lines[pos] != "####":
                pos += 1
                continue
            name = lines[pos + 1].split()[0]
            n_values = int(lines[pos + 2].split()[0])
            data_type = int(lines[pos + 3].split()[0])
            arr, pos = _read_values(lines, pos + 4, n_values, data_type)
            self.entries[name] = arr

    def _scalar(self, name, default=None):
        if name not in self.entries:
            return default
        return self.entries[name][0]

    @property
    def executable_desc(self) -> str:
        return str(self._scalar("executable_desc", "prms")).lower()

    @property
    def parameter_file(self) -> pl.Path:
        return self.path.parent / str(self._scalar("param_file"))

    @property
    def output_dir(self) -> pl.Path:
        """The directory PRMS writes its per-variable csv files to
        (``nhruOutBaseFileName`` / ``nsegmentOutBaseFileName``)."""
        dirs = {
            str(self._scalar(key)).strip()
            for key in ("nhruOutBaseFileName", "nsegmentOutBaseFileName")
            if key in self.entries
        }
        if len(dirs) != 1:
            raise ValueError(
                f"{self.path}: expected one output directory, found {dirs}"
            )
        return self.path.parent / dirs.pop()

    @property
    def nhru_out_vars(self) -> list[str]:
        return [str(vv) for vv in self.entries.get("nhruOutVar_names", [])]

    @property
    def nsegment_out_vars(self) -> list[str]:
        return [str(vv) for vv in self.entries.get("nsegmentOutVar_names", [])]

    @property
    def model_mode(self) -> str:
        return str(self._scalar("model_mode", "PRMS5"))


class ParameterFile:
    """Dimensions and parameters of a PRMS parameter file.

    Only one- and two-dimensional parameters are kept (as in pywatershed,
    2-D arrays are reshaped to the reversed declared dims)."""

    def __init__(self, path: pl.Path):
        self.path = pl.Path(path)
        self.dimensions: dict[str, int] = {}
        self.parameters: dict[str, np.ndarray] = {}
        lines = _read_lines(self.path)
        try:
            dims_start = lines.index("** Dimensions **")
            pars_start = lines.index("** Parameters **")
        except ValueError as err:
            raise ValueError(f"malformed parameter file {self.path}") from err

        pos = dims_start
        while pos < pars_start:
            if lines[pos] == "####":
                self.dimensions[lines[pos + 1].split()[0]] = int(
                    lines[pos + 2].split()[0]
                )
                pos += 3
            else:
                pos += 1

        pos = pars_start
        while pos < len(lines):
            if lines[pos] != "####":
                pos += 1
                continue
            name = lines[pos + 1].split()[0]
            n_dims = int(lines[pos + 2].split()[0])
            dim_names = [
                lines[pos + 3 + ii].split()[0] for ii in range(n_dims)
            ]
            pos += 3 + n_dims
            n_values = int(lines[pos].split()[0])
            data_type = int(lines[pos + 1].split()[0])
            arr, pos = _read_values(lines, pos + 2, n_values, data_type)
            if n_dims == 2:
                arr = arr.reshape(
                    tuple(self.dimensions[dd] for dd in dim_names[::-1])
                )
            self.parameters[name] = arr

    def coordinate(self, name: str) -> np.ndarray | None:
        """``nhm_id`` / ``nhm_seg`` when present, else None."""
        return self.parameters.get(name)

    def hru_ids(self) -> np.ndarray:
        """``nhm_id`` when present, else 1..nhru: PRMS csv headers and
        pywatershed (prms_parameters.py fills a missing nhm_id with
        ``np.arange(1, nhru + 1)``) both count HRUs from 1."""
        ids = self.coordinate("nhm_id")
        if ids is None:
            ids = np.arange(1, self.dimensions["nhru"] + 1)
        return ids
