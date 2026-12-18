"""
Build every chart and GIF in docs/media/ from the data committed in this repo.

No network access and no hard-coded paths:

    python src/make_docs_media.py            # everything (a few minutes)
    python src/make_docs_media.py odds_race  # just the named ones
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "media"

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID, WASH = "#191919", "#666666", "#e4e4e4", "#f5f6f8"
SEQ = LinearSegmentedColormap.from_list("blue", ["#eef6ff", "#9dc8f7", "#338ced", "#0e3d7e"])

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11,
    "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": GRID,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
})

DEMO = "KXTRUMPMENTION-26APR01"      # 1 Apr 2026 Address to the Nation (most-traded event)
DEMO_NAME = "Address to the Nation, 1 April 2026"


# ---------------------------------------------------------------- data
def load():
    words = pd.read_csv(ROOT / "data" / "pre_speech_outcomes_clean.csv")
    for c in ("speech_start_utc", "speech_end_utc"):
        words[c] = pd.to_datetime(words[c], format="ISO8601", utc=True)
    trades = pd.read_csv(ROOT / "data" / "all_trades.csv.gz").drop_duplicates()
    trades["ts"] = pd.to_datetime(trades["created_time"], format="ISO8601", utc=True)
    keep = ["market_ticker", "speech_start_utc", "speech_end_utc", "outcome_yes"]
    joined = trades.merge(words[keep], on="market_ticker").sort_values("ts")
    joined["rel"] = (joined.ts - joined.speech_start_utc).dt.total_seconds() / 60
    return words, joined


def path_of(joined, phrase, grid):
    """Last traded YES price (cents) at each minute in grid, relative to speech start."""
    g = joined[(joined.event_ticker == DEMO) & (joined.phrase == phrase)]
    i = np.searchsorted(g.rel.values, grid, side="right") - 1
    return np.where(i >= 0, g.yes_price_dollars.values[np.maximum(i, 0)] * 100, np.nan)


def bucket(price):
    """10-cent bucket 0-9, via whole cents so 0.30 cannot fall into the 20s by float error."""
    return (price * 100).round().astype(int) // 10


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


def title(fig, head, sub, y=0.965):
    fig.text(0.045, y, head, fontsize=16, weight="bold", va="top")
    fig.text(0.045, y - 0.062, sub, fontsize=11, color=MUTED, va="top")


def save(fig, name):
    fig.savefig(OUT / name, dpi=140)
    plt.close(fig)
    print("wrote", name)


def animate(fig, step, frames, name, fps, hold=0):
    """Write a looping GIF; the last frame is repeated so the result can be read."""
    order = list(range(frames)) + [frames - 1] * hold
    FuncAnimation(fig, step, frames=order, blit=False).save(
        OUT / name, writer=PillowWriter(fps=fps), dpi=90)
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------- stills
def market_anatomy(words, joined):
    grid = np.arange(-150, 44, 0.25)
    y = path_of(joined, "NASA / Moon", grid)
    fig, ax = plt.subplots(figsize=(11, 5.8))
    fig.subplots_adjust(left=0.075, right=0.965, top=0.80, bottom=0.12)
    title(fig, "One contract, start to finish: will Trump say “NASA” or “Moon”?",
          f"YES price from real trades, {DEMO_NAME}. 58¢ means the market sees a 58% chance.")
    ax.axvspan(0, 44, color=WASH, zorder=0)
    ax.plot(grid, y, color=BLUE, lw=2)
    ax.axvline(0, color=MUTED, lw=1.5, ls=(0, (4, 3)))
    ax.set(xlim=(-150, 44), ylim=(0, 108), xlabel="minutes from inferred speech start",
           ylabel="YES price (cents)")
    pre = y[np.searchsorted(grid, 0)]
    ax.scatter([0], [pre], s=70, color=BLUE, edgecolor="white", lw=2, zorder=5)
    arrow = dict(arrowstyle="-", color=MUTED, lw=1)
    ax.annotate("1. Before the speech\nTraders bid on whether it will be said",
                (-110, y[np.searchsorted(grid, -110)]), (-140, 60), arrowprops=arrow)
    ax.annotate(f"2. Pre-speech price: {pre:.0f}¢\nThe number this project studies",
                (0, pre), (-70, 76), arrowprops=arrow)
    ax.annotate("3. Word said\nYES jumps to 99¢\nand pays $1", (5, 99), (9, 70), arrowprops=arrow)
    save(fig, "market_anatomy.png")


def calibration(words, joined):
    d = words.dropna(subset=["pre_speech_yes"])
    g = d.groupby(bucket(d.pre_speech_yes)).agg(n=("outcome_yes", "size"), k=("outcome_yes", "sum"),
                                        p=("pre_speech_yes", "mean"))
    lo, hi = wilson(g.k, g.n)
    rate = g.k / g.n
    fig, ax = plt.subplots(figsize=(8.6, 8))
    fig.subplots_adjust(left=0.10, right=0.96, top=0.85, bottom=0.085)
    title(fig, "Pre-speech prices are close to fair",
          f"{len(d):,} word contracts, {d.event_ticker.nunique()} Trump events, Mar–May 2026. "
          "Bars: 95% Wilson interval.", y=0.972)
    ax.plot([0, 100], [0, 100], color=MUTED, lw=1.5, ls=(0, (4, 3)))
    ax.annotate("fair price (45° line)", (61, 61), (70, 44), color=MUTED,
                arrowprops=dict(arrowstyle="-", color=MUTED))
    ax.vlines(g.p * 100, lo * 100, hi * 100, color=BLUE, lw=2, alpha=0.45)
    ax.plot(g.p * 100, rate * 100, color=BLUE, lw=2)
    ax.scatter(g.p * 100, rate * 100, s=75, color=BLUE, edgecolor="white", lw=2, zorder=5)
    ax.text(6, 88, "above the line:\nsaid more often than priced", color=MUTED)
    ax.text(64, 12, "below the line:\nsaid less often than priced", color=MUTED)
    ax.set(xlim=(0, 100), ylim=(-1, 101), xlabel="average YES price just before the speech (cents)",
           ylabel="how often the word was actually said (%)")
    save(fig, "calibration.png")


def liquidity(words, joined):
    d = words.dropna(subset=["pre_speech_yes"]).copy()
    d["err"] = (d.outcome_yes - d.pre_speech_yes) ** 2
    d["q"] = pd.qcut(d.n_trades_pre_speech, 4, labels=False)
    rng = np.random.default_rng(0)
    groups = [g[["q", "err"]].values for _, g in d.groupby("event_ticker")]
    boots = []
    for _ in range(2000):                       # resample whole speeches, not single words
        s = np.vstack([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        boots.append([s[s[:, 0] == k, 1].mean() for k in range(4)])
    lo, hi = np.percentile(boots, [2.5, 97.5], axis=0)
    m = d.groupby("q").err.mean()
    rngs = d.groupby("q").n_trades_pre_speech.agg(["min", "max"]).astype(int)
    fig, ax = plt.subplots(figsize=(9.6, 5.6))
    fig.subplots_adjust(left=0.09, right=0.965, top=0.79, bottom=0.16)
    title(fig, "Quiet markets were not worse priced in this sample",
          "Brier score (average squared pricing error, lower is better) by pre-speech trade count.\n"
          "Lines: 95% interval, resampling whole speeches.")
    ax.bar(range(4), m, width=0.34, color=BLUE)
    ax.vlines(range(4), lo, hi, color=INK, lw=1.5)
    for i in range(4):
        ax.text(i + 0.21, m[i], f"{m[i]:.3f}", va="center", weight="bold")
    names = ["Fewest trades", "Second", "Third", "Most trades"]
    ax.set_xticks(range(4), [f"{n}\n{a:,}–{b:,}" for n, (a, b) in zip(names, rngs.values)])
    ax.set(ylim=(0, 0.29), ylabel="Brier score")
    ax.grid(axis="x", visible=False)
    save(fig, "liquidity_vs_error.png")


def phrase_gap(words, joined):
    d = words.dropna(subset=["pre_speech_yes"])
    g = d.groupby("phrase").agg(n=("outcome_yes", "size"), p=("pre_speech_yes", "mean"),
                                y=("outcome_yes", "mean"))
    g = g.sort_values("n", ascending=False).head(16).sort_values("y")
    yy = np.arange(len(g))
    fig, ax = plt.subplots(figsize=(9.6, 7.6))
    fig.subplots_adjust(left=0.265, right=0.965, top=0.83, bottom=0.085)
    title(fig, "What the market expected vs what was said",
          "The 16 most-listed phrases. Small samples: read as a description, not a signal.", y=0.972)
    ax.hlines(yy, g.p * 100, g.y * 100, color="#c9c9c9", lw=2)
    ax.scatter(g.p * 100, yy, s=190, color=ORANGE, edgecolor="white", lw=1.5, zorder=4,
               label="average pre-speech price (¢)")
    ax.scatter(g.y * 100, yy, s=80, color=BLUE, edgecolor="white", lw=1.5, zorder=5,
               label="how often it was said (%)")
    ax.set_yticks(yy, [f"{p.split(' / ')[0]}  (n={n})" for p, n in zip(g.index, g.n)], color=INK)
    ax.set(xlim=(-2, 102), xlabel="cents / percent")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncol=2, frameon=False)
    save(fig, "phrase_price_vs_said.png")


def cooccurrence(words, joined):
    p = words.pivot_table(index="event_ticker", columns="phrase", values="outcome_yes", aggfunc="max")
    top = p.count().sort_values(ascending=False).index
    top = [c for c in top if p[c].sum() >= 8][:10]
    n = len(top)
    val, cnt = np.full((n, n), np.nan), np.zeros((n, n), int)
    for i, a in enumerate(top):
        for j, b in enumerate(top):
            if i == j:
                continue
            both = p[[a, b]].dropna()           # speeches where BOTH phrases were listed
            hit = both[both[a] == 1]
            cnt[i, j] = len(hit)
            if len(hit) >= 5:
                val[i, j] = hit[b].mean() * 100
    names = [t.split(" / ")[0] for t in top]
    fig, ax = plt.subplots(figsize=(9.8, 8.6))
    fig.subplots_adjust(left=0.15, right=0.98, top=0.80, bottom=0.03)
    title(fig, "When Trump says the row word, how often is the column word said too?",
          "Percent of speeches where both phrases were listed and the row word was said.\n"
          "Blank: fewer than 5 such speeches.", y=0.975)
    ax.imshow(val, cmap=SEQ, vmin=0, vmax=100, aspect="auto")
    for i in range(n):
        for j in range(n):
            if not np.isnan(val[i, j]):
                ax.text(j, i, f"{val[i, j]:.0f}", ha="center", va="center",
                        color="white" if val[i, j] > 55 else INK)
    ax.set_xticks(range(n), names, rotation=35, ha="left", color=INK)
    ax.set_yticks(range(n), names, color=INK)
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    ax.set_xticks(np.arange(-.5, n), minor=True)
    ax.set_yticks(np.arange(-.5, n), minor=True)
    ax.grid(False)
    ax.grid(which="minor", color="white", lw=2)
    ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    save(fig, "cooccurrence_heatmap.png")


def trade_timing(words, joined):
    edges = np.arange(-180, 125, 5)
    h, _ = np.histogram(joined.rel, edges)
    inside = joined.rel.between(-180, 120).mean()
    fig, ax = plt.subplots(figsize=(10.4, 5.2))
    fig.subplots_adjust(left=0.085, right=0.97, top=0.80, bottom=0.125)
    title(fig, "Trading peaks once the talking starts",
          f"Trades per 5 minutes, {joined.event_ticker.nunique()} events combined. "
          f"This window holds {inside:.0%} of their trades.")
    ax.bar(edges[:-1] + 2.5, h / 1000, width=4.2, color=BLUE)
    ax.axvline(0, color=MUTED, lw=1.5, ls=(0, (4, 3)))
    ax.set_ylim(0, h.max() / 1000 * 1.12)
    ax.text(-3, h.max() / 1000 * 1.05, "inferred speech start", color=MUTED, ha="right")
    ax.set(xlim=(-180, 120), xlabel="minutes from inferred speech start", ylabel="trades (thousands)")
    ax.grid(axis="x", visible=False)
    save(fig, "trade_timing.png")


# ---------------------------------------------------------------- GIFs
def odds_race(words, joined):
    """Six words from one speech on a shared clock."""
    phrases = ["NASA / Moon", "Stock Market", "Trump", "NATO", "Uranium", "Democrat"]
    out = words[words.event_ticker == DEMO].set_index("phrase").outcome_yes
    grid = np.arange(-30, 35, 0.5)
    Y = {p: path_of(joined, p, grid) for p in phrases}
    fig, axes = plt.subplots(2, 3, figsize=(10, 6.2), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.07, right=0.975, top=0.79, bottom=0.10, hspace=0.34, wspace=0.10)
    title(fig, "Six words, one speech: prices move during the talk",
          f"YES price in cents from real trades, {DEMO_NAME}")
    clock = fig.text(0.975, 0.965, "", ha="right", va="top", fontsize=15, weight="bold")
    art = []
    for ax, p in zip(axes.flat, phrases):
        ax.set(xlim=(-30, 37), ylim=(-4, 108))
        ax.axvline(0, color=MUTED, lw=1.2, ls=(0, (4, 3)))
        ax.set_title(p, loc="left", fontsize=12, weight="bold", color=INK)
        line, = ax.plot([], [], color=BLUE, lw=2)
        dot = ax.scatter([], [], s=55, color=BLUE, edgecolor="white", lw=1.5, zorder=5)
        now = ax.set_title("", loc="right", fontsize=12, color=INK)
        art.append((p, line, dot, now))
    fig.supxlabel("minutes from inferred speech start", fontsize=11, color=MUTED)

    def step(i):
        t = grid[i]
        clock.set_text(f"{abs(t):.0f} min " + ("to go" if t < 0 else "in"))
        for p, line, dot, now in art:
            line.set_data(grid[:i + 1], Y[p][:i + 1])
            dot.set_offsets([[t, Y[p][i]]])
            if i == len(grid) - 1:
                now.set_text("SAID → $1" if out[p] == 1 else "NOT SAID → $0")
                now.set_weight("bold")
            else:
                now.set_text(f"{Y[p][i]:.0f}¢")
                now.set_weight("normal")
    animate(fig, step, len(grid), "odds_race.gif", fps=12, hold=40)


def calibration_build(words, joined):
    """The calibration curve settling down as speeches are added."""
    d = words.dropna(subset=["pre_speech_yes"])
    order = d.groupby("event_ticker").speech_start_utc.first().sort_values().index
    fig, ax = plt.subplots(figsize=(7, 7.2))
    fig.subplots_adjust(left=0.115, right=0.96, top=0.83, bottom=0.09)
    title(fig, "Calibration needs many speeches",
          "Each dot is a 10¢ price bucket. Bigger dot, more words.", y=0.97)
    ax.plot([0, 100], [0, 100], color=MUTED, lw=1.5, ls=(0, (4, 3)))
    ax.text(55, 49, "fair price", rotation=45, color=MUTED, rotation_mode="anchor")
    ax.set(xlim=(0, 100), ylim=(-3, 103), xlabel="average pre-speech YES price (cents)",
           ylabel="how often the word was said (%)")
    line, = ax.plot([], [], color=BLUE, lw=1.5, alpha=0.5)
    dots = ax.scatter([], [], color=BLUE, edgecolor="white", lw=1.5, zorder=5)
    label = ax.text(3, 95, "", fontsize=13, weight="bold")

    def step(i):
        s = d[d.event_ticker.isin(order[:i + 1])]
        g = s.groupby(bucket(s.pre_speech_yes)).agg(p=("pre_speech_yes", "mean"), y=("outcome_yes", "mean"),
                             n=("outcome_yes", "size"))
        xy = np.c_[g.p, g.y] * 100
        line.set_data(xy.T)
        dots.set_offsets(xy)
        dots.set_sizes(30 + g.n * 2.2)
        label.set_text(f"{i + 1} speech{'es' if i else ''}, {len(s):,} words")
    animate(fig, step, len(order), "calibration_build.gif", fps=4, hold=14)


def scraper_flow(words, joined):
    """The request chain in kalshi_mention_pull.py, one stage at a time."""
    stages = [
        ("1. Pick series", "GET /series",
         "Keep category “Mentions”, then filter\ntickers and titles by politician keywords.",
         "KXTRUMPMENTION"),
        ("2. List markets", "GET /markets?series_ticker=…&status=settled",
         "One market per word. Follow the cursor\nuntil there are no more pages.",
         "KXTRUMPMENTION-26APR01-NASA   result: yes"),
        ("3. Pull prices", "GET /series/{s}/markets/{m}/candlesticks",
         "One-minute bars for the last 24 hours.\nFour workers; back off on HTTP 429.",
         "[time, 0.58], [time, 0.61], … [time, 0.99]"),
        ("4. Save", "kalshi_mention_raw.json",
         "Store only the moments when\nthe price changed.",
         "{ticker, event, win, vol, seq}"),
        ("5. Analyse", "kalshi_mention_analyze.py",
         "Read each word’s price 10 minutes before\nthe speech and compare with the result.",
         "price 0.58   →   said: 1"),
    ]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    per = 12

    def step(f):
        k = min(f // per, len(stages) - 1)
        ax.clear()
        ax.set(xlim=(0, 100), ylim=(0, 56))
        ax.axis("off")
        ax.text(4.5, 52, "How the mention-market scraper works", fontsize=16, weight="bold", va="center")
        ax.text(4.5, 48, "src/kalshi_mention_pull.py, reading Kalshi’s public API (no key needed)",
                color=MUTED, va="center")
        ax.plot([12, 88], [38, 38], color=GRID, lw=4, solid_capstyle="round", zorder=1)
        done = min(k + min((f % per) / per * 1.6, 1) - 1, len(stages) - 1) if f else 0
        ax.plot([12, 12 + 19 * max(done, 0)], [38, 38], color=BLUE, lw=4, solid_capstyle="round", zorder=2)
        for i, (name, *_rest) in enumerate(stages):
            on = i <= k
            ax.scatter([12 + 19 * i], [38], s=420, color=BLUE if on else "#d9d9d9",
                       edgecolor="white", lw=3, zorder=3)
            ax.text(12 + 19 * i, 37.9, str(i + 1), color="white" if on else INK, weight="bold",
                    ha="center", va="center", zorder=4)
            ax.text(12 + 19 * i, 32.2, name[3:], ha="center", va="center",
                    color=INK if i == k else MUTED, weight="bold" if i == k else "normal")
        name, call, why, sample = stages[k]
        ax.add_patch(FancyBboxPatch((6, 4), 88, 23, boxstyle="round,pad=0,rounding_size=1.4",
                                    fc=WASH, ec=GRID))
        ax.text(9, 23, call, family="Consolas", fontsize=12.5, weight="bold", va="center")
        ax.text(9, 16.4, why, va="center", linespacing=1.4)
        ax.text(9, 8.4, sample, family="Consolas", fontsize=11, color="#1757ac", va="center")
    animate(fig, step, per * len(stages), "scraper_flow.gif", fps=6, hold=8)


def anchor_problem(words, joined):
    """Replay of the scripts' old 'first winner to reach 90c' rule on one event."""
    grid = np.arange(-720, 34, 2.0)
    winners = words[(words.event_ticker == DEMO) & (words.outcome_yes == 1)].phrase
    Y = {p: path_of(joined, p, grid) for p in winners}
    show = {"Nuclear": ORANGE, "NASA / Moon": BLUE, "Trump": AQUA}
    fig, ax = plt.subplots(figsize=(10, 5.8))
    fig.subplots_adjust(left=0.075, right=0.965, top=0.80, bottom=0.12)
    title(fig, "Why the old 90¢ rule misjudged when a speech starts",
          f"{DEMO_NAME}. Three words that were later said, in hours from the speech.")
    ax.axhline(90, color=MUTED, lw=1.5, ls=(0, (4, 3)))
    ax.text(-11.9, 84, "90¢ trigger", color=MUTED)
    ax.axvline(0, color=MUTED, lw=1.5, ls=(0, (4, 3)))
    ax.set(xlim=(-12, 0.6), ylim=(0, 108), ylabel="YES price (cents)",
           xlabel="hours from the dataset’s speech start")
    lines = {p: ax.plot([], [], color=c, lw=2, label=p)[0] for p, c in show.items()}
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 0.02), ncol=3, frameon=False)
    a = ax.annotate("“Nuclear” is already above 90¢,\nso the old rule fired long before\nthe first word was spoken",
                    (-9, 94), (-9.2, 60), arrowprops=dict(arrowstyle="-", color=MUTED))
    b = ax.annotate("The new 99¢ rule fires here,\nat the dataset’s speech start", (0, 62), (-5.6, 60),
                    arrowprops=dict(arrowstyle="-", color=MUTED))
    frames = 70

    def step(i):
        n = int((i + 1) / frames * len(grid))
        for p, ln in lines.items():
            ln.set_data(grid[:n] / 60, Y[p][:n])
        a.set_visible(i > 20)
        b.set_visible(i >= frames - 2)
    animate(fig, step, frames, "anchor_problem.gif", fps=12, hold=45)


ALL = [market_anatomy, calibration, liquidity, phrase_gap, cooccurrence, trade_timing,
       odds_race, calibration_build, scraper_flow, anchor_problem]

if __name__ == "__main__":
    wanted = set(sys.argv[1:])
    unknown = wanted - {f.__name__ for f in ALL}
    if unknown:
        sys.exit(f"unknown: {', '.join(sorted(unknown))}. choose from: {', '.join(f.__name__ for f in ALL)}")
    OUT.mkdir(parents=True, exist_ok=True)
    data = load()
    for build in ALL:
        if not wanted or build.__name__ in wanted:
            build(*data)
