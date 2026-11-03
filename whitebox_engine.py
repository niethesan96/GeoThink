"""Optional WhiteboxTools depression filling with the common GeoThink pipeline.

The same D8, HAND, validation, isolation and export code is used for both engines.
No executable is downloaded automatically by this module.
"""
from pathlib import Path
import importlib.util
import os
import subprocess
import json
from functools import lru_cache


def whitebox_binary():
    spec = importlib.util.find_spec("whitebox")
    if spec is None:
        return None
    package = Path(spec.origin).parent
    name = "whitebox_tools.exe" if os.name == "nt" else "whitebox_tools"
    return next((path for path in (package / name, package / "WBT" / name) if path.is_file()), None)


def run_whitebox(tool, inputs, output_dir, filename, flags=()):
    if tool not in {"FillDepressions", "D8Pointer", "D8FlowAccumulation", "ElevationAboveStream"}:
        raise ValueError("Unsupported Whitebox tool")
    binary = whitebox_binary()
    if binary is None:
        raise RuntimeError("WhiteboxTools executable is missing; install it before selecting the whitebox engine")
    output = Path(output_dir).resolve() / filename
    completed = subprocess.run([
        str(binary), f"--run={tool}",
        *[f"--{name}={Path(value).resolve()}" for name, value in inputs.items()],
        f"--output={output}", f"--wd={Path(output_dir).resolve()}", *flags,
    ], capture_output=True, text=True, timeout=300,
       creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    if completed.returncode != 0 or not output.exists():
        raise RuntimeError(f"WhiteboxTools filling failed: {(completed.stderr or completed.stdout)[-1500:]}")
    return str(output)


@lru_cache(maxsize=2)
def whitebox_version():
    binary = whitebox_binary()
    if binary is None:
        return "unavailable"
    result = subprocess.run([str(binary), "--version"], capture_output=True, text=True, timeout=15,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    return result.stdout.splitlines()[0] if result.stdout.splitlines() else "unknown"


def fill_with_whitebox(dem_path, output_dir):
    import numpy as np
    import rasterio
    with rasterio.open(dem_path) as src:
        values = src.read(1)
        valid = (src.read_masks(1) > 0) & np.isfinite(values)
    if not valid.any():
        raise ValueError("No valid terrain samples to condition")
    # Whitebox v2.0 saves filled GeoTIFFs as float32 even for float64 input.
    # Its automatic increments can fall below one ULP at plateau elevations.
    increment = max(1e-6, float(2 * np.spacing(np.float32(np.max(np.abs(values[valid]))))))
    output = run_whitebox("FillDepressions", {"dem": dem_path}, output_dir, "dem_whitebox.tif",
        ("--fix_flats", f"--flat_increment={increment:.12g}"))
    metadata = {"tool": "FillDepressions", "version": whitebox_version(),
        "flat_increment_m": increment, "numeric_rule": "two float32 ULPs at the maximum absolute input elevation, with a 1 micrometre floor",
        "reason": "Retain strictly descending flat drainage paths after the native tool writes float32 elevations",
        "scope": "Numerical terrain conditioning, not flood-threshold calibration"}
    (Path(output_dir) / "conditioning.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return output


async def execute_workflow(workflow, dispatch_override=None, initial_context=None, completed_steps=None):
    from executor import execute_workflow as execute
    context = dict(initial_context or {})
    context["engine"] = "whitebox"
    return await execute(workflow, dispatch_override=dispatch_override,
                         initial_context=context, completed_steps=completed_steps)
