from netmiko import ConnectHandler
from Config.devices import DEVICES


def get_interface_status(connection):
    print("\nReading current interface state...")

    output = connection.send_command("show ip interface brief")

    print(output)

    return output


def get_required_interface_changes(device, current_output):
    commands = []
    changes_required = False

    for interface in device["interfaces"]:

        interface_name = interface["name"]
        expected_ip = interface["ip"]

        current_line = None

        for line in current_output.splitlines():

            if interface_name in line:
                current_line = line
                break

        if current_line is None:

            print(
                f"{interface_name}: not found."
            )

            changes_required = True

            commands.extend([
                f"interface {interface_name}",
                f"ip address {expected_ip} {interface['mask']}",
                "no shutdown"
            ])

            continue

        if expected_ip in current_line and "up" in current_line:

            print(
                f"{interface_name}: already correct."
            )

        else:

            print(
                f"{interface_name}: configuration change required."
            )

            changes_required = True

            commands.extend([
                f"interface {interface_name}",
                f"ip address {expected_ip} {interface['mask']}",
                "no shutdown"
            ])

    return commands, changes_required


def configure_interfaces(connection, device):

    current_output = get_interface_status(connection)

    commands, changes_required = get_required_interface_changes(
        device,
        current_output
    )

    if not changes_required:

        print("\nNo interface changes required.")

        return False

    print("\nApplying required interface changes...")

    output = connection.send_config_set(commands)

    print(output)

    return True


def configure_ospf(connection, device):

    ospf = device["ospf"]

    print("\nChecking OSPF configuration...")

    current_output = connection.send_command(
        "show running-config | section router ospf"
    )

    commands = [
        f"router ospf {ospf['process_id']}"
    ]

    ospf_changes_required = False

    for network in ospf["networks"]:

        network_command = f"network {network}"

        if network_command in current_output:

            print(
                f"OSPF network already configured: {network}"
            )

        else:

            print(
                f"OSPF network requires configuration: {network}"
            )

            commands.append(network_command)

            ospf_changes_required = True

    if not ospf_changes_required:

        print("\nNo OSPF changes required.")

        return False

    print("\nApplying required OSPF changes...")

    output = connection.send_config_set(commands)

    print(output)

    return True


def verify_interface(connection, device):

    verification = device.get("verification")

    if not verification:

        print("\nNo interface verification configured.")

        return None

    interface = verification["interface"]
    expected_ip = verification["expected_ip"]

    print("\nVerifying interface...")

    output = connection.send_command(
        "show ip interface brief"
    )

    print(output)

    for line in output.splitlines():

        if interface in line and expected_ip in line and "up" in line:

            print(
                f"Interface verification PASSED: {interface}"
            )

            return True

    print(
        f"Interface verification FAILED: {interface}"
    )

    return False


def verify_ospf(connection):

    print("\nVerifying OSPF neighbor...")

    output = connection.send_command(
        "show ip ospf neighbor"
    )

    print(output)

    if "FULL" in output:

        print("OSPF verification PASSED")

        return True

    print("OSPF verification FAILED")

    return False


def verify_reachability(connection, device):

    verification = device.get("verification")

    if not verification:

        print("\nNo reachability verification configured.")

        return None

    test_ip = verification["test_ip"]

    print(
        f"\nTesting reachability to {test_ip}..."
    )

    output = connection.send_command(
        f"ping {test_ip}",
        expect_string=r"#"
    )

    print(output)

    if "Success rate is 100 percent" in output:

        print(
            f"Reachability verification PASSED: {test_ip}"
        )

        return True

    print(
        f"Reachability verification FAILED: {test_ip}"
    )

    return False


def verify_device(connection, device):

    print("\n" + "-" * 60)
    print(f"VERIFYING {device['name']}")
    print("-" * 60)

    interface_result = verify_interface(
        connection,
        device
    )

    ospf_result = verify_ospf(
        connection
    )

    reachability_result = verify_reachability(
        connection,
        device
    )

    print("\nVerification Summary")
    print("-" * 60)

    print(
        f"Interface    : "
        f"{'PASS' if interface_result is not False else 'FAIL'}"
    )

    print(
        f"OSPF         : "
        f"{'PASS' if ospf_result else 'FAIL'}"
    )

    print(
        f"Reachability : "
        f"{'PASS' if reachability_result is not False else 'FAIL'}"
    )


def configure_device(device):

    print("\n" + "=" * 60)
    print(f"Connecting to {device['name']}")
    print("=" * 60)

    connection = ConnectHandler(
        device_type=device["device_type"],
        host=device["host"],
        username=device["username"],
        password=device["password"],
        port=device["port"]
    )

    print(
        f"Connected to {device['name']}"
    )

    interface_changed = configure_interfaces(
        connection,
        device
    )

    ospf_changed = configure_ospf(
        connection,
        device
    )

    if interface_changed or ospf_changed:

        print("\nChanges detected. Saving configuration...")

        save_output = connection.save_config()

        print(save_output)

    else:

        print(
            "\nNo configuration changes detected."
        )

        print(
            "Skipping configuration save."
        )

    verify_device(
        connection,
        device
    )

    connection.disconnect()

    print(
        f"Disconnected from {device['name']}"
    )


def main():

    print("\n")
    print("=" * 60)
    print(
        "       MULTI-VENDOR NETWORK AUTOMATION"
    )
    print("=" * 60)

    for device in DEVICES:

        try:

            configure_device(device)

        except Exception as error:

            print(
                f"\nERROR configuring {device['name']}"
            )

            print(error)


if __name__ == "__main__":

    main()