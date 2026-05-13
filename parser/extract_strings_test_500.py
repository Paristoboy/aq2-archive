from pathlib import Path
import subprocess
from rich import print

DEMOS_DIR = Path("M:/aq2-archive/demos_test_500")
OUTPUT_DIR = Path("M:/aq2-archive/outputs_test_500")
STRINGS_EXE = r"M:\aq2-archive\tools\strings64.exe"

OUTPUT_DIR.mkdir(exist_ok=True)

demo_files = list(DEMOS_DIR.glob("*.dm2"))

print(f"[cyan]Found {len(demo_files)} demos[/cyan]")

for demo in demo_files:

    output_file = OUTPUT_DIR / f"{demo.stem}_strings.txt"

    print(f"[yellow]Extracting[/yellow] {demo.name}")

    result = subprocess.run(
        [STRINGS_EXE, "-accepteula", str(demo)],
        capture_output=True,
        text=True,
        errors="ignore"
    )

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(result.stdout)

print("[bold green]DONE[/bold green]")