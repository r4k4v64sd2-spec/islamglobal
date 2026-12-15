"""Validate the quarantined Qwen intake; not a religious approval."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
data=json.loads((root/"portfolio/intake/qwen-v2-20261215.json").read_text(encoding="utf-8"))
curriculum=json.loads((root/"site/curriculum.json").read_text(encoding="utf-8"))
areas={a["id"] for a in curriculum["areas"]}
topics=data["topics"]
lessons=data["lessons"]
assert data["status"]=="draft_not_for_publication"
assert len(topics)==139==data["counts"]["observed_topic_rows"]
assert len({t["id"] for t in topics})==len(topics)
assert {t["area_id"] for t in topics}==areas
assert all(t["task"]==f'IG-{t["area_id"]:02d}' for t in topics)
assert [l["day"] for l in lessons]==list(range(31,55))
assert all(t["status"]=="draft_not_for_publication" and t["review"]=="pending" and t["license"]=="pending" for t in topics+lessons)
assert all(l["full_lesson"] is False for l in lessons)
assert not any(data["release_gate"].values())
assert data["counts"]["approved"]==0
assert all(t["hadith_candidate_url"].startswith("https://sunnah.com/") for t in topics+lessons)
print("Qwen intake: 139 topic candidates, 24 lesson summaries, 44 areas; quarantine intact.")
