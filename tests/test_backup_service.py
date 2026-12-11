import sqlite3

import pytest

import app.services.backup_service as backup_service_module
from app.services.backup_service import BackupService

REQUIRED_TABLES = {
    "categories",
    "remarks",
    "favourites",
    "recent",
    "clipboard_history",
    "pinned_templates",
    "change_logs",
}


def create_test_database(path, category_value):
    """Create a valid test database without touching the real application DB."""
    connection = sqlite3.connect(path)

    try:
        cursor = connection.cursor()

        for table in sorted(REQUIRED_TABLES):
            cursor.execute(
                f'CREATE TABLE "{table}" ' "(id INTEGER PRIMARY KEY, value TEXT)"
            )

        cursor.execute(
            "INSERT INTO categories (value) VALUES (?)",
            (category_value,),
        )
        connection.commit()
    finally:
        connection.close()


def get_category_values(path):
    connection = sqlite3.connect(path)

    try:
        return [
            row[0]
            for row in connection.execute("SELECT value FROM categories ORDER BY id")
        ]
    finally:
        connection.close()


@pytest.fixture
def backup_environment(tmp_path, monkeypatch):
    """Redirect all backup tests to temporary files."""
    live_database = tmp_path / "live.db"
    backup_folder = tmp_path / "backups"

    create_test_database(live_database, "original-data")

    monkeypatch.setattr(
        backup_service_module,
        "DATABASE_PATH",
        live_database,
    )

    service = BackupService()
    service.settings.backup_path = backup_folder

    return service, live_database, backup_folder


def test_create_backup_produces_valid_database(backup_environment):
    service, live_database, backup_folder = backup_environment

    backup_file = service.create_backup()

    assert backup_file.is_file()
    assert backup_file.parent == backup_folder
    assert service._validate_database(backup_file) is True
    assert get_category_values(backup_file) == get_category_values(live_database)


def test_invalid_backup_is_rejected(tmp_path):
    service = BackupService()
    invalid_database = tmp_path / "invalid.db"

    # A valid SQLite file, but missing required application tables.
    connection = sqlite3.connect(invalid_database)
    connection.execute("CREATE TABLE unrelated (id INTEGER PRIMARY KEY)")
    connection.commit()
    connection.close()

    with pytest.raises(ValueError, match="missing required tables"):
        service._validate_database(invalid_database)


def test_corrupt_backup_is_rejected(tmp_path):
    service = BackupService()
    corrupt_database = tmp_path / "corrupt.db"
    corrupt_database.write_bytes(b"not a valid SQLite database")

    with pytest.raises(ValueError, match="Unable to read SQLite database"):
        service._validate_database(corrupt_database)


def test_cancelled_restore_does_not_change_live_database(
    backup_environment, monkeypatch
):
    service, live_database, _ = backup_environment

    monkeypatch.setattr(
        backup_service_module.filedialog,
        "askopenfilename",
        lambda **kwargs: "",
    )

    result = service.restore_backup()

    assert result is False
    assert get_category_values(live_database) == ["original-data"]


def test_restore_creates_safety_backup_and_restores_data(
    backup_environment, tmp_path, monkeypatch
):
    service, live_database, backup_folder = backup_environment

    selected_backup = tmp_path / "selected_backup.db"
    create_test_database(selected_backup, "restored-data")

    monkeypatch.setattr(
        backup_service_module.filedialog,
        "askopenfilename",
        lambda **kwargs: str(selected_backup),
    )

    result = service.restore_backup()

    assert result is True
    assert get_category_values(live_database) == ["restored-data"]

    safety_backups = list(backup_folder.glob("travelogy_backup_*.db"))
    assert safety_backups, "A safety backup should be created before restore."

    assert get_category_values(safety_backups[0]) == ["original-data"]
    assert service._validate_database(live_database) is True
