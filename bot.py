COURSE = "425"      # your course number
NETID = "kouyang"   # your NetID

"""Login Analysis Lab: audit bot.

Each analysis step is a function in this file. Running `python bot.py`
reruns everything from start to finish and rebuilds FACTS.md.
"""

import matplotlib
matplotlib.use("Agg")  # draw charts to files; no screen needed
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd

LOG_FILE = "data/login_log.csv.gz"
EMP_FILE = "data/employee_data.csv"
FACTS_FILE = "FACTS.md"
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]


def load_data():
    """Read the login log and employee list once; every step reuses them."""
    logs = pd.read_csv(LOG_FILE, parse_dates=["Date"])
    emps = pd.read_csv(EMP_FILE, parse_dates=["StartDate", "EndDate"],
                       date_format="%m/%d/%Y")
    return logs, emps


def part2_login_basics(logs, emps):
    """Part 2: total attempts, failure rate, day-of-week pattern, attempts per active day."""
    lines = ["## Part 2 — Login basics", ""]

    # a. Total login attempts
    total = len(logs)
    lines.append(f"**a. Total login attempts:** {total:,}")
    lines.append("")

    # b. Percentage of all logins that failed
    failures = int((logs["LoginSuccess"] == "Failure").sum())
    fail_pct = round(failures / total * 100, 2)
    lines.append(f"**b. Failed logins:** {failures:,} of {total:,} = **{fail_pct:.2f}%**")
    lines.append("")

    # c. Login attempts by day of week (table + chart)
    by_day = (logs["Date"].dt.day_name()
              .value_counts()
              .reindex(DAY_ORDER, fill_value=0))
    lines.append("**c. Login attempts by day of week:**")
    lines.append("")
    lines.append("| Day | Login attempts |")
    lines.append("|---|---:|")
    for day, count in by_day.items():
        lines.append(f"| {day} | {count:,} |")
    lines.append("")

    chart = "logins_by_day_of_week.png"
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(by_day.index, by_day.values, color="#4C72B0")
    ax.bar_label(bars, labels=[f"{v:,}" for v in by_day.values], fontsize=8)
    start, end = logs["Date"].min(), logs["Date"].max()
    ax.set_title(f"Login attempts by day of week "
                 f"({start:%b %d, %Y} – {end:%b %d, %Y})")
    ax.set_ylabel("Login attempts")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{int(x):,}"))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chart, dpi=150)
    plt.close(fig)
    lines.append(f"![Login attempts by day of week]({chart})")
    lines.append("")

    # d. Average attempts per employee per day they were actually active.
    # An "active day" is a (UserName, Date) pair with at least one attempt.
    def per_active_day(df):
        active_days = df.groupby(["UserName", "Date"]).ngroups
        return len(df), active_days, round(len(df) / active_days, 2)

    emp_logs = logs[logs["UserName"].isin(emps["UserName"])]
    e_n, e_days, e_avg = per_active_day(emp_logs)
    a_n, a_days, a_avg = per_active_day(logs)
    lines.append("**d. Average login attempts per employee per active day:** "
                 f"**{e_avg:.2f}**")
    lines.append("")
    lines.append(f"- Employees only (usernames in `{EMP_FILE}`): "
                 f"{e_n:,} attempts ÷ {e_days:,} active employee-days = {e_avg:.2f}")
    lines.append(f"- All usernames in the log: "
                 f"{a_n:,} attempts ÷ {a_days:,} active user-days = {a_avg:.2f}")
    lines.append("")

    return "\n".join(lines)


def part3_employee_logins(logs, emps):
    """Part 3: successful/failed logins for every employee -> employee_logins.csv."""
    out_file = "employee_logins.csv"

    # Count successes and failures per username in the log.
    counts = (logs.groupby("UserName")["LoginSuccess"]
              .agg(SuccessfulLogins=lambda s: int((s == "Success").sum()),
                   FailedLogins=lambda s: int((s == "Failure").sum())))

    # LEFT join onto the employee list so every employee is kept.
    # Employees with no attempts get blank (null) counts from the join;
    # here "no attempts on record" genuinely means 0, so fill explicitly.
    table = emps.merge(counts, left_on="UserName", right_index=True, how="left")
    table[["SuccessfulLogins", "FailedLogins"]] = (
        table[["SuccessfulLogins", "FailedLogins"]].fillna(0).astype(int))
    table["EmployeeName"] = table["FirstName"] + " " + table["LastName"]

    table = (table[["UserName", "EmployeeName", "SuccessfulLogins", "FailedLogins"]]
             .sort_values(["SuccessfulLogins", "UserName"], ascending=[False, True]))
    table.to_csv(out_file, index=False)

    no_logins = int(((table["SuccessfulLogins"] == 0)
                     & (table["FailedLogins"] == 0)).sum())
    non_emp = sorted(set(logs["UserName"]) - set(emps["UserName"]))
    non_emp_attempts = int(logs["UserName"].isin(non_emp).sum())
    total_attempts = int(table["SuccessfulLogins"].sum() + table["FailedLogins"].sum())

    lines = [
        "## Part 3 — Employee login counts",
        "",
        f"**Employee login table:** `{out_file}` — **{len(table):,} rows** "
        "(one per employee, header not counted), sorted by SuccessfulLogins descending, "
        "ties broken by UserName.",
        "",
        f"- Employees with no login attempts at all (counts filled as 0): {no_logins:,}",
        f"- Attempts covered by the table: {total_attempts:,}",
        f"- Usernames in the log that are not employees (excluded here): "
        f"{', '.join(f'`{u}`' for u in non_emp) or 'none'} "
        f"({non_emp_attempts:,} attempts)",
        "",
    ]
    return "\n".join(lines)


def part3_failure_rates(logs, emps, top_n=15):
    """Part 3: failure rate (failed ÷ total) for every username in the log."""
    # Every username here has at least one attempt, so total is never 0.
    rates = (logs.groupby("UserName")["LoginSuccess"]
             .agg(TotalAttempts="size",
                  FailedLogins=lambda s: int((s == "Failure").sum()))
             .reset_index())
    rates["FailureRatePct"] = rates["FailedLogins"] / rates["TotalAttempts"] * 100
    rates["IsEmployee"] = rates["UserName"].isin(emps["UserName"]).map(
        {True: "Yes", False: "No"})
    rates = rates.sort_values(["FailureRatePct", "UserName"],
                              ascending=[False, True]).reset_index(drop=True)
    top = rates.head(top_n)
    median = rates["FailureRatePct"].median()

    lines = [
        f"**Username failure rates (top {top_n} of {len(rates):,} usernames in the log, "
        "employees and non-employees):**",
        "",
        "| # | UserName | Employee? | Attempts | Failed | Failure rate |",
        "|---:|---|---|---:|---:|---:|",
    ]
    for i, r in top.iterrows():
        lines.append(f"| {i + 1} | {r.UserName} | {r.IsEmployee} | "
                     f"{r.TotalAttempts:,} | {r.FailedLogins:,} | "
                     f"{r.FailureRatePct:.2f}% |")
    lines.append("")
    lines.append(f"Median failure rate across all {len(rates):,} usernames: "
                 f"{median:.2f}%")
    lines.append("")

    # Chart: horizontal bars, highest at the top; non-employees highlighted.
    chart = "top_failure_rates.png"
    plot = top.iloc[::-1]
    colors = ["#C44E52" if e == "No" else "#4C72B0" for e in plot["IsEmployee"]]
    fig, ax = plt.subplots(figsize=(8, 6))
    bars = ax.barh(plot["UserName"], plot["FailureRatePct"], color=colors)
    ax.bar_label(bars, labels=[f"{v:.2f}%" for v in plot["FailureRatePct"]],
                 fontsize=8, padding=3)
    ax.axvline(median, color="gray", linestyle="--", linewidth=1)
    ax.text(median, len(plot) - 0.4, f" median {median:.2f}%", color="gray",
            fontsize=8, va="bottom")
    ax.set_xlim(0, 110)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.set_xlabel("Failure rate (failed ÷ total attempts)")
    ax.set_title(f"Top {top_n} usernames by login failure rate\n"
                 "(red = not in employee list)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chart, dpi=150)
    plt.close(fig)
    lines.append(f"![Top {top_n} usernames by login failure rate]({chart})")
    lines.append("")

    return "\n".join(lines)


def write_facts(sections):
    """Rebuild FACTS.md from scratch. Never hand-edit FACTS.md."""
    header = [
        "# FACTS",
        "",
        f"**Course/NetID:** ACC {COURSE}, {NETID}",
        "",
        "_Generated by `bot.py`. Do not edit by hand; rerun `python bot.py` instead._",
        "",
    ]
    with open(FACTS_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(header) + "\n" + "\n".join(sections))


def main():
    logs, emps = load_data()
    sections = [
        part2_login_basics(logs, emps),
        part3_employee_logins(logs, emps),
        part3_failure_rates(logs, emps),
    ]
    write_facts(sections)
    print(f"Wrote {FACTS_FILE}")


if __name__ == "__main__":
    main()
