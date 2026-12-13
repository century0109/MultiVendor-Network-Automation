# Multi-Vendor Enterprise Network Automation & Configuration Management Platform

A Python-based network automation platform designed to automate network device configuration, configuration backups, monitoring, inventory collection, and network health reporting using Netmiko and EVE-NG.

## Project Overview

Managing enterprise network devices manually can be time-consuming and prone to configuration errors. This project provides a centralized, modular approach to automating routine network administration tasks.

The platform currently implements Cisco IOS device automation and is designed with future multi-vendor support in mind.

## Objectives

- Automate network device configuration.
- Retrieve device information and inventory.
- Create configuration backups.
- Monitor interfaces, OSPF, CPU and memory.
- Maintain device inventory using SQLite.
- Record configuration changes and maintain audit history.
- Generate network health reports.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Netmiko | Network device connectivity and automation |
| SQLite | Device inventory and configuration history |
| EVE-NG | Network simulation environment |
| Cisco IOS CSR | Network devices |
| SSH | Secure device access |
| Git & GitHub | Version control |

## Project Architecture

```text
MultiVendor-Network-Automation/
│
├── Automation/
│   ├── Configure_Devices.py
│   └── Backup_Devices.py
│
├── Config/
│   └── devices.py
│
├── Database/
│   ├── database.py
│   └── schema.sql
│
├── Monitoring/
│   ├── cpu.py
│   ├── memory.py
│   ├── interfaces.py
│   ├── inventory.py
│   ├── ospf_monitor.py
│   └── health_check.py
│
├── Reports/
│   └── network_report.py
│
├── Test/
│   └── Test.py
│
├── Utils/
│   └── logger.py
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Core Features

### 1. Configuration Automation
- Connects to network devices through SSH.
- Applies interface and OSPF configurations.
- Checks existing configurations before applying changes.
- Verifies configuration results.

### 2. Configuration Backup
- Retrieves device configurations.
- Saves configuration backups locally.

### 3. Device Inventory
- Collects device hostname and software information.
- Retrieves interface information.
- Reports interface status.

### 4. Network Monitoring
- Interface monitoring.
- OSPF neighbor monitoring.
- CPU utilization monitoring.
- Memory utilization monitoring.

### 5. Database Management
- SQLite database integration.
- Device inventory management.
- CRUD operations.
- Configuration history and audit records.

### 6. Network Health Reporting
- Collects monitoring and inventory information.
- Generates timestamped network health reports.
- Provides device-level status summaries.

## Lab Environment

The project was developed and tested using an EVE-NG virtual network lab.

**Devices:**
- CSR1
- CSR2
- CSR3

**Routing Protocol:** OSPF

**Network Design:**
- CSR1 acts as the OSPF Area Border Router (ABR).
- Area 0 and Area 1 are configured.
- OSPF neighbor adjacencies are verified.
- Multiple LAN networks are connected through the simulated routers.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/century0109/MultiVendor-Network-Automation.git
cd MultiVendor-Network-Automation
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
CSR1_PASSWORD=your_password
CSR2_PASSWORD=your_password
CSR3_PASSWORD=your_password
```

Configure the corresponding device credentials in your local environment. Never commit `.env` or real credentials to GitHub.

### 5. Configure device inventory

Update `Config/devices.py` with your lab device IP addresses, SSH usernames, interface settings and OSPF parameters.

### 6. Run the application

```bash
python main.py
```

## Application Menu

The main application provides the following operations:

1. Configure Devices
2. Backup Devices
3. Device Inventory
4. Interface Monitoring
5. OSPF Monitoring
6. CPU Monitoring
7. Memory Monitoring
8. Generate Network Health Report
9. Exit

## Testing and Validation

The project was tested in an EVE-NG environment.

Validation activities included:

- SSH connectivity to network devices.
- Interface configuration verification.
- OSPF neighbor adjacency verification.
- Network reachability testing.
- Configuration backup execution.
- Device inventory collection.
- Database CRUD testing.
- Configuration history testing.
- Network health report generation.

## Security Considerations

- SSH is used for network device connectivity.
- Device passwords are loaded through environment variables.
- `.env` files are excluded from version control.
- Runtime database files, backups and logs are excluded from the public repository.

## Current Limitations

- Cisco IOS automation is currently implemented.
- Juniper automation is planned for future development.
- Device inventory is configured through the Python device configuration module.
- Monitoring and reporting depend on device connectivity and command availability.

## Future Enhancements

- Implement Juniper device automation.
- Introduce dynamic database-driven device inventory.
- Add a web-based management dashboard.
- Integrate additional network vendors.
- Expand monitoring and alerting capabilities.

## Author

**Debobrata Khan**

M.Sc. – Advanced Networking and Cyber Security  
Brainware University

GitHub: https://github.com/century0109

## License

This project is intended for academic and educational purposes.