"""Load support tickets from CSV into SQLite and report on them."""
import csv
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

FORMAT = "%Y-%m-%d %H:%M"
SCHEMA = Path(__file__).with_name("schema.sql")

RECURRING = """
SELECT category, COUNT(*) AS total FROM tickets
GROUP BY category HAVING COUNT(*) > 1
ORDER BY total DESC, category
"""
RESOLUTION = """
SELECT teams.name,
       ROUND(AVG((julianday(closed) - julianday(opened)) * 24), 1) AS hours
FROM tickets JOIN teams ON teams.id = tickets.team_id
WHERE closed IS NOT NULL
GROUP BY teams.name ORDER BY hours DESC
"""


def validate(row):
    """Return a cleaned row, or raise ValueError."""
    ticket_id = int(row["id"])
    team, category = row["team"].strip(), row["category"].strip().lower()
    if not team or not category:
        raise ValueError("team and category are required")
    opened = datetime.strptime(row["opened"], FORMAT)
    closed = datetime.strptime(row["closed"], FORMAT) if row["closed"] else None
    if closed and closed < opened:
        raise ValueError("closed is before opened")
    return ticket_id, team, category, row["opened"], row["closed"] or None


def load(connection, rows):
    """Insert valid rows. Return a list of (line number, error)."""
    errors = []
    for number, row in enumerate(rows, start=2):
        try:
            ticket_id, team, category, opened, closed = validate(row)
            with connection:
                connection.execute(
                    "INSERT OR IGNORE INTO teams(name) VALUES (?)", (team,))
                connection.execute(
                    "INSERT INTO tickets SELECT ?, id, ?, ?, ? FROM teams "
                    "WHERE name = ?",
                    (ticket_id, category, opened, closed, team))
        except (ValueError, KeyError, sqlite3.IntegrityError) as error:
            errors.append((number, str(error)))
    return errors


def create_database(path=":memory:"):
    connection = sqlite3.connect(path)
    connection.executescript(SCHEMA.read_text())
    return connection


def main():
    connection = create_database()
    with open(sys.argv[1], newline="", encoding="utf-8") as handle:
        for number, error in load(connection, csv.DictReader(handle)):
            print(f"Skipped line {number}: {error}")
    print("Recurring issues:", connection.execute(RECURRING).fetchall())
    print("Average hours to close:", connection.execute(RESOLUTION).fetchall())


if __name__ == "__main__":
    main()
