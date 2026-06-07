-- Migration: Agent Improvements and Pre-Registration
-- Date: 2026-04-11
-- Description: Add columns and tables for pre-registration system, enhanced agent routing, and HOD rejection messages

USE aifinal;

-- Add columns to users table (check if exists first)
SET @exist := (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='aifinal' AND TABLE_NAME='users' AND COLUMN_NAME='must_reset_password');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN must_reset_password BOOLEAN DEFAULT 0 COMMENT ''Flag for forcing password reset on first login''', 'SELECT ''Column must_reset_password already exists'' AS Info');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;

SET @exist := (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='aifinal' AND TABLE_NAME='users' AND COLUMN_NAME='profile_complete');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN profile_complete BOOLEAN DEFAULT 1 COMMENT ''Flag for tracking profile completion (0 for auto-created accounts)''', 'SELECT ''Column profile_complete already exists'' AS Info');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;

-- Add column to students table
SET @exist := (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='aifinal' AND TABLE_NAME='students' AND COLUMN_NAME='profile_complete');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE students ADD COLUMN profile_complete BOOLEAN DEFAULT 1 COMMENT ''Flag for tracking if student has completed profile after first login''', 'SELECT ''Column profile_complete already exists'' AS Info');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;

-- Add column to agent_decisions table
SET @exist := (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='aifinal' AND TABLE_NAME='agent_decisions' AND COLUMN_NAME='detailed_reason');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE agent_decisions ADD COLUMN detailed_reason TEXT COMMENT ''Human-readable detailed explanation of agent routing decision''', 'SELECT ''Column detailed_reason already exists'' AS Info');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;

-- Add column to requests table
SET @exist := (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='aifinal' AND TABLE_NAME='requests' AND COLUMN_NAME='hod_rejection_reason');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE requests ADD COLUMN hod_rejection_reason TEXT COMMENT ''Reason provided by HOD when rejecting request back to Manager''', 'SELECT ''Column hod_rejection_reason already exists'' AS Info');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;

-- Create sync_log table
CREATE TABLE IF NOT EXISTS sync_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sync_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT 'When the sync operation ran',
    students_synced INT DEFAULT 0 COMMENT 'Number of new students synced',
    students_skipped INT DEFAULT 0 COMMENT 'Number of students skipped (already exist)',
    errors TEXT COMMENT 'JSON array of errors encountered during sync',
    credentials_generated TEXT COMMENT 'JSON array of generated credentials for admin distribution',
    INDEX idx_sync_timestamp (sync_timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Log of sync operations from CollegeSchema to aifinal';

-- Add indexes for performance
SET @exist := (SELECT COUNT(*) FROM information_schema.STATISTICS WHERE TABLE_SCHEMA='aifinal' AND TABLE_NAME='users' AND INDEX_NAME='idx_username');
SET @sqlstmt := IF(@exist = 0, 'CREATE INDEX idx_username ON users(username)', 'SELECT ''Index idx_username already exists'' AS Info');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;

SET @exist := (SELECT COUNT(*) FROM information_schema.STATISTICS WHERE TABLE_SCHEMA='aifinal' AND TABLE_NAME='requests' AND INDEX_NAME='idx_request_status');
SET @sqlstmt := IF(@exist = 0, 'CREATE INDEX idx_request_status ON requests(status)', 'SELECT ''Index idx_request_status already exists'' AS Info');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;

SET @exist := (SELECT COUNT(*) FROM information_schema.STATISTICS WHERE TABLE_SCHEMA='aifinal' AND TABLE_NAME='agent_decisions' AND INDEX_NAME='idx_agent_request_id');
SET @sqlstmt := IF(@exist = 0, 'CREATE INDEX idx_agent_request_id ON agent_decisions(request_id)', 'SELECT ''Index idx_agent_request_id already exists'' AS Info');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;

-- Display success message
SELECT 'Migration completed successfully!' AS status;


