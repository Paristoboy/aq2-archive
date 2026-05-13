import re
from pathlib import Path

# ---------------------------------------------------
# BAD FRAGMENTS
# ---------------------------------------------------

BAD_WORDS = [

    " got ",
    " had ",
    " needs ",
    " saw ",
    " won't ",
    " underestim",
    " surgery",
    " quickness",
    " its ",

    " thanks to ",
    " because of ",
    " between the eyes ",
    " in the legs ",
    " in the stomach ",
]

# ---------------------------------------------------
# BAD STARTS
# ---------------------------------------------------

BAD_STARTS = [

    "was picked off by",
    "was shot in the legs by",
    "was sniped in the stomach by",
    "was taught how to fly by",

    "has a hole in his head from",
    "had a makeover by",

    "is now shorter thanks to",
    "feels some heart burn thanks to",

    "saw the sniper bullet go through",
]

# ---------------------------------------------------
# FAKE CLANS
# ---------------------------------------------------

FAKE_CLANS = {

    "DEAD",
}

# ---------------------------------------------------
# LOAD REMOVED PLAYERS
# ---------------------------------------------------

REMOVE_PLAYERS = set()

remove_file = Path("M:/aq2-archive/database_full/remove_players.txt")

if remove_file.exists():

    with open(remove_file, "r", encoding="utf-8") as f:

        for line in f:

            line = line.strip()

            if line:

                REMOVE_PLAYERS.add(line)

# ---------------------------------------------------
# SPECIAL APOSTROPHE CLANS
# ---------------------------------------------------

APOSTROPHE_CLANS = {

    "Amb",
    "O",
}

# ---------------------------------------------------
# MANUAL PREFIX CLANS
# ---------------------------------------------------

MANUAL_PREFIX_CLANS = {

    "#viagra /": "#viagra",

    ".W. ": ".W.",

    "-SH- ": "-SH-",

    "mJw - ": "mJw",
    "mJw.gg": "mJw",

    "pA! ": "pA!",

    "[D] ": "[D]",

    "_": "_",
}

# ---------------------------------------------------
# MANUAL SUFFIX CLANS
# ---------------------------------------------------

MANUAL_SUFFIX_CLANS = {

    "=A=": "=A=",

    "XIIT!": "XIIT!",
}

# ---------------------------------------------------
# CLEAN PLAYER
# ---------------------------------------------------

def clean_player(player):

    if not player:
        return None

    player = player.strip()

    # Manual removals

    if player in REMOVE_PLAYERS:

        return None

    # Remove possessive endings

    if player.endswith("'s"):

        player = player[:-2]

    lower_player = player.lower()

    # Reject bad starts

    for start in BAD_STARTS:

        if lower_player.startswith(start.lower()):

            return None

    # Reject bad fragments

    for word in BAD_WORDS:

        if word in lower_player:

            return None

    return player

# ---------------------------------------------------
# REGEX CLAN PATTERNS
# ---------------------------------------------------

CLAN_PATTERNS = [

    r'^\[([^\]]+)\]',
    r'^(>[^>]+>)',
    r'^([A-Za-z0-9_\-]+:)',

    r'^<([^>]+)>',
]

# ---------------------------------------------------
# EXTRACT CLAN
# ---------------------------------------------------

def extract_clan(player):

    if not player:
        return None

    # ---------------------------------------------------
    # Manual prefix clans
    # ---------------------------------------------------

    for prefix, clan in MANUAL_PREFIX_CLANS.items():

        if player.startswith(prefix):

            return clan

    # ---------------------------------------------------
    # Manual suffix clans
    # ---------------------------------------------------

    for suffix, clan in MANUAL_SUFFIX_CLANS.items():

        if player.endswith(suffix):

            return clan

    # ---------------------------------------------------
    # Apostrophe clans
    # ---------------------------------------------------

    for clan in APOSTROPHE_CLANS:

        prefix = clan + "'"

        if player.startswith(prefix):

            return clan

    # ---------------------------------------------------
    # Regex clan extraction
    # ---------------------------------------------------

    for pattern in CLAN_PATTERNS:

        match = re.search(pattern, player)

        if match:

            clan = match.group(1).strip()

            clan = clan.strip(':')

            if clan.upper() in FAKE_CLANS:

                return None

            if len(clan) < 2:

                return None

            return clan

    return None