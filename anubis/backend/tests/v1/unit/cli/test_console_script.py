import tomllib


def test_pyproject_exposes_anubis_console_script() -> None:
    with open("pyproject.toml", "rb") as file:
        pyproject = tomllib.load(file)

    assert pyproject["project"]["scripts"]["anubis"] == "anubis.backend.app.cli.main:main"
