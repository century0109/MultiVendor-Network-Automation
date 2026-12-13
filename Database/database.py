
"""
Database Management Module
Project: Multi-Vendor Network Automation
Database: SQLite

Features:
    - Database initialization
    - Device registration
    - Create, Read, Update and Delete operations
    - Device inventory display
    - CRUD testing
"""

import sqlite3
from pathlib import Path

from Config.devices import DEVICES


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

DATABASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = DATABASE_DIR / "network_automation.db"

SCHEMA_PATH = DATABASE_DIR / "schema.sql"


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():
    """Create and return a SQLite database connection."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def initialize_database():
    """Initialize database tables using schema.sql."""

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Database schema not found: {SCHEMA_PATH}"
        )

    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    with get_connection() as connection:
        connection.executescript(schema)

    print("Database initialized successfully.")


# ============================================================
# CREATE DEVICE
# ============================================================

def create_device(
    device_name,
    management_ip,
    vendor="Cisco",
    device_type="cisco_ios",
    status="UNKNOWN"
):
    """Insert a new device into the database."""

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO devices (
                device_name,
                management_ip,
                vendor,
                device_type,
                status
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                device_name,
                management_ip,
                vendor,
                device_type,
                status
            )
        )

        device_id = cursor.lastrowid

    print(f"Device created successfully: {device_name}")

    return device_id


# ============================================================
# READ DEVICE
# ============================================================

def read_device(device_name):
    """Retrieve one device using its name."""

    with get_connection() as connection:

        device = connection.execute(
            """
            SELECT *
            FROM devices
            WHERE device_name = ?
            """,
            (device_name,)
        ).fetchone()

    return device


# ============================================================
# READ ALL DEVICES
# ============================================================

def read_all_devices():
    """Retrieve all registered devices."""

    with get_connection() as connection:

        devices = connection.execute(
            """
            SELECT *
            FROM devices
            ORDER BY id
            """
        ).fetchall()

    return devices


# ============================================================
# UPDATE DEVICE
# ============================================================

def update_device(device_name, **updates):
    """
    Update selected device fields.

    Allowed fields:
        management_ip
        vendor
        device_type
        status
    """

    allowed_fields = {
        "management_ip",
        "vendor",
        "device_type",
        "status"
    }

    if not updates:
        raise ValueError("No update values provided.")

    invalid_fields = set(updates) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Invalid update fields: {invalid_fields}"
        )

    assignments = ", ".join(
        f"{field} = ?" for field in updates
    )

    values = list(updates.values())

    values.append(device_name)

    query = f"""
        UPDATE devices
        SET {assignments},
            updated_at = CURRENT_TIMESTAMP
        WHERE device_name = ?
    """

    with get_connection() as connection:

        cursor = connection.execute(query, values)

        updated_count = cursor.rowcount

    if updated_count:
        print(f"Device updated successfully: {device_name}")
    else:
        print(f"Device not found: {device_name}")

    return updated_count


# ============================================================
# DELETE DEVICE
# ============================================================

def delete_device(device_name):
    """Delete a device by name."""

    with get_connection() as connection:

        cursor = connection.execute(
            """
            DELETE FROM devices
            WHERE device_name = ?
            """,
            (device_name,)
        )

        deleted_count = cursor.rowcount

    if deleted_count:
        print(f"Device deleted successfully: {device_name}")
    else:
        print(f"Device not found: {device_name}")

    return deleted_count


# ============================================================
# REGISTER PROJECT DEVICES
# ============================================================

def register_devices():
    """Register or update devices from Config/devices.py."""

    registered = 0
    updated = 0

    for device in DEVICES:

        device_name = device["name"]
        management_ip = device["host"]
        device_type = device["device_type"]

        vendor = (
            "Cisco"
            if device_type.startswith("cisco")
            else "Other"
        )

        existing = read_device(device_name)

        if existing:

            update_device(
                device_name,
                management_ip=management_ip,
                vendor=vendor,
                device_type=device_type
            )

            updated += 1

        else:

            create_device(
                device_name=device_name,
                management_ip=management_ip,
                vendor=vendor,
                device_type=device_type
            )

            registered += 1

    print("\nDevice registration completed.")
    print(f"New devices : {registered}")
    print(f"Updated     : {updated}")


# ============================================================
# DISPLAY DEVICE INVENTORY
# ============================================================

def display_devices():
    """Display all registered devices."""

    devices = read_all_devices()

    print("\n" + "=" * 85)
    print("                 REGISTERED NETWORK DEVICES")
    print("=" * 85)

    if not devices:
        print("No devices registered.")
        return

    print(
        f"{'ID':<5}"
        f"{'Device':<15}"
        f"{'Management IP':<20}"
        f"{'Vendor':<12}"
        f"{'Device Type':<18}"
        f"{'Status'}"
    )

    print("-" * 85)

    for device in devices:

        device_id, name, ip, vendor, device_type, status, *_ = device

        print(
            f"{device_id:<5}"
            f"{name:<15}"
            f"{ip:<20}"
            f"{vendor:<12}"
            f"{device_type:<18}"
            f"{status}"
        )

    print("=" * 85)
    print(f"Total registered devices: {len(devices)}")


# ============================================================
# CRUD OPERATION TEST
# ============================================================

def test_crud_operations():
    """
    Test CREATE, READ, UPDATE and DELETE
    using a temporary record.

    Existing project devices are not modified.
    """

    test_name = "CRUD_TEST_DEVICE"
    test_ip = "198.51.100.10"

    print("\n" + "=" * 65)
    print("              DATABASE CRUD TEST")
    print("=" * 65)

    try:

        # Remove a leftover test record if one exists.
        delete_device(test_name)

        # CREATE
        create_device(
            device_name=test_name,
            management_ip=test_ip,
            vendor="Cisco",
            device_type="cisco_ios",
            status="UNKNOWN"
        )

        # READ
        device = read_device(test_name)

        assert device is not None
        assert device[1] == test_name

        print("CREATE: PASS")
        print("READ  : PASS")

        # UPDATE
        update_device(
            test_name,
            status="ONLINE"
        )

        updated_device = read_device(test_name)

        assert updated_device[5] == "ONLINE"

        print("UPDATE: PASS")

        # DELETE
        delete_device(test_name)

        deleted_device = read_device(test_name)

        assert deleted_device is None

        print("DELETE: PASS")

        print("\nAll CRUD operations passed.")

    finally:

        # Ensure temporary record is removed.
        if read_device(test_name):
            delete_device(test_name)

    print("=" * 65)


# ============================================================
# DATABASE CONNECTION TEST
# ============================================================

def test_connection():
    """Test SQLite database connectivity."""

    try:

        with get_connection() as connection:

            result = connection.execute(
                "SELECT sqlite_version()"
            ).fetchone()

        print("Database connection: SUCCESS")
        print(f"SQLite version: {result[0]}")

        return True

    except sqlite3.Error as error:

        print("Database connection: FAILED")
        print(f"Error: {error}")

        return False


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():

    print("\n" + "=" * 65)
    print("          NETWORK AUTOMATION DATABASE MANAGER")
    print("=" * 65)

    initialize_database()

    if test_connection():

        register_devices()

        display_devices()

        test_crud_operations()


if __name__ == "__main__":
    main()


# =========================================
# CONFIGURATION HISTORY
# =========================================

def record_configuration_change(
    device_id,
    previous_config,
    new_config,
    change_summary,
    change_status="SUCCESS"
):
    """
    Store a configuration change in the database.
    """

    if change_status not in ("SUCCESS", "FAILED"):
        raise ValueError("change_status must be SUCCESS or FAILED")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO configuration_history (
                device_id,
                previous_config,
                new_config,
                change_summary,
                change_status
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                device_id,
                previous_config,
                new_config,
                change_summary,
                change_status
            )
        )

        connection.commit()

        history_id = cursor.lastrowid

        print(
            f"Configuration history saved successfully. "
            f"Record ID: {history_id}"
        )

        return history_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_configuration_history(device_id=None, limit=20):
    """
    Retrieve configuration history.
    If device_id is supplied, retrieve records for that device only.
    """

    if limit <= 0:
        raise ValueError("limit must be greater than zero")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if device_id is not None:
            cursor.execute(
                """
                SELECT
                    ch.id,
                    d.device_name,
                    ch.previous_config,
                    ch.new_config,
                    ch.change_summary,
                    ch.change_status,
                    ch.changed_at
                FROM configuration_history ch
                JOIN devices d ON ch.device_id = d.id
                WHERE ch.device_id = ?
                ORDER BY ch.changed_at DESC, ch.id DESC
                LIMIT ?
                """,
                (device_id, limit)
            )

        else:
            cursor.execute(
                """
                SELECT
                    ch.id,
                    d.device_name,
                    ch.previous_config,
                    ch.new_config,
                    ch.change_summary,
                    ch.change_status,
                    ch.changed_at
                FROM configuration_history ch
                JOIN devices d ON ch.device_id = d.id
                ORDER BY ch.changed_at DESC, ch.id DESC
                LIMIT ?
                """,
                (limit,)
            )

        return cursor.fetchall()

    finally:
        connection.close()


# =========================================
# CONFIGURATION HISTORY TEST
# =========================================

def test_configuration_history():
    """
    Test configuration history using a temporary record.
    The test record is deleted after verification.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id, device_name FROM devices ORDER BY id LIMIT 1"
        )

        device = cursor.fetchone()

        if device is None:
            print("TEST FAILED: No device found in database.")
            return False

        device_id, device_name = device

        history_id = record_configuration_change(
            device_id=device_id,
            previous_config="TEST_PREVIOUS_CONFIG",
            new_config="TEST_NEW_CONFIG",
            change_summary="Temporary configuration history test",
            change_status="SUCCESS"
        )

        records = get_configuration_history(
            device_id=device_id,
            limit=20
        )

        test_record = next(
            (record for record in records if record[0] == history_id),
            None
        )

        if test_record is None:
            print("READ TEST: FAIL")
            return False

        print(f"Device: {device_name}")
        print("CREATE TEST: PASS")
        print("READ TEST  : PASS")

        cursor.execute(
            "DELETE FROM configuration_history WHERE id = ?",
            (history_id,)
        )

        connection.commit()

        print("CLEANUP TEST: PASS")
        print("Configuration history tests passed.")

        return True

    except Exception as error:
        connection.rollback()
        print(f"CONFIGURATION HISTORY TEST FAILED: {error}")
        return False

    finally:
        connection.close()
