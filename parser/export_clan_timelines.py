import sqlite3
import json
import re
from collections import defaultdict

from player_cleanup import clean_player
from player_cleanup import extract_clan

DB_PATH = "M:/aq2-archive/database_full/aq2_full.db"
OUTPUT_PATH = "M:/aq2-archive/database_full/clan_timelines.json"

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

    # Extract YYYY-MM-DD from filename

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
# BUILD CLANS
# ---------------------------------------------------

clans = defaultdict(list)

for player, dates in player_dates.items():

    print(player)

    clan = extract_clan(player)

    if not clan:
        continue

    first_seen = min(dates)
    last_seen = max(dates)

    clans[clan].append({

        "player": player,
        "first_seen": first_seen,
        "last_seen": last_seen,
    })

# ---------------------------------------------------
# BUILD OUTPUT
# ---------------------------------------------------

output = []

for clan, members in clans.items():

    # Remove duplicate players

    unique_members = {}

    for member in members:

        unique_members[member["player"]] = member

    members = list(unique_members.values())

    # Ignore one-member clans

    if len(members) < 2:
        continue

    # Sort by first appearance

    members = sorted(
        members,
        key=lambda x: x["first_seen"]
    )

    # Clan activity span

    clan_first_seen = min(
        member["first_seen"]
        for member in members
    )

    clan_last_seen = max(
        member["last_seen"]
        for member in members
    )

    output.append({

        "clan": clan,

        "member_count": len(members),

        "first_seen": clan_first_seen,
        "last_seen": clan_last_seen,

        "members": members,
    })

# ---------------------------------------------------
# SORT OUTPUT
# ---------------------------------------------------

output = sorted(
    output,
    key=lambda x: x["member_count"],
    reverse=True
)

# ---------------------------------------------------
# SAVE JSON
# ---------------------------------------------------

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:

    json.dump(output, f, indent=2, ensure_ascii=False)

print(f"Saved {len(output)} clans")
print(f"Output: {OUTPUT_PATH}")