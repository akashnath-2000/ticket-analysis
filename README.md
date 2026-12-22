# Support Ticket Analysis Database

Loads tickets from CSV into SQLite, rejects bad rows, and reports recurring
issues and average hours to close per team.

Requires Python 3.8+. No extra packages.

    python tickets.py sample.csv
    python -m unittest

The sample data is made up. The database is held in memory and rebuilt on each run.
