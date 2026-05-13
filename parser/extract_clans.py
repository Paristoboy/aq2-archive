from pathlib import Path
import sqlite3
import re
from collections import defaultdict

DB_PATH = "M:/aq2-archive/database_test_500/aq2_test_500.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ---------------------------------------------------
# GET ALL PLAYER NAMES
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
# CLAN DETECTION PATTERNS
# ---------------------------------------------------

patterns = [

    # [TAG]Player
    r'^\[([^\]]+)\]',

    # >fs> player
    r'^(>[^>]+>)',

    # Clan:Player
    r'^([A-Za-z0-9_\-]+:)',
]

clans = defaultdict(set)

# ---------------------------------------------------
# EXTRACT CLANS
# ---------------------------------------------------

for player in players:
    # Normalize possessive forms

    if player.endswith("'s"):

        player = player[:-2]
    for pattern in patterns:

        match = re.search(pattern, player)

        if match:

            clan = match.group(1).strip()

            # Cleanup
            clan = clan.strip(':')
            if len(clan) >= 2:

                # Reject obvious obituary fragments

                bad_words = [
                    " got ",
                    " had ",
                    " needs ",
                    " saw ",
                    " won't ",
                    " underestim",
                    " surgery",
                    " quickness",
                    " its ",
                ]

                bad = False

                lower_player = player.lower()

                for word in bad_words:

                    if word in lower_player:

                        bad = True
                        break

                if not bad:

                    clans[clan].add(player)


# ---------------------------------------------------
# PRINT RESULTS
# ---------------------------------------------------

sorted_clans = sorted(
    clans.items(),
    key=lambda x: len(x[1]),
    reverse=True
)

for clan, members in sorted_clans:
    # Ignore one-player clans

    if len(members) < 2:

        continue

    print("=" * 60)
    print(f"CLAN: {clan}")
    print(f"MEMBERS: {len(members)}")
    print()

    for member in sorted(members):

        print(f"  {member}")

    print()