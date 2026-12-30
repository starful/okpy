---
title: 'Sticky Add to Cart Buttons on Mobile: Do They Help?'
date: '2026-07-25'
category: data-analysis
slug: floating-add-to-cart-conversion
summary: 'Published tests of sticky Add to Cart buttons disagree: some show a lift, one shows none. See when a sticky button helps, how to design it, and how to test it.'
lang: en
source: statfacts
cover: /static/images/covers/sticky-add-to-cart.png
description: 'Published tests of sticky Add to Cart buttons disagree: some show a lift, one shows none. See when a sticky button helps, how to design it, and how to test it.'
seo_title: 'Sticky Add to Cart Buttons on Mobile: Do They Help?'
seo_description: 'Published tests of sticky Add to Cart buttons disagree: some show a lift, one shows none. See when a sticky button helps, how to design it, and how to test it.'
---

A sticky "Add to Cart" button stays at the bottom of the phone screen while the shopper scrolls. It can help on long product pages, but **it does not always raise sales**. Published tests give different answers, and most come from companies that sell store tools or services.

An earlier version of this page gave a 7% to 14% increase. When we checked its sources in December 2026, we could not trace that number to any study, so we removed it.

## The short answer

- **Worth testing** if your main button scrolls out of sight on a long page.
- **Probably little help** if the page is short, or if shoppers need time to compare and decide.
- **Measure orders, not only clicks.** A button that is always visible will collect more taps, but taps are not sales.

## What published tests report

| Test | Result | Keep in mind |
| :--- | :--- | :--- |
| Zipify, mobile sales page (2021) | About 10% more add-to-cart clicks and 9% more orders | Published by a company that sells page-building tools |
| Convertibles, product page of a whisky subscription | No lift: revenue per visitor was 2.9% lower, close to a tie (203 and 209 orders) | A small test at one shop |
| Convertibles, home page of the same shop | Conversion rate up 20.4% | The bar led to the product page, so it did a different job |

These are single cases, not an average you can expect. Successful tests are also more likely to be published than failed ones.

The second and third rows are the most useful. **The same shop and the same design gave different results on different pages.** The place and the reason for the button matter more than the button itself.

## Why it can help

On a phone, shoppers scroll down to read the details, reviews, and delivery terms. When they are ready, the button is far above them. A sticky button saves the trip back.

It solves only that problem. It does not help with a price that is too high, unclear sizes, or a delivery date that is too late.

### Good signs

- The product page is several screens long on a phone
- There are few options to choose
- Many shoppers scroll past the main button and come back up

### Bad signs

- The main button is almost always visible
- Shoppers must choose a size, a color, and a plan first
- The bottom of the screen already has a menu, a chat button, or a cookie notice

## How to design it

1. **Show it only after the main button has left the screen.** Two identical buttons at once are confusing.
2. **Show the price and the chosen option** next to the button, such as "Blue, M".
3. **If no size is chosen, open the size list** instead of showing an error.
4. **Show when it is sold out.** Do not leave an active button.
5. **Keep it thin.** It takes space away from the content.
6. **Do not cover other things.** Check it together with the chat button, the cookie notice, and the keyboard.

### Keep it usable for everyone

People who move through a page with a keyboard must be able to see where they are. A sticky bar can hide the selected link or field. WCAG 2.2 has a rule about this, called "Focus Not Obscured". Adding some space at the bottom of the page helps.

```css
html {
  scroll-padding-bottom: 88px; /* a little more than the bar height */
}

.sticky-cart {
  position: fixed;
  inset: auto 0 0 0;
  padding: 12px 16px calc(12px + env(safe-area-inset-bottom));
}
```

The last part keeps the button above the home bar on newer phones.

## Does this work for other buttons?

The same idea is used for "Sign up", "Book", and "Get the app" buttons on landing pages. The same caution applies.

- Use **one** action. Two or three sticky buttons compete with each other.
- Say what happens next, such as "See available dates".
- Count the final result, such as finished bookings, not only clicks.

## How to test it

1. Test on phones only, and on one type of page.
2. Use **orders per visitor** as the main metric. Watch add-to-cart clicks as a second one.
3. Calculate the number of visitors you need before you start.
4. Run it for full weeks, because weekdays and weekends differ.
5. Check returns and canceled orders too. Easy taps can include mistakes.

If clicks go up and orders do not, the button has only moved the clicks to a new place.

## Common questions

### Should I use it on computers too?

Test it separately. Screens are larger, and going back to the button is easier, so the reason to add it is weaker.

### Top or bottom of the screen?

On phones, the bottom is easier to reach with a thumb. Make sure it does not sit on top of the browser's own controls.

### Does it slow the page down?

A simple button should not. An app or plug-in that loads extra code might, so check the speed before and after.

## Summary

A sticky button fixes one problem: **the button is too far away when the shopper is ready**. If you have that problem, test it and count orders. If you do not, work on the price, the delivery information, and the photos first.

## Sources

- [Zipify: mobile sticky button split test](https://zipify.com/mobile-sticky-button-split-test-results/)
- [Convertibles: sticky add to cart tests](https://convertibles.dev/blogs/optimization/does-sticky-add-to-cart-increase-conversions)
- [W3C: Focus Not Obscured (WCAG 2.2)](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html)
