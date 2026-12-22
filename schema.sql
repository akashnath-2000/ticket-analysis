CREATE TABLE teams (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE tickets (
    id        INTEGER PRIMARY KEY,
    team_id   INTEGER NOT NULL REFERENCES teams(id),
    category  TEXT NOT NULL,
    opened    TEXT NOT NULL,
    closed    TEXT,
    CHECK (closed IS NULL OR closed >= opened)
);
CREATE INDEX idx_tickets_category ON tickets(category);
