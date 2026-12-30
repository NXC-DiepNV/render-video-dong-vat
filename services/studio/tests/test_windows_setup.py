"""Windows setup safeguards. No real network, MySQL service or .env needed."""

import hashlib
import io
import shutil
import tempfile
import zipfile
from collections.abc import Iterator
from pathlib import Path

import pytest

from ops import windows_database as db
from ops import windows_packages as packages
from ops import windows_setup as setup


@pytest.fixture
def root(monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    with tempfile.TemporaryDirectory(prefix="studio test ") as temp:
        folder = Path(temp)
        (folder / "runs").mkdir()
        (folder / "ops").mkdir()
        for name in ("ops/init_env.py", ".env.example"):
            shutil.copyfile(packages.ROOT / name, folder / name)
        monkeypatch.setattr(setup, "ROOT", folder)
        monkeypatch.setattr(setup, "RUNS", folder / "runs")
        import sys

        monkeypatch.setattr(setup, "PY", Path(sys.executable))
        yield folder


def test_new_config_then_rerun(root: Path) -> None:
    config = setup.load_config(False)
    assert config["AI_PROVIDER"] == "fixture"
    assert db.account(config) == ("wildlife", "wildlife")
    assert config["MYSQL_PASSWORD"] != config["MYSQL_ROOT_PASSWORD"]
    assert db.bootstrap_sql(config).count("CREATE DATABASE") == 1
    old = (root / ".env").read_bytes()
    assert setup.load_config(False) == config
    assert (root / ".env").read_bytes() == old


def test_keep_database_and_env(root: Path) -> None:
    data = root / "runs/mysqldata"
    data.mkdir()
    with pytest.raises(RuntimeError):
        setup.load_config(False)
    assert not (root / ".env").exists()
    config = {"MYSQL_PASSWORD": "demo", "MYSQL_ROOT_PASSWORD": "root-demo"}
    with pytest.raises(RuntimeError):
        db.initialize(root, root, config)
    marker = data / "mysql.ibd"
    marker.write_bytes(b"prior database")
    db.initialize(root, root, config)
    assert marker.read_bytes() == b"prior database"
    with pytest.raises(ValueError):
        db.bootstrap_sql(dict(config, MYSQL_DATABASE="unsafe;name"))


def test_verified_download_and_cache(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    good = b"verified"
    package = dict(
        file="download.zip",
        sha256=hashlib.sha256(good).hexdigest(),
        urls=["https://example.invalid/pkg"],
    )
    monkeypatch.setattr(packages.time, "sleep", lambda _: None)
    monkeypatch.setattr(packages.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(b"broken"))
    with pytest.raises(RuntimeError, match="SHA-256"):
        packages.fetch(package, root)
    assert not (root / package["file"]).exists()
    monkeypatch.setattr(packages.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(good))
    assert packages.fetch(package, root).read_bytes() == good
    monkeypatch.setattr(packages.urllib.request, "urlopen", lambda *a, **k: pytest.fail("cache ignored"))
    assert packages.fetch(package, root).read_bytes() == good


def test_archive_traversal(root: Path) -> None:
    source = root / "test.zip"
    with zipfile.ZipFile(source, "w") as z:
        z.writestr("../outside.txt", "bad")
    with pytest.raises(ValueError):
        packages.unpack_zip(source, root / "runs")
    assert not (root / "outside.txt").exists()
