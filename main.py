
import os

from Automation.Configure_Devices import main as configure_devices
from Automation.Backup_Devices import main as backup_devices

from Monitoring.inventory import main as inventory
from Monitoring.interfaces import main as interface_monitor
from Monitoring.ospf_monitor import main as ospf_monitor
from Monitoring.cpu import main as cpu_monitor
from Monitoring.memory import main as memory_monitor

from Reports.network_report import main as network_report


# ============================================================
# TERMINAL UTILITIES
# ============================================================

def clear_screen():
    """Clear the Windows terminal screen."""
    os.system("cls")


def display_banner(title):
    """Display a consistent section banner."""

    print("\n")
    print("=" * 60)
    print(f"{title:^60}")
    print("=" * 60)


def pause():
    """Pause before returning to the main menu."""

    input("\nPress ENTER to return to the main menu...")


# ============================================================
# MAIN MENU
# ============================================================

def display_menu():

    display_banner("MULTI-VENDOR NETWORK AUTOMATION")

    print("\n1. Configure Devices")
    print("2. Backup Devices")
    print("3. Device Inventory")
    print("4. Interface Monitoring")
    print("5. OSPF Monitoring")
    print("6. CPU Monitoring")
    print("7. Memory Monitoring")
    print("8. Generate Network Health Report")
    print("9. Exit")

    print("\n" + "=" * 60)


# ============================================================
# OPERATION HANDLER
# ============================================================

def run_operation(operation, operation_name):
    """
    Execute an application operation safely.

    If an unexpected error occurs, display it without
    terminating the entire application.
    """

    try:

        operation()

    except Exception as error:

        print("\n")
        print("=" * 60)
        print(f"{operation_name:^60}")
        print("=" * 60)

        print("\nOperation failed.")
        print(f"Error: {error}")

        print("\nThe application will return to the main menu.")


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():

    while True:

        clear_screen()

        display_menu()

        choice = input("\nSelect an option: ").strip()

        # ----------------------------------------------------
        # 1. CONFIGURE DEVICES
        # ----------------------------------------------------

        if choice == "1":

            clear_screen()

            display_banner("DEVICE CONFIGURATION")

            run_operation(
                configure_devices,
                "CONFIGURATION ERROR"
            )

            display_banner("CONFIGURATION OPERATION COMPLETE")

            pause()

        # ----------------------------------------------------
        # 2. BACKUP DEVICES
        # ----------------------------------------------------

        elif choice == "2":

            clear_screen()

            display_banner("BACKUP SYSTEM")

            run_operation(
                backup_devices,
                "BACKUP ERROR"
            )

            display_banner("BACKUP OPERATION COMPLETE")

            pause()

        # ----------------------------------------------------
        # 3. DEVICE INVENTORY
        # ----------------------------------------------------

        elif choice == "3":

            clear_screen()

            display_banner("DEVICE INVENTORY")

            run_operation(
                inventory,
                "INVENTORY ERROR"
            )

            pause()

        # ----------------------------------------------------
        # 4. INTERFACE MONITORING
        # ----------------------------------------------------

        elif choice == "4":

            clear_screen()

            display_banner("INTERFACE MONITORING")

            run_operation(
                interface_monitor,
                "INTERFACE MONITORING ERROR"
            )

            pause()

        # ----------------------------------------------------
        # 5. OSPF MONITORING
        # ----------------------------------------------------

        elif choice == "5":

            clear_screen()

            display_banner("OSPF MONITORING")

            run_operation(
                ospf_monitor,
                "OSPF MONITORING ERROR"
            )

            pause()

        # ----------------------------------------------------
        # 6. CPU MONITORING
        # ----------------------------------------------------

        elif choice == "6":

            clear_screen()

            display_banner("CPU MONITORING")

            run_operation(
                cpu_monitor,
                "CPU MONITORING ERROR"
            )

            pause()

        # ----------------------------------------------------
        # 7. MEMORY MONITORING
        # ----------------------------------------------------

        elif choice == "7":

            clear_screen()

            display_banner("MEMORY MONITORING")

            run_operation(
                memory_monitor,
                "MEMORY MONITORING ERROR"
            )

            pause()

        # ----------------------------------------------------
        # 8. NETWORK HEALTH REPORT
        # ----------------------------------------------------

        elif choice == "8":

            clear_screen()

            display_banner("NETWORK HEALTH REPORT")

            run_operation(
                network_report,
                "NETWORK REPORT ERROR"
            )

            pause()

        # ----------------------------------------------------
        # 9. EXIT
        # ----------------------------------------------------

        elif choice == "9":

            clear_screen()

            display_banner(
                "EXITING MULTI-VENDOR NETWORK AUTOMATION"
            )

            print("\nThank you for using the application.\n")

            break

        # ----------------------------------------------------
        # INVALID OPTION
        # ----------------------------------------------------

        else:

            print("\nInvalid option.")
            print("Please select a number from 1 to 9.")

            pause()


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()
