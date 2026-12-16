-- Create the Ruifx Security Database
CREATE DATABASE IF NOT EXISTS ruifx_sec_db;
USE ruifx_sec_db;

-- Hosts Table
CREATE TABLE IF NOT EXISTS hosts (
    host_id INT AUTO_INCREMENT PRIMARY KEY,
    ip_address VARCHAR(45) NOT NULL,
    hostname VARCHAR(255),
    status VARCHAR(50),
    scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Ports and Services Table
CREATE TABLE IF NOT EXISTS port_services (
    port_id INT AUTO_INCREMENT PRIMARY KEY,
    host_id INT,
    port_number INT NOT NULL,
    protocol VARCHAR(10) NOT NULL,
    state VARCHAR(50) NOT NULL,
    service_name VARCHAR(100),
    version VARCHAR(255),
    FOREIGN KEY (host_id) REFERENCES hosts(host_id)
);