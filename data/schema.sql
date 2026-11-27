-- Lead Scorer data model (SQLite). Built by scripts/build_db.py into data/leads.db.
--
-- Entities and relationships
--   business        1 ── 0..1  label           (Meti's human judgement, rubric-v1)
--   business        1 ── 0..n  baseline_score  (one row per baseline version)
--   business        1 ── 0..n  prediction      (one row per model run)
--
-- Labels, rule scores and model predictions are kept in SEPARATE tables on purpose:
-- the label is ground truth, the other two are outputs to be compared against it.
-- Mixing them in one table makes it too easy to train on a score by accident (leakage).
--
-- Privacy: no names, addresses, phone numbers, emails or URLs. Those stay in
-- data/private/id_map*.csv, which is never committed.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS business (
    id                       TEXT PRIMARY KEY,          -- B001 (real) or S001 (synthetic)
    dataset                  TEXT NOT NULL CHECK (dataset IN ('pilot', 'synthetic')),
    city                     TEXT NOT NULL,
    country                  TEXT NOT NULL,
    category                 TEXT NOT NULL,
    source                   TEXT NOT NULL,
    collected_on             TEXT NOT NULL,             -- YYYY-MM-DD
    rating                   REAL CHECK (rating BETWEEN 1.0 AND 5.0),
    review_count             INTEGER NOT NULL CHECK (review_count >= 0),
    months_since_last_review INTEGER CHECK (months_since_last_review >= 0),
    photo_count_band         TEXT CHECK (photo_count_band IN ('0', '1-10', '11-50', '50+')),
    has_hours                INTEGER NOT NULL CHECK (has_hours IN (0, 1)),
    has_website              INTEGER NOT NULL CHECK (has_website IN (0, 1)),
    social_only              INTEGER NOT NULL CHECK (social_only IN (0, 1)),
    https                    INTEGER CHECK (https IN (0, 1)),            -- NULL = no site / not measured
    mobile_friendly          INTEGER CHECK (mobile_friendly IN (0, 1)),
    pagespeed_mobile         INTEGER CHECK (pagespeed_mobile BETWEEN 0 AND 100),
    footer_year              INTEGER,
    has_menu_or_booking      INTEGER CHECK (has_menu_or_booking IN (0, 1)),
    is_chain                 INTEGER NOT NULL CHECK (is_chain IN (0, 1))
);

CREATE TABLE IF NOT EXISTS label (
    business_id     TEXT PRIMARY KEY REFERENCES business(id),
    label           TEXT NOT NULL CHECK (label IN ('0', '1', 'unsure')),
    label_notes     TEXT,
    labelled_on     TEXT,
    rubric_version  TEXT NOT NULL DEFAULT 'rubric-v1'
);

CREATE TABLE IF NOT EXISTS baseline_score (
    business_id              TEXT NOT NULL REFERENCES business(id),
    baseline_version         TEXT NOT NULL,             -- e.g. 'outreach_scoring-v1'
    business_strength_score  INTEGER NOT NULL,
    digital_need_score       INTEGER NOT NULL,
    opportunity_score        INTEGER NOT NULL,
    priority                 TEXT NOT NULL CHECK (priority IN ('high', 'medium', 'low')),
    score_reasons            TEXT NOT NULL,             -- JSON list of plain-English reasons
    PRIMARY KEY (business_id, baseline_version)
);

CREATE TABLE IF NOT EXISTS prediction (
    business_id  TEXT NOT NULL REFERENCES business(id),
    run_id       TEXT NOT NULL,                         -- links to results/model_log.jsonl
    model        TEXT NOT NULL,                         -- e.g. 'logreg', 'tree'
    probability  REAL NOT NULL CHECK (probability BETWEEN 0 AND 1),
    predicted    INTEGER NOT NULL CHECK (predicted IN (0, 1)),
    PRIMARY KEY (business_id, run_id, model)
);
