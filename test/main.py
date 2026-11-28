"""
Pulls Discord member counts from https://nk.ax/discord-members.json
and draws two graphs:

  1. Grouped bar chart: both servers + their difference for each day
     (uses the last reading of each day)
  2. Line chart: member count over time for both servers + difference

Colors: minecraftcape = soft red, fanclub = soft green, difference = soft purple
Footer: average growth of each server in members/day

Requires:  pip install matplotlib
"""

import json
from collections import defaultdict
from datetime import datetime
from urllib.request import Request, urlopen

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

URL = "https://nk.ax/discord-members.json"

COLORS = {
    "minecraftcape": "#F28B82",  # soft red
    "fanclub": "#81C995",        # soft green
    "difference": "#B39DDB",     # soft purple
}
LABELS = {
    "minecraftcape": "Minecraft Capes",
    "fanclub": "Fanclub",
    "difference": "Difference",
}
A, B = "minecraftcape", "fanclub"  # the two servers the difference is built from


def fetch_data():
    req = Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=15) as resp:
        return json.load(resp)


def group_by_server(data):
    """Return {invite: [(datetime, members), ...]} sorted by time."""
    series = defaultdict(list)
    for entry in data:
        ts = datetime.fromisoformat(entry["timestamp"])
        series[entry["invite"]].append((ts, entry["members"]))
    for points in series.values():
        points.sort()
    return series


def last_reading_per_day(points):
    """Return {date: members}, keeping the latest reading of each day."""
    daily = {}
    for ts, members in points:  # already sorted, so the last one wins
        daily[ts.date()] = members
    return daily


def difference_series(series):
    """abs(fanclub - minecraftcape) over time.

    The two servers may not be sampled at the exact same moment, so both are
    linearly interpolated onto the combined set of timestamps (only inside the
    range where both have data).
    """
    ta = np.array([p[0].timestamp() for p in series[A]])
    va = np.array([p[1] for p in series[A]], dtype=float)
    tb = np.array([p[0].timestamp() for p in series[B]])
    vb = np.array([p[1] for p in series[B]], dtype=float)

    start, end = max(ta[0], tb[0]), min(ta[-1], tb[-1])
    all_t = np.unique(np.concatenate([ta, tb]))
    all_t = all_t[(all_t >= start) & (all_t <= end)]

    diff = np.abs(np.interp(all_t, tb, vb) - np.interp(all_t, ta, va))
    return [(datetime.fromtimestamp(t), d) for t, d in zip(all_t, diff)]


def growth_per_day(points):
    """Average growth in members/day between first and last reading."""
    (t0, v0), (t1, v1) = points[0], points[-1]
    days = (t1 - t0).total_seconds() / 86400
    return (v1 - v0) / days if days > 0 else 0.0


def growth_text(series):
    parts = []
    for inv in (A, B):
        if inv in series:
            parts.append(f"{LABELS[inv]}: {growth_per_day(series[inv]):+.2f} members/day")
    return "Average growth  |  " + "   •   ".join(parts)


def add_footer(fig, series):
    fig.text(0.5, 0.015, growth_text(series), ha="center", va="bottom",
             fontsize=10, color="#444444")
    fig.tight_layout(rect=[0, 0.05, 1, 1])


def plot_daily_bars(series):
    daily = {inv: last_reading_per_day(pts) for inv, pts in series.items()}

    # daily difference (only for days where both servers have a reading)
    daily["difference"] = {
        d: abs(daily[B][d] - daily[A][d]) for d in daily[A] if d in daily[B]
    }

    days = sorted({d for per_day in daily.values() for d in per_day})
    names = [n for n in (A, B, "difference") if n in daily]

    x = np.arange(len(days))
    width = 0.8 / len(names)

    fig, ax = plt.subplots(figsize=(10, 6))
    for i, name in enumerate(names):
        values = [daily[name].get(d, np.nan) for d in days]
        offset = (i - (len(names) - 1) / 2) * width
        bars = ax.bar(
            x + offset,
            values,
            width,
            label=LABELS.get(name, name),
            color=COLORS.get(name),
        )
        ax.bar_label(bars, padding=3, fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels([d.strftime("%b %d") for d in days])
    ax.set_ylabel("Members")
    ax.set_title("Discord members per day")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    ax.margins(y=0.12)
    add_footer(fig, series)
    fig.savefig("members_daily_bar.png", dpi=150)


def plot_line(series):
    fig, ax = plt.subplots(figsize=(10, 6))

    lines = {inv: points for inv, points in series.items()}
    lines["difference"] = difference_series(series)

    for name in (A, B, "difference"):
        if name not in lines:
            continue
        points = lines[name]
        ax.plot(
            [p[0] for p in points],
            [p[1] for p in points],
            marker="o",
            linewidth=2.5,
            label=LABELS.get(name, name),
            color=COLORS.get(name),
        )

    ax.set_ylabel("Members")
    ax.set_title("Discord members over time")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d %H:%M"))
    fig.autofmt_xdate()
    ax.grid(alpha=0.3)
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    add_footer(fig, series)
    fig.savefig("members_line.png", dpi=150)


def main():
    data = fetch_data()
    series = group_by_server(data)
    plot_daily_bars(series)
    plot_line(series)
    print(growth_text(series))
    print("Saved members_daily_bar.png and members_line.png")
    plt.show()


if __name__ == "__main__":
    main()