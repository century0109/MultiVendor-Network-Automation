
"""
OSPF Monitoring Module
Project: Multi-Vendor Enterprise Network Automation & Configuration Management Platform

Features:
    1. Connect to Cisco network devices using Netmiko.
    2. Check OSPF process status.
    3. Retrieve OSPF neighbor information.
    4. Parse OSPF neighbor output.
    5. Identify FULL and non-FULL neighbors.
    6. Display device-wise OSPF monitoring results.
    7. Generate an overall OSPF network summary.
"""

from ipaddress import ip_address

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)

from Config.devices import DEVICES


# ============================================================
# OSPF NEIGHBOR PARSER
# ============================================================

def parse_ospf_neighbors(output):
    """
    Parse Cisco 'show ip ospf neighbor' output.

    Expected columns:
    Neighbor ID | Pri | State | Dead Time | Address | Interface
    """

    neighbors = []

    for line in output.splitlines():

        fields = line.split()

        if not fields:
            continue

        # Skip table heading.
        if fields[0].lower() == "neighbor":
            continue

        # Cisco output contains six fields.
        if len(fields) < 6:
            continue

        neighbor_id = fields[0]
        priority = fields[1]
        state = fields[2]
        dead_time = fields[3]
        address = fields[4]
        interface = fields[5]

        # Validate neighbor ID and priority.
        try:
            ip_address(neighbor_id)
            int(priority)
        except ValueError:
            continue

        is_full = state.upper().startswith("FULL")

        neighbors.append({
            "neighbor_id": neighbor_id,
            "priority": priority,
            "state": state,
            "dead_time": dead_time,
            "address": address,
            "interface": interface,
            "status": is_full,
        })

    return neighbors


# ============================================================
# OSPF PROCESS CHECK
# ============================================================

def check_ospf_process(connection):
    """
    Check whether OSPF process 1 is configured.
    """

    output = connection.send_command("show ip protocols")

    return 'routing protocol is "ospf 1"' in output.lower()


# ============================================================
# DEVICE-WISE OSPF MONITORING
# ============================================================

def monitor_device(device_name, device):
    """
    Monitor OSPF on an individual network device.
    """

    connection = None

    result = {
        "device": device_name,
        "process": False,
        "neighbors": [],
        "total_neighbors": 0,
        "full_neighbors": 0,
        "failed_neighbors": 0,
        "status": "FAIL",
        "error": None,
    }

    try:

        print(f"\nConnecting to {device_name}...")

        connection_params = {
            "device_type": device.get("device_type", "cisco_ios"),
            "host": device["host"],
            "username": device["username"],
            "password": device["password"],
            "timeout": 15,
            "conn_timeout": 15,
            "banner_timeout": 15,
            "auth_timeout": 15,
        }

        # Establish SSH connection.
        connection = ConnectHandler(**connection_params)

        # Check OSPF process.
        result["process"] = check_ospf_process(connection)

        # Retrieve OSPF neighbors.
        output = connection.send_command(
            "show ip ospf neighbor",
            read_timeout=30,
        )

        # Parse neighbor information.
        neighbors = parse_ospf_neighbors(output)

        result["neighbors"] = neighbors
        result["total_neighbors"] = len(neighbors)

        result["full_neighbors"] = sum(
            1 for neighbor in neighbors
            if neighbor["status"]
        )

        result["failed_neighbors"] = (
            result["total_neighbors"]
            - result["full_neighbors"]
        )

        # Determine device health.
        if (
            result["process"]
            and result["total_neighbors"] > 0
            and result["failed_neighbors"] == 0
        ):
            result["status"] = "PASS"

        elif (
            result["process"]
            and result["total_neighbors"] == 0
        ):
            result["status"] = "WARNING"

        else:
            result["status"] = "FAIL"

        print(f"{device_name}: Monitoring completed.")

    except NetmikoAuthenticationException:

        result["error"] = "SSH authentication failed"

    except NetmikoTimeoutException:

        result["error"] = "Connection timed out"

    except Exception as error:

        result["error"] = str(error)

    finally:

        if connection:
            connection.disconnect()

    return result


# ============================================================
# DISPLAY DEVICE MONITORING RESULTS
# ============================================================

def display_device_result(result):
    """
    Display OSPF monitoring results for one device.
    """

    print("\n" + "=" * 75)
    print(f"OSPF MONITORING - {result['device']}")
    print("=" * 75)

    if result["error"]:

        print("Connection Status : FAIL")
        print(f"Error             : {result['error']}")

        return

    process_status = (
        "ACTIVE" if result["process"] else "NOT FOUND"
    )

    print(f"OSPF Process      : {process_status}")
    print(f"Total Neighbors   : {result['total_neighbors']}")
    print(f"FULL Neighbors    : {result['full_neighbors']}")
    print(f"Failed Neighbors  : {result['failed_neighbors']}")

    print("\nNeighbor Details")
    print("-" * 75)

    if not result["neighbors"]:

        print("No OSPF neighbors detected.")

    else:

        print(
            f"{'Neighbor ID':<18}"
            f"{'State':<16}"
            f"{'Address':<18}"
            f"{'Interface':<20}"
            f"{'Status'}"
        )

        print("-" * 85)

        for neighbor in result["neighbors"]:

            neighbor_status = (
                "PASS" if neighbor["status"] else "FAIL"
            )

            print(
                f"{neighbor['neighbor_id']:<18}"
                f"{neighbor['state']:<16}"
                f"{neighbor['address']:<18}"
                f"{neighbor['interface']:<20}"
                f"{neighbor_status}"
            )

    print("-" * 75)
    print(f"Overall Status    : {result['status']}")
    print("=" * 75)


# ============================================================
# NETWORK-WIDE OSPF MONITORING
# ============================================================

def monitor_ospf():
    """
    Monitor OSPF across all devices in Config/devices.py.

    DEVICES is a list of dictionaries.
    """

    print("\n" + "=" * 75)
    print("                  NETWORK OSPF MONITORING")
    print("=" * 75)

    results = []

    # DEVICES is a LIST, not a dictionary.
    for device in DEVICES:

        device_name = device["name"]

        result = monitor_device(
            device_name,
            device,
        )

        display_device_result(result)

        results.append(result)

    # --------------------------------------------------------
    # Calculate network summary.
    # --------------------------------------------------------

    total_devices = len(results)

    passed_devices = sum(
        1 for result in results
        if result["status"] == "PASS"
    )

    warning_devices = sum(
        1 for result in results
        if result["status"] == "WARNING"
    )

    failed_devices = sum(
        1 for result in results
        if result["status"] == "FAIL"
    )

    total_neighbors = sum(
        result["total_neighbors"]
        for result in results
    )

    total_full = sum(
        result["full_neighbors"]
        for result in results
    )

    total_failed_neighbors = sum(
        result["failed_neighbors"]
        for result in results
    )

    # --------------------------------------------------------
    # Determine overall network status.
    # --------------------------------------------------------

    if total_devices > 0 and passed_devices == total_devices:

        network_status = "PASS"

    elif (
        total_devices > 0
        and passed_devices + warning_devices == total_devices
    ):

        network_status = "WARNING"

    else:

        network_status = "FAIL"

    # --------------------------------------------------------
    # Display final summary.
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("                    OSPF NETWORK SUMMARY")
    print("=" * 75)

    print(f"Total Devices          : {total_devices}")
    print(f"PASS Devices           : {passed_devices}")
    print(f"WARNING Devices        : {warning_devices}")
    print(f"FAIL Devices           : {failed_devices}")

    print("-" * 75)

    print(f"Total OSPF Neighbors   : {total_neighbors}")
    print(f"FULL Neighbors         : {total_full}")
    print(f"Non-FULL Neighbors     : {total_failed_neighbors}")

    print("-" * 75)

    print(f"Network OSPF Status    : {network_status}")

    print("=" * 75)

    return results


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():
    """
    Entry point for integration with main.py.
    """
    return monitor_ospf()


if __name__ == "__main__":
    main()
