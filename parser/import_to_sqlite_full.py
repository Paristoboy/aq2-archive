from pathlib import Path
import sqlite3
import json
from rich import print

PROCESSED_DIR = Path("M:/aq2-archive/processed_full")
DATABASE_PATH = "M:/aq2-archive/database_full/aq2_full.db"

conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()

# ---------------------------------------------------
# CREATE TABLE
# ---------------------------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    demo_file TEXT,
    type TEXT,
    weapon TEXT,
    killer TEXT,
    victim TEXT,
    player TEXT,
    message TEXT,
    raw TEXT
)
""")

conn.commit()

json_files = list(PROCESSED_DIR.glob("*.json"))

print(f"[cyan]Found {len(json_files)} JSON files[/cyan]")

for json_file in json_files:

    print(f"[yellow]Importing[/yellow] {json_file.name}")

    with open(json_file, "r", encoding="utf-8") as f:

        events = json.load(f)

    for event in events:

        cursor.execute("""
        INSERT INTO events (
            demo_file,
            type,
            weapon,
            killer,
            victim,
            player,
            message,
            raw
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            json_file.name,
            event.get("type"),
            event.get("weapon"),
            event.get("killer"),
            event.get("victim"),
            event.get("player"),
            event.get("message"),
            event.get("raw")
        ))

conn.commit()

print("[bold green]DONE[/bold green]")

conn.close()