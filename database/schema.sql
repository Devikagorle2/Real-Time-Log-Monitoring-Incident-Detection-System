CREATE DATABASE sentinel_db;
USE sentinel_db;

CREATE TABLE incidents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    log_level VARCHAR(10),        -- INFO, WARN, ERROR
    message TEXT,                 -- The full log line
    status ENUM('Open', 'Resolved') DEFAULT 'Open',
    resolved_at DATETIME NULL
);

-- ============================================
-- OPERATIONS ANALYTICS QUERIES
-- These queries demonstrate high-level operations skills
-- for trend analysis and incident management
-- ============================================

-- Query 1: Daily Error Trends
-- Shows error count per day for trend analysis
-- Useful for: "Did this error happen more often after the Friday update?"
SELECT 
    DATE(timestamp) as date,
    log_level,
    COUNT(*) as error_count
FROM incidents
WHERE log_level = 'ERROR'
GROUP BY DATE(timestamp), log_level
ORDER BY date DESC;

-- Query 2: Most Frequent Errors
-- Identifies recurring issues that need attention
-- Useful for: Prioritizing which errors to fix first
SELECT 
    message,
    COUNT(*) as occurrence_count,
    MAX(timestamp) as last_seen,
    status
FROM incidents
WHERE log_level = 'ERROR'
GROUP BY message, status
ORDER BY occurrence_count DESC
LIMIT 10;

-- Query 3: Open vs Resolved Incidents
-- Ticketing workflow overview
SELECT 
    status,
    COUNT(*) as count,
    COUNT(CASE WHEN status = 'Open' THEN 1 END) as open_count,
    COUNT(CASE WHEN status = 'Resolved' THEN 1 END) as resolved_count
FROM incidents
GROUP BY status;

-- Query 4: Error Trends by Hour
-- Identifies peak error times (useful for capacity planning)
SELECT 
    HOUR(timestamp) as hour,
    log_level,
    COUNT(*) as error_count
FROM incidents
WHERE log_level = 'ERROR'
GROUP BY HOUR(timestamp), log_level
ORDER BY hour;
