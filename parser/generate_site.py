from pathlib import Path
from collections import defaultdict
import html

from player_cleanup import extract_clan
from player_cleanup import clean_player

# ------------------------------------------------------------
# PATHS
# ------------------------------------------------------------

BASE_DIR = Path(r"M:\aq2-archive")

DATABASE_DIR = BASE_DIR / "database_full"

INPUT_FILE = DATABASE_DIR / "player_timelines.txt"
OUTPUT_FILE = BASE_DIR / "index.html"

# ------------------------------------------------------------
# PARSE DATA
# ------------------------------------------------------------

clans = defaultdict(list)
all_players = []

with open(INPUT_FILE, "r", encoding="utf-8", errors="ignore") as f:

    for line in f:

        line = line.strip()

        if not line:
            continue

        if " ---- " not in line:
            continue

        try:

            player, dates = line.split(" ---- ", 1)

            first_seen, last_seen = dates.split(" --> ")

            player = player.strip()

            player = clean_player(player)

            if not player:
                continue

            # Remove fake DEAD clan entries completely

            if "[DEAD]" in player:
                continue

            first_seen = first_seen.strip()
            last_seen = last_seen.strip()

            all_players.append({
                "player": player,
                "first_seen": first_seen,
                "last_seen": last_seen,
            })

            clan = extract_clan(player)

            if not clan:
                continue

            clans[clan].append({

                "member": player,
                "first_seen": first_seen,
                "last_seen": last_seen,

            })

        except Exception:
            continue

# ------------------------------------------------------------
# FILTER SMALL CLANS
# ------------------------------------------------------------

filtered_clans = {}

for clan, members in clans.items():

    unique_members = set(
        m["member"]
        for m in members
    )

    if len(unique_members) >= 3:

        filtered_clans[clan] = members

# ------------------------------------------------------------
# SORT CLANS
# ------------------------------------------------------------

sorted_clans = sorted(

    filtered_clans.items(),

    key=lambda x: len(x[1]),

    reverse=True
)

# ------------------------------------------------------------
# SORT PLAYERS
# ------------------------------------------------------------

all_players = sorted(
    all_players,
    key=lambda x: x["player"].lower()
)

# ------------------------------------------------------------
# TOTAL COUNTS
# ------------------------------------------------------------

total_clans = len(sorted_clans)

total_players = len(all_players)

# ------------------------------------------------------------
# HTML
# ------------------------------------------------------------

html_parts = []

html_parts.append("""
<!DOCTYPE html>
<html>

<head>

<meta charset="utf-8">

<title>AQ2 Clan Archive</title>

<style>

body {
    background: #111;
    color: #ddd;
    font-family: Arial;
    margin: 40px;
}

h1 {
    color: #fff;
}

.topbar {
    display: flex;
    gap: 10px;
    margin-bottom: 25px;
}

.tab-button {
    background: #222;
    border: 1px solid #333;
    color: #ddd;
    padding: 10px 20px;
    cursor: pointer;
    border-radius: 6px;
    font-size: 16px;
}

.tab-button:hover {
    background: #2a2a2a;
}

.tab-button.active {
    background: #66ccff;
    color: #111;
    font-weight: bold;
}

.section {
    display: none;
}

.section.active {
    display: block;
}

.search-box {
    width: 100%;
    max-width: 500px;
    padding: 12px;
    margin-bottom: 20px;
    background: #1a1a1a;
    border: 1px solid #333;
    color: #ddd;
    border-radius: 6px;
    font-size: 16px;
}

.clan {
    border: 1px solid #333;
    padding: 15px;
    margin-bottom: 15px;
    background: #1a1a1a;
    border-radius: 8px;
}

.clan-header {
    display: flex;
    align-items: center;
    gap: 12px;
    cursor: pointer;
    user-select: none;
}

.clan-header:hover {
    color: #66ccff;
}

.toggle {
    color: #66ccff;
    font-weight: bold;
    font-size: 22px;
    width: 20px;
}

.members {
    display: none;
    margin-top: 15px;
}

.clan.open .members {
    display: block;
}

.member {
    margin-left: 20px;
    margin-bottom: 12px;
    color: #aaa;
    padding-bottom: 10px;
    border-bottom: 1px solid #222;
}

.player {
    border: 1px solid #333;
    background: #1a1a1a;
    padding: 12px;
    margin-bottom: 10px;
    border-radius: 6px;
}

.date {
    color: #66ccff;
}

.stats {
    margin-top: 8px;
    margin-left: 32px;
    color: #999;
}

.hidden {
    display: none;
}

.overview {
    display: flex;
    gap: 20px;
    margin-bottom: 25px;
    flex-wrap: wrap;
}

.overview-box {
    background: #1a1a1a;
    border: 1px solid #333;
    border-radius: 8px;
    padding: 15px 25px;
    min-width: 180px;
}

.overview-title {
    color: #999;
    font-size: 14px;
    margin-bottom: 6px;
}

.overview-value {
    color: #66ccff;
    font-size: 28px;
    font-weight: bold;
}

</style>

</head>

<body>

<h1>AQ2 Clan Archive</h1>

</body>
""")

html_parts.append(f"""
<div class="overview">

<div class="overview-box">
    <div class="overview-title">Total Clans</div>
    <div class="overview-value">{total_clans}</div>
</div>

<div class="overview-box">
    <div class="overview-title">Total Players</div>
    <div class="overview-value">{total_players}</div>
</div>

</div>
""")

html_parts.append("""

<div class="topbar">

<button class="tab-button active" onclick="showSection('clans', this)">
Clans
</button>

<button class="tab-button" onclick="showSection('players', this)">
Players
</button>

</div>

<div id="clans" class="section active">

<input
    type="text"
    class="search-box"
    placeholder="Search clans or members..."
    onkeyup="searchClans(this.value)"
>
""")

# ------------------------------------------------------------
# BUILD CLANS
# ------------------------------------------------------------

for clan, members in sorted_clans:

    unique_members = sorted(set(
        m["member"]
        for m in members
    ))

    first_seen = min(
        m["first_seen"]
        for m in members
    )

    last_seen = max(
        m["last_seen"]
        for m in members
    )

    searchable = (
        clan + " " + " ".join(unique_members)
    ).lower()

    html_parts.append(f"""
<div class="clan" data-search="{html.escape(searchable)}">

<div class="clan-header" onclick="toggleClan(this)">
    <span class="toggle">+</span>
    <h2>{html.escape(clan)}</h2>
</div>

<div class="stats">

Members: {len(unique_members)}

<br>

First Seen:
<span class="date">{html.escape(first_seen)}</span>

<br>

Last Seen:
<span class="date">{html.escape(last_seen)}</span>

</div>

<div class="members">
""")

    sorted_members = sorted(

        members,

        key=lambda x: (
            x["first_seen"],
            x["member"].lower()
        )
    )

    for member in sorted_members:

        member_name = html.escape(member["member"])

        first = html.escape(member["first_seen"])

        last = html.escape(member["last_seen"])

        html_parts.append(f"""
<div class="member">

{member_name}

<br>

<span class="date">
{first} → {last}
</span>

</div>
""")

    html_parts.append("""
</div>
</div>
""")

html_parts.append("""
</div>
""")

# ------------------------------------------------------------
# PLAYERS SECTION
# ------------------------------------------------------------

html_parts.append("""
<div id="players" class="section">

<input
    type="text"
    class="search-box"
    placeholder="Search players..."
    onkeyup="searchPlayers(this.value)"
>
""")

for player in all_players:

    player_name = html.escape(player["player"])

    first = html.escape(player["first_seen"])
    last = html.escape(player["last_seen"])

    searchable = player["player"].lower()

    html_parts.append(f"""
<div class="player" data-search="{html.escape(searchable)}">

<b>{player_name}</b>

<br><br>

<span class="date">
{first} → {last}
</span>

</div>
""")

html_parts.append("""
</div>
""")

# ------------------------------------------------------------
# SCRIPT
# ------------------------------------------------------------

html_parts.append("""
<script>

function toggleClan(header) {

    const clan = header.parentElement;

    clan.classList.toggle("open");

    const toggle = header.querySelector(".toggle");

    toggle.textContent =
        clan.classList.contains("open")
        ? "-"
        : "+";
}

function showSection(sectionId, button) {

    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });

    document.getElementById(sectionId).classList.add('active');

    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });

    button.classList.add('active');
}

function searchClans(query) {

    query = query.toLowerCase();

    document.querySelectorAll('.clan').forEach(clan => {

        const text = clan.dataset.search;

        if (text.includes(query)) {
            clan.style.display = 'block';
        } else {
            clan.style.display = 'none';
        }
    });
}

function searchPlayers(query) {

    query = query.toLowerCase();

    document.querySelectorAll('.player').forEach(player => {

        const text = player.dataset.search;

        if (text.includes(query)) {
            player.style.display = 'block';
        } else {
            player.style.display = 'none';
        }
    });
}

</script>

</body>
</html>
""")

# ------------------------------------------------------------
# SAVE
# ------------------------------------------------------------

final_html = "".join(html_parts)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:

    f.write(final_html)

print(f"Generated site: {OUTPUT_FILE}")