import re
from pathlib import Path
from rich import print

DEMOS_DIR = Path("M:/aq2-archive/demos")
OUTPUT_DIR = Path("M:/aq2-archive/outputs")

OUTPUT_DIR.mkdir(exist_ok=True)

print("[cyan]Scanning demo files...[/cyan]")

demo_files = list(DEMOS_DIR.glob("*.dm2"))

print(f"[green]Found {len(demo_files)} demo files[/green]")

for demo_file in demo_files:
    print(f"\n[yellow]Processing:[/yellow] {demo_file.name}")

    try:
        with open(demo_file, "rb") as f:
            data = f.read()

        # Extract printable ASCII strings
        strings = re.findall(rb"[ -~]{4,}", data)

        decoded_strings = []

        for s in strings:
            try:
                text = s.decode("utf-8", errors="ignore").strip()

                # Ignore very short junk
                if len(text) >= 4:
                    decoded_strings.append(text)

            except:
                pass

        # Remove duplicates while preserving order
        unique_strings = list(dict.fromkeys(decoded_strings))

        output_file = OUTPUT_DIR / f"{demo_file.stem}_strings.txt"

        with open(output_file, "w", encoding="utf-8") as out:
            for line in unique_strings:
                out.write(line + "\n")

        print(f"[green]Extracted {len(unique_strings)} strings[/green]")

    except Exception as e:
        print(f"[red]ERROR:[/red] {e}")

print("\n[bold green]DONE[/bold green]")