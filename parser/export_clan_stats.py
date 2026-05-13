import sqlite3
import json
import re
from collections import defaultdict

DB_PATH = "M:/aq2-archive/database_test_500/aq2_test_500.db"
OUTPUT_PATH = "M:/aq2-archive/database_test_500/clan_stats.json"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ---------------------------------------------------
# LOAD PLAYERS
# ---------------------------------------------------

players = set()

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
# CLAN PATTERNS
# ---------------------------------------------------

patterns = [
    r'^\\[([^\\]]+)\\]',
    r'^(>[^>]+>)',
    r'^([A-Za-z0-9_\\-]+:)',
]

# ---------------------------------------------------
# BUILD CLANS
# ---------------------------------------------------

clans = defaultdict(set)

for player in players:

    if not player:
        continue

    player = player.strip()

    if player.endswith("'s"):
        player = player[:-2]

    for pattern in patterns:

        match = re.search(pattern, player)

        if match:

            clan = match.group(1).strip()
            clan = clan.strip(':')

            if clan.upper() == "DEAD":
                continue

            clans[clan].add(player)

# ---------------------------------------------------
# CALCULATE STATS
# ---------------------------------------------------

output = []

for clan, members in clans.items():

    if len(members) < 2:
        continue

    total_kills = 0
    total_deaths = 0

    member_stats = []

    for member in members:

        cursor.execute("""
        SELECT COUNT(*)
        FROM events
        WHERE type='kill'
        AND killer=?
        """, (member,))

        kills = cursor.fetchone()[0]

        cursor.execute("""
        SELECT COUNT(*)
        FROM events
        WHERE type='kill'
        AND victim=?
        """, (member,))

        deaths = cursor.fetchone()[0]

        total_kills += kills
        total_deaths += deaths

        member_stats.append({
            "player": member,
            "kills": kills,
            "deaths": deaths
        })

    member_stats = sorted(
        member_stats,
        key=lambda x: x["kills"],
        reverse=True
    )

    output.append({
        "clan": clan,
        "member_count": len(members),
        "total_kills": total_kills,
        "total_deaths": total_deaths,
        "members": member_stats
    })

# ---------------------------------------------------
# SORT OUTPUT
# ---------------------------------------------------

output = sorted(
    output,
    key=lambda x: x["total_kills"],
    reverse=True
)

# ---------------------------------------------------
# SAVE
# ---------------------------------------------------

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:

    json.dump(output, f, indent=2, ensure_ascii=False)

print(f"Saved {len(output)} clans")
print(f"Output: {OUTPUT_PATH}")