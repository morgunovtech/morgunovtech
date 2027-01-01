# Semyon Morgunov

I build small tools for everyday problems: a website that goes down while you sleep, a Telegram message you forget to answer, a photo that reveals more than you intended. They are free and open source under the MIT licence unless a row says otherwise. Each project's page says what you need to run it, what may cost money and what it cannot do.

[Claude Code](https://claude.com/claude-code) writes the code; the product decisions are mine.

[s.morgunov.tech](https://s.morgunov.tech/en/) · [LinkedIn](https://www.linkedin.com/in/semyon-morgunov/) · ask@morgunov.tech · Tashkent

## Projects

<!-- projects:start -->
| Project | What it does | For whom | Updated |
|---|---|---|---|
| **[TofsDevOps](https://github.com/morgunovtech/Tofs_DevOps_bot)** | Watches your website, tells you in plain words what broke and what to do, and fixes what it can. | Owners of small sites without a DevOps person | 2026‑12‑29 |
| **[SocialTracker](https://github.com/morgunovtech/social-tracker-bot)** | Tracks your audience, signs of a hijacked account and comments across your social media, in one Telegram bot. | Creators who don't want to live in the feed | 2026‑12‑30 |
| **[tg-inbox](https://github.com/morgunovtech/tg-inbox)** | Zero Inbox in Telegram: Claude shows who is waiting for you and drafts the replies; nothing is sent until you approve it. | Managers whose work runs in Telegram | 2026‑12‑29 |
| **[inReach → Telegram](https://github.com/morgunovtech/inreach-telegram)** | Garmin inReach messages and live location in a private Telegram group. Not an SOS replacement. | Hikers whose family follows them in Telegram | 2027‑01‑01 |
| **[Found You](https://foundyou.morgunov.tech/en/)** · [code](https://github.com/morgunovtech/FoundYou) | Shows what a photo gives away and makes a clean copy; the photo is never uploaded. | Anyone who shares photos online | 2027‑01‑01 |
| **[Fingerprint](https://fprint.morgunov.tech/en/)** · [code](https://github.com/morgunovtech/Fingerprint) | Shows on your own data what gets learned about you while a website opens, and what to do about it. | Non-technical people curious about their privacy | 2026‑12‑31 |
| **[TidyHome](https://github.com/morgunovtech/tidyhome)** | Looks after a ZimaOS server at night: updates apps with a way back, watches the disks, clears Docker leftovers; the home screen shows how it is. Unofficial. | Owners of a home server on ZimaOS | 2027‑01‑01 |
| **[Review Kit](https://github.com/morgunovtech/review-kit)** | Four instruction files with which an AI assistant checks your website or app and reports in plain language; no terminal needed. | People who run a small product themselves | 2026‑12‑25 |
<!-- projects:end -->

<sub>Updated is the day of the last commit on the project's main branch, read from the GitHub API every day.</sub>

## How I build

- **Silent when healthy.** The bots speak up when something needs you, and an alert says what to do next.
- **Privacy by default.** Nothing leaves your device unless the feature can't work otherwise, and the README says exactly what does.
- **Small stacks.** Python and Telegram for bots that run on their own; vanilla JS or TypeScript on Cloudflare for the web; SQLite at most.
- **Shipped properly.** Every repository has CI, Dependabot and secret scanning, and every change goes through a pull request.

The long version, with links to the pull requests behind each point: [HOW-I-BUILD.md](HOW-I-BUILD.md) · [по-русски](HOW-I-BUILD.ru.md).

## Contributions

What I have sent to other people's projects — code, device data, documentation, bug reports, guides, a RIPE Atlas probe — with a link that proves each row and the project's own status for it: [CONTRIBUTIONS.md](CONTRIBUTIONS.md). The list updates itself every day.
