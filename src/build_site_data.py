"""Combine the 2025 dataset, 2026 recheck batches and locations into docs/data.json.

Run from the repo root (after clean.py and geocode.py):  python src/build_site_data.py
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data" / "processed"


def clean_text(v):
    if pd.isna(v):
        return ""
    return " ".join(str(v).split())


def stance_2026(rule):
    return {"prohibited": "Restrictive by default", "allowed": "Permissive by default",
            "instructor_decides": "Instructor decides", "not_stated": "Instructor decides"}.get(rule, "")


def main():
    d = pd.read_csv(P / "r1_genai_policies_clean.csv")
    loc = pd.read_csv(P / "locations.csv")[["unitid", "lat", "lon"]]
    d = d.merge(loc, on="unitid", how="left")

    batches = sorted((ROOT / "data" / "raw").glob("r1_genai_policies_2026_batch*.csv"))
    r26 = pd.concat([pd.read_csv(b, dtype=str) for b in batches]) if batches else pd.DataFrame(columns=["unitid"])
    r26["unitid"] = r26["unitid"].astype(int)
    r26 = r26.drop_duplicates("unitid", keep="last").set_index("unitid")

    approach_2025 = {"Conditional (instructor decides)": "Instructor decides", "Restrictive by default": "Restrictive",
                     "Cautious": "Restrictive", "Supportive / encouraged": "Supportive",
                     "Unclear / not defined": "Unclear"}
    schools = []
    for _, r in d.iterrows():
        s = {
            "id": int(r["unitid"]), "name": r["name"], "city": clean_text(r["city"]), "state": clean_text(r["state"]),
            "control": "Private" if str(r["control"]).startswith("Private") else "Public",
            "size": clean_text(r["Size"]), "lat": r["lat"], "lon": r["lon"],
            "y25": {
                "has_policy": r["has_genai_policy"] == "Yes",
                "approach": approach_2025.get(r["permissiveness_category"], "Unclear"),
                "permissiveness": clean_text(r["Permissiveness Level"]),
                "doc_type": clean_text(r["Type of Policy Document"]),
                "tools": clean_text(r["Explicit Tool Mention"]),
                "allowed": clean_text(r["Allowed Use Cases"]), "prohibited": clean_text(r["Prohibited Use Cases"]),
                "support": clean_text(r["Educational Support Mentioned"]),
                "enforcement": clean_text(r["Enforcement Details"]), "notes": clean_text(r["Notes"]),
                "year": None if pd.isna(r["policy_year"]) else int(r["policy_year"]),
                "url": clean_text(r["URL"]) if str(r["URL"]).startswith("http") else "",
                "chatgpt": bool(r["mentions_chatgpt"]), "gemini": bool(r["mentions_gemini"]),
                "copilot": bool(r["mentions_copilot"]), "claude": bool(r["mentions_claude"]),
                "faculty_discretion": r["faculty_discretion"] == "Yes",
            },
            "y26": None,
        }
        if s["id"] in r26.index:
            x = r26.loc[s["id"]].fillna("")
            s["y26"] = {
                "checked": x["checked_date"], "url": x["source_url"], "status": x["page_status"],
                "updated": x["updated_on_page"], "default_rule": x["default_rule"],
                "approach": stance_2026(x["default_rule"]), "disclosure": x["disclosure"],
                "detectors": x["detectors"],
                "campus_tools": [t for t in x["campus_tools"].split(";") if t],
                "tools": [t for t in x["tools_named"].split(";") if t],
                "privacy": x["privacy_warning"] == "True", "quote": x["quote"], "note": x["review_note"],
            }
        schools.append(s)

    n = len(schools)
    checked = [s for s in schools if s["y26"]]
    live = [s for s in checked if s["y26"]["status"] == "live"]
    summary = {
        "n": n,
        "has_policy": sum(s["y25"]["has_policy"] for s in schools),
        "instructor_decides": sum(s["y25"]["approach"] == "Instructor decides" for s in schools),
        "chatgpt": sum(s["y25"]["chatgpt"] for s in schools),
        "public": sum(s["control"] == "Public" for s in schools),
        "checked": len(checked), "live": len(live),
        "restrictive_default_26": sum(s["y26"]["default_rule"] == "prohibited" for s in live),
        "campus_tools_26": sum(bool(s["y26"]["campus_tools"]) for s in live),
        "disclosure_req_26": sum(s["y26"]["disclosure"] == "required" for s in live),
        "detectors_disc_26": sum(s["y26"]["detectors"] in ("discouraged", "not_used") for s in live),
        "privacy_26": sum(s["y26"]["privacy"] for s in live),
        "needs_source": len(checked) - len(live),
    }
    out = {"generated": pd.Timestamp.today().strftime("%Y-%m-%d"), "summary": summary, "schools": schools}
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "data.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
