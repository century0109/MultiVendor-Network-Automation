
import re

from netmiko import ConnectHandler
from Config.devices import DEVICES
from Utils.logger import logger


MEMORY_THRESHOLD = 80


def monitor_memory(device):

    print("\n" + "=" * 65)
    print(f"MEMORY MONITORING: {device['name']}")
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
            f"{device['name']} | Memory monitoring started"
        )

        # ----------------------------------------------------
        # COLLECT MEMORY INFORMATION
        # ----------------------------------------------------

        output = connection.send_command(
            "show processes memory"
        )

        # ----------------------------------------------------
        # EXTRACT MEMORY UTILIZATION
        # ----------------------------------------------------

        memory_usage = None
        total_memory = None
        used_memory = None
        free_memory = None

        for line in output.splitlines():

            if "Processor Pool Total" in line:

                numbers = re.findall(r"\d+", line)

                if len(numbers) >= 3:

                    total_memory = int(numbers[0])
                    used_memory = int(numbers[1])
                    free_memory = int(numbers[2])

                    if total_memory > 0:

                        memory_usage = (
                            used_memory / total_memory
                        ) * 100

                break

        # ----------------------------------------------------
        # VALIDATE MEMORY INFORMATION
        # ----------------------------------------------------

        if memory_usage is None:

            print("\n[FAIL] Unable to determine memory utilization.")

            logger.warning(
                f"{device['name']} | "
                f"Unable to determine memory utilization"
            )

            return False

        memory_usage = round(memory_usage, 2)

        # ----------------------------------------------------
        # DISPLAY MEMORY SUMMARY
        # ----------------------------------------------------

        print("\n" + "-" * 65)
        print("MEMORY UTILIZATION SUMMARY")
        print("-" * 65)

        print(f"Device Name       : {device['name']}")
        print(f"Management IP     : {device['host']}")
        print(f"Total Memory      : {total_memory:,} KB")
        print(f"Used Memory       : {used_memory:,} KB")
        print(f"Free Memory       : {free_memory:,} KB")
        print(f"Memory Utilization: {memory_usage}%")
        print(f"Memory Threshold  : {MEMORY_THRESHOLD}%")

        print("-" * 65)

        # ----------------------------------------------------
        # MEMORY HEALTH CHECK
        # ----------------------------------------------------

        if memory_usage < MEMORY_THRESHOLD:

            print("Memory Health     : PASS")

            logger.info(
                f"{device['name']} | "
                f"Memory health PASS | {memory_usage}%"
            )

            return True

        else:

            print("Memory Health     : WARNING")

            logger.warning(
                f"{device['name']} | "
                f"Memory utilization high | {memory_usage}%"
            )

            return False

    except Exception as error:

        print(
            f"\n[FAIL] Memory monitoring failed "
            f"for {device['name']}"
        )

        print(f"Reason: {error}")

        logger.error(
            f"{device['name']} | "
            f"Memory monitoring failed | {error}"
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
                f"Memory monitoring disconnected"
            )


def main():

    print("\n")
    print("=" * 65)
    print("                    MEMORY MONITOR")
    print("=" * 65)

    for device in DEVICES:

        monitor_memory(device)


if __name__ == "__main__":

    main()
