# news-image-20261125 v2 — THE WORLD TODAY

[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/Hoppererin/news-image-20261125-v2/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/Hoppererin/news-image-20261125-v2/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

One image summing up the world's news of **Wednesday 25 November 2026**:
50 stories across 9 regions, led by the US Section 301 tariff probe.

## What v2 changes vs v1

- **Lead swapped to the US tariffs story** (Section 301 probe on 16 trading
  partners, new duties expected) — the day's biggest market story, as the
  top-ranked entries do. v1 led with Hormuz.
- **50 stories** (v1: 47), **9 regions** (v1: 7) — Markets & Tech and Space
  are now regions of their own.
- **13 drawn scenes** (v1: 0) — flat-vector illustrations drawn with Pillow:
  tariff chart, tanker + mines, PIF tower + drone, burning refinery, rocket
  + station, courthouse + gavel, Pacific island, asteroid + spacecraft,
  supermarket rescue, trophy + football, gold mine, Boeing jet, plus a globe
  in the masthead. No photos, no images from the internet.
- **World map** with 12 numbered story locations (Hormuz, Riyadh, Samara,
  Jiuquan, Brooklyn, Canberra, Berlin, Cartagena, Rabat, Jakarta, Khartoum,
  Kyiv).
- **New CLAIMED vs CONFIRMED box**: IRGC/Moscow/rebel claims are labelled
  as claims, not facts; jury verdicts, the Shenzhou-24 docking, the Solomon
  treaty, the Cartagena rescue and the CAS ruling are listed as confirmed.
- **No unverified numbers**: no oil price (sources conflicted), no gold-mine
  casualty figure (unconfirmed), two tankers in Hormuz (the fresher 25 Nov
  IRGC statement, not the 24 Nov claim of three).

## Files

- `entry.png` — the image, 1024×1024 RGB, under 1 MiB.
- `render.py` — draws the image with Pillow (deterministic: no clock,
  random or network). Word-wraps every text box and aborts if anything is
  truncated; prints `no truncations` when clean.
- `main.ts` — Node 22, stdlib only. Copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR` (default `/output`), verifying PNG magic, 1024×1024
  dimensions, size under 1 MiB, a complete PNG (IEND present) and a sha256
  identical to the source. Runs with no arguments: `node main.ts`.

## Verification

- `python3 render.py` twice → byte-identical output, `no truncations`.
- `mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts` twice → output
  byte-identical to `entry.png`.
- `node main.ts` with no arguments → exit 0.
- Headline hero + date legible at 300 px.

## Sources

Reuters · AP · AFP · WSJ · CNN · US DOJ · ESA · Nature · RFE/RL · One Turn ·
Open Chronicle. Events first reported 25 Nov 2026 unless dated.
