-- Add routing explanation columns to requests table
ALTER TABLE requests ADD COLUMN agent_routing_explanation LONGTEXT;

-- Add routing explanation column to agent_decisions table
ALTER TABLE agent_decisions ADD COLUMN routing_explanation LONGTEXT;

-- Create index for faster queries
CREATE INDEX idx_agent_routing ON requests(status, agent_routing_explanation(100));
