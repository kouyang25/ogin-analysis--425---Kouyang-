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
import numpy as np
import pandas as pd

LOG_FILE = "data/login_log.csv.gz"
EMP_FILE = "data/employee_data.csv"
FACTS_FILE = "FACTS.md"
AS_OF_DATE = "2022-12-01"  # "as of" date for the inactive-account test
HOLIDAYS = {               # days the company is closed
    "Memorial Day": "2022-05-30",
    "Independence Day": "2022-07-04",
    "Labor Day": "2022-09-05",
    "Thanksgiving": "2022-11-24",
}
RANDOM_SEED = 425          # fixed so every run gives identical numbers
MIN_FLAG_MILES = 100       # moves shorter than this are treated as geolocation noise
MAX_DRIVE_MPH = 75         # faster than this between logins = would have needed a flight
JET_MPH = 500              # rough airliner cruise speed: physically-impossible line
GEO_DEFAULT_POINT = (38.0, -97.0)  # IP-lookup "somewhere in the U.S." placeholder
EARTH_RADIUS_MILES = 3958.8
REGULAR_MAX_HOURS = 6      # Part 7: a user whose logins fall in this few clock hours is "timer-like"
SPIKE_MULTIPLE = 8         # Part 7: a day with this many times the user's median attempts is a spike
OFF_HOURS = {22, 23, 0, 1, 2, 3, 4, 5}  # 22:00-05:59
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


def find_gaps(logs):
    """Return logs sorted by LogEntry plus the row positions right AFTER each gap."""
    s = logs.sort_values("LogEntry").reset_index(drop=True)
    after_gap = np.flatnonzero(s["LogEntry"].diff().to_numpy() > 1)
    return s, after_gap


def part4_missing_log_entries(logs):
    """Part 4: every LogEntry number missing between the first and last entry."""
    out_file = "missing_log_entries.csv"
    lo, hi = int(logs["LogEntry"].min()), int(logs["LogEntry"].max())
    present = logs["LogEntry"].to_numpy()
    missing = np.setdiff1d(np.arange(lo, hi + 1), present)  # sorted ascending
    pd.DataFrame({"LogEntry": missing}).to_csv(out_file, index=False)

    s, after_gap = find_gaps(logs)
    gaps = pd.DataFrame({
        "Date": s.loc[after_gap, "Date"].to_numpy(),
        "Missing": (s.loc[after_gap, "LogEntry"].to_numpy()
                    - s.loc[after_gap - 1, "LogEntry"].to_numpy() - 1),
    })
    by_date = gaps.groupby("Date").agg(Gaps=("Missing", "size"),
                                       Missing=("Missing", "sum"))

    lines = [
        "## Part 4 — Missing log records",
        "",
        f"- LogEntry range: {lo:,} – {hi:,} → {hi - lo + 1:,} expected; "
        f"{len(logs):,} present; duplicates: {int(logs['LogEntry'].duplicated().sum())}",
        f"- **Missing LogEntry numbers: {len(missing):,}** "
        f"(full list: `{out_file}`, ascending)",
        f"- Separate gaps: {len(gaps):,} (largest gap: {int(gaps['Missing'].max())} "
        f"consecutive numbers)",
        f"- All gaps fall on {len(by_date)} dates:",
        "",
        "| Date | Day | Gaps | Missing entries |",
        "|---|---|---:|---:|",
    ]
    for d, r in by_date.iterrows():
        lines.append(f"| {d:%Y-%m-%d} | {d:%A} | {r.Gaps} | {r.Missing} |")
    lines.append("")
    return "\n".join(lines)


def part4_deletion_suspects(logs, window_min=30, controls_per_gap=5, top_n=10):
    """Part 4 evidence: who was logged in when the records were deleted?

    Idea: deleting records requires a live session, so the deleter should have
    a successful login (1) on every deletion date and (2) shortly before each
    gap. (2) is compared to a baseline of the same clock time on the same
    weekday on non-deletion dates, so heavy daytime users don't win by default.
    """
    s, after_gap = find_gaps(logs)
    s["ts"] = pd.to_datetime(s["Date"].dt.strftime("%Y-%m-%d") + " " + s["LoginTime"])
    gap_dates = set(s.loc[after_gap, "Date"])
    succ = s[s["LoginSuccess"] == "Success"]

    # (1) Successful-login presence on deletion dates.
    presence = (succ[succ["Date"].isin(gap_dates)]
                .groupby("UserName")["Date"].nunique()
                .rename("DeletionDatesPresent").reset_index())
    day_users = succ.groupby("Date")["UserName"].nunique()
    presence = presence.sort_values(["DeletionDatesPresent", "UserName"],
                                    ascending=[False, True])
    full = presence[presence["DeletionDatesPresent"] == len(gap_dates)]

    # (2) Logged in within window_min minutes before each gap vs. matched baseline.
    st = succ.sort_values("ts")
    st_ts, st_user = st["ts"].to_numpy(), st["UserName"].to_numpy()
    users = pd.unique(st_user)
    window = np.timedelta64(window_min, "m")

    def coverage(times):
        hits = pd.Series(0, index=users)
        for t in times:
            t = np.datetime64(t)
            lo = np.searchsorted(st_ts, t - window, side="right")
            hi = np.searchsorted(st_ts, t, side="right")
            hits[pd.unique(st_user[lo:hi])] += 1
        return hits / len(times)

    gap_times = s.loc[after_gap - 1, "ts"].reset_index(drop=True)  # last record before gap
    rng = np.random.default_rng(RANDOM_SEED)
    other_days = pd.Series(sorted(set(s["Date"]) - gap_dates))
    controls = []
    for t in gap_times:
        same_dow = other_days[other_days.dt.dayofweek == t.dayofweek].to_numpy()
        for d in rng.choice(same_dow, size=controls_per_gap):
            controls.append(pd.Timestamp(d) + (t - t.normalize()))
    cov = pd.DataFrame({"GapRate": coverage(gap_times), "BaselineRate": coverage(controls)})
    cov["Difference"] = cov["GapRate"] - cov["BaselineRate"]
    cov = cov.sort_values("Difference", ascending=False).head(top_n)

    lines = [
        "**Deletion-suspect evidence** (who had a live session when records vanished):",
        "",
        f"(1) Users with a successful login on the most of the {len(gap_dates)} "
        "deletion dates:",
        "",
        "| UserName | Deletion dates present |",
        "|---|---:|",
    ]
    for r in presence.head(15).itertuples():
        lines.append(f"| {r.UserName} | {r.DeletionDatesPresent} of {len(gap_dates)} |")
    low_days = ", ".join(f"{d:%Y-%m-%d} ({day_users[d]} users)"
                         for d in sorted(gap_dates) if day_users[d] < 200)
    lines += [
        "",
        f"- Present on **all** {len(gap_dates)} deletion dates: "
        f"{', '.join(full['UserName']) or 'nobody'} "
        f"(of {succ['UserName'].nunique():,} users with any successful login)",
        f"- Low-traffic deletion dates (most discriminating): {low_days}",
        "",
        f"(2) Share of the {len(gap_times):,} gaps where the user had a successful "
        f"login in the {window_min} minutes before, vs. a baseline of "
        f"{controls_per_gap} same-weekday, same-clock-time moments per gap on "
        f"non-deletion dates (seed {RANDOM_SEED}). Top {top_n} by difference:",
        "",
        "| UserName | Before gaps | Baseline | Difference |",
        "|---|---:|---:|---:|",
    ]
    for u, r in cov.iterrows():
        lines.append(f"| {u} | {r.GapRate:.1%} | {r.BaselineRate:.1%} | "
                     f"{r.Difference * 100:+.1f} pts |")
    lines += ["", "_The judgment call on who deleted the records is in "
              "INTERPRETATION.md, not here._", ""]
    return "\n".join(lines)


def part5_holidays(logs):
    """Part 5: logins on company holidays vs. what a normal day would show."""
    out_file = "holiday_summary.csv"
    hol = pd.to_datetime(list(HOLIDAYS.values()))

    daily = logs.groupby("Date").size()
    daily = daily.reindex(pd.date_range(daily.index.min(), daily.index.max()),
                          fill_value=0)  # a day with no rows really is 0 logins
    normal = daily[~daily.index.isin(hol)]
    dow = normal.groupby(normal.index.day_name())
    sat_avg = dow.mean()["Saturday"]
    sun_avg = dow.mean()["Sunday"]

    rows = []
    for name, date in HOLIDAYS.items():
        d = pd.Timestamp(date)
        day = logs[logs["Date"] == d]
        wd = d.day_name()
        n = len(day)
        # Largest single-country burst outside the United States, if any.
        foreign = day[day["Country"] != "United States"]
        top_country = foreign["Country"].value_counts()
        burst_country = top_country.index[0] if len(top_country) else ""
        burst = int(top_country.iloc[0]) if len(top_country) else 0
        rows.append({
            "Holiday": name,
            "Date": date,
            "Weekday": wd,
            "Logins": n,
            "Succeeded": int((day["LoginSuccess"] == "Success").sum()),
            "Failed": int((day["LoginSuccess"] == "Failure").sum()),
            "DistinctUsers": day["UserName"].nunique(),
            "ExpectedIfWorkday": round(dow.mean()[wd], 1),
            "MinNormalSameWeekday": int(dow.min()[wd]),
            "PctOfExpected": round(n / dow.mean()[wd] * 100, 2),
            "AvgSaturday": round(sat_avg, 1),
            "AvgSunday": round(sun_avg, 1),
            "TopForeignCountry": burst_country,
            "TopForeignCountryLogins": burst,
            "LoginsExcludingTopForeign": n - burst,
        })
    summary = pd.DataFrame(rows)
    summary.to_csv(out_file, index=False)

    lines = [
        "## Part 5 — Holidays",
        "",
        "**Expectation:** the company is closed, so a holiday should look like a "
        "weekend day, far below a normal workday on the same weekday. "
        f"Baselines (non-holiday days): average Monday {dow.mean()['Monday']:,.0f}, "
        f"average Thursday {dow.mean()['Thursday']:,.0f}, "
        f"average Saturday {sat_avg:,.0f}, average Sunday {sun_avg:,.0f}.",
        "",
        f"Full results: `{out_file}`",
        "",
        "| Holiday | Date | Day | Logins | Failed | Users | Expected if workday | "
        "% of expected | Logins excl. top foreign country |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in summary.itertuples():
        lines.append(f"| {r.Holiday} | {r.Date} | {r.Weekday} | {r.Logins:,} | "
                     f"{r.Failed:,} | {r.DistinctUsers} | {r.ExpectedIfWorkday:,.0f} | "
                     f"{r.PctOfExpected:.2f}% | {r.LoginsExcludingTopForeign:,} |")
    lines.append("")

    # Chart: per holiday, actual logins vs. expected (same-weekday average).
    # The actual bar is split so a foreign burst is visible, not hidden.
    chart = "holiday_logins.png"
    x = np.arange(len(summary))
    w = 0.38
    fig, ax = plt.subplots(figsize=(9, 5))
    exp_bars = ax.bar(x - w / 2, summary["ExpectedIfWorkday"], w,
                      color="#B0B0B0", label="Expected (avg. same weekday, non-holiday)")
    ax.bar(x + w / 2, summary["LoginsExcludingTopForeign"], w,
           color="#4C72B0", label="Actual — normal traffic")
    has_burst = summary["TopForeignCountryLogins"] > 0
    if has_burst.any():
        ax.bar(x + w / 2, summary["TopForeignCountryLogins"], w,
               bottom=summary["LoginsExcludingTopForeign"], color="#C44E52",
               label="Actual — foreign burst ("
                     + ", ".join(summary.loc[has_burst, "TopForeignCountry"].unique())
                     + ")")
    ax.bar_label(exp_bars, labels=[f"{v:,.0f}" for v in summary["ExpectedIfWorkday"]],
                 fontsize=8)
    for xi, n in zip(x, summary["Logins"]):
        ax.text(xi + w / 2, n, f"{n:,}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, [f"{h}\n{d} ({wd[:3]})" for h, d, wd in
                      zip(summary["Holiday"], summary["Date"], summary["Weekday"])])
    ax.set_ylabel("Login attempts")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.set_title("Holiday logins: actual vs. expected for a normal workday")
    ax.legend(fontsize=8, loc="upper right", frameon=False)
    ax.set_ylim(0, max(summary["Logins"].max(), summary["ExpectedIfWorkday"].max()) * 1.2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chart, dpi=150)
    plt.close(fig)
    lines.append(f"![Holiday logins: actual vs. expected]({chart})")
    lines.append("")

    for r in summary.itertuples():
        if r.TopForeignCountryLogins > 0:
            b = logs[(logs["Date"] == pd.Timestamp(r.Date))
                     & (logs["Country"] == r.TopForeignCountry)]
            users = ", ".join(f"`{u}` ({c:,})" for u, c in
                              b["UserName"].value_counts().items())
            lines.append(
                f"- **{r.Holiday}:** {r.TopForeignCountryLogins:,} attempts from "
                f"{r.TopForeignCountry} ({int((b['LoginSuccess'] == 'Failure').sum()):,} "
                f"failed) between {b['LoginTime'].min()} and {b['LoginTime'].max()}, "
                f"from {b['IPAddress'].nunique():,} IP addresses, against {users}. "
                f"Rows from {r.TopForeignCountry} in the entire log: "
                f"{int((logs['Country'] == r.TopForeignCountry).sum()):,}.")
    lines.append("")
    return "\n".join(lines)


def haversine_miles(lat1, lon1, lat2, lon2):
    """Great-circle distance in miles between two lat/long points (arrays OK)."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_MILES * np.arcsin(np.sqrt(a))


def part6_travel_distance(logs):
    """Part 6: is the distance/time between each user's consecutive U.S. logins reasonable?"""
    out_file = "distance_flags.csv"
    us = logs[logs["Country"] == "United States"].copy()
    us["ts"] = pd.to_datetime(us["Date"].dt.strftime("%Y-%m-%d") + " " + us["LoginTime"])
    us["Placeholder"] = ((us["Latitude"] == GEO_DEFAULT_POINT[0])
                         & (us["Longitude"] == GEO_DEFAULT_POINT[1]))
    us = us.sort_values(["UserName", "ts", "LogEntry"])

    cols = ["LogEntry", "Date", "LoginTime", "ts", "State", "Latitude", "Longitude",
            "IPAddress", "LoginSuccess", "Placeholder"]
    prev = us.groupby("UserName")[cols].shift()
    pairs = us[["UserName"] + cols].join(prev.add_prefix("Prev"))
    pairs = pairs[pairs["PrevLogEntry"].notna()].copy()
    pairs["PrevPlaceholder"] = pairs["PrevPlaceholder"].astype(bool)
    total_pairs = len(pairs)

    # A placeholder location is "unknown", not a real place: leave those pairs out.
    has_placeholder = pairs["Placeholder"] | pairs["PrevPlaceholder"]
    n_placeholder = int(has_placeholder.sum())
    pairs = pairs[~has_placeholder].copy()

    pairs["Miles"] = haversine_miles(pairs["PrevLatitude"].astype(float),
                                     pairs["PrevLongitude"].astype(float),
                                     pairs["Latitude"], pairs["Longitude"])
    pairs["Hours"] = (pairs["ts"] - pairs["Prevts"]).dt.total_seconds() / 3600
    pairs["MPH"] = np.where(pairs["Hours"] > 0,
                            pairs["Miles"] / pairs["Hours"].where(pairs["Hours"] > 0),
                            np.where(pairs["Miles"] > 0, np.inf, 0.0))
    pairs["SameDay"] = pairs["Date"] == pairs["PrevDate"]

    flag = (pairs["Miles"] >= MIN_FLAG_MILES) & (pairs["MPH"] > MAX_DRIVE_MPH)
    flagged = pairs[flag].sort_values(["UserName", "ts"])
    impossible = int((flag & (pairs["MPH"] > JET_MPH)).sum())

    out = pd.DataFrame({
        "UserName": flagged["UserName"],
        "PrevLogEntry": flagged["PrevLogEntry"].astype(int),
        "PrevDate": flagged["PrevDate"].dt.strftime("%Y-%m-%d"),
        "PrevLoginTime": flagged["PrevLoginTime"],
        "PrevState": flagged["PrevState"],
        "PrevLatitude": flagged["PrevLatitude"],
        "PrevLongitude": flagged["PrevLongitude"],
        "PrevIPAddress": flagged["PrevIPAddress"],
        "PrevLoginSuccess": flagged["PrevLoginSuccess"],
        "LogEntry": flagged["LogEntry"],
        "Date": flagged["Date"].dt.strftime("%Y-%m-%d"),
        "LoginTime": flagged["LoginTime"],
        "State": flagged["State"],
        "Latitude": flagged["Latitude"],
        "Longitude": flagged["Longitude"],
        "IPAddress": flagged["IPAddress"],
        "LoginSuccess": flagged["LoginSuccess"],
        "Miles": flagged["Miles"].round(1),
        "Hours": flagged["Hours"].round(2),
        "MPH": flagged["MPH"].round(1),
        "SameDay": flagged["SameDay"].map({True: "Yes", False: "No"}),
    })
    out.to_csv(out_file, index=False)

    same_day = int(flagged["SameDay"].sum())
    long_moves = pairs[pairs["Miles"] >= MIN_FLAG_MILES]
    by_user = (flagged.groupby("UserName")
               .agg(Flagged=("LogEntry", "size"),
                    States=("State", lambda s: ", ".join(sorted(set(s) | set(
                        flagged.loc[s.index, "PrevState"])))))
               .reset_index().sort_values(["Flagged", "UserName"],
                                          ascending=[False, True]))
    big_switch = (long_moves.groupby("UserName").size()
                  .rename("Moves").sort_values(ascending=False))

    # Chart: every pair that actually moved 1+ mile, hours since previous login vs.
    # distance. Ordinary pairs sit low (short hops) or far right (long gaps);
    # suspicious ones sit high and left — far apart, little time. Speed lines make
    # the rule visible: anything above the 75-mph line could not have been driven.
    chart = "distance_vs_time.png"
    moved = pairs[(pairs["Miles"] >= 1) & (pairs["Hours"] > 0)]
    ordinary = moved[~moved.index.isin(flagged.index)]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.scatter(ordinary["Hours"], ordinary["Miles"], s=6, color="#B0B0B0",
               alpha=0.35, linewidths=0,
               label=f"Ordinary pairs that moved ≥1 mile ({len(ordinary):,})")
    ax.scatter(flagged["Hours"], flagged["Miles"], s=28, color="#C44E52",
               edgecolors="white", linewidths=0.5, zorder=3,
               label=f"Flagged pairs ({len(flagged):,})")
    hrs = np.logspace(np.log10(0.5), np.log10(moved["Hours"].max()), 300)
    ymax = max(moved["Miles"].max(), 1) * 1.15
    ax.plot(hrs, MAX_DRIVE_MPH * hrs, color="#DD8452", linestyle="--", linewidth=1.2,
            label=f"{MAX_DRIVE_MPH} mph (highway driving) — flag above this")
    ax.plot(hrs, JET_MPH * hrs, color="#555555", linestyle=":", linewidth=1.2,
            label=f"{JET_MPH} mph (airliner) — impossible above this")
    ax.axhline(MIN_FLAG_MILES, color="#4C72B0", linestyle="-.", linewidth=1,
               label=f"{MIN_FLAG_MILES} miles — below = location noise, never flagged")
    for h, lab in [(1, "1 hour"), (24, "1 day"), (24 * 7, "1 week")]:
        ax.axvline(h, color="#DDDDDD", linewidth=0.8, zorder=0)
        ax.text(h, ymax * 0.98, f" {lab}", fontsize=7, color="gray", va="top")
    ax.set_xscale("log")
    ax.set_xlim(0.5, moved["Hours"].max() * 1.3)
    ax.set_ylim(0, ymax)
    ax.set_xlabel("Hours since the user's previous U.S. login (log scale)")
    ax.set_ylabel("Distance from previous login (miles)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_title("Distance vs. time between consecutive logins (U.S. only)")
    ax.legend(fontsize=7.5, loc="upper left", bbox_to_anchor=(0, 0.93), frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chart, dpi=150)
    plt.close(fig)

    lines = [
        "## Part 6 — Travel distance between consecutive logins (U.S. only)",
        "",
        f"**Expectation:** an employee can *drive* between consecutive logins. A pair is "
        f"flagged when the two logins are **≥ {MIN_FLAG_MILES} miles apart** "
        f"(smaller moves are within lat/long noise) **and** the speed needed to get "
        f"from one to the other is **> {MAX_DRIVE_MPH} mph** (faster than highway "
        f"driving, i.e. it would have required a flight). Distance is the straight-line "
        f"(great-circle) distance between the two lat/long points.",
        "",
        f"- U.S. login attempts: {len(us):,}; consecutive same-user pairs: {total_pairs:,}",
        f"- Pairs left out because one side is the IP-lookup placeholder "
        f"{GEO_DEFAULT_POINT} (location unknown, not a real place): {n_placeholder:,}",
        f"- Pairs evaluated: {len(pairs):,}; pairs ≥ {MIN_FLAG_MILES} miles apart: "
        f"{len(long_moves):,}",
        f"- **Pairs flagged: {len(flagged):,}** (full list: `{out_file}`)",
        f"- **Flagged pairs on the same day: {same_day:,}**",
        f"- Flagged pairs faster than an airliner ({JET_MPH} mph, physically impossible): "
        f"{impossible:,}",
        f"- Fastest pair evaluated: {pairs['MPH'].replace(np.inf, np.nan).max():,.1f} mph",
        "",
        "| UserName | Flagged pairs | States involved |",
        "|---|---:|---|",
    ]
    for r in by_user.itertuples():
        lines.append(f"| {r.UserName} | {r.Flagged:,} | {r.States} |")
    lines += [
        "",
        f"Moves of ≥ {MIN_FLAG_MILES} miles between consecutive logins, by user "
        "(flagged or not):",
        "",
        "| UserName | Moves |",
        "|---|---:|",
    ]
    for u, n in big_switch.items():
        lines.append(f"| {u} | {n:,} |")
    lines += [
        "",
        f"![Distance vs. time between consecutive logins]({chart})",
        "",
        "Data-quality notes:",
        f"- U.S. rows at the placeholder point {GEO_DEFAULT_POINT}: "
        f"{int(us['Placeholder'].sum()):,}",
        f"- `State` values that are not U.S. states: "
        + (", ".join(f"`{s}` ({n:,} rows)" for s, n in
                     us["State"].value_counts().items() if s in {"Denver"}) or "none"),
        "- Distances use lat/long, not the `State` label (some labels disagree "
        "with their coordinates).",
        "",
    ]
    return "\n".join(lines)


def part7_own_baseline_anomalies(logs, emps):
    """Part 7: users who behave unusually compared with everyone else / their own normal.

    (1) Clock regularity: in how many different clock hours does each user log in?
        People log in at scattered times; a scheduled job or a shift-shared account
        logs in at the same few times every day.
    (2) Volume spikes: days with SPIKE_MULTIPLE x the user's own median daily attempts.
    Both use employee, U.S.-only rows so Admin and the July 4 North Korea burst
    (already covered in Parts 3 and 5) don't drive the results.
    """
    clock_file = "part7_clock_regularity.csv"
    spike_file = "part7_volume_spikes.csv"
    base = logs[logs["UserName"].isin(emps["UserName"])
                & (logs["Country"] == "United States")].copy()
    excluded = len(logs) - len(base)
    base["Hour"] = base["LoginTime"].str[:2].astype(int)
    base["OffHours"] = base["Hour"].isin(OFF_HOURS)
    names = emps.set_index("UserName")
    names = names["FirstName"] + " " + names["LastName"]

    # (1) Clock regularity
    per_user = base.groupby("UserName").agg(
        Logins=("LogEntry", "size"),
        ActiveDays=("Date", "nunique"),
        DistinctHours=("Hour", "nunique"),
        OffHoursPct=("OffHours", "mean"),
        Hours=("Hour", lambda h: " ".join(f"{x:02d}" for x in sorted(set(h))))
    )
    per_user["OffHoursPct"] = (per_user["OffHoursPct"] * 100).round(2)
    pop_median_hours = per_user["DistinctHours"].median()
    pop_off_pct = base["OffHours"].mean() * 100
    regular = (per_user[per_user["DistinctHours"] <= REGULAR_MAX_HOURS]
               .sort_values(["DistinctHours", "UserName"]).reset_index())
    regular.insert(1, "EmployeeName", regular["UserName"].map(names))
    regular.to_csv(clock_file, index=False)

    # Feature the regular account with the highest share of 22:00-05:59 logins
    # (regular AND at hours people rarely work = least human-looking).
    top = (regular.sort_values(["OffHoursPct", "UserName"], ascending=[False, True])
           .iloc[0]["UserName"] if len(regular) else None)
    if top:
        t = base[base["UserName"] == top].copy()
        t["Clock"] = pd.to_timedelta(t["LoginTime"])
        t["Band"] = (t["Hour"] + 1) // 2  # pair adjacent hours (e.g. 05+06, 13+14)
        bands = t.groupby("Band")["Clock"].median().sort_values()
        typical = ", ".join(f"{int(c.total_seconds() // 3600):02d}:"
                            f"{int(c.total_seconds() % 3600 // 60):02d}" for c in bands)
        per_day = t.groupby("Date").size()
        three_plus = int((per_day >= 3).sum())

    # (2) Volume spikes vs. the user's own median day
    daily = base.groupby(["UserName", "Date"]).size().rename("Attempts").reset_index()
    daily["UserMedian"] = daily.groupby("UserName")["Attempts"].transform("median")
    daily["Multiple"] = (daily["Attempts"] / daily["UserMedian"]).round(2)
    max_mult = daily.groupby("UserName")["Multiple"].max()
    spikes = (daily[daily["Multiple"] >= SPIKE_MULTIPLE]
              .sort_values(["Multiple", "UserName"], ascending=[False, True]))
    detail = base.merge(spikes[["UserName", "Date"]], on=["UserName", "Date"])
    extra = detail.groupby(["UserName", "Date"]).agg(
        Failed=("LoginSuccess", lambda s: int((s == "Failure").sum())),
        DistinctIPs=("IPAddress", "nunique"))
    spikes = spikes.join(extra, on=["UserName", "Date"])
    spikes.assign(Date=spikes["Date"].dt.strftime("%Y-%m-%d")).to_csv(spike_file, index=False)

    # Chart: login time of day vs. date for the most regular user, next to an
    # ordinary user with a similar number of logins. A timer shows flat bands;
    # a person shows a scattered cloud.
    chart = "login_time_regularity.png"
    if top:
        typical_users = per_user[per_user["DistinctHours"] == pop_median_hours]
        comp = (typical_users["Logins"] - per_user.loc[top, "Logins"]).abs() \
            .sort_index().idxmin()
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
        for ax, u, color, label in [
                (axes[0], top, "#C44E52", f"{per_user.loc[top, 'DistinctHours']} distinct hours"),
                (axes[1], comp, "#4C72B0", f"{per_user.loc[comp, 'DistinctHours']} distinct hours "
                                           "(typical)")]:
            x = base[base["UserName"] == u]
            tod = pd.to_timedelta(x["LoginTime"]).dt.total_seconds() / 3600
            ax.scatter(x["Date"], tod, s=8, color=color, alpha=0.6, linewidths=0)
            ax.axhspan(22, 24, color="#EEEEEE", zorder=0)
            ax.axhspan(0, 6, color="#EEEEEE", zorder=0)
            ax.set_title(f"{u} — {per_user.loc[u, 'Logins']:,} logins, {label}", fontsize=10)
            ax.set_ylim(24, 0)
            ax.set_yticks(range(0, 25, 3), [f"{h:02d}:00" for h in range(0, 25, 3)])
            ax.tick_params(axis="x", labelrotation=30, labelsize=8)
            ax.spines[["top", "right"]].set_visible(False)
        axes[0].set_ylabel("Time of day (shaded = 22:00–06:00)")
        fig.suptitle("Login time of day by date: timer-like account vs. a typical employee")
        fig.tight_layout()
        fig.savefig(chart, dpi=150)
        plt.close(fig)

    lines = [
        "## Part 7 — Own-baseline anomalies",
        "",
        f"Rows used: employee logins from the U.S. only ({len(base):,}); "
        f"{excluded:,} rows left out (Admin and non-U.S. rows, already covered in "
        "Parts 3 and 5).",
        "",
        "**(1) Clock regularity.** How many different clock hours does each user log in "
        "during? People log in at scattered times; a scheduled job or an account "
        "shared across shifts logs in at the same few times every day.",
        "",
        f"- Users checked: {len(per_user):,}; median distinct login hours per user: "
        f"{pop_median_hours:g} (range {per_user['DistinctHours'].min()}–"
        f"{per_user['DistinctHours'].max()})",
        f"- Share of all logins between 22:00 and 05:59: {pop_off_pct:.2f}%",
        f"- **Users with ≤ {REGULAR_MAX_HOURS} distinct login hours: {len(regular)}** "
        f"(full list: `{clock_file}`)",
        "",
        "| UserName | EmployeeName | Logins | Active days | Distinct hours | Hours used | "
        "% logins 22:00–05:59 |",
        "|---|---|---:|---:|---:|---|---:|",
    ]
    for r in regular.itertuples():
        lines.append(f"| {r.UserName} | {r.EmployeeName} | {r.Logins:,} | {r.ActiveDays} | "
                     f"{r.DistinctHours} | {r.Hours} | {r.OffHoursPct:.2f}% |")
    if top:
        lines += [
            "",
            f"- Featured account (regular, with the highest share of 22:00–05:59 logins): "
            f"**{top}** — typical login times {typical} (about 8 hours apart); "
            f"3+ logins on {three_plus} of {per_day.size} active days.",
        ]
    lines += [
        "",
        f"![Login time regularity]({chart})",
        "",
        f"**(2) Volume spikes vs. the user's own normal.** A spike is a day with ≥ "
        f"{SPIKE_MULTIPLE}× that user's median daily attempts.",
        "",
        f"- Typical user's busiest day: {max_mult.median():.2f}× their median day "
        f"(75th percentile {max_mult.quantile(0.75):.2f}×)",
        f"- **Spike days: {len(spikes)}** across {spikes['UserName'].nunique()} users "
        f"(full list: `{spike_file}`)",
        "",
        "| UserName | Date | Attempts | User's median day | Multiple | Failed | IPs |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in spikes.head(10).itertuples():
        lines.append(f"| {r.UserName} | {r.Date:%Y-%m-%d} | {r.Attempts} | "
                     f"{r.UserMedian:g} | {r.Multiple:.2f}× | {r.Failed} | {r.DistinctIPs} |")
    lines += ["", "_Whether either pattern is worth escalating is in INTERPRETATION.md._", ""]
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
        part4_missing_log_entries(logs),
        part4_deletion_suspects(logs),
        part5_holidays(logs),
        part6_travel_distance(logs),
        part7_own_baseline_anomalies(logs, emps),
    ]
    write_facts(sections)
    print(f"Wrote {FACTS_FILE}")


if __name__ == "__main__":
    main()
