import sqlite3
import re
from collections import defaultdict

from player_cleanup import clean_player

DB_PATH = "M:/aq2-archive/database_full/aq2_full.db"
OUTPUT_PATH = "M:/aq2-archive/database_full/player_timelines.txt"
CLEANING_OUTPUT_PATH = "M:/aq2-archive/database_full/players_cleaning.txt"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ---------------------------------------------------
# LOAD EVENTS
# ---------------------------------------------------

cursor.execute("""
SELECT demo_file, killer, victim
FROM events
WHERE type='kill'
""")

rows = cursor.fetchall()

# ---------------------------------------------------
# TRACK PLAYER DATES
# ---------------------------------------------------

player_dates = defaultdict(list)

for demo_file, killer, victim in rows:

    match = re.match(r'^(\d{4}-\d{2}-\d{2})', demo_file)

    if not match:
        continue

    date_str = match.group(1)

    # Killer

    cleaned_killer = clean_player(killer)

    if cleaned_killer:

        player_dates[cleaned_killer].append(date_str)

    # Victim

    cleaned_victim = clean_player(victim)

    if cleaned_victim:

        player_dates[cleaned_victim].append(date_str)

# ---------------------------------------------------
# BUILD OUTPUT
# ---------------------------------------------------

lines = []

for player, dates in player_dates.items():

    first_seen = min(dates)
    last_seen = max(dates)

    line = f"{player} ---- {first_seen} --> {last_seen}"

    lines.append(line)

# ---------------------------------------------------
# SORT
# ---------------------------------------------------

lines = sorted(lines, key=str.lower)

# ---------------------------------------------------
# SAVE
# ---------------------------------------------------

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:

    for line in lines:

        f.write(line + "\n")
# ---------------------------------------------------
# SAVE CLEANING FILE
# ---------------------------------------------------

cleaning_lines = sorted(player_dates.keys(), key=str.lower)

with open(CLEANING_OUTPUT_PATH, "w", encoding="utf-8") as f:

    for line in cleaning_lines:

        f.write(line + "\n")

print(f"Saved {len(lines)} players")
print(f"Output: {OUTPUT_PATH}")