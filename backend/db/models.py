"""Database schema (Neon PostgreSQL, plain SQL). Schema only; created in P02 (DATABASE_DESIGN.md)."""

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS brands (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    keyword TEXT NOT NULL,
    official_domain TEXT NOT NULL,
    other_domains TEXT[],
    instagram_url TEXT,
    facebook_url TEXT,
    reference_price_pkr INTEGER,
    alert_email TEXT,
    verified_on DATE
);
CREATE TABLE IF NOT EXISTS domains (
    id SERIAL PRIMARY KEY,
    domain TEXT NOT NULL UNIQUE,
    brand_id INT REFERENCES brands(id),
    source TEXT,
    is_official BOOLEAN DEFAULT false,
    first_seen TIMESTAMPTZ DEFAULT now(),
    last_checked TIMESTAMPTZ
);
CREATE TABLE IF NOT EXISTS domain_info (
    id SERIAL PRIMARY KEY,
    domain_id INT REFERENCES domains(id),
    created_on DATE,
    age_days INT,
    registrar TEXT,
    owner_hidden TEXT,
    data_source TEXT,
    fetched_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE IF NOT EXISTS page_signals (
    id SERIAL PRIMARY KEY,
    domain_id INT REFERENCES domains(id),
    fetched_at TIMESTAMPTZ DEFAULT now(),
    fetch_method TEXT,
    http_status INT,
    content_hash TEXT,
    rule_signals JSONB,
    llm_signals JSONB,
    llm_status TEXT
);
CREATE TABLE IF NOT EXISTS risk_results (
    id SERIAL PRIMARY KEY,
    domain_id INT REFERENCES domains(id),
    checked_at TIMESTAMPTZ DEFAULT now(),
    mode TEXT,
    state TEXT,
    checks JSONB,
    rules_score INT,
    ml_score INT,
    final_score INT,
    level TEXT,
    reasons_en TEXT[],
    reasons_ur TEXT[],
    explanation_source TEXT,
    official_site TEXT
);
CREATE TABLE IF NOT EXISTS review_requests (
    id SERIAL PRIMARY KEY,
    domain TEXT,
    result_id INT,
    name TEXT,
    email TEXT,
    message TEXT CHECK (char_length(message) <= 2000),
    created_at TIMESTAMPTZ DEFAULT now(),
    status TEXT DEFAULT 'new',
    admin_note TEXT
);
CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    brand_id INT REFERENCES brands(id),
    domain_id INT REFERENCES domains(id),
    result_id INT REFERENCES risk_results(id),
    sent_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (brand_id, domain_id)
);
CREATE TABLE IF NOT EXISTS buyer_reports (
    id SERIAL PRIMARY KEY,
    domain TEXT,
    submitted_at TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_domains_brand ON domains(brand_id);
CREATE INDEX IF NOT EXISTS idx_results_domain_time ON risk_results(domain_id, checked_at DESC);
CREATE INDEX IF NOT EXISTS idx_page_signals_hash ON page_signals(content_hash);
"""
