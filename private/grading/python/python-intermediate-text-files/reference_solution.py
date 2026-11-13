from pathlib import Path
from tempfile import TemporaryDirectory
with TemporaryDirectory() as directory:
    path = Path(directory) / "players.txt"
    path.write_text(input(), encoding="utf-8")
    with path.open(encoding="utf-8") as source:
        print(source.read())

