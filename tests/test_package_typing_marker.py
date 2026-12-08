from pathlib import Path


PACKAGE_ROOT = Path(__file__).resolve().parents[1] / "src" / "relatom_kit"


def test_relatom_kit_declares_pep561_typing_marker() -> None:
    assert (PACKAGE_ROOT / "py.typed").is_file()
