-- MYCELIS Platform Database Initialization Script
-- This script sets up the initial database, users, and permissions

-- Set up database encoding and locale
ALTER DATABASE mycelis SET timezone TO 'UTC';

-- Create extensions required by the application
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";
CREATE EXTENSION IF NOT EXISTS "btree_gist";

-- Create application schema (separate from public for security)
CREATE SCHEMA IF NOT EXISTS mycelis_app;

-- Grant necessary permissions to the mycelis user
GRANT USAGE ON SCHEMA mycelis_app TO mycelis;
GRANT CREATE ON SCHEMA mycelis_app TO mycelis;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA mycelis_app TO mycelis;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA mycelis_app TO mycelis;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA mycelis_app TO mycelis;

-- Set default privileges for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA mycelis_app GRANT ALL ON TABLES TO mycelis;
ALTER DEFAULT PRIVILEGES IN SCHEMA mycelis_app GRANT ALL ON SEQUENCES TO mycelis;
ALTER DEFAULT PRIVILEGES IN SCHEMA mycelis_app GRANT ALL ON FUNCTIONS TO mycelis;

-- Create read-only user for monitoring/analytics (optional)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'mycelis_readonly') THEN
        CREATE ROLE mycelis_readonly LOGIN PASSWORD 'readonly_password_change_in_production';
    END IF;
END
$$;

GRANT USAGE ON SCHEMA mycelis_app TO mycelis_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA mycelis_app TO mycelis_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA mycelis_app GRANT SELECT ON TABLES TO mycelis_readonly;

-- Set search_path for the mycelis user
ALTER USER mycelis SET search_path TO mycelis_app, public;

-- Log successful initialization
DO $$
BEGIN
    RAISE NOTICE 'MYCELIS database initialization completed successfully';
    RAISE NOTICE 'Schema: mycelis_app created';
    RAISE NOTICE 'User: mycelis configured with full privileges';
    RAISE NOTICE 'User: mycelis_readonly configured with read-only access';
    RAISE NOTICE 'Extensions: uuid-ossp, pg_stat_statements, pg_trgm, btree_gin, btree_gist installed';
END
$$;