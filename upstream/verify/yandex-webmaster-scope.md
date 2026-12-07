# yandex-webmaster-scope (checked 2026-12-07)

Vendor docs read:
- https://yandex.ru/dev/webmaster/doc/ru/tasks/how-to-get-oauth: «укажите webmaster:hostinfo и webmaster:verify». The page does not explain what either right does and has no feedback link.
- https://yandex.ru/dev/webmaster/doc/ru/troubleshooting.md: «Если вы не нашли ответ на свой вопрос в документации, задайте его через форму ниже»; the form is an iframe `https://forms.yandex.ru/surveys/2201/?&iframe=1`. This is the API support form.

Our records:
- `~/SocialBot/CHANGELOG.md:436-438` (1.19.1): hostinfo alone: site list answers, popular queries 403 `ACCESS_FORBIDDEN`; Yandex's guide asks both; `webmaster:verify` also lets the token add sites.
- `~/SocialBot/bot/reputation/yandex.py:5-7` (comment), `:43` (`ACCESS_FORBIDDEN` -> "yandex_rights"). Date 2026-11-30 is from the comment/handoff.

Caveats: that verify allows adding sites is from our CHANGELOG, not from the vendor page (not quoted in the draft as a vendor claim). Yandex's docs do not list a read-only scope; I did not check the API reference for one. Draft asks for it as a request, not a bug.
