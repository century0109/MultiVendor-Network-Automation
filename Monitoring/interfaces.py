from netmiko import ConnectHandler
from Config.devices import DEVICES
from Utils.logger import logger


def monitor_interfaces(device):

    print("\n" + "=" * 60)
    print(f"INTERFACE MONITORING: {device['name']}")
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
            f"{device['name']} | Interface monitoring started"
        )

        # ----------------------------------------------------
        # COLLECT INTERFACE INFORMATION
        # ----------------------------------------------------

        output = connection.send_command(
            "show ip interface brief"
        )

        # ----------------------------------------------------
        # MONITORED INTERFACES
        # ----------------------------------------------------

        monitored_interfaces = device.get(
            "interfaces",
            []
        )

        results = []

        print("\n" + "-" * 95)
        print("INTERFACE HEALTH STATUS")
        print("-" * 95)

        print(
            f"{'Interface':<25}"
            f"{'Expected IP':<18}"
            f"{'Actual IP':<18}"
            f"{'Status':<10}"
            f"{'Protocol':<10}"
            f"{'Result':<8}"
        )

        print("-" * 95)

        # ----------------------------------------------------
        # VERIFY EACH MONITORED INTERFACE
        # ----------------------------------------------------

        for interface in monitored_interfaces:

            interface_name = interface["name"]
            expected_ip = interface["ip"]

            found = False

            for line in output.splitlines():

                if interface_name in line:

                    found = True

                    fields = line.split()

                    if len(fields) >= 6:

                        actual_ip = fields[1]
                        status = fields[-2]
                        protocol = fields[-1]

                        if (
                            actual_ip == expected_ip
                            and status == "up"
                            and protocol == "up"
                        ):

                            result = "PASS"

                        else:

                            result = "FAIL"

                        print(
                            f"{interface_name:<25}"
                            f"{expected_ip:<18}"
                            f"{actual_ip:<18}"
                            f"{status:<10}"
                            f"{protocol:<10}"
                            f"{result:<8}"
                        )

                        results.append(
                            result == "PASS"
                        )

                    else:

                        print(
                            f"{interface_name:<25}"
                            f"{expected_ip:<18}"
                            f"{'UNKNOWN':<18}"
                            f"{'UNKNOWN':<10}"
                            f"{'UNKNOWN':<10}"
                            f"{'FAIL':<8}"
                        )

                        results.append(False)

                    break

            # ------------------------------------------------
            # INTERFACE NOT FOUND
            # ------------------------------------------------

            if not found:

                print(
                    f"{interface_name:<25}"
                    f"{expected_ip:<18}"
                    f"{'NOT FOUND':<18}"
                    f"{'N/A':<10}"
                    f"{'N/A':<10}"
                    f"{'FAIL':<8}"
                )

                results.append(False)

        print("-" * 95)

        # ----------------------------------------------------
        # OVERALL INTERFACE HEALTH
        # ----------------------------------------------------

        total_interfaces = len(results)
        passed_interfaces = sum(results)
        failed_interfaces = total_interfaces - passed_interfaces

        if results and all(results):

            print(
                f"\nInterface Health   : PASS"
            )

            print(
                f"Interfaces Checked : {total_interfaces}"
            )

            print(
                f"Interfaces Passed  : {passed_interfaces}"
            )

            print(
                f"Interfaces Failed  : {failed_interfaces}"
            )

            logger.info(
                f"{device['name']} | "
                f"Interface health PASS"
            )

            return True

        print(
            f"\nInterface Health   : FAIL"
        )

        print(
            f"Interfaces Checked : {total_interfaces}"
        )

        print(
            f"Interfaces Passed  : {passed_interfaces}"
        )

        print(
            f"Interfaces Failed  : {failed_interfaces}"
        )

        logger.warning(
            f"{device['name']} | "
            f"Interface health FAIL"
        )

        return False

    except Exception as error:

        print(
            f"\n[FAIL] Error monitoring interfaces "
            f"for {device['name']}"
        )

        print(f"Reason: {error}")

        logger.error(
            f"{device['name']} | "
            f"Interface monitoring failed | {error}"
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
                f"Interface monitoring disconnected"
            )


def main():

    print("\n")
    print("=" * 60)
    print("       NETWORK INTERFACE MONITOR")
    print("=" * 60)

    for device in DEVICES:

        monitor_interfaces(device)


if __name__ == "__main__":

    main()