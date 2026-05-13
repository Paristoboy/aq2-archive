import re
import json
from pathlib import Path
from rich import print

RAW_DIR = Path("M:/aq2-archive/outputs")
PROCESSED_DIR = Path("M:/aq2-archive/processed")

PROCESSED_DIR.mkdir(exist_ok=True)

string_files = list(RAW_DIR.glob("*_strings.txt"))

print(f"[cyan]Found {len(string_files)} extracted files[/cyan]")

# ---------------------------------------------------
# EVENT PATTERNS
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
    ],

    "kill": [

        r"^(.+?) was shot in the .+? by (.+)",
        r"^(.+?) had a makeover by (.+?)'s",
        r"^(.+?) is now shorter thanks to (.+?)'s",
        r"^(.+?) has an upset stomach thanks to (.+?)'s",
        r"^(.+?) feels some heart burn thanks to (.+?)'s",
        r"^(.+?) is full of buckshot from (.+?)'s",
        r"^(.+?) ate (.+?)'s sawed-off 12 gauge",
        r"^(.+?) caught (.+?)'s flying knife"
    ]
}

# ---------------------------------------------------
# PROCESS FILES
# ---------------------------------------------------

for file in string_files:

    print(f"[yellow]Processing[/yellow] {file.name}")

    events = []

    with open(file, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    for line in lines:

        line = line.strip()

        if not line:
            continue

        for event_type, regex_list in patterns.items():

            matched = False

            for regex in regex_list:

                match = re.findall(regex, line)

                if match:

                    matched = True

                    # ---------------------------------------------------
                    # PLAYER REGISTRATION
                    # ---------------------------------------------------

                    if event_type == "player_registration":

                        player = match[0]

                        events.append({
                            "type": event_type,
                            "player": player,
                            "raw": line
                        })

                    # ---------------------------------------------------
                    # TEAM JOIN
                    # ---------------------------------------------------

                    elif event_type == "team_join":

                        player, team = match[0]

                        events.append({
                            "type": event_type,
                            "player": player,
                            "team": team,
                            "raw": line
                        })

                    # ---------------------------------------------------
                    # ROUND END
                    # ---------------------------------------------------

                    elif event_type == "round_end":

                        winner = match[0]

                        events.append({
                            "type": event_type,
                            "winner": winner,
                            "raw": line
                        })

                    # ---------------------------------------------------
                    # MAP
                    # ---------------------------------------------------

                    elif event_type == "map":

                        mapname = match[0]

                        events.append({
                            "type": event_type,
                            "map": mapname,
                            "raw": line
                        })

                    # ---------------------------------------------------
                    # CHAT
                    # ---------------------------------------------------

                    elif event_type == "chat":

                        player, message = match[0]

                        events.append({
                            "type": event_type,
                            "player": player.strip(),
                            "message": message.strip(),
                            "raw": line
                        })

                    # ---------------------------------------------------
                    # TEAM CHAT
                    # ---------------------------------------------------

                    elif event_type == "team_chat":

                        player, message = match[0]

                        events.append({
                            "type": event_type,
                            "player": player.strip(),
                            "message": message.strip(),
                            "raw": line
                        })

                    # ---------------------------------------------------
                    # KILL EVENTS
                    # ---------------------------------------------------

                    elif event_type == "kill":

                        victim, killer = match[0]

                        events.append({
                            "type": event_type,
                            "killer": killer.strip(),
                            "victim": victim.strip(),
                            "raw": line
                        })

                    # ---------------------------------------------------
                    # SIMPLE EVENTS
                    # ---------------------------------------------------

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