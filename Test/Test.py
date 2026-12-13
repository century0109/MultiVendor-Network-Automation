from netmiko import ConnectHandler

devices = [
    {
        "device_type": "cisco_ios",
        "host": "192.168.1.10",
        "username": "admin",
        "password": "Cisco@123",
        "port": 22,
        "name": "CSR1"
    },
    {
        "device_type": "cisco_ios",
        "host": "192.168.1.11",
        "username": "admin",
        "password": "Cisco@123",
        "port": 22,
        "name": "CSR2"
    }
]

for device in devices:

    print(f"\nConnecting to {device['name']}...")

    connection = ConnectHandler(
        device_type=device["device_type"],
        host=device["host"],
        username=device["username"],
        password=device["password"],
        port=device["port"]
    )

    print(f"Connected successfully to {device['name']}!")

    output = connection.send_command("show ip interface brief")

    print(f"\n===== {device['name']} INTERFACE STATUS =====")
    print(output)

    connection.disconnect()

    print(f"Disconnected from {device['name']}.")