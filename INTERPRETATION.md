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
[What did you expect, and what did the bot compute?]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 6 — Travel distance

Your threshold and what the bot flagged:

[What threshold or rule did you use, and how many pairs did it flag?]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 7 — What we found on our own

[What did you look for? What (if anything) did you find? Do you think it's worth escalating? What's one additional check that would help you decide?]
