---
title: 'Relative vs Absolute: Understanding Difference, Change & Risk'
date: '2026-06-09'
category: data-analysis
slug: relative-vs-absolute-effects
summary: Why +10% and +10 points are not the same—and how to avoid embarrassing math
  in your next deck.
lang: en
source: statfacts
cover: /static/images/covers/relative-vs-absolute.png
---

"Conversion went up 10%" can mean two very different things. It can mean 10% more than before, or 10 percentage points more. This guide shows how to tell them apart, how to judge a benchmark you found online, and how to use it in a test plan or a slide without overstating it.

## The short answer

- **Relative change** compares the new number with the old one. From 20% to 23% is a 15% relative increase.
- **Absolute change** is the plain difference. From 20% to 23% is 3 percentage points.
- Always write **both numbers and the baseline**: "from 20% to 23% (+3 points, +15% relative)".

## Relative and absolute, side by side

| Baseline | New rate | Absolute change | Relative change |
| :--- | :--- | :--- | :--- |
| 5% | 6% | +1 point | +20% |
| 20% | 23% | +3 points | +15% |
| 30% | 38% | +8 points | +26.7% |
| 50% | 51% | +1 point | +2% |

Look at the first and last rows. Both gained one point, but one sounds ten times larger. A big percentage on a small baseline can be a small real change.

The two formulas are:

- Absolute change = new rate − old rate
- Relative change = (new rate − old rate) ÷ old rate

### Turning it into people

Numbers of people are the easiest to understand. Suppose 10,000 visitors arrive each month.

- 5% to 6% means 500 to 600 sign-ups: **100 more**
- 20% to 23% means 2,000 to 2,300 sign-ups: **300 more**

The first change has the larger percentage, but the second one brings in more people.

### The same rule for risk

If a risk falls from 2 in 1,000 to 1 in 1,000, the relative drop is 50%. The absolute drop is 0.1 percentage points, or 1 person in 1,000. Both are correct. A headline that gives only "50% lower risk" leaves out how small the risk was to begin with.

## Before you trust a benchmark

Ask these five questions.

1. **What exactly changed?** "Better checkout" is not enough. You need to know which part was different.
2. **What was measured?** Clicks, orders, and revenue are not the same.
3. **Who was measured, and when?** Results from a mobile game may not fit business software.
4. **How many people were included?** A large lift from a small test is often noise.
5. **Can you open the original source?** If the link goes to a home page or a missing page, treat the number as unverified.

The fifth question catches the most problems. A number that has been copied from article to article may have no study behind it at all.

## How strong is the evidence?

| Type | What it tells you | What to watch for |
| :--- | :--- | :--- |
| Meta-analysis | The combined result of many studies | Studies may differ a lot, and failed ones may be missing |
| Controlled experiment | Whether the change caused the result there | It was one place, at one time |
| Observational study | That two things appear together | Something else may be the cause |
| Case study from a seller | That it may have worked once | Good results are more likely to be published |
| Rule of thumb | An idea to test | There may be no data behind it |

A meta-analysis is not always better than one good experiment. It depends on the studies that went into it.

## When not to use a benchmark

- **Your starting point is very different.** Cutting a 20-field form helps more than cutting a 4-field form.
- **Your users are different.** First-time shoppers and daily users behave differently.
- **One number went up and another went down.** Do not quote only the good half.
- **You need a forecast.** A benchmark shows what happened elsewhere, not what will happen to you.
- **It is a legal, medical, or hiring decision.** Ask a qualified person.

## Using a benchmark to plan an A/B test

Say your sign-up rate is 22%, and a source you checked reports a 12% to 18% relative increase.

1. **Convert it to your baseline.** 22% × 1.12 = 24.6%, and 22% × 1.18 = 26.0%. The result is not 34% to 40%.
2. **Pick one main metric.** Here, completed sign-ups.
3. **Choose the smallest change worth having.** This might be a 5% relative lift, or 22% to 23.1%. Do not simply copy the best result from the benchmark.
4. **Calculate the number of users before you start.** Smaller changes need many more users.
5. **Set a guardrail.** For example, "the share of new users who come back does not fall".
6. **Decide the end date, and do not stop early** just because the result looks good.

If the test would take many months, test a bigger change or choose a metric that happens more often.

## Quoting a number in a slide

Include four things: what changed, what moved, the size with its unit, and a link to the original source.

> A 2012 study of more than 45,000 players found that tutorials increased play time by up to 29% in the most complex of three games, but made no significant difference in the two simpler ones. (Andersen et al., CHI 2012)

This is a good quote because it also says where the effect **did not** appear.

| Avoid | Write instead |
| :--- | :--- |
| "Proven to increase sales by 10%" | "One test reported 10% more add-to-cart clicks" |
| "Conversion went up 5%" | "Conversion rose from 20% to 21% (+1 point)" |
| "Studies show…" | Name the study and link to it |

## Common questions

### Which one should I report?

Report both. If there is room for only one, give the before and after rates, such as "20% to 23%". Readers can work out the rest.

### What does "pp" mean?

It is short for percentage points, the unit for absolute change between two percentages.

### Can I add relative changes together?

No. Two increases of 10% in a row make 21%, because the second one starts from a higher number (1.1 × 1.1 = 1.21).

## Summary

Ask "**10% of what?**" every time. Find the baseline, open the source, and write the change in both ways. If you cannot open the source, treat the number as an idea to test, not as evidence.

## Source

- [Andersen et al. (2012), The Impact of Tutorials on Games of Varying Complexity](https://grail.cs.washington.edu/projects/game-abtesting/chi2012/)
