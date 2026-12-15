"""Fail-closed structural validation of the quarantined Qwen intake.
This validates records and reference syntax, not religious truth or approval.
"""
import copy
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
GATES = {"production_ready", "expert_approved", "source_relevance_verified",
         "license_verified", "semantic_dedup_complete"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def safe_hadith_url(value):
    if not isinstance(value, str) or re.search(r"[\s\\\x00-\x1f\x7f]", value):
        return False
    try:
        u = urlsplit(value)
        return (u.scheme == "https" and u.netloc == "sunnah.com"
                and bool(re.fullmatch(r"/[a-z]+:[0-9]+[a-z]?", u.path))
                and not u.query and not u.fragment)
    except ValueError:
        return False


def candidate_ayah(value, verse_counts):
    if value is None:
        return True  # Explicitly absent, never treated as a verified reference.
    if not isinstance(value, str):
        return False
    match = re.fullmatch(r"([1-9][0-9]{0,2}):([1-9][0-9]{0,2})(?:-([1-9][0-9]{0,2}))?", value)
    if not match:
        return False
    surah, start, end = match.groups()
    return int(surah) in verse_counts and int(start) <= int(end or start) <= verse_counts[int(surah)]


def validate(data, curriculum, surahs, starters):
    require(isinstance(surahs, list) and [s['number'] for s in surahs] == list(range(1, 115)), 'Surah inventory changed')
    require(all(type(s['verses']) is int and s['verses'] > 0 for s in surahs) and sum(s['verses'] for s in surahs) == 6236, 'Verse count inventory invalid')
    verse_counts = {s['number']: s['verses'] for s in surahs}
    require([s['day'] for s in starters] == list(range(1, 31)), 'Starter inventory changed')
    starter_titles = {s['day']: s['title'] for s in starters}
    areas = {a["id"]: set(a["topics"]) for a in curriculum["areas"]}
    topics, lessons = data["topics"], data["lessons"]
    counts = data["counts"]
    require(data["status"] == "draft_not_for_publication", "Intake is not quarantined")
    require(set(data["release_gate"]) == GATES and all(v is False for v in data["release_gate"].values()), "Missing or non-false release gate")
    require(counts["approved"] == 0, "Approval not permitted in this intake")
    require(counts["observed_topic_rows"] == len(topics) == 139, "Topic count mismatch")
    require(counts["lesson_candidates"] == len(lessons) == 24, "Lesson count mismatch")
    require(counts["areas"] == len(areas) == 44, "Area count mismatch")
    require([t["id"] for t in topics] == [f"QT-{n:03d}" for n in range(1, 140)], "Canonical intake IDs changed")
    require({t["area_id"] for t in topics} == set(areas), "Area coverage mismatch")
    require([l["day"] for l in lessons] == list(range(31, 55)), "Lesson day mismatch")
    for row in topics + lessons:
        require(row["status"] == "draft_not_for_publication" and row["review"] == "pending" and row["license"] == "pending", "Quarantine violation")
        require(nonempty(row["title"]), "Missing title")
        require(candidate_ayah(row["ayah_candidate"], verse_counts), "Invalid ayah reference syntax")
        require(isinstance(row["hadith_candidate_id"], str) and bool(re.fullmatch(r"H[0-9]{2}", row["hadith_candidate_id"])), "Invalid hadith candidate ID")
        require(safe_hadith_url(row["hadith_candidate_url"]), "Unsafe or invalid hadith candidate URL")
        require(isinstance(row["possible_overlap"], list), "Invalid overlap candidates")
    for row in topics:
        require(row["task"] == f'IG-{row["area_id"]:02d}', "Task/area mismatch")
        require(row["source_relevance"] == "unverified", "Reference relevance not yet approved")
        require(all(nonempty(x) for x in row["possible_overlap"]) and set(row["possible_overlap"]) <= areas[row["area_id"]], "Overlap outside existing area")
    for row in lessons:
        require(row["full_lesson"] is False and nonempty(row["editorial_summary"]), "Summary must not be counted as a complete lesson")
        require(all(isinstance(x, dict) and set(x) == {"day", "title"} and type(x["day"]) is int and 1 <= x["day"] <= 30 and starter_titles[x["day"]] == x["title"] for x in row["possible_overlap"]), "Invalid lesson overlap pointers")
    require({x["id"] for x in data["source_corrections"]} == {"H06", "H24"}, "Required correction records missing")
    for row in data["source_corrections"]:
        require(nonempty(row["issue"]) and len(row["urls"]) >= 2 and all(safe_hadith_url(x) for x in row["urls"]), "Invalid correction evidence")
    return sum(t["ayah_candidate"] is None for t in topics)


def regression(data, curriculum, surahs, starters):
    def rejection(change):
        bad = copy.deepcopy(data)
        change(bad)
        try:
            validate(bad, curriculum, surahs, starters)
        except ValueError:
            return
        raise RuntimeError("Invalid intake unexpectedly accepted")
    rejection(lambda x: x["release_gate"].pop("expert_approved"))
    rejection(lambda x: x["release_gate"].update(production_ready=0))
    rejection(lambda x: x["topics"][0].update(source_relevance="verified"))
    rejection(lambda x: x["topics"][0].update(hadith_candidate_url="https://sunnah.com@evil.example/bukhari:1"))
    rejection(lambda x: x["topics"][0].update(ayah_candidate="115:1"))
    rejection(lambda x: x["topics"][0].update(ayah_candidate="114:7"))
    rejection(lambda x: x["topics"][0].update(ayah_candidate="1:6-8"))
    rejection(lambda x: x["lessons"][0].update(possible_overlap=[{"day": 1, "title": "Wrong baseline title"}]))
    rejection(lambda x: x["topics"][0].update(possible_overlap=["Nonexistent topic"]))
    rejection(lambda x: x["lessons"][0].update(full_lesson=True))
    rejection(lambda x: x["counts"].update(approved=1))
    rejection(lambda x: x["topics"][1].update(id="QT-001"))
    rejection(lambda x: x["source_corrections"].pop())
    rejection(lambda x: x["lessons"][0].update(possible_overlap=[{"day": 31, "title": "Invalid baseline day"}]))
    rejection(lambda x: x["lessons"][0].update(possible_overlap=["Invalid lesson pointer"]))


if __name__ == "__main__":
    data = json.loads((ROOT / "portfolio/intake/qwen-v2-20261215.json").read_text(encoding="utf-8"))
    curriculum = json.loads((ROOT / "site/curriculum.json").read_text(encoding="utf-8"))
    surahs = json.loads((ROOT / 'site/kuran.json').read_text(encoding='utf-8'))
    starters = json.loads((ROOT / 'site/marifetullah.json').read_text(encoding='utf-8'))
    missing = validate(data, curriculum, surahs, starters)
    regression(data, curriculum, surahs, starters)
    print(f"Qwen intake: 139 topic candidates, 24 lesson summaries; {missing} topics without ayah candidate; quarantine intact; 15 negative regressions passed; surah-specific verse bounds and baseline day/title pointers checked. No scholarly approval.")
