"""Export only English fields from a local bilingual JSON dictionary."""

import argparse
from catalog import dump, load, rows

parser = argparse.ArgumentParser()
parser.add_argument("input", nargs="?", default="work/translation/en/game.en.json")
args = parser.parse_args()
source = load(args.input)
out = {}
for key, item in source.items():
    assert item["sha"] == rows[key]["sha"]
    clean = {field: item[field] for field in ("en", "sha", "short") if field in item}
    assert clean["en"] and all(value.isascii() for value in clean.values())
    out[key] = clean
target = "work/translation/en/game.en.json"
if out != load(target):
    dump(target, out)
print(len(out), "English entries checked")
