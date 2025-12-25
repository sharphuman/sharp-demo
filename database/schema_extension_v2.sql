-- ============================================================================
-- SHARP RECRUITER v3.5 - SCHEMA EXTENSION (BULLETPROOF)
-- ============================================================================
-- Run this AFTER schema_migration.sql
-- ============================================================================

-- STEP 1: Add missing column to user_profiles (standalone statement)
ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS organization_id UUID;

-- ============================================================================
-- REVENUE TABLES
-- ============================================================================

CREATE TABLE IF NOT EXISTS placements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    candidate_id UUID,
    pipeline_id UUID,
    company_id UUID,
    deal_id UUID,
    candidate_name TEXT NOT NULL,
    candidate_email TEXT,
    job_title TEXT NOT NULL,
    client_name TEXT NOT NULL,
    client_contact TEXT,
    placement_type TEXT DEFAULT 'permanent',
    fee_type TEXT DEFAULT 'percentage',
    candidate_salary DECIMAL(12,2),
    fee_percentage DECIMAL(5,2),
    bill_rate DECIMAL(10,2),
    pay_rate DECIMAL(10,2),
    estimated_duration_months INTEGER,
    fee_amount DECIMAL(12,2) NOT NULL,
    currency TEXT DEFAULT 'USD',
    invoice_number TEXT,
    invoice_date DATE,
    invoice_sent_at TIMESTAMPTZ,
    payment_terms_days INTEGER DEFAULT 30,
    payment_due_date DATE,
    payment_status TEXT DEFAULT 'pending',
    amount_paid DECIMAL(12,2) DEFAULT 0,
    paid_at TIMESTAMPTZ,
    guarantee_period_days INTEGER DEFAULT 90,
    guarantee_expires_at DATE,
    guarantee_status TEXT DEFAULT 'active',
    start_date DATE NOT NULL,
    offer_accepted_at TIMESTAMPTZ,
    status TEXT DEFAULT 'active',
    fallen_off_reason TEXT,
    fallen_off_at TIMESTAMPTZ,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    invoice_number TEXT NOT NULL,
    company_id UUID,
    placement_id UUID,
    client_name TEXT NOT NULL,
    client_email TEXT,
    client_address TEXT,
    subtotal DECIMAL(12,2) NOT NULL,
    tax_rate DECIMAL(5,2) DEFAULT 0,
    tax_amount DECIMAL(12,2) DEFAULT 0,
    total_amount DECIMAL(12,2) NOT NULL,
    currency TEXT DEFAULT 'USD',
    payment_terms_days INTEGER DEFAULT 30,
    due_date DATE NOT NULL,
    status TEXT DEFAULT 'draft',
    amount_paid DECIMAL(12,2) DEFAULT 0,
    line_items JSONB DEFAULT '[]',
    issued_at TIMESTAMPTZ,
    sent_at TIMESTAMPTZ,
    paid_at TIMESTAMPTZ,
    pdf_url TEXT,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS revenue_goals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    period_type TEXT NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    revenue_target DECIMAL(12,2) NOT NULL,
    placements_target INTEGER,
    revenue_actual DECIMAL(12,2) DEFAULT 0,
    placements_actual INTEGER DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS commission_splits (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    placement_id UUID,
    user_id UUID NOT NULL,
    role TEXT DEFAULT 'recruiter',
    split_percentage DECIMAL(5,2) NOT NULL,
    split_amount DECIMAL(12,2) NOT NULL,
    status TEXT DEFAULT 'pending',
    paid_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- CANDIDATE INTELLIGENCE TABLES
-- ============================================================================

CREATE TABLE IF NOT EXISTS candidate_scores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    candidate_id UUID NOT NULL,
    user_id UUID NOT NULL,
    pipeline_id UUID,
    match_score INTEGER,
    match_reasoning TEXT,
    engagement_score INTEGER,
    interest_level TEXT,
    flight_risk TEXT,
    salary_expectation_min DECIMAL(12,2),
    salary_expectation_max DECIMAL(12,2),
    preferred_work_style TEXT,
    likely_decision_factors JSONB DEFAULT '[]',
    best_contact_method TEXT,
    best_contact_times JSONB DEFAULT '[]',
    response_time_avg_hours INTEGER,
    personality_traits JSONB DEFAULT '[]',
    strengths_summary TEXT,
    concerns_summary TEXT,
    talking_points JSONB DEFAULT '[]',
    last_calculated_at TIMESTAMPTZ DEFAULT NOW(),
    model_version TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS candidate_alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    candidate_id UUID NOT NULL,
    alert_type TEXT NOT NULL,
    severity TEXT DEFAULT 'medium',
    title TEXT NOT NULL,
    description TEXT,
    suggested_action TEXT,
    status TEXT DEFAULT 'active',
    snoozed_until TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- CLIENT INTELLIGENCE TABLES
-- ============================================================================

CREATE TABLE IF NOT EXISTS client_health (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID NOT NULL,
    user_id UUID NOT NULL,
    health_score INTEGER NOT NULL,
    health_status TEXT,
    engagement_score INTEGER,
    satisfaction_score INTEGER,
    revenue_score INTEGER,
    recency_score INTEGER,
    lifetime_value DECIMAL(12,2) DEFAULT 0,
    total_placements INTEGER DEFAULT 0,
    total_revenue DECIMAL(12,2) DEFAULT 0,
    avg_time_to_fill_days INTEGER,
    fill_rate_percentage DECIMAL(5,2),
    days_since_last_contact INTEGER,
    days_since_last_placement INTEGER,
    active_searches INTEGER DEFAULT 0,
    churn_risk TEXT,
    next_placement_likelihood TEXT,
    recommended_actions JSONB DEFAULT '[]',
    relationship_summary TEXT,
    key_contacts_notes TEXT,
    last_calculated_at TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS client_alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    company_id UUID NOT NULL,
    alert_type TEXT NOT NULL,
    severity TEXT DEFAULT 'medium',
    title TEXT NOT NULL,
    description TEXT,
    suggested_action TEXT,
    status TEXT DEFAULT 'active',
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- MARKET INTELLIGENCE TABLES
-- ============================================================================

CREATE TABLE IF NOT EXISTS salary_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_title TEXT NOT NULL,
    job_family TEXT,
    seniority_level TEXT,
    location_type TEXT,
    location_name TEXT NOT NULL,
    country_code TEXT,
    salary_min DECIMAL(12,2),
    salary_median DECIMAL(12,2),
    salary_max DECIMAL(12,2),
    salary_currency TEXT DEFAULT 'USD',
    bonus_percentage_avg DECIMAL(5,2),
    equity_percentage_avg DECIMAL(5,2),
    sample_size INTEGER,
    data_source TEXT,
    confidence_level TEXT,
    yoy_change_percentage DECIMAL(5,2),
    trend TEXT,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS skills_demand (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    skill_name TEXT NOT NULL,
    skill_category TEXT,
    location_name TEXT DEFAULT 'Global',
    demand_score INTEGER,
    demand_trend TEXT,
    demand_change_percentage DECIMAL(5,2),
    supply_score INTEGER,
    supply_demand_ratio DECIMAL(5,2),
    salary_premium_percentage DECIMAL(5,2),
    job_postings_count INTEGER,
    job_postings_change_percentage DECIMAL(5,2),
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS market_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    title TEXT NOT NULL,
    report_type TEXT,
    job_family TEXT,
    location TEXT,
    seniority_levels TEXT[],
    summary TEXT,
    content_html TEXT,
    data_snapshot JSONB DEFAULT '{}',
    company_id UUID,
    shared_with_client BOOLEAN DEFAULT FALSE,
    shared_at TIMESTAMPTZ,
    share_link TEXT,
    pdf_url TEXT,
    status TEXT DEFAULT 'draft',
    published_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- WORKFLOW AUTOMATION TABLES
-- ============================================================================

CREATE TABLE IF NOT EXISTS workflows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    trigger_type TEXT NOT NULL,
    trigger_conditions JSONB DEFAULT '{}',
    schedule_cron TEXT,
    schedule_timezone TEXT DEFAULT 'UTC',
    is_active BOOLEAN DEFAULT TRUE,
    times_triggered INTEGER DEFAULT 0,
    last_triggered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS workflow_steps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID NOT NULL,
    step_order INTEGER NOT NULL,
    action_type TEXT NOT NULL,
    action_config JSONB NOT NULL,
    delay_minutes INTEGER DEFAULT 0,
    delay_type TEXT DEFAULT 'after_previous',
    condition_type TEXT,
    condition_value TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS workflow_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID NOT NULL,
    user_id UUID NOT NULL,
    entity_type TEXT,
    entity_id UUID,
    status TEXT DEFAULT 'running',
    current_step INTEGER DEFAULT 1,
    started_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    next_step_at TIMESTAMPTZ,
    steps_completed INTEGER DEFAULT 0,
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS scheduled_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    task_type TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    entity_type TEXT,
    entity_id UUID,
    due_at TIMESTAMPTZ NOT NULL,
    reminder_at TIMESTAMPTZ,
    status TEXT DEFAULT 'pending',
    completed_at TIMESTAMPTZ,
    priority TEXT DEFAULT 'medium',
    created_by TEXT DEFAULT 'user',
    workflow_run_id UUID,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- AI ASSISTANT TABLES
-- ============================================================================

CREATE TABLE IF NOT EXISTS ai_conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    title TEXT,
    context_type TEXT,
    context_id UUID,
    is_active BOOLEAN DEFAULT TRUE,
    message_count INTEGER DEFAULT 0,
    last_message_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    actions_taken JSONB DEFAULT '[]',
    model_used TEXT,
    tokens_used INTEGER,
    response_time_ms INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS daily_briefings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    briefing_date DATE NOT NULL,
    summary TEXT,
    priority_tasks JSONB DEFAULT '[]',
    deals_update JSONB DEFAULT '{}',
    candidates_update JSONB DEFAULT '{}',
    clients_update JSONB DEFAULT '{}',
    alerts JSONB DEFAULT '[]',
    insights JSONB DEFAULT '[]',
    content_html TEXT,
    email_sent BOOLEAN DEFAULT FALSE,
    email_sent_at TIMESTAMPTZ,
    viewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- NOTIFICATIONS & COMMUNICATION TABLES
-- ============================================================================

CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    notification_type TEXT NOT NULL,
    title TEXT NOT NULL,
    message TEXT,
    link_type TEXT,
    link_id UUID,
    link_url TEXT,
    is_read BOOLEAN DEFAULT FALSE,
    read_at TIMESTAMPTZ,
    in_app BOOLEAN DEFAULT TRUE,
    email_sent BOOLEAN DEFAULT FALSE,
    push_sent BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS communication_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    contact_type TEXT,
    contact_id UUID,
    contact_name TEXT,
    contact_email TEXT,
    communication_type TEXT NOT NULL,
    subject TEXT,
    content_preview TEXT,
    content_full TEXT,
    duration_minutes INTEGER,
    outcome TEXT,
    sentiment TEXT,
    attachments JSONB DEFAULT '[]',
    source TEXT DEFAULT 'manual',
    external_id TEXT,
    occurred_at TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- TEAM TABLES
-- ============================================================================

CREATE TABLE IF NOT EXISTS team_members (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID,
    user_id UUID NOT NULL,
    role TEXT DEFAULT 'member',
    permissions JSONB DEFAULT '{}',
    monthly_revenue_target DECIMAL(12,2),
    monthly_placements_target INTEGER,
    status TEXT DEFAULT 'active',
    invited_at TIMESTAMPTZ,
    joined_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS team_activity (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID,
    user_id UUID,
    activity_type TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    entity_type TEXT,
    entity_id UUID,
    is_private BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- DONE
-- ============================================================================

SELECT 'Schema extension complete - 22 tables created' as result;
