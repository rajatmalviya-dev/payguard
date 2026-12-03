from importlib.metadata import version

import payguard


def test_package_import() -> None:
    assert payguard.__name__ == "payguard"


def test_package_version() -> None:
    assert version("payguard") == "0.1.0"
