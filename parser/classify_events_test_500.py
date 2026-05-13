import re
import json
from pathlib import Path
from rich import print

RAW_DIR = Path("M:/aq2-archive/outputs_test_500")
PROCESSED_DIR = Path("M:/aq2-archive/processed_test_500")

PROCESSED_DIR.mkdir(exist_ok=True)

string_files = list(RAW_DIR.glob("*_strings.txt"))

print(f"[cyan]Found {len(string_files)} extracted files[/cyan]")

# ---------------------------------------------------
# WEAPON PHRASE MAPS
# ---------------------------------------------------

weapon_patterns = {

    "Pistol": [
        "has a hole in his head from",
        "loses a vital chest organ thanks to",
        "loses his lunch to",
        "legless because of"
    ],

    "Akimbo": [
        "trepanned by",
        "John Woo'd by",
        "new kidneys thanks to",
        "akimbo Mark 23"
    ],

    "Throwing Knife": [
        "flying knife",
        "ribs don't help against",
        "own stomach thanks to",
        "cut off thanks to"
    ],

    "Slashing Knife": [
        "throat slit by",
        "compliments of",
        "was gutted by",
        "stabbed repeatedly"
    ],

    "MP5": [
        "brains are on the wall thanks to",
        "feels some chest pain via",
        "needs some Pepto Bismol after",
        "legs blown off thanks to"
    ],

    "M4": [
        "had a makeover by",
        "feels some heart burn thanks to",
        "has an upset stomach thanks to",
        "is now shorter thanks to"
    ],

    "Sniper": [
        "scope thanks to",
        "caught a sniper bullet between the eyes from",
        "was picked off by",
        "was sniped in the stomach by",
        "was shot in the legs by"
    ],

    "Handcannon": [
        "is full of buckshot from",
        "ate",
        "metal detector anymore thanks to",
        "underestimated"
    ],

    "M3": [
        "accepts",
        "'s m3"
    ],

    "Grenade": [
        "handgrenade"
    ],

    "Kick": [
        "ass kicked by",
        "Bruce Lee put on him by",
        "couldn't remove",
        "feels"
    ],

    "Punch": [
        "iron fist",
        "free facelift",
        "knocked out"
    ],

    "Forced Fall": [
        "taught how to fly"
    ]
}

# ---------------------------------------------------
# OTHER EVENT PATTERNS
# ---------------------------------------------------

patterns = {

    "player_registration": [
        r"^(.+?)\\male\/"
    ],

    "team_join": [
        r"^(.+?) joined (Red|Blue)\."
    ],

    "round_start": [
        r"^The round will begin"
    ],

    "round_end": [
        r"^(Red|Blue) won!"
    ],

    "map": [
        r"^maps\/(.+?)\.bsp"
    ],

    "chat": [
        r"^([^()\[][^:]+): (.+)"
    ],

    "team_chat": [
        r"^\((.+?)\): (.+)"
    ]
}

# ---------------------------------------------------
# KILL EXTRACTION
# ---------------------------------------------------

killer_regex = r"(?:by|from|thanks to|against|after|via)\s+(.+?)(?:'s|$)"

# ---------------------------------------------------
# PROCESS FILES
# ---------------------------------------------------

for file in string_files:

    print(f"[yellow]Processing[/yellow] {file.name}")

    events = []
    known_players = set()

    with open(file, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    # ---------------------------------------------------
    # FIRST PASS - COLLECT KNOWN PLAYERS
    # ---------------------------------------------------

    for line in lines:

        line = line.strip()

        registration_match = re.findall(
            r"^(.+?)\\male\/",
            line
        )

        if registration_match:

            player_name = registration_match[0].strip()

            known_players.add(player_name)

    for line in lines:

        line = line.strip()

        if not line:
            continue

        classified = False

        # ---------------------------------------------------
        # WEAPON KILL DETECTION
        # ---------------------------------------------------

        for weapon, phrases in weapon_patterns.items():

            for phrase in phrases:

                pattern = r"\b" + re.escape(phrase.lower()) + r"\b"

                if re.search(pattern, line.lower()):

                    if weapon not in ["Grenade", "Throwing Knife"]:

                        killer = "UNKNOWN"
                    # SPECIAL GRENADE PARSING
                    # SPECIAL THROWING KNIFE PARSING

                    elif weapon == "Throwing Knife":

                        knife_match = re.search(
                            r"(.+?) caught (.+?)'s flying knife",
                            line
                        )

                        if knife_match:

                            victim = knife_match.group(1).strip()
                            killer = knife_match.group(2).strip()

                        else:
                            killer = "UNKNOWN"

                    if weapon == "Grenade":

                        grenade_match = re.search(
                            r"(.+?) didn't see (.+?)'s handgrenade",
                            line
                        )

                        if grenade_match:

                            victim = grenade_match.group(1).strip()
                            killer = grenade_match.group(2).strip()

                        else:
                            killer = "UNKNOWN"

                    killer_keywords = [
                        "by",
                        "from",
                        "thanks to",
                        "against",
                        "after",
                        "via",
    			"because of",
			"ate",
			"to"
                    ]

                    lower_line = line.lower()

                    for keyword in killer_keywords:

                        marker = f"{keyword} "

                        keyword_index = lower_line.find(marker)

                        if keyword_index != -1:

                            killer_part = line[keyword_index + len(marker):]

                            if "'s" in killer_part:
                                killer = killer_part.split("'s")[0].strip()
                            else:
                                killer = killer_part.strip()

                            break
                    if weapon not in ["Grenade", "Throwing Knife"]:

                        victim = None

                        for phrase in phrases:

                            phrase_index = line.lower().find(phrase.lower())

                            if phrase_index != -1:

                                victim = line[:phrase_index].strip()
                                trailing_words = [
                                    " is",
                                    " was",
                                    " has",
                                    " had",
                                    " feels",
                                    " needs"
                                ]

                                for trailing in trailing_words:

                                    if victim.endswith(trailing):

                                        victim = victim[:-len(trailing)].strip()

                                break

                        if not victim:
                            victim = "UNKNOWN"
                    events.append({
                        "type": "kill",
                        "weapon": weapon,
                        "killer": killer,
                        "victim": victim,
                        "raw": line
                    })

                    classified = True
                    break

            if classified:
                break

        if classified:
            continue

        # ---------------------------------------------------
        # OTHER EVENT TYPES
        # ---------------------------------------------------

        for event_type, regex_list in patterns.items():

            matched = False

            for regex in regex_list:

                match = re.findall(regex, line)

                if match:

                    matched = True

                    # PLAYER REGISTRATION

                    if event_type == "player_registration":

                        player = match[0]

                        events.append({
                            "type": event_type,
                            "player": player,
                            "raw": line
                        })

                    # TEAM JOIN

                    elif event_type == "team_join":

                        player, team = match[0]

                        events.append({
                            "type": event_type,
                            "player": player,
                            "team": team,
                            "raw": line
                        })

                    # ROUND END

                    elif event_type == "round_end":

                        winner = match[0]

                        events.append({
                            "type": event_type,
                            "winner": winner,
                            "raw": line
                        })

                    # MAP

                    elif event_type == "map":

                        mapname = match[0]

                        events.append({
                            "type": event_type,
                            "map": mapname,
                            "raw": line
                        })

                    # CHAT

                    elif event_type == "chat":

                        player, message = match[0]
                        if player.strip() not in known_players:
                            matched = True
                            classified = True
                            break
                        system_prefixes = [
                            "Game ending at",
                            "Time limit hit",
                            "Map changed",
                            "Server",
                            "Console",
			    "Current score is"
			    			
                        ]

                        if any(player.strip().startswith(prefix) for prefix in system_prefixes):
                            matched = True
                            classified = True
                            break

                        events.append({
                            "type": event_type,
                            "player": player.strip(),
                            "message": message.strip(),
                            "raw": line
                        })

                    # TEAM CHAT

                    elif event_type == "team_chat":

                        player, message = match[0]
                        if player.strip() not in known_players:
                            matched = True
                            classified = True
                            break

                        events.append({
                            "type": event_type,
                            "player": player.strip(),
                            "message": message.strip(),
                            "raw": line
                        })

                    # SIMPLE EVENTS

                    else:

                        events.append({
                            "type": event_type,
                            "raw": line
                        })

                    break

            if matched:
                break

    # ---------------------------------------------------
    # SAVE JSON
    # ---------------------------------------------------

    output_file = PROCESSED_DIR / f"{file.stem}.json"

    with open(output_file, "w", encoding="utf-8") as out:
        json.dump(events, out, indent=2)

    print(f"[green]{len(events)} events classified[/green]")

print("[bold green]DONE[/bold green]")