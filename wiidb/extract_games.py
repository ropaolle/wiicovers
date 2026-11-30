import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
NAMES_FILE = BASE_DIR / "names.json"
XML_FILE = BASE_DIR / "wiitdb.xml"
OUTPUT_FILE = BASE_DIR / "test.xml"


def normalize_name(name):
    name = name.replace("-", " ").replace(":", " ")
    return re.sub(r"\s+", " ", name).strip().casefold()


def main():
    with NAMES_FILE.open(encoding="utf-8") as file:
        names = json.load(file)
    if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
        raise ValueError(f"{NAMES_FILE.name} must contain a JSON array of strings")

    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    tree = ET.parse(XML_FILE, parser=parser)
    root = tree.getroot()

    wanted_names = {normalize_name(Path(name).stem) for name in names}
    matched_names = set()
    matched_count = 0
    for game in root.findall("game"):
        game_name = game.get("name", "")
        normalized = normalize_name(game_name)
        if normalized in wanted_names:
            matched_names.add(normalized)
            matched_count += 1
        else:
            root.remove(game)

    if not matched_names:
        raise ValueError("No game names matched; test.xml was not created")

    metadata = root.find("WiiTDB")
    if metadata is not None:
        metadata.set("games", str(matched_count))

    ET.indent(tree, space="  ")
    tree.write(OUTPUT_FILE, encoding="utf-8", xml_declaration=True)

    missing = [
        name for name in names
        if normalize_name(Path(name).stem) not in matched_names
    ]
    print(f"Wrote {matched_count} matching game sections to {OUTPUT_FILE.name}")
    if missing:
        print(f"No XML game matched {len(missing)} name(s) from {NAMES_FILE.name}.", file=sys.stderr)
        for name in missing:
            print(f"  {name}", file=sys.stderr)


if __name__ == "__main__":
    main()
