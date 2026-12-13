import io
from contextlib import redirect_stdout

from Config.devices import DEVICES
from Utils.logger import logger

from Monitoring.interfaces import monitor_interfaces
from Monitoring.ospf_monitor import monitor_ospf
from Monitoring.cpu import monitor_cpu
from Monitoring.memory import monitor_memory


def run_silently(function, device):

    """
    Run an existing monitoring function without displaying
    its detailed terminal output.
    """

    captured_output = io.StringIO()

    try:

        with redirect_stdout(captured_output):

            result = function(device)

        return result

    except Exception as error:

        logger.error(
            f"{device['name']} | "
            f"{function.__name__} failed | "
            f"{error}"
        )

        return False


def health_check_device(device):

    interface_result = run_silently(
        monitor_interfaces,
        device
    )

    ospf_result = run_silently(
        monitor_ospf,
        device
    )

    cpu_result = run_silently(
        monitor_cpu,
        device
    )

    memory_result = run_silently(
        monitor_memory,
        device
    )

    overall_result = all([
        interface_result,
        ospf_result,
        cpu_result,
        memory_result
    ])

    return {
        "interface": interface_result,
        "ospf": ospf_result,
        "cpu": cpu_result,
        "memory": memory_result,
        "overall": overall_result
    }


def main():

    print("\n")
    print("=" * 70)
    print("                    NETWORK HEALTH REPORT")
    print("=" * 70)

    print()

    print(
        f"{'Device':<12}"
        f"{'Interface':<13}"
        f"{'OSPF':<11}"
        f"{'CPU':<11}"
        f"{'Memory':<11}"
        f"{'Overall'}"
    )

    print("-" * 70)

    all_results = []

    for device in DEVICES:

        results = health_check_device(device)

        all_results.append(results)

        interface_status = (
            "PASS" if results["interface"] else "FAIL"
        )

        ospf_status = (
            "PASS" if results["ospf"] else "FAIL"
        )

        cpu_status = (
            "PASS" if results["cpu"] else "FAIL"
        )

        memory_status = (
            "PASS" if results["memory"] else "FAIL"
        )

        overall_status = (
            "PASS" if results["overall"] else "FAIL"
        )

        print(
            f"{device['name']:<12}"
            f"{interface_status:<13}"
            f"{ospf_status:<11}"
            f"{cpu_status:<11}"
            f"{memory_status:<11}"
            f"{overall_status}"
        )

    print("-" * 70)

    network_health = all(
        result["overall"]
        for result in all_results
    )

    if network_health:

        print(
            "\nOverall Network Health: PASS"
        )

        logger.info(
            "Overall Network Health: PASS"
        )

    else:

        print(
            "\nOverall Network Health: FAIL"
        )

        logger.warning(
            "Overall Network Health: FAIL"
        )

    print("=" * 70)


if __name__ == "__main__":
    main()