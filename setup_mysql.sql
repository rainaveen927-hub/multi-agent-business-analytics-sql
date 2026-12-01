CREATE DATABASE IF NOT EXISTS northwind CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'analytics_reader'@'localhost' IDENTIFIED BY 'ChangeThisPassword!';
CREATE USER IF NOT EXISTS 'analytics_reader'@'127.0.0.1' IDENTIFIED BY 'ChangeThisPassword!';
GRANT SELECT ON northwind.* TO 'analytics_reader'@'localhost';
GRANT SELECT ON northwind.* TO 'analytics_reader'@'127.0.0.1';
FLUSH PRIVILEGES;
