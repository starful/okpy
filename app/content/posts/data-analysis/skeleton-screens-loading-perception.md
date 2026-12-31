---
title: Do skeleton screens significantly improve user satisfaction with perceived
  loading times?
date: '2026-07-08'
category: data-analysis
slug: skeleton-screens-loading-perception
summary: Skeleton screens can make a wait feel easier, but studies disagree and they do not speed up the page. See when to use one, how to build it, and how to test it.
lang: en
source: statfacts
cover: /static/images/covers/skeleton-screens.png
---

Skeleton screens are the gray boxes you see while a page loads. They can make a wait **feel** easier, but the evidence is mixed, and **they do not make the page load faster**.

Earlier versions of this page and a related page gave a 15% to 28% rise in satisfaction and a 10% to 20% drop in bounce rate. When we checked the sources in December 2026, we could not trace those numbers to any study, so we removed them.

## The short answer

- **Use a skeleton** when a whole page or a large area takes a few seconds, and you know its layout.
- **Use a spinner** when one small part is loading.
- **Use a progress bar** when the wait is 10 seconds or more.
- **Show nothing special** when the wait is under 1 second.
- Make the page faster first. A skeleton only covers the wait that is left.

## What research says

| Source | What it found |
| :--- | :--- |
| Mejtoft and others, 2018 | On average, skeleton screens scored higher for perceived speed and ease of navigation |
| Viget, 2017 | In a small test, the skeleton felt longer than a spinner |
| Nielsen Norman Group | Skeletons can make a wait seem shorter and show what is coming |

The first is an academic paper, and we read only its published summary. The second is a company test with a few dozen people per version, and we could not open the full article again when we checked. The third is expert advice, not a measured effect.

So it is fair to say "a skeleton may help." It is not fair to promise a fixed percentage.

## Which loading sign to use

These are the time limits that Nielsen Norman Group suggests.

| Wait | What to show |
| :--- | :--- |
| Under 1 second | Nothing. A quick flash can annoy people |
| About 2 to 10 seconds, full page | Skeleton screen |
| About 2 to 10 seconds, one small part | Spinner |
| 10 seconds or more | Progress bar that shows how much is left |

For uploads, downloads, and file conversion, use a progress bar. There is no page layout to preview, so a skeleton makes no sense there.

## How to build a good one

- **Match the real layout.** Use the same number of columns, and boxes of about the same size.
- **Reserve the real space.** If content jumps when it arrives, people lose their place. This also hurts Cumulative Layout Shift (CLS), and Google's web.dev calls 0.1 or less a good score.
- **Do not show only a header and an empty page.** Nielsen Norman Group advises against this type.
- **Keep movement gentle.** Turn it off for people who ask for less motion.
- **Plan for failure.** If loading fails, replace the skeleton with a message and a retry button.

```html
<div class="card" aria-busy="true">
  <div class="sk sk-image" aria-hidden="true"></div>
  <div class="sk sk-line" aria-hidden="true"></div>
  <p class="visually-hidden" role="status">Loading articles</p>
</div>
```

```css
.sk { background: #e5e5e5; border-radius: 6px; }
.sk-image { aspect-ratio: 16 / 9; }
.sk-line { height: 1em; margin-top: 12px; }

@media (prefers-reduced-motion: no-preference) {
  .sk { animation: pulse 1.5s ease-in-out infinite; }
}
@keyframes pulse { 50% { opacity: 0.5; } }
```

The gray boxes are hidden from screen readers, and one short message says that the content is loading. `visually-hidden` is a class you add yourself to hide text only from the screen. When the content is ready, remove the skeleton and set `aria-busy` to `false`.

## How to test it

1. Show the skeleton to half of your visitors and your current loading sign to the other half.
2. Keep the real loading time the same in both groups.
3. Choose one main metric before you start, such as the share of people who leave before the content appears.
4. If you want to know how the wait feels, ask people right after it. Clicks alone cannot tell you.
5. Look at slow connections separately. Fast visitors hardly see the skeleton.

## Common questions

### Does a skeleton screen improve page speed?

No. The data takes just as long to arrive. A skeleton with the right size can prevent layout jumps, but it does not shorten the wait.

### Can a skeleton make things worse?

Yes. It can look broken if it stays too long, and it can confuse people if the real page looks different.

### Should every page have one?

No. Start with one slow page that has a steady layout, such as a list or a dashboard.

## Summary

A skeleton screen is a good placeholder for a full page that takes a few seconds. Treat it as a way to explain the wait, not as a proven way to raise satisfaction or cut bounces. Speed up the page first, then test.

## Sources

- [Nielsen Norman Group: Skeleton Screens 101](https://www.nngroup.com/articles/skeleton-screens/)
- [Nielsen Norman Group: Progress indicators](https://www.nngroup.com/articles/progress-indicators/)
- [Mejtoft and others: The effect of skeleton screens (2018)](https://doi.org/10.1145/3232078.3232086)
- [Viget: A Bone to Pick with Skeleton Screens](https://www.viget.com/articles/a-bone-to-pick-with-skeleton-screens/)
- [web.dev: Cumulative Layout Shift](https://web.dev/articles/cls)
