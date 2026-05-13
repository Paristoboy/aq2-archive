import sqlite3
from rich import print

DATABASE_PATH = "M:/aq2-archive/database/aq2_v3.db"

conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()

# ---------------------------------------------------
# QUERY
# ---------------------------------------------------

query = """

SELECT
    weapon,
    COUNT(*) as total

FROM events

WHERE type = 'kill'
AND weapon IS NOT NULL
AND killer LIKE '%Battery%'

GROUP BY weapon

ORDER BY total DESC

"""

cursor.execute(query)

results = cursor.fetchall()

# ---------------------------------------------------
# DISPLAY
# ---------------------------------------------------

print("\n[bold cyan]BATTERY KILLS BY WEAPON[/bold cyan]\n")

grand_total = 0

for weapon, total in results:

    print(f"[green]{weapon:<20}[/green] {total}")

    grand_total += total

print("\n[bold yellow]TOTAL BATTERY KILLS:[/bold yellow]", grand_total)

conn.close()