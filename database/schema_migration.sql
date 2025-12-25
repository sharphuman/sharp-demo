-- ============================================================================
-- SHARP RECRUITER v3.0 - MIGRATION SCHEMA
-- ============================================================================
-- Safe migration for existing databases
-- Run this in Supabase SQL Editor
-- ============================================================================

-- ===========================================
-- SECTION 1: ADD MISSING COLUMNS TO EXISTING TABLES
-- ===========================================

-- Add organization_id to user_profiles if it doesn't exist
DO $$ 
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                   WHERE table_name = 'user_profiles' AND column_name = 'organization_id') THEN
        ALTER TABLE user_profiles ADD COLUMN organization_id UUID;
    END IF;
END $$;

-- ===========================================
-- SECTION 2: CREATE NEW CORE TABLES
-- ===========================================

-- Organizations (for future team features)
CREATE TABLE IF NOT EXISTS organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    slug TEXT UNIQUE,
    plan TEXT DEFAULT 'free',
    stripe_customer_id TEXT,
    stripe_subscription_id TEXT,
    subscription_status TEXT DEFAULT 'none',
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- User Preferences
CREATE TABLE IF NOT EXISTS user_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE UNIQUE,
    theme TEXT DEFAULT 'dark',
    sidebar_collapsed BOOLEAN DEFAULT FALSE,
    default_module TEXT DEFAULT 'dashboard',
    ai_creativity REAL DEFAULT 0.7,
    ai_formality TEXT DEFAULT 'professional',
    email_notifications BOOLEAN DEFAULT TRUE,
    usage_alerts BOOLEAN DEFAULT TRUE,
    default_company_name TEXT,
    default_timezone TEXT DEFAULT 'UTC',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Integrations (Ghost, GitHub, etc.)
CREATE TABLE IF NOT EXISTS integrations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    integration_type TEXT NOT NULL,
    api_url TEXT,
    api_key TEXT,
    api_secret TEXT,
    access_token TEXT,
    refresh_token TEXT,
    token_expires_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT TRUE,
    last_sync_at TIMESTAMPTZ,
    sync_status TEXT DEFAULT 'never',
    error_message TEXT,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, integration_type)
);

-- ===========================================
-- SECTION 3: RECRUIT MODULE - NEW TABLES
-- ===========================================

-- Interview Analyses
CREATE TABLE IF NOT EXISTS interview_analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    interview_id UUID,
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    overall_score INTEGER,
    communication_score INTEGER,
    technical_score INTEGER,
    culture_fit_score INTEGER,
    problem_solving_score INTEGER,
    hiring_recommendation TEXT,
    confidence_level TEXT DEFAULT 'medium',
    summary TEXT,
    strengths JSONB DEFAULT '[]',
    concerns JSONB DEFAULT '[]',
    red_flags JSONB DEFAULT '[]',
    follow_up_questions JSONB DEFAULT '[]',
    raw_response JSONB DEFAULT '{}',
    model_used TEXT,
    tokens_used INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_interview_analyses_user ON interview_analyses(user_id);

-- Interview Comparisons (candidate progress tracking)
CREATE TABLE IF NOT EXISTS interview_comparisons (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    comparison_type TEXT NOT NULL DEFAULT 'candidate_progress',
    candidate_id UUID,
    interview_ids UUID[] NOT NULL DEFAULT '{}',
    analysis_ids UUID[] NOT NULL DEFAULT '{}',
    trend TEXT,
    trend_score INTEGER,
    score_history JSONB DEFAULT '[]',
    comparison_summary TEXT,
    key_improvements JSONB DEFAULT '[]',
    persistent_concerns JSONB DEFAULT '[]',
    recommendations JSONB DEFAULT '[]',
    interviews_compared INTEGER,
    date_range_start TIMESTAMPTZ,
    date_range_end TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_interview_comparisons_user ON interview_comparisons(user_id);

-- ===========================================
-- SECTION 4: SALES MODULE - ALL TABLES
-- ===========================================

-- Companies (CRM)
CREATE TABLE IF NOT EXISTS companies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    website TEXT,
    industry TEXT,
    size TEXT,
    relationship_type TEXT DEFAULT 'prospect',
    address TEXT,
    city TEXT,
    state TEXT,
    country TEXT,
    estimated_revenue TEXT,
    employee_count INTEGER,
    lead_source TEXT,
    lead_score INTEGER,
    notes TEXT,
    tags TEXT[] DEFAULT '{}',
    became_client_at TIMESTAMPTZ,
    churned_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_companies_user ON companies(user_id);
CREATE INDEX IF NOT EXISTS idx_companies_relationship ON companies(relationship_type);

-- Contacts
CREATE TABLE IF NOT EXISTS contacts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    company_id UUID REFERENCES companies(id) ON DELETE SET NULL,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    job_title TEXT,
    department TEXT,
    linkedin_url TEXT,
    contact_type TEXT DEFAULT 'other',
    is_primary BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    last_contacted_at TIMESTAMPTZ,
    next_follow_up DATE,
    notes TEXT,
    tags TEXT[] DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_contacts_user ON contacts(user_id);
CREATE INDEX IF NOT EXISTS idx_contacts_company ON contacts(company_id);

-- Deals
CREATE TABLE IF NOT EXISTS deals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    company_id UUID REFERENCES companies(id) ON DELETE SET NULL,
    contact_id UUID REFERENCES contacts(id) ON DELETE SET NULL,
    name TEXT NOT NULL,
    description TEXT,
    stage TEXT DEFAULT 'lead',
    stage_entered_at TIMESTAMPTZ DEFAULT NOW(),
    value DECIMAL(12,2),
    currency TEXT DEFAULT 'USD',
    probability INTEGER DEFAULT 50,
    deal_type TEXT DEFAULT 'new_business',
    expected_close_date DATE,
    actual_close_date DATE,
    won_reason TEXT,
    lost_reason TEXT,
    competitor TEXT,
    owner_id UUID,
    notes TEXT,
    tags TEXT[] DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    closed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_deals_user ON deals(user_id);
CREATE INDEX IF NOT EXISTS idx_deals_company ON deals(company_id);
CREATE INDEX IF NOT EXISTS idx_deals_stage ON deals(stage);

-- Deal Activities
CREATE TABLE IF NOT EXISTS deal_activities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    deal_id UUID REFERENCES deals(id) ON DELETE CASCADE,
    user_id UUID,
    activity_type TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    metadata JSONB DEFAULT '{}',
    from_stage TEXT,
    to_stage TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_deal_activities_deal ON deal_activities(deal_id);

-- Sales Calls
CREATE TABLE IF NOT EXISTS sales_calls (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    deal_id UUID REFERENCES deals(id) ON DELETE SET NULL,
    company_id UUID REFERENCES companies(id) ON DELETE SET NULL,
    contact_id UUID REFERENCES contacts(id) ON DELETE SET NULL,
    call_type TEXT DEFAULT 'discovery',
    sales_rep TEXT,
    prospect_name TEXT,
    prospect_company TEXT,
    transcript TEXT,
    audio_url TEXT,
    meeting_platform TEXT,
    meeting_id TEXT,
    recording_url TEXT,
    deal_size TEXT,
    deal_stage TEXT,
    status TEXT DEFAULT 'pending',
    call_date TIMESTAMPTZ DEFAULT NOW(),
    duration_minutes INTEGER,
    analyzed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_sales_calls_user ON sales_calls(user_id);
CREATE INDEX IF NOT EXISTS idx_sales_calls_deal ON sales_calls(deal_id);
CREATE INDEX IF NOT EXISTS idx_sales_calls_rep ON sales_calls(sales_rep);

-- Call Analyses
CREATE TABLE IF NOT EXISTS call_analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id UUID REFERENCES sales_calls(id) ON DELETE CASCADE,
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    overall_score INTEGER,
    discovery_score INTEGER,
    objection_handling_score INTEGER,
    closing_score INTEGER,
    next_steps_clarity INTEGER,
    rapport_score INTEGER,
    deal_likelihood TEXT,
    deal_likelihood_score INTEGER,
    summary TEXT,
    strengths JSONB DEFAULT '[]',
    improvements JSONB DEFAULT '[]',
    missed_opportunities JSONB DEFAULT '[]',
    objections_raised JSONB DEFAULT '[]',
    recommended_follow_up TEXT,
    next_steps JSONB DEFAULT '[]',
    raw_response JSONB DEFAULT '{}',
    model_used TEXT,
    tokens_used INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_call_analyses_call ON call_analyses(call_id);
CREATE INDEX IF NOT EXISTS idx_call_analyses_user ON call_analyses(user_id);

-- Call Comparisons (salesperson progress)
CREATE TABLE IF NOT EXISTS call_comparisons (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    comparison_type TEXT NOT NULL DEFAULT 'rep_progress',
    sales_rep TEXT,
    deal_id UUID REFERENCES deals(id) ON DELETE SET NULL,
    call_ids UUID[] NOT NULL DEFAULT '{}',
    analysis_ids UUID[] NOT NULL DEFAULT '{}',
    trend TEXT,
    trend_score INTEGER,
    score_history JSONB DEFAULT '[]',
    comparison_summary TEXT,
    key_improvements JSONB DEFAULT '[]',
    persistent_weaknesses JSONB DEFAULT '[]',
    coaching_recommendations JSONB DEFAULT '[]',
    discovery_trend TEXT,
    objection_handling_trend TEXT,
    closing_trend TEXT,
    calls_compared INTEGER,
    date_range_start TIMESTAMPTZ,
    date_range_end TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_call_comparisons_user ON call_comparisons(user_id);
CREATE INDEX IF NOT EXISTS idx_call_comparisons_rep ON call_comparisons(sales_rep);

-- Sales Metrics
CREATE TABLE IF NOT EXISTS sales_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    period_type TEXT NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    total_deals INTEGER DEFAULT 0,
    new_deals INTEGER DEFAULT 0,
    won_deals INTEGER DEFAULT 0,
    lost_deals INTEGER DEFAULT 0,
    pipeline_value DECIMAL(12,2) DEFAULT 0,
    weighted_pipeline DECIMAL(12,2) DEFAULT 0,
    won_value DECIMAL(12,2) DEFAULT 0,
    lost_value DECIMAL(12,2) DEFAULT 0,
    win_rate DECIMAL(5,2),
    avg_deal_size DECIMAL(12,2),
    avg_days_to_close INTEGER,
    calls_made INTEGER DEFAULT 0,
    meetings_held INTEGER DEFAULT 0,
    proposals_sent INTEGER DEFAULT 0,
    avg_call_score INTEGER,
    call_score_trend TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, period_type, period_start)
);

CREATE INDEX IF NOT EXISTS idx_sales_metrics_user ON sales_metrics(user_id);

-- ===========================================
-- SECTION 5: CONTENT MODULE
-- ===========================================

-- Content Pieces
CREATE TABLE IF NOT EXISTS content_pieces (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    content_type TEXT NOT NULL,
    title TEXT,
    content TEXT NOT NULL,
    excerpt TEXT,
    tone TEXT,
    target_audience TEXT,
    keywords TEXT[],
    word_count INTEGER,
    pipeline_id UUID,
    candidate_id UUID,
    company_id UUID,
    prompt_used TEXT,
    model_used TEXT,
    tokens_used INTEGER,
    status TEXT DEFAULT 'draft',
    version INTEGER DEFAULT 1,
    parent_id UUID,
    fact_checked BOOLEAN DEFAULT FALSE,
    fact_check_result JSONB,
    fact_checked_at TIMESTAMPTZ,
    views INTEGER DEFAULT 0,
    engagement_score INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    published_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_content_pieces_user ON content_pieces(user_id);
CREATE INDEX IF NOT EXISTS idx_content_pieces_type ON content_pieces(content_type);

-- Content Versions
CREATE TABLE IF NOT EXISTS content_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    content_id UUID REFERENCES content_pieces(id) ON DELETE CASCADE,
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL,
    content TEXT NOT NULL,
    title TEXT,
    change_summary TEXT,
    changed_by TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_content_versions_content ON content_versions(content_id);

-- Ghost Posts
CREATE TABLE IF NOT EXISTS ghost_posts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    content_id UUID REFERENCES content_pieces(id) ON DELETE SET NULL,
    integration_id UUID REFERENCES integrations(id) ON DELETE SET NULL,
    ghost_post_id TEXT NOT NULL,
    ghost_post_url TEXT,
    ghost_post_slug TEXT,
    publish_status TEXT DEFAULT 'draft',
    title TEXT,
    content_snapshot TEXT,
    last_synced_at TIMESTAMPTZ,
    sync_status TEXT DEFAULT 'synced',
    published_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ghost_posts_user ON ghost_posts(user_id);

-- ===========================================
-- SECTION 6: OUTREACH MODULE
-- ===========================================

-- Email Templates
CREATE TABLE IF NOT EXISTS email_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT,
    subject TEXT,
    body TEXT NOT NULL,
    template_type TEXT DEFAULT 'outreach',
    channel TEXT DEFAULT 'email',
    variables JSONB DEFAULT '[]',
    times_used INTEGER DEFAULT 0,
    is_default BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_email_templates_user ON email_templates(user_id);

-- Email Sequences
CREATE TABLE IF NOT EXISTS email_sequences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT,
    sequence_type TEXT DEFAULT 'outreach',
    step_count INTEGER DEFAULT 0,
    total_days INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    times_used INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_email_sequences_user ON email_sequences(user_id);

-- Sequence Steps
CREATE TABLE IF NOT EXISTS sequence_steps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sequence_id UUID REFERENCES email_sequences(id) ON DELETE CASCADE,
    template_id UUID REFERENCES email_templates(id) ON DELETE SET NULL,
    step_number INTEGER NOT NULL,
    delay_days INTEGER DEFAULT 0,
    send_time TEXT,
    send_day TEXT,
    subject TEXT,
    body TEXT,
    condition_type TEXT DEFAULT 'always',
    condition_value TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_sequence_steps_sequence ON sequence_steps(sequence_id);

-- Sequence Exports
CREATE TABLE IF NOT EXISTS sequence_exports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    sequence_id UUID REFERENCES email_sequences(id) ON DELETE SET NULL,
    export_format TEXT NOT NULL,
    file_name TEXT,
    file_url TEXT,
    export_purpose TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ===========================================
-- SECTION 7: ANALYTICS
-- ===========================================

-- Usage Events
CREATE TABLE IF NOT EXISTS usage_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    event_category TEXT,
    metadata JSONB DEFAULT '{}',
    module TEXT,
    feature TEXT,
    session_id TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_usage_events_user ON usage_events(user_id);
CREATE INDEX IF NOT EXISTS idx_usage_events_time ON usage_events(created_at DESC);

-- Feature Engagement
CREATE TABLE IF NOT EXISTS feature_engagement (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    feature_name TEXT NOT NULL,
    total_uses INTEGER DEFAULT 1,
    uses_this_period INTEGER DEFAULT 1,
    first_used_at TIMESTAMPTZ DEFAULT NOW(),
    last_used_at TIMESTAMPTZ DEFAULT NOW(),
    last_rating INTEGER,
    feedback TEXT,
    UNIQUE(user_id, feature_name)
);

-- ===========================================
-- SECTION 8: HELPER FUNCTIONS
-- ===========================================

-- Update timestamp trigger
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Check user limit function
CREATE OR REPLACE FUNCTION check_user_limit(
    p_user_id UUID,
    p_usage_type TEXT
) RETURNS JSONB AS $$
DECLARE
    v_plan TEXT;
    v_usage JSONB;
    v_current INTEGER;
    v_limit INTEGER;
    v_limits JSONB;
BEGIN
    SELECT plan, usage_this_month INTO v_plan, v_usage
    FROM user_profiles WHERE id = p_user_id;
    
    IF NOT FOUND THEN
        RETURN jsonb_build_object('allowed', true, 'error', 'User not found - allowing');
    END IF;
    
    v_limits := jsonb_build_object(
        'free', jsonb_build_object(
            'jds', 3, 'cvs', 10, 'interviews', 5, 
            'outreach', 10, 'content', 5, 'sales_calls', 0, 'github_searches', 0
        ),
        'solo', jsonb_build_object(
            'jds', 25, 'cvs', 100, 'interviews', 50, 
            'outreach', 100, 'content', 50, 'sales_calls', 0, 'github_searches', 25
        ),
        'pro', jsonb_build_object(
            'jds', 100, 'cvs', 500, 'interviews', 200, 
            'outreach', 500, 'content', 200, 'sales_calls', 50, 'github_searches', 100
        ),
        'elite', jsonb_build_object(
            'jds', -1, 'cvs', -1, 'interviews', -1, 
            'outreach', -1, 'content', -1, 'sales_calls', -1, 'github_searches', -1
        ),
        'agency', jsonb_build_object(
            'jds', -1, 'cvs', -1, 'interviews', -1, 
            'outreach', -1, 'content', -1, 'sales_calls', -1, 'github_searches', -1
        )
    );
    
    v_current := COALESCE((v_usage->>p_usage_type)::INTEGER, 0);
    v_limit := COALESCE((v_limits->COALESCE(v_plan, 'free')->>p_usage_type)::INTEGER, 0);
    
    IF v_limit = -1 THEN
        RETURN jsonb_build_object('allowed', true, 'current', v_current, 'limit', 'unlimited');
    END IF;
    
    RETURN jsonb_build_object(
        'allowed', v_current < v_limit,
        'current', v_current,
        'limit', v_limit,
        'remaining', GREATEST(v_limit - v_current, 0)
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Update user usage function
CREATE OR REPLACE FUNCTION update_user_usage(
    p_user_id UUID,
    p_usage_type TEXT,
    p_increment INTEGER DEFAULT 1
) RETURNS JSONB AS $$
DECLARE
    v_usage JSONB;
    v_current INTEGER;
BEGIN
    SELECT usage_this_month INTO v_usage
    FROM user_profiles WHERE id = p_user_id;
    
    IF v_usage IS NULL THEN
        v_usage := '{}'::jsonb;
    END IF;
    
    v_current := COALESCE((v_usage->>p_usage_type)::INTEGER, 0);
    v_usage := jsonb_set(v_usage, ARRAY[p_usage_type], to_jsonb(v_current + p_increment));
    
    UPDATE user_profiles 
    SET usage_this_month = v_usage 
    WHERE id = p_user_id;
    
    RETURN jsonb_build_object('success', true, 'new_value', v_current + p_increment);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ===========================================
-- SECTION 9: ROW LEVEL SECURITY
-- ===========================================

-- Enable RLS on new tables (safe - won't error if already enabled)
DO $$
DECLARE
    t TEXT;
BEGIN
    FOR t IN VALUES 
        ('organizations'),
        ('user_preferences'),
        ('integrations'),
        ('interview_analyses'),
        ('interview_comparisons'),
        ('companies'),
        ('contacts'),
        ('deals'),
        ('deal_activities'),
        ('sales_calls'),
        ('call_analyses'),
        ('call_comparisons'),
        ('sales_metrics'),
        ('content_pieces'),
        ('content_versions'),
        ('ghost_posts'),
        ('email_templates'),
        ('email_sequences'),
        ('sequence_steps'),
        ('sequence_exports'),
        ('usage_events'),
        ('feature_engagement')
    LOOP
        EXECUTE format('ALTER TABLE IF EXISTS %I ENABLE ROW LEVEL SECURITY;', t);
    END LOOP;
END;
$$;

-- Create basic policies for user-owned tables
DO $$
DECLARE
    t TEXT;
BEGIN
    FOR t IN VALUES 
        ('user_preferences'),
        ('integrations'),
        ('interview_analyses'),
        ('interview_comparisons'),
        ('companies'),
        ('contacts'),
        ('deals'),
        ('sales_calls'),
        ('call_analyses'),
        ('call_comparisons'),
        ('sales_metrics'),
        ('content_pieces'),
        ('content_versions'),
        ('ghost_posts'),
        ('email_templates'),
        ('email_sequences'),
        ('sequence_exports'),
        ('usage_events'),
        ('feature_engagement')
    LOOP
        -- Drop existing policies first
        EXECUTE format('DROP POLICY IF EXISTS "Users own data %s" ON %I;', t, t);
        EXECUTE format('DROP POLICY IF EXISTS "Service role %s" ON %I;', t, t);
        
        -- Create user policy
        EXECUTE format('
            CREATE POLICY "Users own data %s" ON %I
            FOR ALL USING (user_id = auth.uid());
        ', t, t);
        
        -- Create service role policy
        EXECUTE format('
            CREATE POLICY "Service role %s" ON %I
            FOR ALL USING (auth.role() = ''service_role'');
        ', t, t);
    END LOOP;
END;
$$;

-- ===========================================
-- DONE! 🎉
-- ===========================================

SELECT 'Sharp Recruiter v3.0 migration complete!' as status;
