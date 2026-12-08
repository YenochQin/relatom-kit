import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

sys.path.insert(0, str(SRC))


@pytest.fixture(autouse=True)
def preserve_relatom_kit_modules() -> None:
    saved_modules = {
        name: module
        for name, module in sys.modules.items()
        if name == "relatom_kit" or name.startswith("relatom_kit.")
    }
    yield
    for module_name in list(sys.modules):
        if (
            module_name == "relatom_kit"
            or module_name.startswith("relatom_kit.")
        ):
            sys.modules.pop(module_name, None)
    sys.modules.update(saved_modules)


def _run_python(code: str) -> dict[str, object]:
    env = os.environ.copy()
    existing_pythonpath = env.get("PYTHONPATH")
    env["PYTHONPATH"] = (
        f"{SRC}{os.pathsep}{existing_pythonpath}"
        if existing_pythonpath
        else str(SRC)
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


def _clear_relatom_kit_modules() -> None:
    for module_name in list(sys.modules):
        if (
            module_name == "relatom_kit"
            or module_name.startswith("relatom_kit.")
        ):
            sys.modules.pop(module_name, None)


def test_import_relatom_kit_keeps_root_lightweight() -> None:
    result = _run_python(
        """
import json
import sys

import relatom_kit

print(json.dumps({
    "all": relatom_kit.__all__,
    "ml_loaded": any(name == "relatom_kit.ml_module" or name.startswith("relatom_kit.ml_module.") for name in sys.modules),
    "plot_loaded": any(name == "relatom_kit.plot" or name.startswith("relatom_kit.plot.") for name in sys.modules),
}))
"""
    )

    assert result["all"] == ["__author__", "__version__"]
    assert result["ml_loaded"] is False
    assert result["plot_loaded"] is False


def test_import_relatom_kit_data_io_does_not_load_ml_module() -> None:
    result = _run_python(
        """
import json
import sys

import relatom_kit.data_IO

print(json.dumps({
    "ml_loaded": any(name == "relatom_kit.ml_module" or name.startswith("relatom_kit.ml_module.") for name in sys.modules),
    "plot_loaded": any(name == "relatom_kit.plot" or name.startswith("relatom_kit.plot.") for name in sys.modules),
}))
"""
    )

    assert result["ml_loaded"] is False
    assert result["plot_loaded"] is False


def test_root_does_not_expose_tools_configuration() -> None:
    _clear_relatom_kit_modules()
    relatom_kit = importlib.import_module("relatom_kit")

    assert "relatom_kit.data_IO" not in sys.modules
    assert not hasattr(relatom_kit, "MLCalConfig")
    assert not hasattr(relatom_kit, "CalPath")
    assert not hasattr(relatom_kit, "load_config")
    assert "relatom_kit.ml_module" not in sys.modules


def test_root_no_longer_exposes_ml_or_plot_compat_exports() -> None:
    _clear_relatom_kit_modules()
    relatom_kit = importlib.import_module("relatom_kit")
    relatom_kit_utils = importlib.import_module("relatom_kit.utils")

    assert not hasattr(relatom_kit, "train_model")
    assert not hasattr(relatom_kit, "inter_coupling_channel_bar")
    assert not hasattr(relatom_kit_utils, "inter_coupling_channel_bar")
    assert not hasattr(relatom_kit_utils, "fig_settings")

    assert "relatom_kit.ml_module" not in sys.modules
    assert "relatom_kit.plot" not in sys.modules


def test_removed_ml_packages_are_not_importable() -> None:
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("relatom_kit.ml_module")
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("graspkit_ml")
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("graspkit_config")
