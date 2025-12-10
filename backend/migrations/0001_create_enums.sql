-- Migration 0001: Create PostgreSQL ENUM types
-- Run this first, before any tables that use these enums
-- Idempotent: safe to run multiple times

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'userrole') THEN
    CREATE TYPE userrole AS ENUM ('STUDENT', 'MENTOR', 'ADMIN');
  END IF;
END
$$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'projectdifficulty') THEN
    CREATE TYPE projectdifficulty AS ENUM ('BEGINNER', 'INTERMEDIATE', 'ADVANCED');
  END IF;
END
$$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'projectstatus') THEN
    CREATE TYPE projectstatus AS ENUM ('DRAFT', 'PUBLISHED', 'RETIRED');
  END IF;
END
$$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'projectrole') THEN
    CREATE TYPE projectrole AS ENUM ('LEADER', 'FRONTEND_DEVELOPER', 'BACKEND_DEVELOPER', 'UI_UX_DESIGNER', 'DATA_SCIENTIST', 'DEVOPS_ENGINEER', 'CONTRIBUTOR');
  END IF;
END
$$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'participantstatus') THEN
    CREATE TYPE participantstatus AS ENUM ('ONLINE', 'AWAY', 'BUSY', 'OFFLINE');
  END IF;
END
$$;
