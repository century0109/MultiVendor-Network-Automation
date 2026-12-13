from netmiko import ConnectHandler
from Config.devices import DEVICES
from Utils.logger import logger

from pathlib import Path
from datetime import datetime


# ============================================================
# BACKUP DIRECTORY
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKUP_DIR = PROJECT_ROOT / "Backups"

BACKUP_DIR.mkdir(exist_ok=True)


# ============================================================
# BACKUP VALIDATION
# ============================================================

def validate_backup(backup_file, device_name):

    print("\nValidating backup...")

    # --------------------------------------------------------
    # CHECK 1 — FILE EXISTS
    # --------------------------------------------------------

    if not backup_file.exists():

        print("Backup validation FAILED: File does not exist")

        logger.error(
            f"{device_name} | Backup validation FAILED | File does not exist"
        )

        return False

    # --------------------------------------------------------
    # CHECK 2 — FILE SIZE
    # --------------------------------------------------------

    file_size = backup_file.stat().st_size

    if file_size == 0:

        print("Backup validation FAILED: File is empty")

        logger.error(
            f"{device_name} | Backup validation FAILED | Empty file"
        )

        return False

    # --------------------------------------------------------
    # CHECK 3 — CONFIGURATION CONTENT
    # --------------------------------------------------------

    try:

        with open(
            backup_file,
            "r",
            encoding="utf-8"
        ) as file:

            content = file.read()

    except Exception as error:

        print(
            f"Backup validation FAILED: Unable to read file"
        )

        logger.error(
            f"{device_name} | Backup validation FAILED | "
            f"Unable to read file | {error}"
        )

        return False

    # --------------------------------------------------------
    # BASIC CONFIGURATION CONTENT CHECK
    # --------------------------------------------------------

    configuration_markers = [
        "Building configuration",
        "Current configuration",
        "version",
        "hostname"
    ]

    content_found = any(
        marker in content
        for marker in configuration_markers
    )

    if not content_found:

        print(
            "Backup validation FAILED: "
            "Configuration content not detected"
        )

        logger.error(
            f"{device_name} | Backup validation FAILED | "
            f"Configuration content not detected"
        )

        return False

    # --------------------------------------------------------
    # VALIDATION SUCCESS
    # --------------------------------------------------------

    print(
        f"Backup validation PASSED | "
        f"{file_size} bytes"
    )

    logger.info(
        f"{device_name} | Backup validation PASSED | "
        f"{file_size} bytes"
    )

    return True


# ============================================================
# BACKUP DEVICE
# ============================================================

def backup_device(device):

    device_name = device["name"]

    print("\n" + "=" * 60)
    print(f"Connecting to {device_name}")
    print("=" * 60)

    connection = None

    logger.info(
        f"{device_name} | Backup started"
    )

    try:

        # ----------------------------------------------------
        # CONNECT
        # ----------------------------------------------------

        connection = ConnectHandler(
            device_type=device["device_type"],
            host=device["host"],
            username=device["username"],
            password=device["password"],
            port=device["port"]
        )

        print(f"Connected to {device_name}")

        logger.info(
            f"{device_name} | Connected successfully"
        )

        # ----------------------------------------------------
        # COLLECT CONFIGURATION
        # ----------------------------------------------------

        print("\nCollecting running configuration...")

        logger.info(
            f"{device_name} | Collecting running configuration"
        )

        running_config = connection.send_command(
            "show running-config"
        )

        # ----------------------------------------------------
        # CREATE BACKUP FILE
        # ----------------------------------------------------

        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S"
        )

        backup_file = (
            BACKUP_DIR /
            f"{device_name}_{timestamp}.txt"
        )

        # ----------------------------------------------------
        # SAVE BACKUP
        # ----------------------------------------------------

        with open(
            backup_file,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(running_config)

        print("\nBackup completed successfully!")

        print(
            f"Backup file:\n{backup_file}"
        )

        logger.info(
            f"{device_name} | Backup saved | "
            f"{backup_file.name}"
        )

        # ----------------------------------------------------
        # VALIDATE BACKUP
        # ----------------------------------------------------

        validation_result = validate_backup(
            backup_file,
            device_name
        )

        if validation_result:

            print(
                f"{device_name} | "
                f"Backup validation: PASS"
            )

        else:

            print(
                f"{device_name} | "
                f"Backup validation: FAIL"
            )

    except Exception as error:

        print(
            f"\nERROR backing up {device_name}"
        )

        print(error)

        logger.error(
            f"{device_name} | Backup failed | {error}"
        )

    finally:

        if connection:

            connection.disconnect()

            print(
                f"\nDisconnected from {device_name}"
            )

            logger.info(
                f"{device_name} | Disconnected"
            )


# ============================================================
# MAIN
# ============================================================

def main():

    print("\n")
    print("=" * 60)
    print("       NETWORK DEVICE BACKUP SYSTEM")
    print("=" * 60)

    logger.info(
        "Backup system started"
    )

    for device in DEVICES:

        backup_device(device)

    logger.info(
        "Backup system completed"
    )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()