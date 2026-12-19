# Semyon Morgunov

I build small, useful tools around privacy, monitoring and security. Most of the projects below are live and maintained; the table says which are open source and when each was last updated.

[Claude Code](https://claude.com/claude-code) writes the code; the product decisions are mine.

[s.morgunov.tech](https://s.morgunov.tech/en/) · [LinkedIn](https://www.linkedin.com/in/semyon-morgunov/) · ask@morgunov.tech · Tashkent

## Projects

<!-- projects:start -->
| Project | What it does | For whom | Code | Updated |
|---|---|---|---|---|
| **[TofsDevOps](https://github.com/morgunovtech/Tofs_DevOps_bot)** | Website monitoring for people who have never heard of DNS or a 502. If your site goes down, its certificate is about to expire or search engines and AI assistants stop seeing it, the bot tells you first and explains in plain words what to do. It fixes what it can and stays quiet while all is well. | Owners of small sites and pet projects without a DevOps person | [Open source](https://github.com/morgunovtech/Tofs_DevOps_bot) · MIT | 2026‑12‑18 |
| **[Found You](https://foundyou.morgunov.tech/en/)** | A photo check before you post: what a picture gives away — the place, the time, your phone and the people in it. The app makes a clean copy, and the file never leaves your device. | Anyone who shares photos online | [Open source](https://github.com/morgunovtech/FoundYou) · MIT | 2026‑12‑18 |
| **[Fingerprint](https://fprint.morgunov.tech/en/)** | A browser privacy check: what gets learned about you while a website opens — six steps from switching on your laptop to a loaded page, on your real data and in plain words, and what to do at each step. | Non-technical people who want to see who learns what about them online | [Open source](https://github.com/morgunovtech/Fingerprint) · MIT | 2026‑12‑18 |
| **[SocialTracker](https://github.com/morgunovtech/social-tracker-bot)** | A free, open-source Telegram bot for people who want to run their social media without getting stuck in it: it tracks your audience on Telegram, YouTube, Instagram, LinkedIn and GitHub, spots signs of a hijack and your email in data breaches, checks comments and suspicious links, and shows how people and AI find you. Quiet while all is well. | Creators and professionals who want a public presence without living in the feed | [Open source](https://github.com/morgunovtech/social-tracker-bot) · MIT | 2026‑12‑17 |
| **[inReach → Telegram](https://github.com/morgunovtech/inreach-telegram)** | Messages and positions from a Garmin inReach in a private Telegram group, without the Messenger app or a phone: a Cloudflare Worker adds a live location while tracking, a pinned cost estimate and a silence watch for the trip. Not an SOS replacement. | Hikers and travellers with an inReach whose family follows them in Telegram | [Open source](https://github.com/morgunovtech/inreach-telegram) · MIT | 2026‑12‑15 |
| **[morgunov.tech](https://s.morgunov.tech/en/)** | My site: zero-build pages, an edge CMS on Cloudflare Pages, KV and R2, and the design system the other projects share. | People who want to know who I am or work with me | [Open source](https://github.com/morgunovtech/about-me-page) · MIT | 2026‑12‑18 |
| **Lenses** | CLI that audits a person's public digital footprint through six perception lenses. | People checking how they look online | Closed source | 2026‑12‑07 |
<!-- projects:end -->

<sub>Updated is the day of the last commit on the project's main branch, read from the GitHub API every day for the open-source rows; the closed-source row is updated by hand.</sub>

## How I build

- **Silent when healthy.** My tools speak up only when something needs you, and every alert says what to do next.
- **Privacy by default.** Nothing leaves your device unless the feature can't work otherwise, and the README says exactly what does.
- **Small stacks.** Python and Telegram for bots that run on their own; vanilla JS or TypeScript on Cloudflare for the web; SQLite at most.
- **Shipped properly.** Every repository has CI, Dependabot and secret scanning, and every change goes through a pull request.

The long version, with links to the pull requests behind each point: [HOW-I-BUILD.md](HOW-I-BUILD.md) · [по-русски](HOW-I-BUILD.ru.md).

## Contributions

What I have sent to other people's projects — code, device data, documentation, bug reports, guides, a RIPE Atlas probe — with a link that proves each row and the project's own status for it: [CONTRIBUTIONS.md](CONTRIBUTIONS.md). The list updates itself every day.
