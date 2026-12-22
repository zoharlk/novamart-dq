import novamart_dq


def test_package_is_importable():
    """Smoke test: the package is installed in the environment."""
    assert novamart_dq.__version__ == "0.1.0"
