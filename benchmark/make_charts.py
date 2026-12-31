"""Build the final-report figures from benchmark/results CSV files.

ASCII-only source. Chart text uses English technical labels.
Run: python -X utf8 benchmark/make_charts.py
"""
import csv
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"
FIG_DIR = Path(__file__).resolve().parent.parent / "docs" / "final-report" / "figures"

THRESHOLD = 80
CONF_EDGES = list(range(50, 101, 5))
QUERY_CONF_COLUMN = "confidence"
FORMS_CONF_COLUMN = "pair_confidence"

COLOR_Q = "#0072B2"
COLOR_F = "#D55E00"
COLOR_Q_CORRECT = "#0072B2"
COLOR_Q_WRONG = "#CC79A7"
COLOR_FORMS = "#E69F00"
COLOR_GRID = "#D9D9D9"


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def group_by(rows, key):
    groups = {}
    for row in rows:
        groups.setdefault(row[key], []).append(row)
    return groups


def slot_stats(rows):
    total = len(rows)
    correct = sum(1 for r in rows if r["label"] == "correct")
    wrong = sum(1 for r in rows if r["label"] == "wrong")
    blank = sum(1 for r in rows if r["label"] == "blank")
    answered = correct + wrong
    return {
        "total": total,
        "correct": correct,
        "wrong": wrong,
        "blank": blank,
        "answered": answered,
        "accuracy": 100.0 * correct / total if total else float("nan"),
        "coverage": 100.0 * answered / total if total else float("nan"),
        "correct_answered": 100.0 * correct / answered if answered else None,
    }


def file_format(row):
    return row["file"].rsplit(".", 1)[-1].lower()


def group_stats(rows, key, value_fn=None):
    value_fn = value_fn or (lambda r: r[key])
    groups = {}
    for row in rows:
        groups.setdefault(value_fn(row), []).append(row)
    return {name: slot_stats(items) for name, items in groups.items()}


def conf_values(rows, column):
    return [float(r[column]) for r in rows if r.get(column, "").strip()]


def confidence_stats(rows, column, threshold=THRESHOLD):
    vals = conf_values(rows, column)
    if not vals:
        return {"n": 0, "mean": None, "median": None, "min": None, "max": None,
                "below": 0, "below_rate": None}
    below = sum(1 for v in vals if v < threshold)
    return {
        "n": len(vals),
        "mean": statistics.mean(vals),
        "median": statistics.median(vals),
        "min": min(vals),
        "max": max(vals),
        "below": below,
        "below_rate": 100.0 * below / len(vals),
    }


def bin_index(value, edges=CONF_EDGES):
    if value <= edges[0]:
        return 0
    if value >= edges[-1]:
        return len(edges) - 2
    for i in range(len(edges) - 1):
        if edges[i] <= value < edges[i + 1]:
            return i
    return len(edges) - 2


def confidence_hist(values, edges=CONF_EDGES):
    counts = [0] * (len(edges) - 1)
    for value in values:
        counts[bin_index(value, edges)] += 1
    return counts


def latency_stats(rows):
    vals = [float(r["latency_seconds"]) for r in rows if r["status"] == "ok"]
    if not vals:
        return {"n": 0, "mean": None, "median": None, "min": None, "max": None}
    return {
        "n": len(vals),
        "mean": statistics.mean(vals),
        "median": statistics.median(vals),
        "min": min(vals),
        "max": max(vals),
    }


def async_per_file(rows):
    return {r["file"]: float(r["latency_seconds"])
            for r in rows if r["route"] == "async" and r["status"] == "ok"}


def summary(q_slots, f_slots, q_time, f_time):
    """Return every aggregate the charts show, for stdout and tests."""
    q_overall = slot_stats(q_slots)
    f_overall = slot_stats(f_slots)
    q_by_type = group_stats(q_slots, "doc_type")
    f_by_type = group_stats(f_slots, "doc_type")
    doc_order = sorted(q_by_type, key=lambda k: (-q_by_type[k]["total"], k))
    formats = ("pdf", "jpg")
    pages = ("1", "2")
    routes = ("sync", "async")
    q_fmt = group_stats(q_slots, None, file_format)
    f_fmt = group_stats(f_slots, None, file_format)
    q_page = group_stats(q_slots, "gt_page")
    f_page = group_stats(f_slots, "gt_page")
    q_route = group_stats(q_slots, "route")
    f_route = group_stats(f_slots, "route")
    q_time_route = group_by(q_time, "route")
    f_time_route = group_by(f_time, "route")
    q_conf = {
        "correct": confidence_stats([r for r in q_slots if r["label"] == "correct"], QUERY_CONF_COLUMN),
        "wrong": confidence_stats([r for r in q_slots if r["label"] == "wrong"], QUERY_CONF_COLUMN),
        "forms": confidence_stats(f_slots, FORMS_CONF_COLUMN),
    }
    return {
        "overall": {"Queries": q_overall, "FORMS": f_overall},
        "doc_types": doc_order,
        "by_doc_type": {"Queries": q_by_type, "FORMS": f_by_type},
        "formats": formats,
        "by_format": {"Queries": q_fmt, "FORMS": f_fmt},
        "pages": pages,
        "by_page": {"Queries": q_page, "FORMS": f_page},
        "routes": routes,
        "by_route": {"Queries": q_route, "FORMS": f_route},
        "confidence": q_conf,
        "latency": {
            route: {"Queries": latency_stats(q_time_route.get(route, [])),
                    "FORMS": latency_stats(f_time_route.get(route, []))}
            for route in routes
        },
        "async_files": async_per_file(q_time),
        "async_files_forms": async_per_file(f_time),
    }


def _style(ax, ylim=None, ylabel=None, title=None):
    ax.grid(axis="y", color=COLOR_GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if ylim is not None:
        ax.set_ylim(*ylim)
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, fontsize=11)


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _source_note(fig, text):
    fig.text(0.01, 0.005, text, fontsize=7, color="#555555", ha="left", va="bottom")


def plot_overall(q_rows, f_rows, path):
    q = slot_stats(q_rows)
    f = slot_stats(f_rows)
    groups = [
        ("Accuracy", q["accuracy"], q["correct"], f["accuracy"], f["correct"]),
        ("Coverage", q["coverage"], q["answered"], f["coverage"], f["answered"]),
    ]
    x = np.arange(len(groups))
    width = 0.36
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    q_bars = ax.bar(x - width / 2, [g[1] for g in groups], width, color=COLOR_Q, label="Queries")
    f_bars = ax.bar(x + width / 2, [g[3] for g in groups], width, color=COLOR_F, label="FORMS")
    total = q["total"]
    for bars, idx in ((q_bars, 2), (f_bars, 4)):
        for bar, group in zip(bars, groups):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
                    "%d/%d\n%.1f%%" % (group[idx], total, group[idx - 1]),
                    ha="center", va="bottom", fontsize=8.5)
    ax.set_xticks(x, [g[0] + " (of %d scorable slots)" % total for g in groups])
    _style(ax, ylim=(0, 118), ylabel="Percent of scorable slots (%)",
           title="Overall accuracy and coverage, Queries vs FORMS")
    ax.legend(loc="center", bbox_to_anchor=(0.5, 0.55), frameon=False)
    _source_note(fig, "Source: benchmark/results/queries-slots.csv, forms-slots.csv")
    _save(fig, path)


def plot_doc_type(q_rows, f_rows, path):
    q_by = group_stats(q_rows, "doc_type")
    f_by = group_stats(f_rows, "doc_type")
    order = sorted(q_by, key=lambda k: (-q_by[k]["total"], k))
    y = np.arange(len(order))[::-1]
    height = 0.38
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    q_vals = [q_by[k]["accuracy"] for k in order]
    f_vals = [f_by[k]["accuracy"] for k in order]
    ax.barh(y - height / 2, q_vals, height, color=COLOR_Q, label="Queries")
    ax.barh(y + height / 2, f_vals, height, color=COLOR_F, label="FORMS")
    for yi, k in zip(y, order):
        qs, fs = q_by[k], f_by[k]
        ax.text(qs["accuracy"] + 1.0, yi - height / 2, "%.1f%% (%d/%d)" % (
            qs["accuracy"], qs["correct"], qs["total"]), va="center", fontsize=7.5)
        ax.text(fs["accuracy"] + 1.0, yi + height / 2, "%.1f%% (%d/%d)" % (
            fs["accuracy"], fs["correct"], fs["total"]), va="center", fontsize=7.5)
    ax.set_yticks(y, ["%s (n=%d)" % (k, q_by[k]["total"]) for k in order])
    ax.set_xlim(0, 128)
    ax.grid(axis="x", color=COLOR_GRID, linewidth=0.6)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("Accuracy (% of scorable slots in that type)")
    ax.set_title("Accuracy by document type, Queries vs FORMS", fontsize=11)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=2, frameon=False)
    _source_note(fig, "Source: benchmark/results/queries-slots.csv, forms-slots.csv")
    _save(fig, path)


def plot_confidence(q_rows, f_rows, path):
    q_correct = conf_values([r for r in q_rows if r["label"] == "correct"], QUERY_CONF_COLUMN)
    q_wrong = conf_values([r for r in q_rows if r["label"] == "wrong"], QUERY_CONF_COLUMN)
    f_pairs = conf_values(f_rows, FORMS_CONF_COLUMN)
    hist_qc = confidence_hist(q_correct)
    hist_qw = confidence_hist(q_wrong)
    hist_f = confidence_hist(f_pairs)
    centers = [edge + 2.5 for edge in CONF_EDGES[:-1]]
    labels = ["%d-%d" % (CONF_EDGES[i], CONF_EDGES[i + 1]) for i in range(len(CONF_EDGES) - 1)]
    x = np.arange(len(centers))
    width = 0.27
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    ax.bar(x - width, hist_qc, width, color=COLOR_Q_CORRECT,
           label="Queries correct (n=%d)" % len(q_correct))
    ax.bar(x, hist_qw, width, color=COLOR_Q_WRONG,
           label="Queries wrong (n=%d)" % len(q_wrong))
    ax.bar(x + width, hist_f, width, color=COLOR_FORMS,
           label="FORMS pairs (n=%d)" % len(f_pairs))
    ax.axvline(5.5, color="#333333", linestyle="--", linewidth=1.0)
    peak = max(max(hist_qc), max(hist_qw), max(hist_f)) or 1
    ax.set_ylim(0, peak * 1.38)
    ax.text(5.62, peak * 1.15, "Threshold 80",
            ha="left", va="center", fontsize=8.5, rotation=90,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    ax.set_xticks(x, labels)
    ax.set_xlabel("Textract confidence (%)")
    _style(ax, ylabel="Slots",
           title="Confidence distribution with threshold 80")
    for bars in ax.containers:
        for bar in bars:
            height = bar.get_height()
            if height and height < 30:
                ax.text(bar.get_x() + bar.get_width() / 2, height + 0.8, "%d" % height,
                        ha="center", va="bottom", fontsize=6.5)
    ax.text(0.01, 0.98,
            "Below threshold 80: Queries correct %d, Queries wrong %d, FORMS %d" % (
                sum(1 for v in q_correct if v < THRESHOLD),
                sum(1 for v in q_wrong if v < THRESHOLD),
                sum(1 for v in f_pairs if v < THRESHOLD)),
            transform=ax.transAxes, ha="left", va="top", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.92), frameon=False, fontsize=8)
    _source_note(fig, "Source: benchmark/results/queries-slots.csv, forms-slots.csv")
    _save(fig, path)


def plot_latency_route(q_time, f_time, path):
    q_by = group_by(q_time, "route")
    f_by = group_by(f_time, "route")
    routes = ["sync", "async"]
    x = np.arange(len(routes))
    width = 0.36
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for offset, stats, color, label in (
            (-width / 2, {r: latency_stats(q_by.get(r, [])) for r in routes}, COLOR_Q, "Queries"),
            (width / 2, {r: latency_stats(f_by.get(r, [])) for r in routes}, COLOR_F, "FORMS")):
        means = [stats[r]["mean"] for r in routes]
        yerr = [[stats[r]["mean"] - stats[r]["min"] for r in routes],
                [stats[r]["max"] - stats[r]["mean"] for r in routes]]
        bars = ax.bar(x + offset, means, width, color=color, label=label)
        ax.errorbar(x + offset, means, yerr=yerr, fmt="none", ecolor="#333333",
                    elinewidth=1.0, capsize=4)
        ax.scatter(x + offset, [stats[r]["median"] for r in routes], marker="D", s=26,
                   facecolor="white", edgecolor="#111111", zorder=5)
        for bar, route in zip(bars, routes):
            ax.text(bar.get_x() + bar.get_width() / 2, stats[route]["max"] + 0.35,
                    "%.2f" % stats[route]["mean"], ha="center", va="bottom", fontsize=8.5)
    ax.scatter([], [], marker="D", s=26, facecolor="white", edgecolor="#111111",
               label="Median; whiskers: min to max")
    n_q = {r: latency_stats(q_by.get(r, []))["n"] for r in routes}
    n_f = {r: latency_stats(f_by.get(r, []))["n"] for r in routes}
    ax.set_xticks(x, ["Sync (n=%d Queries / %d FORMS)" % (n_q["sync"], n_f["sync"]),
                      "Async (n=%d Queries / %d FORMS)" % (n_q["async"], n_f["async"])])
    _style(ax, ylim=(0, max(1.0, max(
        latency_stats(q_by.get(r, []))["max"] for r in routes)) * 1.15),
        ylabel="Seconds per file", title="Latency by route, Queries vs FORMS")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    _source_note(fig, "Source: benchmark/results/queries-timing.csv, forms-timing.csv")
    _save(fig, path)


def plot_async_per_file(q_time, f_time, path):
    qa = async_per_file(q_time)
    fa = async_per_file(f_time)
    files = sorted(set(qa) & set(fa), key=lambda name: (-qa[name], name))
    y = np.arange(len(files))[::-1]
    height = 0.38
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    ax.barh(y - height / 2, [qa[f] for f in files], height, color=COLOR_Q, label="Queries")
    ax.barh(y + height / 2, [fa[f] for f in files], height, color=COLOR_F, label="FORMS")
    for yi, name in zip(y, files):
        ax.text(qa[name] + 0.25, yi - height / 2, "%.2f" % qa[name], va="center", fontsize=7.5)
        ax.text(fa[name] + 0.25, yi + height / 2, "%.2f" % fa[name], va="center", fontsize=7.5)
    ax.set_yticks(y, files)
    ax.set_xlim(0, max(max(qa.values()), max(fa.values())) * 1.16)
    ax.grid(axis="x", color=COLOR_GRID, linewidth=0.6)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("Latency (seconds, end to end per file)")
    ax.set_title("Async latency per file, Queries vs FORMS", fontsize=11)
    ax.legend(loc="lower right", frameon=False)
    _source_note(fig, "Source: benchmark/results/queries-timing.csv, forms-timing.csv")
    _save(fig, path)


def plot_format_page(q_rows, f_rows, path):
    specs = [
        ("PDF", lambda r: file_format(r) == "pdf"),
        ("JPG", lambda r: file_format(r) == "jpg"),
        ("Page 1", lambda r: r["gt_page"] == "1"),
        ("Page 2", lambda r: r["gt_page"] == "2"),
    ]
    q_stats = [slot_stats([r for r in q_rows if pred(r)]) for _, pred in specs]
    f_stats = [slot_stats([r for r in f_rows if pred(r)]) for _, pred in specs]
    positions = [0, 1, 3, 4]
    width = 0.36
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for idx, (xpos, qs, fs) in enumerate(zip(positions, q_stats, f_stats)):
        ax.bar(xpos - width / 2, qs["accuracy"], width, color=COLOR_Q,
               label="Queries" if idx == 0 else None)
        ax.bar(xpos + width / 2, fs["accuracy"], width, color=COLOR_F,
               label="FORMS" if idx == 0 else None)
        ax.text(xpos - width / 2, qs["accuracy"] + 1.5,
                "%d/%d\n%.1f%%" % (qs["correct"], qs["total"], qs["accuracy"]),
                ha="center", va="bottom", fontsize=7.5)
        ax.text(xpos + width / 2, fs["accuracy"] + 1.5,
                "%d/%d\n%.1f%%" % (fs["correct"], fs["total"], fs["accuracy"]),
                ha="center", va="bottom", fontsize=7.5)
    ax.set_xticks(positions, ["%s\n(n=%d)" % (name, q_stats[i]["total"])
                              for i, (name, _) in enumerate(specs)])
    ax.axvline(2.0, color="#999999", linestyle=":", linewidth=0.8)
    ax.text(0.5, 112, "By format", ha="center", fontsize=9)
    ax.text(3.5, 112, "By ground-truth page", ha="center", fontsize=9)
    _style(ax, ylim=(0, 122), ylabel="Accuracy (% of scorable slots)",
           title="Accuracy by format and ground-truth page, Queries vs FORMS")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=8)
    _source_note(fig, "Source: benchmark/results/queries-slots.csv, forms-slots.csv")
    _save(fig, path)


def print_summary(data):
    def pct(stats, key):
        return "-" if stats[key] is None else "%.1f%%" % stats[key]

    def line(*cols):
        print("  ".join(str(c).ljust(width) for c, width in zip(cols, widths)))

    widths = (26, 6, 8, 6, 6, 9, 9, 9, 9)
    print("== Overall ==")
    line("feature", "slots", "correct", "wrong", "blank", "answered", "accuracy", "coverage", "corr/ans")
    for name in ("Queries", "FORMS"):
        s = data["overall"][name]
        line(name, s["total"], s["correct"], s["wrong"], s["blank"], s["answered"],
             pct(s, "accuracy"), pct(s, "coverage"), pct(s, "correct_answered"))
    print()
    print("== By document type ==")
    line("doc_type", "slots", "Q corr", "Q acc", "Q cov", "F corr", "F acc", "F cov", "")
    for key in data["doc_types"]:
        q = data["by_doc_type"]["Queries"][key]
        f = data["by_doc_type"]["FORMS"][key]
        line(key, q["total"], q["correct"], pct(q, "accuracy"), pct(q, "coverage"),
             f["correct"], pct(f, "accuracy"), pct(f, "coverage"), "")
    print()
    print("== By format ==")
    line("format", "slots", "Q corr", "Q acc", "Q cov", "F corr", "F acc", "F cov", "")
    for key in data["formats"]:
        q = data["by_format"]["Queries"][key]
        f = data["by_format"]["FORMS"][key]
        line(key.upper(), q["total"], q["correct"], pct(q, "accuracy"), pct(q, "coverage"),
             f["correct"], pct(f, "accuracy"), pct(f, "coverage"), "")
    print()
    print("== By ground-truth page ==")
    line("page", "slots", "Q corr", "Q acc", "Q cov", "F corr", "F acc", "F cov", "")
    for key in data["pages"]:
        q = data["by_page"]["Queries"][key]
        f = data["by_page"]["FORMS"][key]
        line(key, q["total"], q["correct"], pct(q, "accuracy"), pct(q, "coverage"),
             f["correct"], pct(f, "accuracy"), pct(f, "coverage"), "")
    print()
    print("== Confidence ==")
    line("series", "n", "mean", "median", "min", "max", "below80", "below%", "")
    for name in ("correct", "wrong", "forms"):
        c = data["confidence"][name]
        label = {"correct": "Queries correct", "wrong": "Queries wrong", "forms": "FORMS pairs"}[name]
        line(label, c["n"], "%.2f" % c["mean"], "%.2f" % c["median"],
             "%.2f" % c["min"], "%.2f" % c["max"], c["below"], pct(c, "below_rate"), "")
    print()
    print("== Latency by route ==")
    line("series", "n", "mean", "median", "min", "max", "", "", "")
    for route in data["routes"]:
        for name in ("Queries", "FORMS"):
            s = data["latency"][route][name]
            line("%s %s" % (name, route), s["n"], "%.2f" % s["mean"], "%.2f" % s["median"],
                 "%.2f" % s["min"], "%.2f" % s["max"], "", "", "")
    print()
    print("== Async latency per file (seconds) ==")
    line("file", "Queries", "FORMS", "delta", "", "", "", "", "")
    for name in sorted(set(data["async_files"]) & set(data["async_files_forms"])):
        q = data["async_files"][name]
        f = data["async_files_forms"][name]
        print("  ".join(str(c).ljust(w) for c, w in zip(
            (name, "%.2f" % q, "%.2f" % f, "%+.2f" % (f - q)), widths)))


def main():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                         "axes.titlesize": 11, "axes.labelsize": 9})
    q_slots = read_rows(RESULTS / "queries-slots.csv")
    f_slots = read_rows(RESULTS / "forms-slots.csv")
    q_time = read_rows(RESULTS / "queries-timing.csv")
    f_time = read_rows(RESULTS / "forms-timing.csv")
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plot_overall(q_slots, f_slots, FIG_DIR / "fig1-overall.png")
    plot_doc_type(q_slots, f_slots, FIG_DIR / "fig2-doc-type.png")
    plot_confidence(q_slots, f_slots, FIG_DIR / "fig3-confidence.png")
    plot_latency_route(q_time, f_time, FIG_DIR / "fig4-latency-route.png")
    plot_async_per_file(q_time, f_time, FIG_DIR / "fig5-async-per-file.png")
    plot_format_page(q_slots, f_slots, FIG_DIR / "fig6-format-page.png")
    data = summary(q_slots, f_slots, q_time, f_time)
    print_summary(data)
    for name in ("fig1-overall.png", "fig2-doc-type.png", "fig3-confidence.png",
                 "fig4-latency-route.png", "fig5-async-per-file.png", "fig6-format-page.png"):
        path = FIG_DIR / name
        print("wrote %s (%d bytes)" % (path, path.stat().st_size))


if __name__ == "__main__":
    main()
