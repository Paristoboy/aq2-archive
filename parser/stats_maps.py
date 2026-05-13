import sqlite3
from rich import print

DATABASE_PATH = "M:/aq2-archive/database/aq2.db"

conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()

query = """

SELECT
    map,
    COUNT(*) as total

FROM events

WHERE type = 'map'

GROUP BY map

ORDER BY total DESC

"""

cursor.execute(query)

results = cursor.fetchall()

print("\n[bold cyan]MOST PLAYED MAPS[/bold cyan]\n")

for mapname, total in results:

    print(f"[green]{mapname}[/green] -> {total}")

conn.close()