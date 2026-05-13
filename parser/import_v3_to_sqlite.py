import json
import sqlite3
from pathlib import Path
from rich import print

PROCESSED_DIR = Path("M:/aq2-archive/processed_v3")
DATABASE_PATH = "M:/aq2-archive/database/aq2_v3.db"

# ---------------------------------------------------
# CONNECT DATABASE
# ---------------------------------------------------

conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()

# ---------------------------------------------------
# CREATE TABLE
# ---------------------------------------------------

cursor.execute("""

CREATE TABLE IF NOT EXISTS events (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    demo TEXT,
    type TEXT,

    player TEXT,

    killer TEXT,
    victim TEXT,

    weapon TEXT,

    team TEXT,
    map TEXT,

    message TEXT,

    winner TEXT,

    raw TEXT
)

""")

conn.commit()

# ---------------------------------------------------
# LOAD JSON FILES
# ---------------------------------------------------

json_files = list(PROCESSED_DIR.glob("*.json"))

print(f"[cyan]Found {len(json_files)} JSON files[/cyan]")

total_events = 0

for json_file in json_files:

    print(f"[yellow]Importing[/yellow] {json_file.name}")

    with open(json_file, "r", encoding="utf-8") as f:
        events = json.load(f)

    for event in events:

        cursor.execute("""

        INSERT INTO events (

            demo,
            type,

            player,

            killer,
            victim,

            weapon,

            team,
            map,

            message,

            winner,

            raw

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            json_file.name,

            event.get("type"),

            event.get("player"),

            event.get("killer"),
            event.get("victim"),

            event.get("weapon"),

            event.get("team"),
            event.get("map"),

            event.get("message"),

            event.get("winner"),

            event.get("raw")

        ))

        total_events += 1

conn.commit()

# ---------------------------------------------------
# INDEXES
# ---------------------------------------------------

print("[cyan]Creating indexes...[/cyan]")

cursor.execute("CREATE INDEX IF NOT EXISTS idx_weapon ON events(weapon)")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_killer ON events(killer)")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_map ON events(map)")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_type ON events(type)")

conn.commit()

print(f"[bold green]Imported {total_events} events[/bold green]")

conn.close()

print("[bold green]DONE[/bold green]")