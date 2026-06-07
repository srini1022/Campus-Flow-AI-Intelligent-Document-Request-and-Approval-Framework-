-- Add agent tables to aifinal database
USE aifinal;

-- Add columns to requests table if they don't exist
ALTER TABLE requests ADD COLUMN IF NOT EXISTS agent_score INT;
ALTER TABLE requests ADD COLUMN IF NOT EXISTS routed_by VARCHAR(50);
ALTER TABLE requests ADD COLUMN IF NOT EXISTS routed_at TIMESTAMP;

-- Create validation_results table
CREATE TABLE IF NOT EXISTS validation_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    validation_score INT,
    validation_status ENUM('auto_approved', 'transferred'),
    agent_reasoning TEXT,
    validation_details JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE
);

-- Create agent_decisions table
CREATE TABLE IF NOT EXISTS agent_decisions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    decision_type ENUM('send_to_hod', 'send_to_manager'),
    decision_reason TEXT,
    score INT,
    issues_found JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE
);
