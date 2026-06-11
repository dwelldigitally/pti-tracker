-- PTI Tracker database schema (SQLite)
-- ----------------------------------------------------------------------------
-- One file. No server. Holds a DATED SNAPSHOT of the BC PTIRU world every week.
-- The newsletter is the DIFF between two snapshot dates (see scripts/diff.py).
--
-- Golden rules baked into this schema (see CLAUDE.md):
--   * institution_num ("ID-XXXXX") is the universal join key across every table.
--   * Every row is stamped with snapshot_date so history accumulates in one file
--     and "what changed this week" is a query, not a re-scrape.
--   * tech_signals is INTERNAL TARGETING ONLY. Never put its data in a
--     director-facing newsletter (homepage pixels cause false positives).
-- ----------------------------------------------------------------------------

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- One row per weekly scan. The anchor every other table points back to.
CREATE TABLE IF NOT EXISTS snapshots (
    snapshot_date     TEXT PRIMARY KEY,   -- '2026-06' (baseline) or 'YYYY-MM-DD' (weekly)
    loaded_at         TEXT NOT NULL,      -- ISO timestamp the load ran
    source_dir        TEXT,               -- folder the JSON was loaded from
    institution_count INTEGER,            -- # rows in institutions for this snapshot
    program_count     INTEGER,            -- # rows in programs for this snapshot
    notes             TEXT
);

-- The backbone: the FULL BC registry (~1,859 rows), incl. closed / not-certified.
-- GRAIN = one row per campus LOCATION. An institution can run several campuses
-- that share an institution_num but have distinct location_id values, so
-- location_id is the unique key; institution_num is the join attribute that ties
-- a location back to its enrichment (contacts, programs, tech) and its director.
-- Enrichment columns (email..cert_expiry) are populated only for the ~290 active
-- certified institutions; they are NULL for the rest.
CREATE TABLE IF NOT EXISTS institutions (
    snapshot_date         TEXT NOT NULL,
    location_id           TEXT NOT NULL,  -- unique per registry row (the PK)
    institution_num       TEXT NOT NULL,  -- 'ID-XXXXX'  (join key, repeats per campus)

    -- from registry (authoritative legal state) --------------------------------
    name                  TEXT,
    name_and_street       TEXT,
    certificate_type      TEXT,           -- Designated / Registered / Not Certified ...
    certificate_status    TEXT,           -- 'Active', 'voluntary closure', etc.
    city                  TEXT,
    region                TEXT,
    dt_row_id             TEXT,           -- per-institution id (repeats per campus)
    accredited            TEXT,
    enforcement_flag      INTEGER,        -- registry boolean -> 0/1
    previous_operating_name TEXT,
    legal_names           TEXT,

    -- enrichment for the active-certified 290 ----------------------------------
    is_active_certified   INTEGER NOT NULL DEFAULT 0,
    email                 TEXT,
    phone                 TEXT,
    fax                   TEXT,
    website               TEXT,
    address               TEXT,
    legal_name            TEXT,
    cert_expiry           TEXT,
    program_count         INTEGER,

    PRIMARY KEY (snapshot_date, location_id),
    FOREIGN KEY (snapshot_date) REFERENCES snapshots(snapshot_date) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_inst_num    ON institutions(snapshot_date, institution_num);
CREATE INDEX IF NOT EXISTS idx_inst_status ON institutions(snapshot_date, certificate_status);
CREATE INDEX IF NOT EXISTS idx_inst_type   ON institutions(snapshot_date, certificate_type);

-- One row per program offered (from the tuition pull, ~2,801 rows).
CREATE TABLE IF NOT EXISTS programs (
    snapshot_date     TEXT NOT NULL,
    institution_num   TEXT NOT NULL,
    program_pid       TEXT NOT NULL,      -- stable program id from PTIRU
    program_name      TEXT,
    cip               TEXT,
    noc               TEXT,
    credential        TEXT,
    hours             REAL,
    weeks_ft          REAL,
    delivery          TEXT,
    domestic_tuition  REAL,
    intl_tuition      REAL,
    domestic_app_fee  REAL,

    PRIMARY KEY (snapshot_date, institution_num, program_pid),
    FOREIGN KEY (snapshot_date) REFERENCES snapshots(snapshot_date) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_prog_inst ON programs(snapshot_date, institution_num);

-- One row per enforcement action (merged from the programs/enforcement pull and
-- the enforcement feed). Director-safe: enforcement is public PTIRU record.
CREATE TABLE IF NOT EXISTS enforcement (
    snapshot_date     TEXT NOT NULL,
    institution_num   TEXT NOT NULL,
    action_type       TEXT,               -- 'Administrative Penalty', 'Cancellation', ...
    action_date       TEXT,
    details           TEXT,
    source            TEXT,               -- which pull it came from
    event_key         TEXT NOT NULL,      -- stable dedupe key (num|date|type)

    PRIMARY KEY (snapshot_date, institution_num, event_key),
    FOREIGN KEY (snapshot_date) REFERENCES snapshots(snapshot_date) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_enf_inst ON enforcement(snapshot_date, institution_num);

-- Segment layer: curated market groupings of program fields. Competition is
-- program-to-program; an institution belongs to EVERY segment its programs touch.
CREATE TABLE IF NOT EXISTS segments (
    segment_key TEXT PRIMARY KEY,
    label       TEXT NOT NULL,
    news_query  TEXT
);

CREATE TABLE IF NOT EXISTS cip_segment_map (
    cip_label   TEXT PRIMARY KEY,
    segment_key TEXT NOT NULL REFERENCES segments(segment_key) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS institution_segments (
    snapshot_date   TEXT NOT NULL,
    institution_num TEXT NOT NULL,
    segment_key     TEXT NOT NULL REFERENCES segments(segment_key) ON DELETE CASCADE,
    program_count   INTEGER NOT NULL,
    PRIMARY KEY (snapshot_date, institution_num, segment_key),
    FOREIGN KEY (snapshot_date) REFERENCES snapshots(snapshot_date) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_instseg_seg  ON institution_segments(snapshot_date, segment_key);
CREATE INDEX IF NOT EXISTS idx_instseg_inst ON institution_segments(snapshot_date, institution_num);

-- Industry news per segment (free Google News RSS). Runs independently of the
-- PTIRU snapshots, so it carries its own scan_date.
CREATE TABLE IF NOT EXISTS news_items (
    segment_key TEXT NOT NULL REFERENCES segments(segment_key) ON DELETE CASCADE,
    url         TEXT NOT NULL,
    title       TEXT,
    source      TEXT,
    published   TEXT,
    scan_date   TEXT NOT NULL,
    fetched_at  TEXT NOT NULL,
    PRIMARY KEY (segment_key, url)
);
CREATE INDEX IF NOT EXISTS idx_news_seg ON news_items(segment_key, scan_date);

-- Website change-detection. A changed content_hash between two scan_dates is a
-- LOW-CONFIDENCE internal signal, never auto-newsletter copy.
CREATE TABLE IF NOT EXISTS site_snapshots (
    scan_date       TEXT NOT NULL,
    institution_num TEXT NOT NULL,
    url             TEXT NOT NULL,
    http_status     INTEGER,
    content_hash    TEXT,
    text_length     INTEGER,
    error           TEXT,
    fetched_at      TEXT NOT NULL,
    PRIMARY KEY (scan_date, institution_num, url)
);
CREATE INDEX IF NOT EXISTS idx_site_inst ON site_snapshots(institution_num, url, scan_date);

-- Newsletter recipients. status: 'implied' (CASL implied consent, cold-start),
-- 'subscribed' (opted in), 'unsubscribed'. Segments/competitors/news derived
-- from the subscriber's institution_num.
CREATE TABLE IF NOT EXISTS subscribers (
    email           TEXT PRIMARY KEY,
    institution_num TEXT NOT NULL,
    contact_name    TEXT,
    status          TEXT NOT NULL DEFAULT 'implied',
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sub_inst ON subscribers(institution_num);
CREATE INDEX IF NOT EXISTS idx_sub_status ON subscribers(status);

-- Govt/PTIRU rule-page monitor. A changed content_hash between two scans flags a
-- possible rule change that applies to EVERY subscriber (the newsletter's global
-- section). High-signal, but verify before publishing.
CREATE TABLE IF NOT EXISTS rule_sources (
    source_key TEXT PRIMARY KEY,
    label      TEXT NOT NULL,
    url        TEXT NOT NULL,
    category   TEXT
);

CREATE TABLE IF NOT EXISTS rule_snapshots (
    scan_date    TEXT NOT NULL,
    source_key   TEXT NOT NULL REFERENCES rule_sources(source_key) ON DELETE CASCADE,
    http_status  INTEGER,
    content_hash TEXT,
    text_length  INTEGER,
    error        TEXT,
    fetched_at   TEXT NOT NULL,
    PRIMARY KEY (scan_date, source_key)
);
CREATE INDEX IF NOT EXISTS idx_rulesnap_src ON rule_snapshots(source_key, scan_date);

-- INTERNAL TARGETING ONLY. CRM/SIS/competitor detection from homepage scans.
-- !! NEVER surface any column here in a director-facing newsletter. !!
-- Homepage pixels produce false positives (confirmed HubSpot pixels on
-- Moodle-running schools). For internal lead targeting only.
CREATE TABLE IF NOT EXISTS tech_signals (
    snapshot_date     TEXT NOT NULL,
    institution_num   TEXT NOT NULL,
    tech_stack        TEXT,               -- JSON array
    tech_segment      TEXT,
    competitor_systems TEXT,              -- JSON array
    competitors       TEXT,               -- JSON array (named SIS/CRM competitors)
    sis_lms           TEXT,               -- JSON array
    evidence          TEXT,               -- JSON array

    PRIMARY KEY (snapshot_date, institution_num),
    FOREIGN KEY (snapshot_date) REFERENCES snapshots(snapshot_date) ON DELETE CASCADE
);
