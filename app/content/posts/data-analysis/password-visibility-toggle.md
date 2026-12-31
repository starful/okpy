---
title: Does a 'show password' toggle improve form completion rates?
date: '2026-07-20'
category: data-analysis
slug: password-visibility-toggle
summary: A show password button is good practice, but no solid study proves a fixed rise in sign-ups. See what NIST and GOV.UK advise, and whether you need a strength meter.
lang: en
source: statfacts
cover: /static/images/covers/show-password-button.png
---

A "Show password" button lets people check what they typed. Usability and security guidance both support it. But **we could not find a public study showing that it raises form completion by a fixed percentage**.

Earlier versions of this page gave a 4% to 8% increase from the button. A related page gave a figure for password strength meters. When we checked the sources in December 2026, we could not trace those numbers to any study, so we removed them.

## The short answer

- **Add the button** to both sign-up and login forms.
- **Hide the password at first**, and let people choose to show it.
- **Allow pasting and password managers.** This matters as much as the button.
- **A strength meter is optional.** It can lead to longer passwords, but a strict one can also annoy people.

## What the guidance says

| Source | What it says |
| :--- | :--- |
| NIST (US standards agency) | Sites should offer an option to display the password while it is typed |
| GOV.UK Design System | Hide the password by default, with a "Show" button |
| Nielsen Norman Group | People make more errors and feel less sure when they cannot see what they type |
| web.dev (Google) | Add a "Show password" toggle so people can check their entry |

These are recommendations from experts and standards. They explain **why** the button helps, but not **how much** it changes sign-ups.

## Do you also need a strength meter?

A strength meter rates a password while someone creates it. The best-known study tested 14 meters with 2,931 people in 2012.

| Question | Result |
| :--- | :--- |
| Were passwords longer? | Yes, with many kinds of meters |
| Were they much harder to crack? | Only with meters that scored strictly |
| What was the cost? | With strict meters, people took longer and were more likely to find the meter annoying |

The study measured passwords, not how many people finished a sign-up form.

NIST does not ask for a meter. It asks sites to do these things instead:

- Require at least **15 characters** when the password is the only way to log in, or at least 8 when it is used with a second step
- Accept long passwords, at least up to 64 characters
- Check new passwords against a list of common and leaked ones, and explain why one was rejected
- **Not** force a mix of letters, numbers, and symbols
- **Not** ask people to change passwords on a schedule

So a short, clear hint such as "Use 15 or more characters. A few random words work well." is often more useful than a colored bar.

## How to build the button

```html
<label for="new-password">Password</label>
<input type="password" id="new-password" name="password"
       autocomplete="new-password" aria-describedby="pw-hint">
<button type="button" id="toggle" aria-controls="new-password"
        aria-label="Show password">Show</button>
<p id="pw-hint">Use 15 or more characters.</p>
```

```js
const input = document.getElementById("new-password");
const button = document.getElementById("toggle");

function setVisible(visible) {
  input.type = visible ? "text" : "password";
  button.textContent = visible ? "Hide" : "Show";
  button.setAttribute("aria-label", visible ? "Hide password" : "Show password");
}

button.addEventListener("click", () => setVisible(input.type === "password"));
input.form?.addEventListener("submit", () => setVisible(false));
```

- **Use `type="button"`.** Without it, the button may submit the form.
- **Use a word, not only an eye icon.** "Show" and "Hide" are easier to understand.
- **Hide the password again when the form is sent.** GOV.UK recommends this.
- On a login form, use `autocomplete="current-password"` instead of `new-password`.

## Mistakes to avoid

- **Blocking paste.** Password managers may need it, and it can also fail the WCAG 2.2 rule on accessible login.
- **Asking for the password twice.** GOV.UK says a second field is not necessary when people can show the password.
- **Showing the password by default.** The person may not be in a private place.
- **Saying which part of a login was wrong.** Do not reveal whether it was the username or the password.

## How to test it

1. Compare the form with the button and the same form without it.
2. For sign-up, use **completed sign-ups ÷ people who started the form**.
3. For login, use **successful logins ÷ people who tried**.
4. Also watch password errors and "Forgot password" clicks.
5. Test the button and the strength meter separately. If you add both at once, you will not know which one made the difference.

Never record the password itself in your analytics or session recordings.

## Common questions

### Is it safe to show a password?

It is safe enough when the person chooses it. The main risk is someone looking at the screen, so hide it by default.

### Should the login form have the button too?

Yes. Typing errors happen there as well, especially on phones.

### Should I remove my strength meter?

Not without a test. Check that it does not reject a long, unusual password just because it has no symbol.

## Summary

Add a "Show" button, allow pasting, and ask for length instead of symbols. These choices have solid guidance behind them. For the effect on your own sign-ups, run a test.

## Sources

- [NIST SP 800-63B: passwords](https://pages.nist.gov/800-63-4/sp800-63b.html)
- [GOV.UK Design System: password input](https://design-system.service.gov.uk/components/password-input/)
- [Nielsen Norman Group: Stop Password Masking](https://www.nngroup.com/articles/stop-password-masking/)
- [web.dev: sign-in form best practices](https://web.dev/articles/sign-in-form-best-practices)
- [Ur and others: The effect of strength meters on password creation (2012)](https://www.usenix.org/conference/usenixsecurity12/technical-sessions/presentation/ur)
- [W3C: accessible authentication](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html)
