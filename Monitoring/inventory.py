from netmiko import ConnectHandler
from Config.devices import DEVICES
from Utils.logger import logger


def collect_inventory(device):

    print("\n" + "=" * 60)
    print(f"COLLECTING INVENTORY: {device['name']}")
    print("=" * 60)

    connection = None

    try:

        connection = ConnectHandler(
            device_type=device["device_type"],
            host=device["host"],
            username=device["username"],
            password=device["password"],
            port=device["port"]
        )

        print(f"[PASS] Connected to {device['name']}")

        logger.info(
            f"{device['name']} | Inventory collection started"
        )

        # ----------------------------------------------------
        # HOSTNAME
        # ----------------------------------------------------

        hostname_output = connection.send_command(
            "show running-config | include hostname"
        )

        # ----------------------------------------------------
        # VERSION
        # ----------------------------------------------------

        version_output = connection.send_command(
            "show version"
        )

        # ----------------------------------------------------
        # INTERFACES
        # ----------------------------------------------------

        interfaces_output = connection.send_command(
            "show ip interface brief"
        )

        # ----------------------------------------------------
        # EXTRACT HOSTNAME
        # ----------------------------------------------------

        hostname = device["name"]

        for line in hostname_output.splitlines():

            if line.strip().startswith("hostname"):

                parts = line.split()

                if len(parts) >= 2:

                    hostname = parts[1]

                break

        # ----------------------------------------------------
        # EXTRACT VERSION
        # ----------------------------------------------------

        version = "Unknown"

        for line in version_output.splitlines():

            if "Cisco IOS XE Software" in line:

                version = line.strip()
                break

            if "Version" in line:

                version = line.strip()
                break

        # ----------------------------------------------------
        # COUNT INTERFACES
        # ----------------------------------------------------

        interface_count = 0
        up_count = 0
        down_count = 0

        for line in interfaces_output.splitlines():

            line = line.strip()

            if not line:
                continue

            if line.startswith("Interface"):
                continue

            parts = line.split()

            if len(parts) >= 6:

                interface_count += 1

                status = parts[4].lower()
                protocol = parts[5].lower()

                if status == "up" and protocol == "up":

                    up_count += 1

                else:

                    down_count += 1

        # ----------------------------------------------------
        # DISPLAY SUMMARY
        # ----------------------------------------------------

        print("\n" + "-" * 60)
        print("DEVICE INVENTORY SUMMARY")
        print("-" * 60)

        print(f"Device Name       : {device['name']}")
        print(f"Hostname          : {hostname}")
        print(f"Management IP     : {device['host']}")
        print(f"Device Type       : {device['device_type']}")
        print(f"Software Version  : {version}")

        print("\nInterface Summary")
        print(f"Total Interfaces  : {interface_count}")
        print(f"Interfaces UP     : {up_count}")
        print(f"Interfaces DOWN   : {down_count}")

        print("-" * 60)
        print(f"Inventory Status   : PASS")
        print("-" * 60)

        logger.info(
            f"{device['name']} | Inventory collected successfully"
        )

        return {
            "name": device["name"],
            "hostname": hostname,
            "version": version,
            "interfaces": interfaces_output,
            "interface_count": interface_count,
            "up_count": up_count,
            "down_count": down_count
        }

    except Exception as error:

        print(
            f"\n[FAIL] Error collecting inventory for "
            f"{device['name']}"
        )

        print(f"Reason: {error}")

        logger.error(
            f"{device['name']} | Inventory collection failed | {error}"
        )

        return None

    finally:

        if connection:

            connection.disconnect()

            print(
                f"[INFO] Disconnected from {device['name']}"
            )

            logger.info(
                f"{device['name']} | Inventory disconnected"
            )


def main():

    print("\n")
    print("=" * 60)
    print("             NETWORK DEVICE INVENTORY")
    print("=" * 60)

    for device in DEVICES:

        collect_inventory(device)


if __name__ == "__main__":

    main()