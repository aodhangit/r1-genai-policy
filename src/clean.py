"""Clean the raw R1 generative-AI policy dataset.

Input:  data/raw/r1_genai_policies_raw.csv  (hand-coded, Summer 2025)
Output: data/processed/r1_genai_policies_clean.csv

Run from the repo root:  python src/clean.py
"""
from pathlib import Path
import re

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "r1_genai_policies_raw.csv"
OUT = ROOT / "data" / "processed" / "r1_genai_policies_clean.csv"


def permissiveness_category(text) -> str:
    """Collapse ~20 hand-typed labels (with typos) into 5 categories."""
    if pd.isna(text):
        return "Unclear / not defined"
    t = str(text).lower()
    if "strict" in t or "limited" in t or "prohibit" in t and "plag" not in t:
        return "Restrictive by default"
    if "supportive" in t or "encourag" in t:
        return "Supportive / encouraged"
    if "cautious" in t:
        return "Cautious"
    if "cond" in t or "discretion" in t:  # catches "Condtional" typos
        return "Conditional (instructor decides)"
    return "Unclear / not defined"


def plagiarism_flag(text) -> bool:
    # raw data spells it "Plagiarism", "Plagariasm", and "Plagairism"
    return bool(re.search(r"plag", str(text), re.I))


def yes_no(text):
    if pd.isna(text):
        return pd.NA
    t = str(text).strip().lower()
    if t.startswith("yes"):
        return "Yes"
    if t.startswith("no") or t.startswith("not"):
        return "No / not explicit"
    return "Other"


def policy_year(value):
    """Dates were entered as dates, Excel serial numbers, and free text."""
    if pd.isna(value):
        return pd.NA
    s = str(value).strip()
    if re.fullmatch(r"\d{5}(\.0)?", s):  # Excel serial date, e.g. 45383
        return (pd.Timestamp("1899-12-30") + pd.Timedelta(days=int(float(s)))).year
    m = re.search(r"(20\d{2})", s)
    return int(m.group(1)) if m else pd.NA


TOOLS = {
    "mentions_chatgpt": r"chatgpt|openai|dall",
    "mentions_copilot": r"copilot",
    "mentions_gemini": r"gemini|bard",
    "mentions_claude": r"claude",
    "mentions_grammarly": r"grammarly",
}


def main():
    df = pd.read_csv(RAW)

    # Fix a data-entry error found by the name check: the UT Austin and UT Dallas policy
    # columns were swapped (confirmed by the policy URLs: utexas.edu vs utdallas.edu).
    policy_cols = list(df.columns[df.columns.get_loc("Institution Name"):])
    a = df.index[df["name"] == "The University of Texas at Austin"][0]
    b = df.index[df["name"] == "The University of Texas at Dallas"][0]
    if "utdallas" in str(df.at[a, "URL"]):
        df.loc[[a, b], policy_cols] = df.loc[[b, a], policy_cols].to_numpy()

    # UT Dallas (unitid 228787) is missing its Carnegie location/control fields in the raw sheet
    ut = df["unitid"] == 228787
    df.loc[ut, ["city", "state", "control"]] = df.loc[ut, ["city", "state", "control"]].fillna(
        {"city": "Richardson", "state": "TX", "control": "Public"})

    df["permissiveness_category"] = df["Permissiveness Level"].map(permissiveness_category)
    df["plagiarism_explicitly_prohibited"] = df["Permissiveness Level"].map(plagiarism_flag)
    df["faculty_discretion"] = df["Faculty Discretion Mentioned"].map(yes_no)
    df["has_genai_policy"] = df["GenAI Policy Presence (mentioned)"].map(
        lambda x: "Yes" if str(x).lower().startswith("yes") else "No / emerging / missing"
    )
    df["policy_year"] = df["Date of Policy"].map(policy_year).astype("Int64")

    tools = df["Explicit Tool Mention"].fillna("").str.lower()
    for col, pattern in TOOLS.items():
        df[col] = tools.str.contains(pattern, regex=True)

    # Quality check: the policy row should describe the same school as the Carnegie row
    def norm(s):
        s = re.sub(r"[^a-z ]", " ", str(s).lower()).replace("the ", " ")
        return " ".join(s.split())

    df["name_check_needed"] = [
        pd.notna(b) and norm(b) not in norm(a) and norm(a) not in norm(b)
        for a, b in zip(df["name"], df["Institution Name"])
    ]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Saved {len(df)} rows -> {OUT.relative_to(ROOT)}")
    print(f"Rows flagged for a name check: {int(df['name_check_needed'].sum())}")


if __name__ == "__main__":
    main()
