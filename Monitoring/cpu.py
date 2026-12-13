
import re

from netmiko import ConnectHandler
from Config.devices import DEVICES
from Utils.logger import logger


CPU_THRESHOLD = 80


def monitor_cpu(device):

    print("\n" + "=" * 65)
    print(f"CPU MONITORING: {device['name']}")
    print("=" * 65)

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
            f"{device['name']} | CPU monitoring started"
        )

        # ----------------------------------------------------
        # COLLECT CPU INFORMATION
        # ----------------------------------------------------

        output = connection.send_command(
            "show processes cpu"
        )

        # ----------------------------------------------------
        # EXTRACT CPU UTILIZATION
        # ----------------------------------------------------

        cpu_5_seconds = None
        cpu_1_minute = None
        cpu_5_minutes = None

        for line in output.splitlines():

            if "CPU utilization for five seconds" in line:

                match = re.search(
                    r"five seconds:\s*(\d+(?:\.\d+)?)%"
                    r"/\d+%;\s*one minute:\s*"
                    r"(\d+(?:\.\d+)?)%;\s*five minutes:\s*"
                    r"(\d+(?:\.\d+)?)%",
                    line
                )

                if match:

                    cpu_5_seconds = float(match.group(1))
                    cpu_1_minute = float(match.group(2))
                    cpu_5_minutes = float(match.group(3))

                break

        # ----------------------------------------------------
        # VALIDATE CPU INFORMATION
        # ----------------------------------------------------

        if cpu_5_seconds is None:

            print("\n[FAIL] Unable to determine CPU utilization.")

            logger.warning(
                f"{device['name']} | "
                f"Unable to determine CPU utilization"
            )

            return False

        # ----------------------------------------------------
        # DISPLAY CPU SUMMARY
        # ----------------------------------------------------

        print("\n" + "-" * 65)
        print("CPU UTILIZATION SUMMARY")
        print("-" * 65)

        print(f"Device Name          : {device['name']}")
        print(f"Management IP        : {device['host']}")
        print(f"CPU (5 Seconds)      : {cpu_5_seconds}%")
        print(f"CPU (1 Minute)       : {cpu_1_minute}%")
        print(f"CPU (5 Minutes)      : {cpu_5_minutes}%")
        print(f"CPU Threshold        : {CPU_THRESHOLD}%")

        print("-" * 65)

        # ----------------------------------------------------
        # CPU HEALTH CHECK
        # ----------------------------------------------------

        if cpu_5_seconds < CPU_THRESHOLD:

            print("CPU Health           : PASS")

            logger.info(
                f"{device['name']} | "
                f"CPU health PASS | "
                f"{cpu_5_seconds}%"
            )

            return True

        else:

            print("CPU Health           : WARNING")

            logger.warning(
                f"{device['name']} | "
                f"CPU utilization high | "
                f"{cpu_5_seconds}%"
            )

            return False

    except Exception as error:

        print(
            f"\n[FAIL] CPU monitoring failed "
            f"for {device['name']}"
        )

        print(f"Reason: {error}")

        logger.error(
            f"{device['name']} | "
            f"CPU monitoring failed | {error}"
        )

        return False

    finally:

        if connection:

            connection.disconnect()

            print(
                f"\n[INFO] Disconnected from {device['name']}"
            )

            logger.info(
                f"{device['name']} | "
                f"CPU monitoring disconnected"
            )


def main():

    print("\n")
    print("=" * 65)
    print("                     CPU MONITOR")
    print("=" * 65)

    for device in DEVICES:

        monitor_cpu(device)


if __name__ == "__main__":

    main()
