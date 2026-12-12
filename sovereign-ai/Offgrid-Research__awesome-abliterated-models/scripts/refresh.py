"""Refresh public metadata for entries already selected for the index."""

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "awesome-abliterated-models/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def refresh_models():
    path = DATA / "models.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    catalogue = get_json(data["source"])
    by_id = {m["id"]: m for m in catalogue["models"]}

    for entry in data["models"]:
        live = by_id.get(entry["id"])
        if not live:
            continue
        entry["inputPrice"] = live["inputPrice"]
        entry["outputPrice"] = live["outputPrice"]
        entry["context"] = live.get("context")
        entry["availability"] = live.get("availability", entry["availability"])

    data["asOf"] = catalogue.get("asOf", data.get("asOf"))
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print("models.json:", len(data["models"]), "entries")


def refresh_open_weights():
    path = DATA / "open-weights.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for build in data["builds"]:
        try:
            info = get_json(f"{data['source']}/{build['repoId']}")
        except Exception as exc:  # keep old numbers if one repo fails
            print("skip", build["repoId"], exc)
            continue
        build["downloads"] = info.get("downloads", build["downloads"])
        build["likes"] = info.get("likes", build["likes"])
        if info.get("gated"):
            build["access"] = info["gated"]
        elif "gated" in info:
            build.pop("access", None)
        card = info.get("cardData") or {}
        for key, value in {"baseModel": card.get("base_model"), "license": card.get("license"), "revision": info.get("sha")}.items():
            if value:
                build[key] = value
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print("open-weights.json:", len(data["builds"]), "builds")


if __name__ == "__main__":
    refresh_models()
    refresh_open_weights()
