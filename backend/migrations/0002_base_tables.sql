-- Migration 0002: Create base tables (users, projects, etc.)
-- Depends on: 0001_create_enums.sql
-- Idempotent: safe to run multiple times

-- Core user table
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    username VARCHAR(100) NOT NULL UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    hashed_password TEXT,
    role userrole NOT NULL DEFAULT 'STUDENT',
    bio TEXT,
    avatar_url TEXT,
    timezone VARCHAR(50) DEFAULT 'UTC',
    reputation_score INTEGER DEFAULT 0,
    total_points INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    email_verified BOOLEAN DEFAULT false,
    selected_field TEXT,
    proficiency_level TEXT,
    onboarding_completed BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Projects table
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    brief TEXT NOT NULL,
    description TEXT,
    difficulty projectdifficulty NOT NULL,
    tags JSONB DEFAULT '[]',
    required_skills JSONB DEFAULT '[]',
    milestones JSONB DEFAULT '[]',
    test_spec JSONB,
    is_community BOOLEAN DEFAULT false,
    status projectstatus DEFAULT 'DRAFT',
    estimated_hours INTEGER,
    max_team_size INTEGER DEFAULT 1,
    created_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Tracks table
CREATE TABLE IF NOT EXISTS tracks (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(255) NOT NULL,
    description TEXT,
    levels JSONB DEFAULT '[]',
    ordering JSONB DEFAULT '[]',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Submissions table
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    project_id INTEGER REFERENCES projects(id),
    code TEXT,
    test_results JSONB,
    score DECIMAL(5,2),
    status VARCHAR(50),
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    reviewed_at TIMESTAMP WITH TIME ZONE,
    reviewer_id INTEGER REFERENCES users(id)
);

-- User skills table
CREATE TABLE IF NOT EXISTS user_skills (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    skill_name VARCHAR(100),
    proficiency_level VARCHAR(50),
    years_experience DECIMAL(3,1),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Reviews table
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY,
    submission_id INTEGER REFERENCES submissions(id),
    reviewer_id INTEGER REFERENCES users(id),
    rating INTEGER,
    feedback TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Teams table
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255),
    project_id INTEGER REFERENCES projects(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Team members table
CREATE TABLE IF NOT EXISTS team_members (
    id INTEGER PRIMARY KEY,
    team_id INTEGER REFERENCES teams(id),
    user_id INTEGER REFERENCES users(id),
    role VARCHAR(100),
    joined_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Hints table
CREATE TABLE IF NOT EXISTS hints (
    id INTEGER PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id),
    hint_text TEXT,
    hint_order INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
