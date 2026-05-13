import sqlite3
import json
from collections import defaultdict

from player_cleanup import clean_player
from player_cleanup import extract_clan

DB_PATH = "M:/aq2-archive/database_full/aq2_full.db"
OUTPUT_PATH = "M:/aq2-archive/database_full/clans.json"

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
# BUILD CLANS
# ---------------------------------------------------

clans = defaultdict(set)

for player in players:

    cleaned_player = clean_player(player)

    if not cleaned_player:
        continue

    clan = extract_clan(cleaned_player)

    if not clan:
        continue

    clans[clan].add(cleaned_player)

# ---------------------------------------------------
# BUILD OUTPUT
# ---------------------------------------------------

output = []

sorted_clans = sorted(
    clans.items(),
    key=lambda x: len(x[1]),
    reverse=True
)

for clan, members in sorted_clans:

    # Ignore one-member clans

    if len(members) < 2:
        continue

    output.append({
        "clan": clan,
        "member_count": len(members),
        "members": sorted(list(members))
    })

# ---------------------------------------------------
# SAVE JSON
# ---------------------------------------------------

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:

    json.dump(output, f, indent=2, ensure_ascii=False)

print(f"Saved {len(output)} clans")
print(f"Output: {OUTPUT_PATH}")