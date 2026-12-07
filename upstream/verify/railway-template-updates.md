# railway-template-updates (checked 2026-12-07)

Vendor docs read:
- https://docs.railway.com/guides/templates, table «Template updates»: «Receive notifications when templates you've deployed have been updated by their maintainers.» Links to /templates/updates.
- https://docs.railway.com/templates/updates: «If an upstream update is available, you will receive a notification.»; «Updates are opt-in, you control when to apply them.»; Railway «monitors the template's source repository for changes». The page does not mention Settings > Source > Upstream Repo, «Check for updates», or the «latest version» wording.

Our records:
- `~/SocialBot/CHANGELOG.md:319-320` (1.20.3): project stays on its version, settings say «You're on the latest version of this repository» until asked; new version shows after Settings > Source > Upstream Repo > «Check for updates» («New version of the upstream repo available!» > «Update» > «Yes»); checked live 1.20.1 -> 1.20.2.

Premise note: the handoff says the docs "said otherwise" about us; the docs promise a notification. Whether a notification was actually shown is NOT recorded anywhere, so the draft says only "did not offer the update by itself" and asks whether a notification is expected. The station.railway.com category names are not verified (needs login).
