-- Online Shoppers Purchasing Intention - 3NF Schema

-- 1. Visitors Table
CREATE TABLE IF NOT EXISTS Visitors (
    visitor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    visitor_type TEXT CHECK(visitor_type IN ('Returning_Visitor', 'New_Visitor', 'Other')),
    is_weekend BOOLEAN DEFAULT 0,
    region_id INTEGER,
    browser_id INTEGER,
    operating_system_id INTEGER
);

-- 2. TrafficSources Table
CREATE TABLE IF NOT EXISTS TrafficSources (
    source_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_name TEXT NOT NULL UNIQUE,
    traffic_type INTEGER
);

-- 3. Sessions Table
CREATE TABLE IF NOT EXISTS Sessions (
    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    visitor_id INTEGER,
    source_id INTEGER,
    month TEXT CHECK(month IN ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'June', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')),
    special_day_proximity REAL CHECK(special_day_proximity >= 0 AND special_day_proximity <= 1),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (visitor_id) REFERENCES Visitors(visitor_id) ON DELETE CASCADE,
    FOREIGN KEY (source_id) REFERENCES TrafficSources(source_id) ON DELETE CASCADE
);

-- 4. PageMetrics Table
CREATE TABLE IF NOT EXISTS PageMetrics (
    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER,
    administrative_pages INTEGER DEFAULT 0,
    administrative_duration REAL DEFAULT 0,
    informational_pages INTEGER DEFAULT 0,
    informational_duration REAL DEFAULT 0,
    product_related_pages INTEGER DEFAULT 0,
    product_related_duration REAL DEFAULT 0,
    bounce_rates REAL DEFAULT 0,
    exit_rates REAL DEFAULT 0,
    page_values REAL DEFAULT 0,
    FOREIGN KEY (session_id) REFERENCES Sessions(session_id) ON DELETE CASCADE
);

-- 5. Transactions Table
CREATE TABLE IF NOT EXISTS Transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER UNIQUE,
    revenue_generated BOOLEAN DEFAULT 0,
    transaction_amount REAL DEFAULT 0,
    FOREIGN KEY (session_id) REFERENCES Sessions(session_id) ON DELETE CASCADE
);

-- 6. PredictionLogs Table
CREATE TABLE IF NOT EXISTS PredictionLogs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER,
    predicted_revenue BOOLEAN,
    probability REAL,
    model_version TEXT,
    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES Sessions(session_id) ON DELETE CASCADE
);

-- Indices for Performance
CREATE INDEX IF NOT EXISTS idx_sessions_visitor ON Sessions(visitor_id);
CREATE INDEX IF NOT EXISTS idx_pagemetrics_session ON PageMetrics(session_id);

-- Views
CREATE VIEW IF NOT EXISTS vw_ConversionFunnel AS
SELECT 
    s.month,
    COUNT(s.session_id) as total_sessions,
    SUM(CASE WHEN t.revenue_generated = 1 THEN 1 ELSE 0 END) as total_conversions,
    ROUND(CAST(SUM(CASE WHEN t.revenue_generated = 1 THEN 1 ELSE 0 END) AS REAL) / COUNT(s.session_id) * 100, 2) as conversion_rate
FROM Sessions s
LEFT JOIN Transactions t ON s.session_id = t.session_id
GROUP BY s.month;

CREATE VIEW IF NOT EXISTS vw_HighIntentVisitors AS
SELECT 
    v.visitor_id,
    v.visitor_type,
    pm.page_values,
    pm.exit_rates,
    t.revenue_generated
FROM Visitors v
JOIN Sessions s ON v.visitor_id = s.visitor_id
JOIN PageMetrics pm ON s.session_id = pm.session_id
LEFT JOIN Transactions t ON s.session_id = t.session_id
WHERE pm.page_values > 10 OR pm.exit_rates < 0.02;

-- Triggers
-- Create a table for stats if needed, or just demonstrate trigger logic
CREATE TABLE IF NOT EXISTS VisitorStats (
    visitor_type TEXT PRIMARY KEY,
    total_sessions INTEGER DEFAULT 0,
    total_revenue_sessions INTEGER DEFAULT 0
);

INSERT OR IGNORE INTO VisitorStats (visitor_type) VALUES ('Returning_Visitor'), ('New_Visitor'), ('Other');

CREATE TRIGGER IF NOT EXISTS trg_UpdateStatsAfterSession
AFTER INSERT ON Sessions
BEGIN
    UPDATE VisitorStats 
    SET total_sessions = total_sessions + 1
    WHERE visitor_type = (SELECT visitor_type FROM Visitors WHERE visitor_id = NEW.visitor_id);
END;

CREATE TRIGGER IF NOT EXISTS trg_UpdateStatsAfterTransaction
AFTER INSERT ON Transactions
WHEN NEW.revenue_generated = 1
BEGIN
    UPDATE VisitorStats 
    SET total_revenue_sessions = total_revenue_sessions + 1
    WHERE visitor_type = (SELECT v.visitor_type 
                         FROM Visitors v 
                         JOIN Sessions s ON v.visitor_id = s.visitor_id 
                         WHERE s.session_id = NEW.session_id);
END;
