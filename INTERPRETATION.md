# Findings and Interpretation

**425/Kouyang:** [fill in, e.g. "ACC 625, jsmith22"]

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

[Does the day-of-week pattern make sense? Does the chart make anything easier to see than the numbers alone?]
yes day of week pattern makes sense there is less login in during the weekends, and yes the chart help see the difference between the week day and weekend
## Part 3 — The failure-rate list

[What did you notice at the very top of the username failure-rate ranking, and why is it suspicious?]
admin is at 100% showing they never successfully login in, and this is bad because we dont see when they really login in 
**Post-termination logins:** [A sentence or two describing what you found.]
I found nearly 4600 logins by 5 former employees with around 3400 of them being successful
**Inactive accounts (30+ days, not terminated):** [A sentence or two describing what you found.]
theres two inactive accounts one of which has been inactive for 107 days and the other one for 45 days 
**Non-employee logins:** [A sentence or two describing what you found.]
1277 attempts all from admin none succeed spanning for 32 different countries
## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:
ABovaird72. They're the only user present on every deletion day, including the two low-traffic days, and they rank at or near the top when the timing is checked fairly


The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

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
