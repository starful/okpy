---
title: Do Checkout Progress Bars Work? What the Evidence Shows
date: '2026-06-29'
category: data-analysis
slug: progress-bar-checkout
summary: A progress bar helps shoppers see where they are, but there is little solid proof that it raises sales. See what research says, how to design one, and what to fix first.
lang: en
source: statfacts
cover: /static/images/covers/checkout-progress-bar.png
seo_title: Do Checkout Progress Bars Work? What the Evidence Shows
description: A progress bar helps shoppers see where they are, but there is little solid proof that it raises sales. See what research says, how to design one, and what to fix first.
seo_description: A progress bar helps shoppers see where they are, but there is little solid proof that it raises sales. See what research says, how to design one, and what to fix first.
---

A progress bar at the top of a checkout shows shoppers which step they are on and how many are left. It is a sensible thing to add to a checkout with several pages. But **we could not find a solid public study showing that it raises completed orders by a fixed percentage**.

An earlier version of this page gave a 4% to 10% increase. When we checked its sources in December 2026, we could not trace that number to any study, so we removed it.

## The short answer

- **Add one** if your checkout has several pages. It helps people find their place.
- **Do not expect it to fix abandonment** by itself.
- **Fix bigger problems first**: surprise costs, forced accounts, and too many form fields.
- If you want to know the effect on your sales, **test it on your own site**.

## What research says

The closest strong evidence comes from online surveys, not from shops. A meta-analysis combined 32 randomized experiments on progress indicators in web surveys.

| Type of progress bar | Result |
| :--- | :--- |
| Moves at a steady speed | No significant help in reducing drop-offs overall |
| Fast at first, then slower | Fewer people dropped out |
| Slow at first, then faster | More people dropped out |

So a progress bar can even hurt if the start feels slow. A survey is not a checkout, though. Shoppers want the product at the end, so the result may be different.

## What to fix first

Baymard Institute asked US online shoppers why they left during checkout. Leaving out people who were only browsing, the main reasons were:

| Reason | Share |
| :--- | :--- |
| Extra costs were too high | 40% |
| Delivery was too slow | 20% |
| Did not trust the site with card details | 19% |
| Had to create an account | 18% |
| Checkout was too long or complicated | 17% |

A progress bar speaks only to the last one, and only partly. Baymard also says that **the number of form fields matters more than the number of steps**. Hiding 20 fields behind a neat three-step bar does not make the work smaller.

A better order is:

1. Show the full cost, including shipping, as early as you can
2. Let people buy without an account
3. Remove fields you do not need
4. Then add a clear progress bar

## How to design a good one

- **Use names, not only numbers.** "Shipping, Payment, Review" says more than "1, 2, 3".
- **Be honest.** Do not show three steps if "Payment" is really three pages.
- **Let people go back** to a finished step without losing what they typed.
- **Do not use color alone** to show the current step. Add bold text or a check mark.
- **Keep it small on phones.** "Step 2 of 3: Payment" is enough.
- **Say it in the page title and heading too.** W3C recommends this because screen reader users hear the title first.

```html
<title>Step 2 of 3: Payment – Example Shop</title>
...
<h1>Payment (Step 2 of 3)</h1>
```

## When you can skip it

- The whole checkout fits on one short page
- There are only two steps, and the button already says what comes next
- The number of steps changes for each person, and you cannot show it correctly

## How to test it

1. Send half of the shoppers who start checkout to the version with the bar, and half to the version without it.
2. Use **completed orders ÷ started checkouts** as the main metric.
3. Work out how many shoppers you need before you start.
4. Check phones and computers separately, but decide on the total.
5. Also watch errors and the number of people who go back a step.

Test only the bar. If you also remove two fields, you will not know which change made the difference.

## Common questions

### How many steps should a checkout have?

There is no perfect number. Baymard found an average of 5.1 steps in 2024. Focus on the number of fields people must fill in.

### Is a percentage bar better than step names?

For a checkout, step names are usually clearer. People want to know what is coming, not that they are "60% done".

### Should I remove a progress bar I already have?

Not without a reason. If it is correct and easy to read, it still helps people find their place.

## Summary

A progress bar is good **orientation**, not a proven sales tool. Show clear step names, keep them honest, and spend your first effort on costs, accounts, and form fields.

## Sources

- [Villar, Callegaro, and Yang: meta-analysis of progress indicators in web surveys](https://research.google/pubs/where-am-i-a-meta-analysis-of-experiments-on-the-effects-of-progress-indicators-for-web-surveys/)
- [Baymard Institute: cart abandonment reasons](https://baymard.com/blog/cart-abandonment-rate)
- [Baymard Institute: checkout steps and form fields](https://baymard.com/research-articles/checkout-flow-average-form-fields)
- [W3C: multi-page forms](https://www.w3.org/WAI/tutorials/forms/multi-page/)
