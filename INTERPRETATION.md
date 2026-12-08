# Findings and Interpretation

**425/Kouyang:** [fill in, e.g. "ACC 625, jsmith22"]

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

[Does the day-of-week pattern make sense? Does the chart make anything easier to see than the numbers alone?]
yes day of week pattern makes sense there is less login in during the weekends, and yes the chart help see the difference between the week day and weekend
## Part 3 — The failure-rate list

[What did you notice at the very top of the username failure-rate ranking, and why is it suspicious?]
admin is at 100% showing they never successfully login in, and this is bad because we dont see when they really login in 
**Post-termination logins:** 
I found nearly 4600 logins by 5 former employees with around 3400 of them being successful
**Inactive accounts (30+ days, not terminated):** 
theres two inactive accounts one of which has been inactive for 107 days and the other one for 45 days 
**Non-employee logins:** 
1277 attempts all from admin none succeed spanning for 32 different countries
## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:
ABovaird72. They're the only user present on every deletion day, including the two low-traffic days, and they rank at or near the top when the timing is checked fairly


The agent's take:
- Agent's answer:
- ABovaird72 is the only username with a successful login on all [N] days where LogEntry IDs are missing, including the two low-traffic days when just [k] users were active, and their logins fall closest to the gap windows (rank [r] of [m] users, median [x] minutes away). This evidence is circumstantial, since a frequent user could match by chance, so it makes ABovaird72 the leading lead for follow-up and not a confirmed actor."

Additional test: a base-rate check. Compute how often ABovaird72, and every other user, is present on days with no gaps. If ABovaird72 logs in on nearly every day anyway, being present on deletion days says little, and the two low-traffic days carry most of the weight. If their overall attendance is much lower than their attendance on deletion days, the case gets much stronger. Run the same timing ranking on a sample of non-deletion days too. If ABovaird72 ranks near the top there as well, the timing result is just a sign of heavy usage and not evidence of deletion.
- Do you agree? yes i feel like a base-rate check could bring further evidence for this case abing able to prove if the timing result are just coincidence  

## Part 5 — Holidays

Your baseline/expectation and what the bot found:
expectation were way higher than what actually happen 
Expected: About 8,095 logins on a normal Monday and 8,004 on a normal Thursday, with far fewer on closed holidays.

Actual: Memorial Day had 164, Labor Day 169, and Thanksgiving 180, all about 2% of normal. Independence Day had 8,533, about 5% above a normal Monday.

Takeaway: July 4 is the only holiday that breaks the pattern, and the chart shows almost all of its volume is a foreign burst from North Korea. Normal traffic that day was only about 100 logins, in line with the other holidays.

Next check: Confirm how many of those logins succeeded versus failed, since successes would be far more serious than a failed brute-force attempt.

The agent's take:
- Agent's answer: Independence Day (2022-07-04) is the holiday that doesn't match. It had 8,533 logins, about 5% above a normal Monday (8,095), while the other three holidays had only 164 to 180 logins, around 2% of normal. Nearly all of the July 4 volume is a burst from North Korea, so I would break that day down by success versus failure, usernames targeted, and IP addresses, then check whether the same traffic appears on non-holiday days.
- Do you agree? Agree. The expectation is reasonable: the baseline uses the average of non-holiday days with the same weekday, and three of the four holidays came in at about 2% of it, which is what a closed office should look like. Independence Day is the one exception, and the chart shows the extra volume is a foreign burst, not normal employee activity, so the agent's pick of July 4 and its investigation plan make sense.

## Part 6 — Travel distance

Your threshold and what the bot flagged:

Threshold: I flagged pairs at least 100 miles apart that required more than 75 mph, since that is faster than driving and would require a flight. I ignored moves under 100 miles because lat/long values are approximate, and excluded 21,136 pairs at 38.0, −97.0, the placeholder IP-lookup services return when they can't locate an address.

What the bot flagged: 44 pairs, none on the same day and none impossible (the fastest needed 219 mph, versus about 500 for an airliner). All belong to MPiddlesden66, who switched between Champaign, IL and Santa Barbara, CA (about 1,780 miles) 67 times over seven months. Each trip is possible overnight, but doing it twice a week for seven months is not realistic, so a shared account or VPN is more likely.

The agent's take:
- Agent's answer: All 44 flagged pairs sit at about 1,775 miles and 8 to 24 hours apart. None are above the 500 mph line, so none are impossible, but all are too fast to drive. A pair is worth investigating if the same user jumps once and returns, or if the gap is near 8 hours. It is explainable if the same two places repeat (VPN or carrier routing) or the gap is long enough to fly. I would check how many distinct users and state pairs are in the 44 first.
- Do you agree? I agree with the agent. The 75 mph threshold is reasonable because anything faster is not possible by car, and the 100 mile floor removes normal location noise. The 500 mph line shows none of the 44 pairs are physically impossible. The most important detail is that every flagged pair is almost exactly the same distance, which real travel would not produce. That suggests one repeated location pair, such as a VPN or routing hub, and not 44 separate trips. I would still investigate the pairs closest to 8 hours, since those leave almost no time to fly, and I would check how many distinct users and state pairs are in the flagged set before deciding whether to escalate.

## Part 7 — What we found on our own

What I looked for: Employees whose login hours or daily volume differ from their own normal or from everyone else's, using only U.S. employee logins so Admin and the July 4 attack wouldn't skew results.

What I found: A typical employee logs in during about 15 different hours. BCraney52 logs in at almost exactly 6 a.m., 2 p.m., and 10 p.m. on 115 of 138 active days, with 36% of logins overnight versus under 2% for everyone else. ACoskerry10 and JMatskevich81 show a similar two-window pattern. The 29 unusually busy days (largest: BGheeorghie50, 161 vs. a usual 14) came from one IP and mostly succeeded, so they look like a dropping session.

Escalate? Yes, BCraney52, at moderate priority, as a question and not a finding. An exact 8-hour clock suggests a scheduled program or one login shared across shifts, both of which break the one-person, one-account control. I would not escalate the volume spikes.

One more check: Ask HR and IT what BCraney52's job is and whether an automated job was approved, then compare what the account does after each login.
