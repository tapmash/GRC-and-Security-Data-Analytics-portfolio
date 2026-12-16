import mysql.connector
import re

# Connect to your local MySQL ruifx database
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Km0508tb#1983",
    database="ruifx_sec_db"
)
cursor = db.cursor()

# Clear existing tables to start fresh with new data
cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
cursor.execute("TRUNCATE TABLE port_services;")
cursor.execute("TRUNCATE TABLE hosts;")
cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
db.commit()

# Read the scan file from the data folder
file_path = "data/ruifx_network_scan.txt"
with open(file_path, "r") as f:
    lines = f.readlines()

current_host_id = None

for line in lines:
    # Check for Nmap host report lines
    host_match = re.search(r"Nmap scan report for (?:([\w.-]+) \()?([\d.]+)\)?", line)
    if host_match:
        hostname = host_match.group(1) if host_match.group(1) else "unknown"
        ip_address = host_match.group(2)
        
        # Insert host record
        cursor.execute(
            "INSERT INTO hosts (ip_address, hostname, status) VALUES (%s, %s, %s)",
            (ip_address, hostname, "up")
        )
        current_host_id = cursor.lastrowid

    # Check for port/service rows (e.g., "80/tcp   open  http        Apache httpd 2.4.52")
    port_match = re.match(r"^(\d+)\/(\s*\w+)\s+(\w+)\s+([\w-]+)\s*(.*)?$", line.strip())
    if port_match and current_host_id:
        port_number = int(port_match.group(1))
        protocol = port_match.group(2).strip()
        state = port_match.group(3)
        service_name = port_match.group(4)
        version = port_match.group(5).strip() if port_match.group(5) else ""

        # Insert port service record
        cursor.execute(
            """INSERT INTO port_services 
            (host_id, port_number, protocol, state, service_name, version) 
            VALUES (%s, %s, %s, %s, %s, %s)""",
            (current_host_id, port_number, protocol, state, service_name, version)
        )

db.commit()
print("Successfully parsed and inserted fictional scan data into ruifx_sec_db!")
cursor.close()
db.close()