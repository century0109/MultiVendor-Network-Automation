import os
from dotenv import load_dotenv

load_dotenv()



DEVICES = [

    # ============================================================
    # CSR1
    # ============================================================

    {
        "name": "CSR1",
        "device_type": "cisco_ios",
        "host": "192.168.1.10",
        "username": "admin",
        "password": os.getenv("CSR1_PASSWORD"),
        "port": 22,

        "interfaces": [
            {
                "name": "GigabitEthernet0/1",
                "ip": "10.10.10.1",
                "mask": "255.255.255.0"
            },
            {
                "name": "GigabitEthernet0/2",
                "ip": "10.10.20.1",
                "mask": "255.255.255.0"
            }
        ],

        "ospf": {
            "process_id": 1,
            "networks": [
                "10.10.10.0 0.0.0.255 area 1",
                "10.10.20.0 0.0.0.255 area 0"
            ]
        }
    },


    # ============================================================
    # CSR2
    # ============================================================

    {
        "name": "CSR2",
        "device_type": "cisco_ios",
        "host": "192.168.1.11",
        "username": "admin",
        "password": os.getenv("CSR2_PASSWORD"),
        "port": 22,

        "interfaces": [
            {
                "name": "GigabitEthernet0/0",
                "ip": "10.10.10.2",
                "mask": "255.255.255.0"
            },
            {
                "name": "GigabitEthernet0/1",
                "ip": "192.168.20.1",
                "mask": "255.255.255.0"
            },
            {
                "name": "GigabitEthernet0/3",
                "ip": "192.168.30.1",
                "mask": "255.255.255.0"
            }
        ],

        "ospf": {
            "process_id": 1,
            "networks": [
                "10.10.10.0 0.0.0.255 area 1",
                "192.168.20.0 0.0.0.255 area 1",
                "192.168.30.0 0.0.0.255 area 1"
            ]
        },

        "verification": {
            "interface": "GigabitEthernet0/3",
            "expected_ip": "192.168.30.1",
            "test_ip": "192.168.30.10"
        }
    },


    # ============================================================
    # CSR3
    # ============================================================

    {
        "name": "CSR3",
        "device_type": "cisco_ios",
        "host": "192.168.1.12",
        "username": "admin",
        "password": os.getenv("CSR3_PASSWORD"),
        "port": 22,

        "interfaces": [
            {
                "name": "GigabitEthernet0/0",
                "ip": "10.10.20.2",
                "mask": "255.255.255.0"
            },
            {
                "name": "GigabitEthernet0/2",
                "ip": "192.168.40.1",
                "mask": "255.255.255.0"
            }
        ],

        "ospf": {
            "process_id": 1,
            "networks": [
                "10.10.20.0 0.0.0.255 area 0",
                "192.168.40.0 0.0.0.255 area 0"
            ]
        },

        "verification": {
            "interface": "GigabitEthernet0/2",
            "expected_ip": "192.168.40.1",
            "test_ip": "192.168.40.10"
        }
    }

]