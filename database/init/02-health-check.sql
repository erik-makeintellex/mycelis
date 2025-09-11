-- MYCELIS Platform Database Health Check Setup
-- This script creates a simple health check table and function

-- Create health check table in the application schema
CREATE TABLE IF NOT EXISTS mycelis_app.health_check (
    id SERIAL PRIMARY KEY,
    service_name VARCHAR(50) NOT NULL DEFAULT 'database',
    status VARCHAR(20) NOT NULL DEFAULT 'healthy',
    last_check TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    message TEXT,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Insert initial health check record
INSERT INTO mycelis_app.health_check (service_name, status, message) 
VALUES ('database', 'healthy', 'Database initialized successfully')
ON CONFLICT DO NOTHING;

-- Create health check function
CREATE OR REPLACE FUNCTION mycelis_app.check_database_health()
RETURNS TABLE(
    service VARCHAR(50),
    status VARCHAR(20),
    message TEXT,
    uptime INTERVAL,
    connections INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        'database'::VARCHAR(50) as service,
        'healthy'::VARCHAR(20) as status,
        'Database is operational'::TEXT as message,
        CURRENT_TIMESTAMP - pg_postmaster_start_time() as uptime,
        (SELECT count(*)::INTEGER FROM pg_stat_activity WHERE state = 'active') as connections;
END;
$$ LANGUAGE plpgsql;

-- Grant execute permission to the mycelis user
GRANT EXECUTE ON FUNCTION mycelis_app.check_database_health() TO mycelis;

-- Create index for efficient health check queries
CREATE INDEX IF NOT EXISTS idx_health_check_service_time 
ON mycelis_app.health_check(service_name, last_check DESC);

-- Log completion
DO $$
BEGIN
    RAISE NOTICE 'Health check setup completed successfully';
END
$$;