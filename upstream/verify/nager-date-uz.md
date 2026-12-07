# Verify: nager-date-uz (handoff 1.1)

Date: 2026-12-07 (UTC 2026-12-06 21:xx). Machine: macOS 27.2.1 arm64.
SCRATCH = `<session scratchpad>/nager`.
Upstream clone: SCRATCH/Nager.Date, base `origin/main` = `39f683017c3ed49783a84ff142877e49dd95801e` (2026-11-30, "Dominican Republic - Adjust holidays (#1229)").
Branch: `uzbekistan-holiday-provider`, one commit `0edd6e9`, unpushed.

Result: the provider (7 fixed holidays from Labour Code art. 208) builds and passes all tests. One handoff premise does not hold: the project **does** have Hijri support and a hardcoded-by-year precedent (Türkiye, Egypt, Mali). The README still states Islamic holidays are not included, 33+ providers keep them as TODO, Kazakhstan included; so the draft keeps them as TODO and offers a follow-up lookup table (the maintainer suggested exactly that in #1187). FoundYou: fixed dates match the law; the 2027 Ramazon hayit entry is not backed by an Uzbek announcement.

## 1. Live API has no UZ data

```
$ curl -sS -o /dev/null -w "%{http_code} %{size_download}\n" https://date.nager.at/api/v3/PublicHolidays/2026/UZ
204 0
$ curl -sS -o /dev/null -w "%{http_code} %{size_download}\n" https://date.nager.at/api/v3/PublicHolidays/2026/KZ
200 2530
$ curl -sS https://date.nager.at/api/v3/AvailableCountries | python3 -c "...count, 'UZ' in codes, 'KZ' in codes"
204 False True
```

## 2. Legal basis (lex.uz)

```
$ curl -sSL -A 'Mozilla/5.0' https://lex.uz/docs/6257288      -> 200, 4259501 bytes (official Uzbek text, Cyrillic)
$ curl -sSL -A 'Mozilla/5.0' https://lex.uz/ru/docs/6257291   -> 200, 4275105 bytes (Russian)
$ curl -sSL https://lex.uz/en/docs/6257291                    -> same Russian document, no English text ("Article 208" not found)
```
HTML stripped to text with a short Python script (SCRATCH/lex/*.txt).

Document header (Russian page): `28.10.2022. Трудовой кодекс Республики Узбекистан` ... `Дата вступления в силу 30.04.2023`.

Article anchors (from the HTML, `<div name="6262941" id="6262941">Статья 208. Праздничные нерабочие дни</div>`):
- Uzbek: https://lex.uz/docs/6257288#6262819
- Russian: https://lex.uz/ru/docs/6257291#6262941

Article 208, Russian text (decisive lines):
```
Статья 208. Праздничные нерабочие дни
Праздничными нерабочими днями являются:
1 января — Новый год;
8 марта — День женщин;
21 марта — Праздник Навруз;
9 мая — День памяти и почестей;
1 сентября — День Независимости;
1 октября — День учителя и наставника;
8 декабря — День Конституции Республики Узбекистан;
первый день религиозного праздника «Руза хайит» (Ийд-ал-Фитр);
первый день религиозного праздника «Курбан хайит» (Ийд-ал-Адха).
При совпадении выходного дня с праздничным нерабочим днем выходной день переносится на рабочий день, следующий после праздничного нерабочего дня. При этом при выполнении в праздничные нерабочие дни работ, приостановка которых невозможна по производственно-техническим и организационным условиям (непрерывно действующее производство, ежедневное обслуживание населения, работа вахтовым методом и другие), перенос выходных дней не производится.
В целях рационального использования работниками выходных и праздничных нерабочих дней выходные дни могут переноситься на другие дни указом Президента Республики Узбекистан.
```

Article 208, official Uzbek text (Cyrillic):
```
208-модда. Ишланмайдиган байрам кунлари
Қуйидаги кунлар ишланмайдиган байрам кунларидир:
1 январь — Янги йил;
8 март — Хотин-қизлар куни;
21 март — Наврўз байрами;
9 май — Хотира ва қадрлаш куни;
1 сентябрь — Мустақиллик куни;
1 октябрь — Ўқитувчи ва мураббийлар куни;
8 декабрь — Ўзбекистон Республикаси Конституцияси куни;
Рўза ҳайит (Ийд ал-Фитр) диний байрамининг биринчи куни;
Қурбон ҳайит (Ийд ал-Адҳа) диний байрамининг биринчи куни.
Дам олиш куни ишланмайдиган байрам кунига тўғри келган тақдирда, дам олиш куни байрамдан кейинги иш кунига кўчирилади. ...
```

Weekend rule: yes, but it is the **weekly day off** that moves to the next working day after the holiday (not for continuous operations); part 3 lets a presidential decree move days off.

Has the list changed recently? No amendment note on article 208:
```
$ grep -n '208' 6257288.txt | head        # Uzbek text: only TOC line 291 and the article itself (4636); no "(208-модда ... таҳририда)" note
$ sed -n 4630,4675p 6257291.txt | grep -i 'редакц\|изменен\|дополн'   -> (nothing)
$ sed -n 4630,4675p 6257288.txt | grep -i 'таҳрир\|ўзгартир\|қўшимча' -> (nothing)
```
The code's amendment list on the Uzbek page runs to `13.11.2026 й., 03/26/1189/1128-сон` (current edition), none touching art. 208.

Previous code, same list: Labour Code of 21.12.1995, "Акт утратил силу 30.04.2023", article 131 (https://lex.uz/ru/docs/145261#146332):
```
Статья 131. Праздничные (нерабочие) дни
1 января — Новый год; 8 марта — День женщин; 21 марта — Праздник Навруз;
9 мая — День Памяти и Почестей; (... в редакции Закона ... от 15 апреля 1999 года № 772-I ...)
1 сентября — День Независимости;
1 октября — День учителя и наставника; (статья 131 дополнена ... Законом ... от 27 декабря 1996 года № 367-I ...)
8 декабря — День Конституции;
первый день ... «Руза хайит» (Ийд-ал-Фитр); первый день ... «Курбан хайит» (Ийд-ал-Адха)».
```
So the fixed dates are the same for every year since 1999; the tests' 2020–2027 range is covered by law.

## 3. Hayit dates (for the PR note and the FoundYou check)

Presidential resolutions on president.uz (curl, 200):
```
https://president.uz/ru/lists/view/9019  "О праздновании священного Рамазан хайита", 18.03.2026, Постановление Президента
  1. Принять к сведению информацию Управления мусульман Узбекистана о совпадении в текущем году первого дня Рамазан хайита с 20 марта - пятницей, широко отметить 20 марта 2026 года ...
https://president.uz/ru/lists/view/9233  "О праздновании священного Курбан хайита", 20.05.2026, Постановление Президента
  1. Принимая во внимание информацию Управления мусульман Узбекистана о совпадении в 2026 году первого дня священного Курбан хайита с 27 мая – средой ...
  2. a) согласно статье 208 Трудового кодекса первый день Курбан хайита установлен нерабочим праздничным днем;
```
2027: two web searches (Uzbek and Russian: "Ramazon hayit 2027 9 mart Oʻzbekiston musulmonlari idorasi", "Рамазан хайит 2027 дата Узбекистан Управление мусульман 9 марта") and a third for the 2027 day-off calendar found **no announcement by the Muslim Board of Uzbekistan or president.uz**. The only "9 March 2027" source found is Kazakhstan's:
```
WebFetch https://rus.azattyq-ruhy.kz/society/117936-ramazan-i-kurban-ait-dumk-utverdilo-daty-na-2027-god/amp
  "Ночь предопределения ожидается в ночь с 5 на 6 марта, а Ораза айт - 9 марта."  (published 19.10.2026; DUMK = Spiritual Administration of Muslims of Kazakhstan; marked preliminary)
```

## 4. How Nager.Date handles Islamic holidays

```
$ sed -n 118,120p README.md
## Limitation Regarding Islamic Holidays
Some Islamic holidays (e.g., Eid al-Fitr, Eid al-Adha) are based on the Islamic lunar calendar ... these dates cannot be reliably calculated in advance. Therefore, such holidays are not included in this project.

$ grep -l -i 'TODO.*\(islamic\|hijri\|eid\)' src/Nager.Date/HolidayProviders/*.cs | wc -l
33
$ grep -n TODO src/Nager.Date/HolidayProviders/KazakhstanHolidayProvider.cs
28:            //TODO: Last day of Hajj -> Islamic calendar
```
Exceptions (contradict the handoff premise "no Hijri support, no hardcoded precedent"):
- `TuerkiyeHolidayProvider.cs`: `HijriCalendar` + `_hijriAdjustments` table with `IsVerified` (git: #1058, #1124, 2026-07).
- `EgyptHolidayProvider.cs`: `year switch` with hardcoded dates 2021–2026 (lines 107, 150, ...; #1121, 2026-07-27).
- `MaliHolidayProvider.cs`: `HijriCalendar`, "(Roughly Date)", with `// TODO: Implement Hijri adjustment mechanism`.

Maintainer on the open issue #1187 "Morocco - Islamic holidays" (2026-10-30):
```
$ gh issue view 1187 --repo nager/Nager.Date --json comments --jq '.comments[].body'
tinohager: Maybe we can solve this with a lookup table, like this. .../MongoliaHolidayProvider.cs#L233  Or like this .../TuerkiyeHolidayProvider.cs#L177
```
And on #758 (Albania, 2025): "The holiday is based on the Islamic calendar and cannot be calculated in advance..."
Decision for this PR: TODO (README rule, Kazakhstan neighbour, handoff instruction); lookup table offered as a follow-up.

Observed rules: neighbours with the same "day off moves" labour-code rule do not use `ObservedRuleSet`:
```
Russia observed=0  Kazakhstan observed=0  Belarus observed=0  Ukraine observed=0  Armenia observed=0  Georgia observed=0
```

## 5. Contribution rules and AI policy

- `.github/CONTRIBUTING.md`: provider in `src/Nager.Date/HolidayProviders`, PascalCase `<Country>HolidayProvider`, file name = class name, ISO 3166-1 alpha-2, consistent English names, `ObservedRuleSet` only for moved holidays, sources required ("Official government websites or national laws", Wikipedia as fallback).
- No PR template (`ls .github` -> CONTRIBUTING.md, ISSUE_TEMPLATE, dependabot.yml, workflows). Issue forms only.
- AI policy: `grep -rn -i -E '\b(AI|LLM|Copilot|ChatGPT|Claude|generated|artificial)\b' README.md doc .github CHANGELOG.md` -> no matches. No policy; default disclosure footer (R.6) used.
- No country list in README/doc to update (README links to https://nagerholidays.com/country/coverage). Registration is one line in `HolidaySystem.cs`; `CountryCode.UZ` already exists (CountryCode.cs:1181). Recent additions (e.g. Mali #1056) touched only the provider and `HolidaySystem.cs`.
- Commit/PR title convention from history: "Mali - Add holiday provider (#1056)", "Ethiopia - Add holiday provider (#1116)".

## 6. Duplicates (2026-12-06 ~21:50 UTC)

```
$ gh search issues --repo nager/Nager.Date "Uzbekistan" --include-prs   -> (none)
$ gh search issues --repo nager/Nager.Date "Kazakhstan" --include-prs   -> 618 merged pr=true Add Kazakhstan   (positive control)
$ gh search issues --repo nager/Nager.Date "UZ in:title" --include-prs  -> (none)
$ gh search issues --repo nager/Nager.Date "Uzbek" --include-prs        -> (none)
$ gh search issues/prs --repo nager/Nager.Date "Uzbek" | "UZ holiday" | "Ozbekiston" | "Navruz"  -> []
$ gh issue list / gh pr list --state all --search "Uzbekistan" | "Tashkent" | "hayit" | "Nowruz" | "Central Asia" -> []
```
`gh search issues` covers open and closed.

## 7. .NET SDK

No `global.json` in the repo; CI (`.github/workflows/dotnet.yml`, `dotnet-release.yml`) uses `actions/setup-dotnet` with `10.0.x`; test projects target `net10.0`, the library `net481;netstandard2.0;net8.0;net10.0`. `brew info dotnet` -> `stable 11.0.100` (no 10.0 runtime for the tests), so the official script was used:
```
$ curl -sSL https://dot.net/v1/dotnet-install.sh -o SCRATCH/installer/dotnet-install.sh   # sha256 082f7685e156738a1b2e2ed8381a621870d4ce8e8c59278034556f05c186eb2e
$ bash SCRATCH/installer/dotnet-install.sh --channel 10.0 --install-dir SCRATCH/dotnet --no-path
dotnet-install: Installed version is 10.0.404
$ SCRATCH/dotnet/dotnet --list-runtimes
Microsoft.AspNetCore.App 10.0.15
Microsoft.NETCore.App 10.0.15
```

## 8. Build and tests

Baseline on `origin/main` (before changes), in `src/`:
```
$ dotnet restore && dotnet build --configuration Release --no-restore && dotnet test --configuration Release --no-build --verbosity minimal
Build succeeded.  0 Warning(s)  0 Error(s)
Passed!  - Failed: 0, Passed:    5, Skipped: 0, Total:    5 - Nager.Date.ArchitectureTest.dll (net10.0)
Passed!  - Failed: 0, Passed: 4504, Skipped: 1, Total: 4505 - Nager.Date.UnitTest.dll (net10.0)   (skipped: CheckHolidaySources_ForEveryCountry, [Ignore] upstream)
```
On the branch (commit `0edd6e9`), same commands:
```
Build succeeded.  0 Warning(s)  0 Error(s)          (bin/Release has net10.0, net481, net8.0, netstandard2.0)
Passed!  - Failed: 0, Passed:    5, Skipped: 0, Total:    5 - Nager.Date.ArchitectureTest.dll (net10.0)
Passed!  - Failed: 0, Passed: 4560, Skipped: 1, Total: 4561 - Nager.Date.UnitTest.dll (net10.0)
$ dotnet test Nager.Date.UnitTest --configuration Release --no-build --filter 'FullyQualifiedName~UzbekistanTest'
Passed!  - Failed: 0, Passed: 56, Skipped: 0, Total: 56
```
4560 - 4504 = 56 = 7 holidays x 8 years (2020–2027). The generic tests (unique Id, Id format, no holiday in another year, duplicate definition, country code) now include UZ.

Negative control (registration line stashed, rebuilt):
```
$ git stash push src/Nager.Date/HolidaySystem.cs && dotnet build Nager.Date.UnitTest -c Release && dotnet test ... --filter UzbekistanTest
  Failed TestNewYearsDay (2020,2020,1,1) ...   (all fail)
$ git stash pop   -> rebuilt, 56 passed again
```

## 9. What the provider returns for 2026

Probe app SCRATCH/probe (references `src/Nager.Date/Nager.Date.csproj`; reads the upstream repo's own public test key from `src/Nager.Date.UnitTest/AssemblyInitialize.cs` at runtime, nothing copied):
```
$ dotnet run -c Release -- .../AssemblyInitialize.cs 2026
| 2026-01-01 | New Year's Day | Yangi yil | UZ-NEWYEARSDAY-01 | Public |
| 2026-03-08 | International Women's Day | Xotin-qizlar kuni | UZ-INTERNATIONALWOMENSDAY-01 | Public |
| 2026-03-21 | Nowruz | Navroʻz bayrami | UZ-NOWRUZ-01 | Public |
| 2026-05-09 | Day of Remembrance and Honour | Xotira va qadrlash kuni | UZ-REMEMBRANCEANDHONOURDAY-01 | Public |
| 2026-09-01 | Independence Day | Mustaqillik kuni | UZ-INDEPENDENCEDAY-01 | Public |
| 2026-10-01 | Teachers' Day | Oʻqituvchi va murabbiylar kuni | UZ-TEACHERSDAY-01 | Public |
| 2026-12-08 | Constitution Day | Oʻzbekiston Respublikasi Konstitutsiyasi kuni | UZ-CONSTITUTIONDAY-01 | Public |
```
Local names: Latin transliteration of the official Uzbek text (oʻ = U+02BB, checked: the only non-ASCII code point in the file is `0x2bb MODIFIER LETTER TURNED COMMA`). English names: existing Ids `NOWRUZ-01` (Albania, Iraq), `TEACHERSDAY-01` (Latvia "Teachers' Day"), `INTERNATIONALWOMENSDAY-01` (18 providers incl. Kazakhstan); "Day of Remembrance and Honour" per https://en.wikipedia.org/wiki/Public_holidays_in_Uzbekistan (Wikipedia API wikitext, 200).

## 10. FoundYou vs the law

Source: `git -C ~/meta-data show origin/main:functions/api/holidays.ts` (origin/main `75ab626`, 2026-12-04), lines 62–99.

| FoundYou | Law / official source | Verdict |
|---|---|---|
| 01-01, 03-08, 03-21, 05-09, 09-01, 10-01, 12-08 | art. 208 part 1 | match |
| fitr = Shawwal 1, adha = Dhu al-Hijjah 10, first day only | art. 208: first day of each | match |
| `'2026-fitr': '2026-03-20'` | president.uz/ru/lists/view/9019 (18.03.2026) | match |
| `'2026-adha': '2026-05-27'`, source cited: gazeta.uz 2025-12-25 | president.uz/ru/lists/view/9233 (20.05.2026) | date matches; the cited source predates the announcement |
| `'2027-fitr': '2027-03-09'` marked announced; test `src/__tests__/functions/holidays.test.ts:349` says "the Muslim Board announced 2027-03-09" | no Uzbek announcement found; 9 March 2027 is Kazakhstan DUMK's preliminary date (azattyq-ruhy.kz, 19.10.2026) | **not backed** |
| `Konstitutsiya kuni`, `Ramazon hayit` | law: "Oʻzbekiston Respublikasi Konstitutsiyasi kuni", "Roʻza hayit" (decree 2026 uses "Рамазан хайит") | naming only, not an error |
| holidays only | art. 208 part 2: weekly day off moves to the next working day | not modelled (only matters if FoundYou counts days off) |
