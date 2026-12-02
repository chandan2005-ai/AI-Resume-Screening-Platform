from sqlalchemy.engine import make_url

from app.config import _database_uri


def _clear_database_env(monkeypatch):
    for key in (
        "DATABASE_URL", "DB_DRIVER", "DB_HOST", "DB_PORT",
        "DB_USER", "DB_PASSWORD", "DB_NAME", "DB_SQLITE_PATH",
    ):
        monkeypatch.delenv(key, raising=False)


def test_mysql_uri_uses_separate_db_environment_values(monkeypatch):
    _clear_database_env(monkeypatch)
    monkeypatch.setenv("DB_DRIVER", "mysql+pymysql")
    monkeypatch.setenv("DB_HOST", "127.0.0.1")
    monkeypatch.setenv("DB_PORT", "3307")
    monkeypatch.setenv("DB_USER", "talentmatch_app")
    monkeypatch.setenv("DB_PASSWORD", "p@ss:/# word")
    monkeypatch.setenv("DB_NAME", "talentmatch")

    url = make_url(_database_uri())
    assert url.drivername == "mysql+pymysql"
    assert url.username == "talentmatch_app"
    assert url.password == "p@ss:/# word"
    assert url.host == "127.0.0.1"
    assert url.port == 3307
    assert url.database == "talentmatch"
    assert url.query["charset"] == "utf8mb4"


def test_database_url_override_is_used_when_set(monkeypatch):
    _clear_database_env(monkeypatch)
    override = "mysql+pymysql://example:secret@localhost:3306/example_db"
    monkeypatch.setenv("DATABASE_URL", override)
    assert _database_uri() == override


def test_sqlite_mode_creates_parent_directory(tmp_path, monkeypatch):
    _clear_database_env(monkeypatch)
    db_path = tmp_path / "instance" / "talentmatch.db"
    monkeypatch.setenv("DB_DRIVER", "sqlite")
    monkeypatch.setenv("DB_SQLITE_PATH", str(db_path))
    url = make_url(_database_uri())
    assert url.drivername == "sqlite"
    assert url.database == str(db_path)
    assert db_path.parent.is_dir()


def test_invalid_mysql_port_has_a_clear_error(monkeypatch):
    _clear_database_env(monkeypatch)
    monkeypatch.setenv("DB_PORT", "not-a-port")
    try:
        _database_uri()
    except ValueError as error:
        assert "DB_PORT" in str(error)
    else:
        raise AssertionError("Expected invalid DB_PORT to raise ValueError")
