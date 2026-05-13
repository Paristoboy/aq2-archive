from player_cleanup import clean_player
import sqlite3
import json

DB_PATH = "M:/aq2-archive/database_test_500/aq2_test_500.db"
OUTPUT_PATH = "M:/aq2-archive/database_test_500/players.json"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

players = set()

# ---------------------------------------------------
# LOAD PLAYERS
# ---------------------------------------------------

cursor.execute("""
SELECT killer
FROM events
WHERE killer IS NOT NULL
AND killer != 'UNKNOWN'
""")

for row in cursor.fetchall():

    players.add(row[0])

cursor.execute("""
SELECT victim
FROM events
WHERE victim IS NOT NULL
AND victim != 'UNKNOWN'
""")

for row in cursor.fetchall():

    players.add(row[0])

# ---------------------------------------------------
# CLEANUP
# ---------------------------------------------------

cleaned = []


for player in players:

    cleaned_player = clean_player(player)

    if not cleaned_player:
        continue

    cleaned.append(cleaned_player)

# ---------------------------------------------------
# SAVE
# ---------------------------------------------------

cleaned = sorted(set(cleaned))

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:

    json.dump(cleaned, f, indent=2, ensure_ascii=False)

print(f"Saved {len(cleaned)} players")
print(f"Output: {OUTPUT_PATH}")