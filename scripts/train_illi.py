#!/usr/bin/env python3
"""Build local trained index from illi_dataset_v1.json"""
import json
from pathlib import Path
from collections import defaultdict

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "memory" / "training" / "illi_dataset_v1.json"
OUT = BASE / "memory" / "training" / "trained_index.json"

def tokenize(s):
    s = (s or "").lower()
    for ch in "?,.!;:'\"()[]":
        s = s.replace(ch, " ")
    return [w for w in s.split() if len(w) > 1]

def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    # inverted index: token -> list of (kind, id, weight)
    inv = defaultdict(list)
    intents = data["intents"]
    faqs = data["faqs"]

    for i, intent in enumerate(intents):
        for ex in intent.get("examples") or []:
            for tok in tokenize(ex):
                inv[tok].append({"kind": "intent", "id": i, "w": 2.0})
        for tok in tokenize(intent.get("intent", "")):
            inv[tok].append({"kind": "intent", "id": i, "w": 1.5})

    for i, faq in enumerate(faqs):
        for tok in tokenize(faq.get("q", "")):
            inv[tok].append({"kind": "faq", "id": i, "w": 2.5})
        for tag in faq.get("tags") or []:
            inv[tag.lower()].append({"kind": "faq", "id": i, "w": 1.2})
        for tok in tokenize(faq.get("a", ""))[:40]:
            inv[tok].append({"kind": "faq", "id": i, "w": 0.3})

    index = {
        "version": 1,
        "intents": intents,
        "faqs": faqs,
        "inverted": {k: v for k, v in inv.items()},
        "stats": {"tokens": len(inv), "intents": len(intents), "faqs": len(faqs)}
    }
    OUT.write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    print(f"Trained index written: {OUT}")
    print(index["stats"])

if __name__ == "__main__":
    main()
