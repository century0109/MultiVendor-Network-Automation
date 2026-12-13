
import os
from datetime import datetime
from contextlib import redirect_stdout
import io

from Config.devices import DEVICES
from Monitoring.health_check import health_check_device
from Monitoring.inventory import collect_inventory


# =========================================
# REPORT DIRECTORY
# =========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REPORT_DIR = os.path.join(BASE_DIR, "Reports")


# =========================================
# STATUS FORMATTER
# =========================================

def get_status(value):

    if value is True:
        return "PASS"

    if value is False:
        return "FAIL"

    return "SKIPPED"


# =========================================
# COLLECT DEVICE REPORT DATA
# =========================================

def collect_device_report(device):

    print(f"\nCollecting report data for {device['name']}...")

    result = {
        "device": device["name"],
        "management_ip": device["host"],
        "health": None,
        "inventory": None,
        "error": None
    }

    try:

        # Collect network health information
        result["health"] = health_check_device(device)

        # Collect device inventory without displaying
        # the detailed inventory output in the terminal.
        captured_output = io.StringIO()

        with redirect_stdout(captured_output):

            result["inventory"] = collect_inventory(device)

        print(f"[PASS] Report data collected: {device['name']}")

    except Exception as error:

        result["error"] = str(error)

        print(
            f"[FAIL] Report collection failed: "
            f"{device['name']} | {error}"
        )

    return result


# =========================================
# GENERATE REPORT CONTENT
# =========================================

def generate_report_content(all_results):

    report_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    lines = []

    lines.append("=" * 75)
    lines.append("       MULTI-VENDOR NETWORK AUTOMATION")
    lines.append("             NETWORK HEALTH REPORT")
    lines.append("=" * 75)

    lines.append(f"Generated At : {report_time}")
    lines.append(f"Total Devices: {len(all_results)}")

    lines.append("")
    lines.append("-" * 75)
    lines.append("NETWORK HEALTH SUMMARY")
    lines.append("-" * 75)

    lines.append(
        f"{'Device':<12}"
        f"{'Interface':<12}"
        f"{'OSPF':<12}"
        f"{'CPU':<12}"
        f"{'Memory':<12}"
        f"{'Overall':<12}"
    )

    lines.append("-" * 75)

    pass_count = 0
    fail_count = 0

    for result in all_results:

        health = result["health"]

        if health is None:

            interface = "UNKNOWN"
            ospf = "UNKNOWN"
            cpu = "UNKNOWN"
            memory = "UNKNOWN"
            overall = "FAIL"

        else:

            interface = get_status(health["interface"])
            ospf = get_status(health["ospf"])
            cpu = get_status(health["cpu"])
            memory = get_status(health["memory"])
            overall = get_status(health["overall"])

        if overall == "PASS":
            pass_count += 1
        else:
            fail_count += 1

        lines.append(
            f"{result['device']:<12}"
            f"{interface:<12}"
            f"{ospf:<12}"
            f"{cpu:<12}"
            f"{memory:<12}"
            f"{overall:<12}"
        )

    lines.append("-" * 75)

    network_status = (
        "PASS" if fail_count == 0 and pass_count > 0
        else "FAIL"
    )

    lines.append(f"Devices Passed : {pass_count}")
    lines.append(f"Devices Failed : {fail_count}")
    lines.append(f"Network Health : {network_status}")

    # =====================================
    # DEVICE INVENTORY DETAILS
    # =====================================

    lines.append("")
    lines.append("=" * 75)
    lines.append("                 DEVICE INVENTORY")
    lines.append("=" * 75)

    for result in all_results:

        inventory = result["inventory"]

        lines.append("")
        lines.append("-" * 75)

        lines.append(f"Device Name      : {result['device']}")
        lines.append(f"Management IP    : {result['management_ip']}")

        if inventory:

            lines.append(
                f"Hostname         : {inventory['hostname']}"
            )

            lines.append(
                f"Software Version : {inventory['version']}"
            )

            lines.append(
                f"Total Interfaces : {inventory['interface_count']}"
            )

            lines.append(
                f"Interfaces UP    : {inventory['up_count']}"
            )

            lines.append(
                f"Interfaces DOWN  : {inventory['down_count']}"
            )

            lines.append("Inventory Status : PASS")

        else:

            lines.append("Inventory Status : FAIL")

        if result["error"]:

            lines.append(
                f"Collection Error : {result['error']}"
            )

    lines.append("")
    lines.append("=" * 75)
    lines.append("                 END OF REPORT")
    lines.append("=" * 75)

    return "\n".join(lines)


# =========================================
# SAVE REPORT
# =========================================

def save_report(report_content):

    os.makedirs(REPORT_DIR, exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = f"Network_Health_Report_{timestamp}.txt"

    report_path = os.path.join(
        REPORT_DIR,
        filename
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as report_file:

        report_file.write(report_content)

    return report_path


# =========================================
# MAIN
# =========================================

def main():

    print("\n")
    print("=" * 70)
    print("       NETWORK HEALTH REPORT GENERATOR")
    print("=" * 70)

    all_results = []

    for device in DEVICES:

        result = collect_device_report(device)

        all_results.append(result)

    report_content = generate_report_content(
        all_results
    )

    report_path = save_report(report_content)

    print("\n" + "=" * 70)
    print("REPORT GENERATION COMPLETED")
    print("=" * 70)

    print(f"\nTotal Devices : {len(all_results)}")

    print(f"Report Saved  : {report_path}")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
