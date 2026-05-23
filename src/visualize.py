"""
visualize.py
Generates static charts from processed openFDA data for use in policy reports.
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

PROCESSED_DIR = Path(__file__).parents[1] / "data" / "processed"
FIGURES_DIR = Path(__file__).parents[1] / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", palette="Blues_d")
FIGSIZE = (10, 5)


def plot_adverse_events_over_time(df: pd.DataFrame):
    monthly = df.set_index("receive_date").resample("ME").size().reset_index(name="count")
    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.plot(monthly["receive_date"], monthly["count"], linewidth=2, color="#1f77b4")
    ax.fill_between(monthly["receive_date"], monthly["count"], alpha=0.15)
    ax.set_title("FDA Adverse Event Reports Over Time", fontsize=14, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Number of Reports")
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "adverse_events_trend.png", dpi=150)
    plt.close(fig)


def plot_top_reactions(df: pd.DataFrame, top_n: int = 15):
    reactions = (
        df["reactions"].dropna()
        .str.split("; ")
        .explode()
        .str.strip()
        .value_counts()
        .head(top_n)
    )
    fig, ax = plt.subplots(figsize=FIGSIZE)
    reactions[::-1].plot(kind="barh", ax=ax, color="#1f77b4")
    ax.set_title(f"Top {top_n} Reported Adverse Reactions", fontsize=14, fontweight="bold")
    ax.set_xlabel("Report Count")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "top_reactions.png", dpi=150)
    plt.close(fig)


def plot_recall_classifications(df: pd.DataFrame):
    counts = df["classification"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(counts, labels=counts.index, autopct="%1.1f%%", startangle=140)
    ax.set_title("Drug Recalls by FDA Classification", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "recall_classifications.png", dpi=150)
    plt.close(fig)


def run():
    events_path = PROCESSED_DIR / "drug_events.csv"
    enforcement_path = PROCESSED_DIR / "drug_enforcement.csv"

    if events_path.exists():
        df_events = pd.read_csv(events_path, parse_dates=["receive_date"])
        plot_adverse_events_over_time(df_events)
        plot_top_reactions(df_events)
        print("Saved adverse event charts to figures/")

    if enforcement_path.exists():
        df_enf = pd.read_csv(enforcement_path, parse_dates=["recall_initiation_date"])
        plot_recall_classifications(df_enf)
        print("Saved enforcement charts to figures/")


if __name__ == "__main__":
    run()
