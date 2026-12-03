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
AS_OF_DATE = "2022-12-01"  # "as of" date for the inactive-account test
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


def part3_post_termination_logins(logs, emps):
    """Part 3: logins dated one or more days after the employee's EndDate."""
    out_file = "post_termination_logins.csv"
    m = logs.merge(emps, on="UserName", how="inner")
    m["EmployeeName"] = m["FirstName"] + " " + m["LastName"]

    # Null EndDate = still employed, never flagged (null is not zero).
    # NaT comparisons evaluate False, but we filter explicitly to be clear.
    gap_days = (m["Date"] - m["EndDate"]).dt.days
    flagged = m[m["EndDate"].notna() & (gap_days >= 1)].sort_values("LogEntry")
    on_end_date = int((m["EndDate"].notna() & (gap_days == 0)).sum())

    out = flagged[["LogEntry", "EmployeeName", "EndDate", "Date", "LoginSuccess"]] \
        .rename(columns={"Date": "LoginDate"})
    out.assign(EndDate=out["EndDate"].dt.strftime("%Y-%m-%d"),
               LoginDate=out["LoginDate"].dt.strftime("%Y-%m-%d")) \
        .to_csv(out_file, index=False)

    succ = int((flagged["LoginSuccess"] == "Success").sum())
    fail = int((flagged["LoginSuccess"] == "Failure").sum())
    summary = (flagged.groupby(["UserName", "EmployeeName"])
               .agg(EndDate=("EndDate", "first"), First=("Date", "min"),
                    Last=("Date", "max"), Logins=("LogEntry", "size"),
                    Succeeded=("LoginSuccess", lambda s: int((s == "Success").sum())))
               .reset_index().sort_values(["Logins", "UserName"],
                                          ascending=[False, True]))

    lines = [
        "**Logins after termination** (login Date ≥ 1 day after EndDate; "
        "blank EndDate = still employed, never flagged):",
        "",
        f"- Full list: `{out_file}` — **{len(out):,} rows**, sorted by LogEntry",
        f"- Succeeded: {succ:,} · Failed: {fail:,}",
        f"- Former employees involved: {flagged['UserName'].nunique():,}",
        f"- Logins on the termination date itself (0-day gap, not flagged): "
        f"{on_end_date:,}",
        "",
        "| UserName | EmployeeName | EndDate | First login after | Last login | "
        "Logins | Succeeded |",
        "|---|---|---|---|---|---:|---:|",
    ]
    for r in summary.itertuples():
        lines.append(f"| {r.UserName} | {r.EmployeeName} | {r.EndDate:%Y-%m-%d} | "
                     f"{r.First:%Y-%m-%d} | {r.Last:%Y-%m-%d} | {r.Logins:,} | "
                     f"{r.Succeeded:,} |")
    lines.append("")
    return "\n".join(lines)


def part3_inactive_accounts(logs, emps, min_days=30):
    """Part 3: non-terminated employees with no login for min_days+ as of AS_OF_DATE."""
    as_of = pd.Timestamp(AS_OF_DATE)
    # Not terminated as of the as-of date: blank EndDate, or EndDate after it.
    active = emps[emps["EndDate"].isna() | (emps["EndDate"] > as_of)]
    m = logs[logs["UserName"].isin(active["UserName"])]

    def flag(df):
        last = df.groupby("UserName")["Date"].max()
        days = (as_of - last).dt.days
        out = pd.DataFrame({"LastLoginDate": last, "TimeToLogin": days})
        return out[out["TimeToLogin"] >= min_days] \
            .reset_index() \
            .sort_values(["TimeToLogin", "UserName"], ascending=[False, True])

    any_attempt = flag(m)
    success_only = flag(m[m["LoginSuccess"] == "Success"])
    same = any_attempt[["UserName", "LastLoginDate"]].reset_index(drop=True) \
        .equals(success_only[["UserName", "LastLoginDate"]].reset_index(drop=True))

    lines = [
        f"**Inactive accounts** (not terminated, ≥1 login in the data, last login "
        f"{min_days}+ days before {AS_OF_DATE}):",
        "",
        f"- Non-terminated employees with at least one login checked: "
        f"{m['UserName'].nunique():,}",
        f"- Flagged: **{len(any_attempt):,}** (last login = most recent attempt of any kind)",
        f"- Using successful logins only gives "
        f"{'the same users and dates' if same else f'{len(success_only):,} users (differs)'}",
        "",
        "| UserName | LastLoginDate | TimeToLogin (days) |",
        "|---|---|---:|",
    ]
    for r in any_attempt.itertuples():
        lines.append(f"| {r.UserName} | {r.LastLoginDate:%Y-%m-%d} | {r.TimeToLogin} |")
    lines.append("")
    return "\n".join(lines)


def part3_non_employee_logins(logs, emps):
    """Part 3: attempts whose username is not in the employee file."""
    ne = logs[~logs["UserName"].isin(emps["UserName"])]
    succ = int((ne["LoginSuccess"] == "Success").sum())
    fail = int((ne["LoginSuccess"] == "Failure").sum())
    by_user = ne["UserName"].value_counts()
    by_country = (ne.loc[ne["LoginSuccess"] == "Failure", "Country"]
                  .value_counts().rename_axis("Country").reset_index(name="Failures")
                  .sort_values(["Failures", "Country"], ascending=[False, True]))

    lines = [
        "**Non-employee logins** (username not in the employee file):",
        "",
        f"- Attempts: **{len(ne):,}** — Succeeded: **{succ:,}** · Failed: **{fail:,}**",
        f"- Usernames: " + ", ".join(f"`{u}` ({n:,})" for u, n in by_user.items()),
        f"- Distinct IP addresses: {ne['IPAddress'].nunique():,} · "
        f"Countries (failures): {len(by_country):,}",
        "",
        "| Country | Failed attempts |",
        "|---|---:|",
    ]
    for r in by_country.itertuples():
        lines.append(f"| {r.Country} | {r.Failures:,} |")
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
        part3_post_termination_logins(logs, emps),
        part3_inactive_accounts(logs, emps),
        part3_non_employee_logins(logs, emps),
    ]
    write_facts(sections)
    print(f"Wrote {FACTS_FILE}")


if __name__ == "__main__":
    main()
