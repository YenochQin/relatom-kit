import ast
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

sys.path.insert(0, str(SRC))


def _run_python(code: str) -> dict[str, object]:
    env = os.environ.copy()
    existing_pythonpath = env.get("PYTHONPATH")
    env["PYTHONPATH"] = (
        f"{SRC}{os.pathsep}{existing_pythonpath}" if existing_pythonpath else str(SRC)
    )

    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout)


def test_import_relatom_kit_keeps_core_boundary_without_ml_and_plot() -> None:
    result = _run_python(
        """
import json
import sys

import relatom_kit
import relatom_kit.data_IO

print(json.dumps({
    "ml_loaded": any(name == "relatom_kit.ml_module" or name.startswith("relatom_kit.ml_module.") for name in sys.modules),
    "plot_loaded": any(name == "relatom_kit.plot" or name.startswith("relatom_kit.plot.") for name in sys.modules),
    "has_ml_config": hasattr(relatom_kit.data_IO, "MLCalConfig"),
    "has_load_config": hasattr(relatom_kit.data_IO, "load_config"),
}))
"""
    )

    assert result["ml_loaded"] is False
    assert result["plot_loaded"] is False
    assert result["has_ml_config"] is False
    assert result["has_load_config"] is False


def test_relatom_kit_distribution_no_longer_contains_ml_layer() -> None:
    result = _run_python(
        """
import json
from pathlib import Path
import relatom_kit

print(json.dumps({
    "ml_path_exists": (Path(relatom_kit.__file__).parent / "ml_module").exists(),
}))
"""
    )

    assert result["ml_path_exists"] is False


def test_import_relatom_kit_plot_loads_plot_layer_without_ml() -> None:
    result = _run_python(
        """
import json
import sys

import relatom_kit.plot

print(json.dumps({
    "ml_loaded": any(name == "relatom_kit.ml_module" or name.startswith("relatom_kit.ml_module.") for name in sys.modules),
    "plot_loaded": any(name == "relatom_kit.plot" or name.startswith("relatom_kit.plot.") for name in sys.modules),
    "has_plot_bar": hasattr(relatom_kit.plot, "inter_coupling_channel_bar"),
}))
"""
    )

    assert result["ml_loaded"] is False
    assert result["plot_loaded"] is True
    assert result["has_plot_bar"] is True


def test_core_sources_do_not_import_ml_module() -> None:
    core_roots = [
        ROOT / "src" / "relatom_kit" / "data_IO",
        ROOT / "src" / "relatom_kit" / "grasp_data_extractor",
        ROOT / "src" / "relatom_kit" / "CSFs_processor",
        ROOT / "src" / "relatom_kit" / "utils" / "data_modules.py",
        ROOT / "src" / "relatom_kit" / "utils" / "environment_config.py",
        ROOT / "src" / "relatom_kit" / "utils" / "quadrupole_deformation.py",
        ROOT / "src" / "relatom_kit" / "utils" / "tool_function.py",
    ]

    offending_imports: list[str] = []

    for root in core_roots:
        paths = [root] if root.is_file() else sorted(root.rglob("*.py"))
        for path in paths:
            module_tree = ast.parse(
                path.read_text(encoding="utf-8"), filename=str(path)
            )
            for node in ast.walk(module_tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if (
                            alias.name == "relatom_kit.ml_module"
                            or alias.name.startswith("relatom_kit.ml_module.")
                        ):
                            offending_imports.append(f"{path}: import {alias.name}")
                elif isinstance(node, ast.ImportFrom):
                    if node.module is None:
                        continue
                    parts = node.module.split(".")
                    if "ml_module" in parts:
                        offending_imports.append(
                            f"{path}: from {'.' * node.level}{node.module} import ..."
                        )

    assert offending_imports == []
