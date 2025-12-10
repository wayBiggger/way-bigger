-- Migration 0005: Create indexes and seed data
-- Depends on: 0004_collaboration_tables.sql
-- Idempotent: safe to run multiple times

-- ==============================================
-- INDEXES FOR PERFORMANCE
-- ==============================================

-- User indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

-- Project indexes
CREATE INDEX IF NOT EXISTS idx_projects_created_by ON projects(created_by);
CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status);
CREATE INDEX IF NOT EXISTS idx_projects_difficulty ON projects(difficulty);

-- Submission indexes
CREATE INDEX IF NOT EXISTS idx_submissions_user_id ON submissions(user_id);
CREATE INDEX IF NOT EXISTS idx_submissions_project_id ON submissions(project_id);
CREATE INDEX IF NOT EXISTS idx_submissions_status ON submissions(status);

-- Gamification indexes
CREATE INDEX IF NOT EXISTS idx_user_progress_user_id ON user_progress(user_id);
CREATE INDEX IF NOT EXISTS idx_user_badges_user_progress_id ON user_badges(user_progress_id);
CREATE INDEX IF NOT EXISTS idx_xp_transactions_user_progress_id ON xp_transactions(user_progress_id);
CREATE INDEX IF NOT EXISTS idx_leaderboards_category_period ON leaderboards(category, period);

-- Mentorship indexes
CREATE INDEX IF NOT EXISTS idx_mentorship_contexts_user_id ON mentorship_contexts(user_id);
CREATE INDEX IF NOT EXISTS idx_mentorship_sessions_context_id ON mentorship_sessions(context_id);

-- Collaboration indexes
CREATE INDEX IF NOT EXISTS idx_team_projects_created_by ON team_projects(created_by);
CREATE INDEX IF NOT EXISTS idx_project_participants_project_id ON project_participants(project_id);

-- ==============================================
-- SEED DATA
-- ==============================================

-- Insert default badges
INSERT INTO badges (name, description, icon, category, rarity, xp_reward, requirements) VALUES
('First Steps', 'Complete your first project', '🎯', 'milestone', 'common', 100, '{"projects_completed": 1}'),
('Code Warrior', 'Complete 10 projects', '⚔️', 'milestone', 'rare', 500, '{"projects_completed": 10}'),
('Streak Master', 'Maintain a 7-day streak', '🔥', 'consistency', 'uncommon', 200, '{"streak_days": 7}'),
('Team Player', 'Join your first team project', '👥', 'collaboration', 'common', 150, '{"team_projects_joined": 1}'),
('Mentor', 'Help 5 other users', '🎓', 'mentorship', 'rare', 300, '{"users_helped": 5}')
ON CONFLICT (name) DO NOTHING;

-- Insert default unlockable features
INSERT INTO unlockable_features (name, description, requirements) VALUES
('collaboration', 'Real-time collaboration features', '{"level": 3, "projects_completed": 5}'),
('mentoring', 'Access to mentorship system', '{"level": 10, "projects_completed": 15}'),
('industry_challenges', 'Industry challenge participation', '{"level": 5, "projects_completed": 10}'),
('advanced_portfolio', 'Advanced portfolio customization', '{"level": 8, "projects_completed": 12}')
ON CONFLICT (name) DO NOTHING;

-- Insert default skill trees
INSERT INTO skill_trees (name, description, category) VALUES
('Web Development', 'Full-stack web development skills', 'web-dev'),
('Data Science', 'Data analysis and machine learning', 'data-science'),
('Mobile Development', 'iOS and Android development', 'mobile'),
('AI/ML', 'Artificial Intelligence and Machine Learning', 'ai-ml')
ON CONFLICT DO NOTHING;

-- Insert default achievements
INSERT INTO achievements (name, description, icon, category, requirements, reward_xp) VALUES
('Early Bird', 'Complete your first project within 24 hours', '🐦', 'speed', '{"first_project_time": 86400}', 100),
('Perfectionist', 'Get 100% score on 5 projects', '💎', 'quality', '{"perfect_scores": 5}', 250),
('Social Butterfly', 'Participate in 10 team projects', '🦋', 'collaboration', '{"team_projects": 10}', 300),
('Knowledge Seeker', 'Complete 5 different skill tracks', '🔍', 'learning', '{"tracks_completed": 5}', 200)
ON CONFLICT (name) DO NOTHING;
