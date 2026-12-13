
PRAGMA foreign_keys = ON;

-- =========================================
-- TABLE 1: DEVICES
-- Stores network device inventory
-- =========================================

CREATE TABLE IF NOT EXISTS devices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_name TEXT NOT NULL UNIQUE,
    management_ip TEXT NOT NULL UNIQUE,
    vendor TEXT NOT NULL DEFAULT 'Cisco',
    device_type TEXT NOT NULL,
    status TEXT DEFAULT 'UNKNOWN',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);


-- =========================================
-- TABLE 2: BACKUP RECORDS
-- Stores configuration backup information
-- =========================================

CREATE TABLE IF NOT EXISTS backup_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    backup_filename TEXT NOT NULL,
    backup_status TEXT NOT NULL,
    backup_time DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (device_id)
        REFERENCES devices(id)
);


-- =========================================
-- TABLE 3: MONITORING RECORDS
-- Stores network monitoring results
-- =========================================

CREATE TABLE IF NOT EXISTS monitoring_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    check_type TEXT NOT NULL,
    check_status TEXT NOT NULL,
    details TEXT,
    checked_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (device_id)
        REFERENCES devices(id)
);


-- =========================================
-- TABLE 4: AUDIT LOGS
-- Stores application operation logs
-- =========================================

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    operation TEXT NOT NULL,
    result TEXT NOT NULL,
    message TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (device_id)
        REFERENCES devices(id)
);


-- =========================================
-- TABLE 5: CONFIGURATION HISTORY
-- Tracks configuration changes on devices
-- =========================================

CREATE TABLE IF NOT EXISTS configuration_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    previous_config TEXT,
    new_config TEXT,
    change_summary TEXT,
    change_status TEXT NOT NULL DEFAULT 'SUCCESS',
    changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (device_id)
        REFERENCES devices(id)
);
