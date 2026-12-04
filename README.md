# THE WORLD — Friday 4 December 2026

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/museshiro/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/museshiro/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

[news-image-20261204 on make.fun](https://make.fun/bounty/news-image-20261204)

One image that sums up the world's news of **Friday 4 December 2026**: a
newspaper front page, drawn flat with Python/PIL (no AI image generation, so
every word on the page is legible).

## What the page shows

- **Six picture panels** for the day's biggest stories: the Senate grilling
  of Nvidia chief Jensen Huang over smuggled AI chips; Trump's 63 pardons
  and commutations; Italy's nationwide general strike; Milei taking the
  Mercosur chair in Montevideo as Lula warns of a split; the Federal Court
  ruling that Woolworths faked its "Prices Dropped" discounts; and the Paris
  summit plotting boardings of Russia's shadow fleet. Each panel carries its
  section label, its source, and a status tag (CONFIRMED / OFFICIAL / CLAIM).
- **The Rest of the Day** — 26 more stories, numbered 7–32, each with its
  source and a colour-coded status number: the UN's $2.8bn Horn of Africa
  appeal, the Çorum earthquake, Gukesh's game-7 draw at the World Chess
  Championship, the Fort Hood execution ruling,
  calling a Murdoch nephew's exit "vindication", the Odisha hooch toll
  rising to 15, the UN refugee award for a Libyan rights defender,
  Belgium's King Philippe in Lebanon, NSW ending native forest logging by
  2030, the FIBA U15 Oceania semi-finals, and more.
- **Where It Happened** — a schematic world-map strip with a graticule and
  a numbered pin for each of the six big stories (1·2 Washington, 3 Rome,
  4 Montevideo, 5 Melbourne, 6 Paris), with the continent names printed on
  the map.
- **Today's Diary** — the day's agenda in GMT order, from the West Bengal
  Assembly session opening to the US jobs report at 13:30 GMT.
- **Date Check** — every story on the page was first reported on Friday
  4 December 2026. Fix round 2 replaced the three panels that had been
  honestly tagged 3 DEC (India bills, El Niño, UAE) with stories first
  reported on 4 Dec, and caught two more mis-dated items on re-check
  (bitcoin's two-year low was 3 Dec; the Gaza force pilot was approved
  29 Nov); all five now sit in Left Out on Purpose with their real dates.
- **Left Out on Purpose** — big stories from 29 Nov–3 Dec (Nepal's flood
  toll of 5,366, the EU's Meta DSA breach finding, Ethiopia voting Abiy
  president, Kim Jong Un's arrival in Beijing, the Alaska and Mexico
  quakes, the Myanmar bus crash, the Epstein files bill, the India bills,
  the El Niño record, the UAE quitting the Sudan Quad, bitcoin's two-year
  low, the Gaza force pilot) are named as excluded, not counted as today's
  news.
- **Stories by region** — North America 7 · South Asia 7 · Europe 7 ·
  Africa 3 · Middle East 2 · Oceania 4 · Latin America 1 · East Asia 1 ·
  **Total: 32 stories, 8 regions, 6 continents.**

## How it is built

`generate.py` draws the page with PIL from the story lists it carries
(`PANELS`, `INDEX`, `DIARY`, `LEFT_OUT`); the regional tally is computed
from those lists, so the count on the page always matches the stories
listed. `SOURCES.md` records every story with its source. `main.ts`
(Node 22, standard library only) copies the shipped `entry.png` byte for
byte to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR` for a local run).
It writes only that one file and never deletes anything.

```sh
python3 generate.py entry.png   # redraw the page (deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Verified: `entry.png` is 1024×1024, under 1 MiB, and two runs of the
generator produce byte-identical files (same sha256).

## Sources

See [SOURCES.md](SOURCES.md) for the full story list with sources.
