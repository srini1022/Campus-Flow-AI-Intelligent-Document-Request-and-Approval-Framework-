-- ============================================================================
-- Migration: Add Cryptographic Security Columns
-- ============================================================================
-- Description: Adds RSA digital signature and SHA-256 hash columns to requests table
-- Date: 2026-04-22
-- Purpose: Enable automatic cryptographic signing and verification of requests
-- ============================================================================

USE aifinal;

-- Add digital_signature column (if not exists)
ALTER TABLE requests 
ADD COLUMN IF NOT EXISTS digital_signature LONGTEXT DEFAULT NULL 
COMMENT 'Base64 encoded RSA-2048 digital signature of request payload';

-- Add public_key column (if not exists)
ALTER TABLE requests 
ADD COLUMN IF NOT EXISTS public_key TEXT DEFAULT NULL 
COMMENT 'RSA public key in PEM format for signature verification';

-- Add request_hash column (if not exists)
ALTER TABLE requests 
ADD COLUMN IF NOT EXISTS request_hash VARCHAR(64) DEFAULT NULL 
COMMENT 'SHA-256 hash of request payload for integrity verification';

-- Add index on request_hash for faster lookups
CREATE INDEX IF NOT EXISTS idx_request_hash ON requests(request_hash);

-- Display confirmation
SELECT '============================================' AS '';
SELECT 'CRYPTOGRAPHIC COLUMNS ADDED SUCCESSFULLY' AS '';
SELECT '============================================' AS '';
SELECT 'Added columns:' AS '';
SELECT '  - digital_signature (LONGTEXT)' AS '';
SELECT '  - public_key (TEXT)' AS '';
SELECT '  - request_hash (VARCHAR(64))' AS '';
SELECT '============================================' AS '';

-- ============================================================================
-- VERIFICATION QUERY
-- ============================================================================
-- Run this to verify the columns were added:
-- DESCRIBE requests;
-- ============================================================================
