-- deployment_prepare.sql
-- DDL for the structure of the logged Feedback data,
-- in case it is mirrored to a relational database for analytics.
-- Note: This application primarily uses Google Cloud Logging for persistence.
-- This script provides a model for the logged data structure.

CREATE TABLE IF NOT EXISTS feedback_logs (
    log_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    log_timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    user_id VARCHAR(36) NOT NULL COMMENT 'UUID of the user who provided feedback',
    session_id VARCHAR(36) NOT NULL COMMENT 'UUID of the session',
    score FLOAT NOT NULL COMMENT 'Rating provided by the user (0.0 to 5.0, or similar)',
    text TEXT NULL COMMENT 'Optional text commentary from the user',
    service_name VARCHAR(10) NOT NULL DEFAULT 'k73',
    log_type VARCHAR(10) NOT NULL DEFAULT 'feedback',
    INDEX idx_user_session (user_id, session_id)
);

-- DML Section (No DML required for initial deployment as data is populated dynamically
-- via the /feedback API endpoint and sent to Google Cloud Logging.)
-- INSERT INTO config_table (key, value) VALUES ('service_version', '0.1.0');
