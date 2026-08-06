-- Stage 1 Extension: Additive Visitor Profile & Long-Term Memory Schema

CREATE TABLE IF NOT EXISTS visitor_profiles (
    id SERIAL PRIMARY KEY,
    visitor_id VARCHAR(255) NOT NULL UNIQUE REFERENCES visitors(id) ON DELETE CASCADE,
    tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    
    -- Academic
    interested_course VARCHAR(100),
    alternative_courses JSONB DEFAULT '[]'::jsonb,
    preferred_department VARCHAR(100),
    marks VARCHAR(100),
    preferred_degree VARCHAR(100),
    
    -- Financial
    budget VARCHAR(100),
    scholarship_interest BOOLEAN DEFAULT FALSE,
    financial_aid_interest BOOLEAN DEFAULT FALSE,
    
    -- Accommodation
    hostel_required BOOLEAN DEFAULT FALSE,
    transportation_required BOOLEAN DEFAULT FALSE,
    
    -- Personal
    preferred_language VARCHAR(50),
    home_city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    
    -- Behaviour & Engagement
    frequently_asked_topics JSONB DEFAULT '[]'::jsonb,
    conversation_style VARCHAR(50) DEFAULT 'STANDARD',
    returning_visitor_count INTEGER DEFAULT 1,
    total_conversations INTEGER DEFAULT 1,
    engagement_score INTEGER DEFAULT 0,
    
    -- Journey & Communication
    admission_stage VARCHAR(50) DEFAULT 'JUST_EXPLORING',
    wants_counselor BOOLEAN DEFAULT FALSE,
    followup_requested BOOLEAN DEFAULT FALSE,
    preferred_contact_time VARCHAR(50),
    
    -- Structured Memory & Audit
    memory_facts JSONB DEFAULT '{}'::jsonb,
    memory_confidence JSONB DEFAULT '{}'::jsonb,
    fact_history JSONB DEFAULT '[]'::jsonb,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_visitor_profiles_visitor_tenant ON visitor_profiles(visitor_id, tenant_id);
