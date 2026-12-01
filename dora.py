#!/usr/bin/env python3
"""dora.py: the four DORA metrics and the slowest stage, from delivery data.

Usage:  python3 dora.py [DATA_DIR] [all|first|second]      (defaults: data  all)

The reading of the files, the filtering and the printing are done for you.
Some metrics are done as examples. Your job: the lines marked TODO (Part 2 of the lab).
Run the script after each TODO:  python3 dora.py
"""
import csv
import datetime as dt
import os
import statistics as st
import sys

# ---------- Done for you: helpers ----------
FORMAT = "%Y-%m-%d %H:%M"


def hours(start, end):
    """Hours between two timestamps written like '2026-08-05 10:45'."""
    a = dt.datetime.strptime(start, FORMAT)
    b = dt.datetime.strptime(end, FORMAT)
    return (b - a).total_seconds() / 3600


def when(text):
    return dt.datetime.strptime(text, FORMAT)


# ---------- Done for you: arguments and the period ----------
data = sys.argv[1] if len(sys.argv) > 1 else "data"
part = sys.argv[2] if len(sys.argv) > 2 else "all"
if not os.path.isdir(data):
    print(f"error: data folder {data} not found", file=sys.stderr)
    sys.exit(2)

start = dt.datetime(2026, 8, 1)
middle = start + dt.timedelta(days=45)
end = start + dt.timedelta(days=90)
first, last = {"all": (start, end), "first": (start, middle), "second": (middle, end)}[part]
weeks = (last - first).days / 7


def read(name):
    with open(os.path.join(data, name)) as f:
        return list(csv.DictReader(f))  # a list of rows; each row is a dict: row["status"], row["deploy_time"]...


# ---------- Done for you: the rows of the period ----------
deployments = [d for d in read("deployments.csv") if first <= when(d["deploy_time"]) < last]
deployment_ids = {d["id"] for d in deployments}
incidents = [i for i in read("incidents.csv") if i["deployment_id"] in deployment_ids]
tickets = [t for t in read("tickets.csv") if first <= when(t["deployed"]) < last]

# ---------- Example: deployment frequency, and its level ----------
deployments_per_week = len(deployments) / weeks
if deployments_per_week >= 7:
    level_df = "elite"
elif deployments_per_week >= 1:
    level_df = "high"
elif deployments_per_week >= 0.25:
    level_df = "medium"
else:
    level_df = "low"

# ---------- Example: lead time, the median of (deploy_time - commit_time) in hours ----------
lead_time = st.median(hours(d["commit_time"], d["deploy_time"]) for d in deployments)

# ---------- TODO 1: change failure rate, in % ----------
# Failed deployments divided by all deployments, times 100. A deployment failed when d["status"] == "failed".
# Hint: sum(1 for d in deployments if d["status"] == "failed") counts them.
failure_rate = None

# ---------- TODO 2: time to restore, the median of (end - start) in hours over the incidents ----------
# Like lead time, with the incidents and their "start" and "end" columns. If there are no incidents, use 0.0.
time_to_restore = None

# ---------- TODO 3: the three other levels ----------
# Copy the if/elif block of level_df and change the variable and the limits, using the table in the lab.
# Careful: for lead time and restore time, SMALLER is better ("under 24" means  < 24).
level_lt = "TODO"
level_cfr = "TODO"
level_ttr = "TODO"

# ---------- Done for you: the overall level is the weakest of the four ----------
order = ["elite", "high", "medium", "low", "TODO"]
overall = max([level_df, level_lt, level_cfr, level_ttr], key=order.index)

# ---------- Stage times: the median hours of each stage over the tickets ----------
stage = {}
stage["dev"] = st.median(hours(t["work_started"], t["review_started"]) for t in tickets)  # example
# TODO 4: the same for "review" (review_started -> merged) and "deploy" (merged -> deployed)
stage["review"] = None
stage["deploy"] = None

# ---------- Done for you: print the 13 lines ----------
def show(value):
    return "TODO" if value is None else f"{value:.1f}"


print(f"deployments_per_week {deployments_per_week:.1f}")
print(f"lead_time_hours_median {lead_time:.1f}")
print(f"change_failure_rate_pct {show(failure_rate)}")
print(f"time_to_restore_hours_median {show(time_to_restore)}")
print(f"level_deployment_frequency {level_df}")
print(f"level_lead_time {level_lt}")
print(f"level_change_failure_rate {level_cfr}")
print(f"level_time_to_restore {level_ttr}")
print(f"overall_level {overall}")
for name in ("dev", "review", "deploy"):
    print(f"stage_median_hours_{name} {show(stage[name])}")
if None in stage.values():
    print("bottleneck TODO")
else:
    print(f"bottleneck {max(stage, key=stage.get)}")  # the stage with the largest median
