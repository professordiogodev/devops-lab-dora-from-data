<p align="center"><img src="assets/banner.svg" alt="DevOps Metrics: What Does Our Data Say?" width="100%"></p>

| | |
|-|-|
| **Time** | 60-75 min |
| **Cost** | free |
| **You need** | Python 3 |

> [!TIP]
> **Read this the day before:** [`before.pdf`](before.pdf) is one page with the problem, the steps, the key ideas and the traps of this lab. It takes five minutes.

## How this lab works

1. **Fork** this repository to your own GitHub account (button at the top right).
2. Clone **your fork** in your Ubuntu environment (WSL on Windows, your OrbStack machine on Mac).
3. Read the lab below (the same text is in [`LAB.md`](LAB.md)) and follow the mission. A word in angle brackets in a command, like `<handle>` or `<id>`, is a placeholder: replace it, brackets included, with your own value.
4. Answer the questions in [`SUBMISSION.md`](SUBMISSION.md). Where a question asks for output, paste it in a code block. No screenshots needed.
5. Commit and push. Open the **Actions** tab of your fork (click *I understand my workflows, go ahead and enable them* the first time). The **Lab check** shows what is still missing.
6. When the check is green, **submit the URL of your fork** in the course platform.

> [!NOTE]
> The check only looks at your answers and any files the lab asks you to commit. Your instructor reads your work and may ask you to explain any line.

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

**In short:** three people make three claims about how well the team delivers software. You check them against 90 days of real data, using the four DORA metrics and a look at where tickets wait the longest.

| You start with | You finish with |
|----------------|-----------------|
| three CSV files (deployments, incidents, tickets) and three opinions | a completed `dora.py` that computes the metrics, a verdict on each claim with numbers, one recommendation, and a green `verify.sh` |

## 🎬 The situation

<p align="center"><img src="assets/gifs/situation.gif?v=06d0d650" width="300" alt="Delivery metrics plotted over ninety days"></p>

At the quarterly review, the CTO says "we ship fast", the head of QA says "we break production every other release", and the team lead says "review is what slows us down". Nobody has evidence. You are the fact-checker: for each claim, say true, false or not enough data.

> [!IMPORTANT]
> **Your mission**
> - Compute the four DORA metrics from raw CSV files and place the team on the performance scale
> - Find the bottleneck stage of the flow from ticket timestamps
> - Compare the first and the second half of the period and explain what changed
> - Recommend one experiment, with the numbers behind it

**Time:** 60-75 min | **Cost:** free | **You need:** Python 3

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## Words you will meet

| Word | In plain words |
|------|----------------|
| **DORA** | a research programme that found four numbers that predict how well a software team delivers |
| **deployment frequency** | how often the team puts a change in production |
| **lead time** | how long a change takes from the commit to running in production |
| **change failure rate** | the share of deployments that cause a problem for users |
| **time to restore** | how long it takes to fix a problem once it has started |
| **median** | the middle value of a sorted list: half the values are smaller, half larger. Unlike the average, one extreme value does not move it |
| **bottleneck** | the stage where work waits the longest |
| **WIP** (work in progress) | how many things are started but not finished |

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## Part 0 - Set the scene

Fork this repository and clone your fork. The data is in `data/`:

| File | Columns |
|------|---------|
| `deployments.csv` | `id`, `service`, `commit_time`, `deploy_time`, `status` (`success` or `failed`) |
| `incidents.csv` | `id`, `deployment_id`, `start`, `end` (every failed deployment caused one) |
| `tickets.csv` | `id`, `created`, `work_started`, `review_started`, `merged`, `deployed` |

All timestamps look like `2026-08-01 09:30`. The data starts on **2026-08-01 at 00:00** and covers 90 days.

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## Part 1 - Recon: look before you calculate

<p align="center"><img src="assets/gifs/recon.gif?v=a7282d0e" width="300" alt="Animation: gut vs data"></p>

1. Open the three files. How many rows has each? (`wc -l`)
2. Pick one deployment. What was its `commit_time` and `deploy_time`? How long did the change wait? Does it have an incident?
3. Pick one ticket and trace it: `created`, `work_started`, `review_started`, `merged`, `deployed`. Where did it spend the most time?
4. What does `status=failed` mean for the customer? How does this connect to `incidents.csv`?

> [!NOTE]
> **Predict** Without any calculation, write down your gut feeling: how often does the team deploy, how long do changes wait, how many deployments fail, how fast does the team recover? Compare with the numbers later.

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## Part 2 - The four metrics

`dora.py` is already in the repository. Open it with `nano dora.py` (`Ctrl+O`, `Enter` saves, `Ctrl+X` closes) and read it from top to bottom. Reading the CSV files, choosing the period, the `hours()` helper and printing the 13 lines are done for you. Three metrics are done as **examples**: the deployment frequency with its level, the lead time, and the `dev` stage time.

**Your job is the four `TODO`s**: the change failure rate, the time to restore, the three other levels, and the two other stage times. Each one is a copy of an example with a small change, and the comment above it says which. Run it after each `TODO`:

```bash
python3 dora.py
```

Lines you have not done yet print `TODO`. When all four are done, the output for the whole period is **exactly these 13 lines**:

```text
deployments_per_week 11.6
lead_time_hours_median 31.9
change_failure_rate_pct 8.1
time_to_restore_hours_median 3.4
level_deployment_frequency elite
level_lead_time high
level_change_failure_rate high
level_time_to_restore high
overall_level high
stage_median_hours_dev 17.8
stage_median_hours_review 47.7
stage_median_hours_deploy 11.4
bottleneck review
```

(The values above are for the whole period of your data. Your script has to work for any data of the same shape.)

**Definitions** (use these exactly):

- **Deployment frequency:** number of deployments in the period divided by the number of weeks of the period (the period is 90 days = 90/7 weeks, **not** the span between the first and last deployment).
- **Lead time for changes:** the **median** of `deploy_time - commit_time` in hours, over the deployments in the period.
- **Change failure rate:** failed deployments divided by all deployments, as a percentage.
- **Time to restore:** the **median** of `end - start` in hours, over incidents linked to deployments in the period (0.0 if there are none).
- **Levels** (deployment frequency per week, lead time in hours, failure rate %, restore hours):

| Level | Frequency | Lead time | Failure rate | Restore |
|-------|-----------|-----------|--------------|---------|
| elite | 7 or more | under 24 | 5 or less | under 1 |
| high | 1 or more | under 168 | 10 or less | under 24 |
| medium | 0.25 or more | under 720 | 15 or less | under 168 |
| low | below | above | above | above |

- **Overall level:** the **lowest** of the four. The chain is only as strong as its weakest link.
- **Stage times** are medians over tickets deployed in the period: `dev` = `review_started - work_started`, `review` = `merged - review_started`, `deploy` = `deployed - merged`. The **bottleneck** is the stage with the largest median.

**Arguments** (done for you): `python3 dora.py [DATA_DIR] [all|first|second]`. The default is `data` and `all`.

- `first` = days 0-44 and `second` = days 45-89 counted from 2026-08-01. Filter deployments by `deploy_time` and tickets by `deployed`; each half is 45 days = 45/7 weeks.
- A missing folder: print an error to stderr and exit with a non-zero code (done for you).

> [!TIP]
> **Checkpoint** Print the numbers for the whole period and compare with your Part 1 gut feeling. Which one surprised you?

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## Part 3 - Reading the flow

Look at the three stage medians. Little's Law says: **cycle time = work in progress / throughput**. If tickets wait 48 hours in review and the team finishes about one ticket per day, how many tickets sit in review at any moment?

Count it from the data for one date: how many tickets are in `review` (between `review_started` and `merged`) on 2026-09-15 at noon? You can do it in a few lines of Python or a spreadsheet.

<details>
<summary>Show a starting point in Python</summary>

Save as `count_review.py` and run `python3 count_review.py`. A ticket is "in review" at moment `t` when `review_started <= t < merged`.

```python
import csv
from datetime import datetime

t = datetime(2026, 9, 15, 12, 0)          # the moment we look at
f = "%Y-%m-%d %H:%M"                      # how the timestamps are written in the files
n = 0
for row in csv.DictReader(open("data/tickets.csv")):
    start = datetime.strptime(row["review_started"], f)
    end = datetime.strptime(row["merged"], f)
    if start <= t < end:
        n += 1
print(n)
```

</details>

If that number is big, a **WIP limit** on the review column would force the team to finish reviews before starting new work.

> [!NOTE]
> **Think** Propose a WIP limit for review. What do you expect to happen to the review wait? What is the cost to developers who would otherwise start a new ticket?

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## Part 4 - Before and after

Something changed around day 45. Run:

```bash
python3 dora.py data first
python3 dora.py data second
```

For each of the four metrics, write whether it improved and by how much. What do you think the team changed? (Hint: look at which metrics moved the most and think about what would cause that.) Which metric moved the **least**, and why would that be harder to improve?

> [!WARNING]
> **Break it** A manager says: "Great, deployments went up eight times, so we should now require 20 deployments a week." Use the change failure rate and the restore time to argue what could go wrong when the number is chased instead of the outcome.

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## Part 5 - Prove it

<p align="center"><img src="assets/gifs/verify.gif?v=343336d0" width="300" alt="A terminal running the lab&#x27;s verify script and printing PASS lines, ending with ALL CHECKS PASSED"></p>

```bash
python3 verify.py
```

It compares your output with an independent reference on your data (all three periods) **and on a dataset it generates just now**, so hard-coded numbers fail.

<!-- submission:start (generated by labs.py, do not edit) -->
## 📬 Submission

Answer the questions in `SUBMISSION.md` in **your fork** (paste output in code blocks where asked), push, then submit the **URL of your fork**.

**Files to commit**

- `dora.py`: your script, committed to the repo

**Questions to answer**

1. Paste the output of `python3 dora.py`. Which of the four metrics pulled the overall level down, and what level is the team?
2. Which column of the board is the bottleneck? Show the numbers. Propose a WIP limit and explain what you expect it to do to cycle time (Little's Law).
3. Paste the output of `python3 verify.py`. It must end with **ALL CHECKS PASSED**.
<!-- submission:end -->
