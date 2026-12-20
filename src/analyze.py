"""Summarize the cleaned R1 GenAI policy dataset and save charts to figures/.

Run from the repo root (after clean.py):  python src/analyze.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "r1_genai_policies_clean.csv"
FIG = ROOT / "figures"

BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED = "#191919", "#666666"

plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 150,
})


def hbar(series: pd.Series, title: str, xlabel: str, fname: str, total: int, color=BLUE):
    series = series.sort_values()
    fig, ax = plt.subplots(figsize=(8, 0.55 * len(series) + 1.4))
    bars = ax.barh(series.index, series.values, color=color, height=0.6)
    for b, v in zip(bars, series.values):
        ax.text(b.get_width() + total * 0.01, b.get_y() + b.get_height() / 2,
                f"{v} ({v / total:.0%})", va="center", color=INK, fontsize=10)
    ax.set_title(title, loc="left", color=INK, fontsize=13, pad=12)
    ax.set_xlabel(xlabel)
    ax.set_xlim(0, series.max() * 1.25)
    ax.grid(axis="x", color="#e6e6e6")
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(FIG / fname)
    plt.close(fig)


def main():
    df = pd.read_csv(DATA)
    n = len(df)
    FIG.mkdir(exist_ok=True)

    # 1. How permissive are policies?
    hbar(df["permissiveness_category"].value_counts(),
         f"How R1 universities approach student GenAI use (n={n})",
         "Number of institutions", "permissiveness.png", n)

    # 2. Which tools do policies name?
    tools = {
        "ChatGPT / OpenAI": "mentions_chatgpt", "Gemini / Bard": "mentions_gemini",
        "Microsoft Copilot": "mentions_copilot", "Claude": "mentions_claude",
        "Grammarly": "mentions_grammarly",
    }
    tool_counts = pd.Series({k: int(df[v].sum()) for k, v in tools.items()})
    hbar(tool_counts, "AI tools named in R1 policy documents",
         "Number of institutions", "tools_named.png", n, color=ORANGE)

    # 3. When were policies issued?
    years = df["policy_year"].dropna().astype(int).value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.bar(years.index.astype(str), years.values, color=BLUE, width=0.6)
    for x, v in zip(years.index.astype(str), years.values):
        ax.text(x, v + 1, str(v), ha="center", color=INK, fontsize=10)
    ax.set_title("Year of the most recent GenAI policy document", loc="left", color=INK, fontsize=13)
    ax.set_ylabel("Institutions")
    ax.grid(axis="y", color="#e6e6e6")
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(FIG / "policy_year.png")
    plt.close(fig)

    # Text summary for the README
    pub = df[df["control"] == "Public"]
    priv = df[df["control"] == "Private not-for-profit"]
    print(f"Institutions: {n} (public {len(pub)}, private {len(priv)})")
    print(f"Have a GenAI policy/guidance: {(df.has_genai_policy == 'Yes').sum()}")
    print(f"Faculty discretion mentioned: {(df.faculty_discretion == 'Yes').sum()}")
    print(f"Plagiarism explicitly prohibited in summary: {df.plagiarism_explicitly_prohibited.sum()}")
    print("\nPermissiveness by control (%):")
    print((pd.crosstab(df["control"], df["permissiveness_category"], normalize="index") * 100).round(1).T)
    print("\nTools named (%):")
    print((tool_counts / n * 100).round(1))


if __name__ == "__main__":
    main()
