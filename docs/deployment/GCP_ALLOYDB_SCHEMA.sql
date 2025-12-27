-- AlloyDB AI Schema for HomeView AI Memory & Context Engineering
-- Supports pgvector extension + Vertex AI integration

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Enable AlloyDB AI extensions
CREATE EXTENSION IF NOT EXISTS google_ml_integration;

-- ============================================================================
-- 1. CONVERSATIONAL MEMORY
-- ============================================================================

CREATE TABLE chat_messages (
    id BIGSERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    thread_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    
    -- Vector embedding for semantic search
    embedding vector(768),  -- text-embedding-gecko dimension
    
    -- Metadata
    metadata JSONB DEFAULT '{}',
    
    -- Summary reference (if this message was summarized)
    summary_id VARCHAR(255),
    
    -- Importance scoring (0.0 - 1.0)
    importance_score FLOAT DEFAULT 0.5,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    
    -- Indexes
    INDEX idx_thread (thread_id),
    INDEX idx_user (user_id),
    INDEX idx_created (created_at DESC),
    INDEX idx_importance (importance_score DESC)
);

-- Vector similarity index (IVFFlat for fast ANN search)
CREATE INDEX idx_chat_embedding ON chat_messages 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Composite index for user + thread queries
CREATE INDEX idx_user_thread ON chat_messages (user_id, thread_id, created_at DESC);

-- ============================================================================
-- 2. CONVERSATION SUMMARIES
-- ============================================================================

CREATE TABLE conversation_summaries (
    id BIGSERIAL PRIMARY KEY,
    summary_id VARCHAR(255) UNIQUE NOT NULL,
    thread_id VARCHAR(255) NOT NULL,
    user_id VARCHAR(255) NOT NULL,
    
    -- Summary content
    summary_text TEXT NOT NULL,
    description VARCHAR(500),
    
    -- Original messages that were summarized
    original_message_ids JSONB NOT NULL,
    message_count INTEGER NOT NULL,
    
    -- Token savings
    original_tokens INTEGER,
    summary_tokens INTEGER,
    tokens_saved INTEGER GENERATED ALWAYS AS (original_tokens - summary_tokens) STORED,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    
    -- Indexes
    INDEX idx_summary_id (summary_id),
    INDEX idx_thread (thread_id),
    INDEX idx_user (user_id)
);

-- ============================================================================
-- 3. PROJECT CONTEXT MEMORY
-- ============================================================================

CREATE TABLE project_contexts (
    id BIGSERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    project_id VARCHAR(255) NOT NULL,
    session_id VARCHAR(255),
    
    -- Project details
    room_type VARCHAR(100),
    project_type VARCHAR(100),
    
    -- Structured data
    dimensions JSONB,
    materials JSONB,
    preferences JSONB,
    
    -- Full analysis reference
    full_analysis_id VARCHAR(255),
    analysis_summary JSONB,
    
    -- Vector embedding for similarity search
    embedding vector(768),
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    
    -- Indexes
    INDEX idx_user (user_id),
    INDEX idx_project (project_id),
    INDEX idx_room_type (room_type),
    INDEX idx_created (created_at DESC)
);

-- Vector similarity index
CREATE INDEX idx_project_embedding ON project_contexts 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 50);

-- ============================================================================
-- 4. USER TRANSFORMATIONS (Studio → Guide History)
-- ============================================================================

CREATE TABLE user_transformations (
    id BIGSERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    session_id VARCHAR(255) NOT NULL,
    
    -- Transformation details
    workflow_type VARCHAR(100),
    room_type VARCHAR(100),
    style VARCHAR(100),
    
    -- Image URLs
    original_image_url TEXT,
    transformed_image_url TEXT,
    thumbnail_url TEXT,
    
    -- Analysis summary
    analysis_summary JSONB,
    
    -- Vector embedding for style similarity
    embedding vector(768),
    
    -- User feedback
    user_rating INTEGER CHECK (user_rating BETWEEN 1 AND 5),
    user_feedback TEXT,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    
    -- Indexes
    INDEX idx_user (user_id),
    INDEX idx_session (session_id),
    INDEX idx_workflow (workflow_type),
    INDEX idx_room_type (room_type),
    INDEX idx_created (created_at DESC)
);

-- Vector similarity index
CREATE INDEX idx_transformation_embedding ON user_transformations 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 50);

-- ============================================================================
-- 5. FULL ANALYSIS STORAGE (for JIT retrieval)
-- ============================================================================

CREATE TABLE full_analyses (
    id BIGSERIAL PRIMARY KEY,
    analysis_id VARCHAR(255) UNIQUE NOT NULL,
    user_id VARCHAR(255) NOT NULL,
    
    -- Full analysis data (500+ fields)
    analysis_data JSONB NOT NULL,
    
    -- Metadata
    analysis_type VARCHAR(100),  -- 'room', 'material', 'spatial'
    created_at TIMESTAMP DEFAULT NOW(),
    
    -- Auto-delete after 90 days (GDPR compliance)
    expires_at TIMESTAMP GENERATED ALWAYS AS (created_at + INTERVAL '90 days') STORED,
    
    -- Indexes
    INDEX idx_analysis_id (analysis_id),
    INDEX idx_user (user_id),
    INDEX idx_expires (expires_at)
);

-- ============================================================================
-- 6. ALLOYDB AI FUNCTIONS (Built-in LLM Integration)
-- ============================================================================

-- Generate embeddings using Vertex AI (AlloyDB AI feature)
CREATE OR REPLACE FUNCTION generate_embedding(text_input TEXT)
RETURNS vector(768)
AS $$
    SELECT embedding('textembedding-gecko@003', text_input)::vector(768);
$$ LANGUAGE SQL;

-- Semantic search function
CREATE OR REPLACE FUNCTION search_similar_messages(
    query_text TEXT,
    user_id_filter VARCHAR(255),
    k INTEGER DEFAULT 5
)
RETURNS TABLE (
    id BIGINT,
    content TEXT,
    similarity FLOAT,
    created_at TIMESTAMP
)
AS $$
    WITH query_embedding AS (
        SELECT generate_embedding(query_text) AS emb
    )
    SELECT 
        cm.id,
        cm.content,
        1 - (cm.embedding <=> qe.emb) AS similarity,
        cm.created_at
    FROM chat_messages cm, query_embedding qe
    WHERE cm.user_id = user_id_filter
    ORDER BY cm.embedding <=> qe.emb
    LIMIT k;
$$ LANGUAGE SQL;

-- ============================================================================
-- 7. CLEANUP & MAINTENANCE
-- ============================================================================

-- Auto-delete expired analyses
CREATE OR REPLACE FUNCTION cleanup_expired_analyses()
RETURNS void AS $$
    DELETE FROM full_analyses WHERE expires_at < NOW();
$$ LANGUAGE SQL;

-- Vacuum and analyze for vector indexes
CREATE OR REPLACE FUNCTION maintain_vector_indexes()
RETURNS void AS $$
    VACUUM ANALYZE chat_messages;
    VACUUM ANALYZE project_contexts;
    VACUUM ANALYZE user_transformations;
$$ LANGUAGE SQL;

