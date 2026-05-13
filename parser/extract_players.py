import re
from pathlib import Path
from rich import print

OUTPUT_DIR = Path("M:/aq2-archive/outputs")
PLAYER_OUTPUT = OUTPUT_DIR / "all_players.txt"

player_names = set()

# Patterns to identify player names
patterns = [
    r"(.+?) was shot",
    r"(.+?) is now shorter thanks to",
    r"(.+?) plummets to his death",
    r"You hit (.+?) in the",
    r"\((.+?)\):",
]

string_files = list(OUTPUT_DIR.glob("*_strings.txt"))

print(f"[cyan]Scanning {len(string_files)} extracted files...[/cyan]")

for file in string_files:

    with open(file, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()

        for pattern in patterns:
            matches = re.findall(pattern, line)

            for match in matches:
                name = match.strip()

                # Cleanup
                name = name.replace("\x00", "")
                name = name.strip()

                # Ignore junk
                if len(name) < 2:
                    continue

                if len(name) > 30:
                    continue

                player_names.add(name)

sorted_players = sorted(player_names)

with open(PLAYER_OUTPUT, "w", encoding="utf-8") as out:
    for player in sorted_players:
        out.write(player + "\n")

print(f"[green]Found {len(sorted_players)} unique player names[/green]")
print(f"[yellow]Saved to:[/yellow] {PLAYER_OUTPUT}")