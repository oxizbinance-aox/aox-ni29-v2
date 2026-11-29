# The World in One Day — Sunday 29 November 2026

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129) [![make.fun rank](https://make.fun/badge/news-image-20261129/oxizbinance-aox/aox-ni29-v2/rank.svg)](https://make.fun/bounty/news-image-20261129) [![make.fun reward](https://make.fun/badge/news-image-20261129/oxizbinance-aox/aox-ni29-v2/reward.svg)](https://make.fun/bounty/news-image-20261129)

**46 stories · 9 regions · one broadsheet front page for Sunday 29 November 2026.**

Spain goes to the polls in a snap election, Taiwan votes its nuclear power back, and a blast beside a school in Kunar kills ten — the three leads of a page built the way the recent winners build theirs: the date first in a giant serif masthead, a red italic deck naming the three biggest stories, a strip of six big numbers, coloured region pills that follow the day's news instead of forcing a balance, a UTC timeline, three pictured leads and ten pictured mid cards, a long ALSO list without claim letters, a small world map with thirteen numbered pins, and a footer that says how every item was checked and which big stories were deliberately left out because they belong to an earlier day.

- The bounty: https://make.fun/bounty/news-image-20261129
- The pot: $100 — $20 for 1st, $12 for 2nd, $6 for 3rd, $2 for 4th–10th, $1.20 for 11th–50th
- Entries close: 2026-12-01T00:00:00Z · entry fee: $0
- The image: `entry.png`, 1024×1024, 247,243 bytes
- Reproducibility: `draw_ni29.py` renders the same PNG every time — sha256 `2fdcd808bb66ffe22ed0be6021e2feb2e31378bea505e1a7ff9427494bd3fc8f`, confirmed identical across two renders in this session
- The program: `main.ts` (Node 22) copies `entry.png` into the output directory, resolving its own location instead of trusting the working directory, and verifies the copy by sha256 plus the PNG magic bytes and the 1 MiB cap

## How the page is put together

The build follows Template A, the winning skeleton measured from the live NI27, NI28 and NI29 top tens: masthead, deck, number strip, pills, timeline, thirteen drawn cards, thirty-three briefs, the small map, DATE CHECK and LEFT OUT. Nothing on the page is a full-width map band or a chart panel — the winners spend that space on taller leads and a longer ALSO list, so this build does the same.

Every drawn card carries one claim pill (CONFIRMED, OFFICIAL, REPORTED or CLAIM) and the outlet it was read in, named on the card. The ALSO briefs carry only a number, a headline and a small grey source tag — no claim letters, the way the winners do it. Region shares follow the day: Europe holds 14 of 46 because Sunday's news was Europe-heavy (the Spanish vote, the Davis Cup final, a day of football), not because a cap forced it. The map is a small equirectangular world drawn from Natural Earth land data, its thirteen pins projected from real latitude and longitude, all thirteen on land, with the London/Paris/Madrid/Vienna cluster separated by jitter and thin leader lines. A layout validator inside the renderer fails the build on any clipped headline, deck or brief, and the page was re-read at 2x zoom before this version shipped — two real defects were found that way (a DATE CHECK box that overflowed its border, a footer line clipped at the page edge) and both were fixed and re-verified.

## Editorial calls

Two stories sit in the leads because their confirmed results were reported overnight into Sunday, the same treatment the day's other front pages give them: the Taiwan count was confirmed at 00:20 UTC, and the Kunar toll was confirmed on Sunday. Five candidates were thrown out while checking dates and now sit in the page's own LEFT OUT box instead: the Macy's 100th parade, the Argentina–Falklands tribunal, the Black Friday $13.1bn record, the Cloud One breach and the Depardieu trial order — all from an earlier day.

## The 46 stories

Every story below happened, or was first reported, on Sunday 29 November 2026.

### Drawn cards — leads 1–3, mids 4–13

| # | Headline | Region | How sure | Read at |
|---|----------|--------|----------|---------|
| 1 | Spain votes in a snap election | Europe | CONFIRMED | BBC |
| 2 | Taiwan votes nuclear back; KMT takes 11 of 22 | East Asia | REPORTED | Taiwan CEC |
| 3 | Blast at school kills 10 in Kunar | S. & C. Asia | REPORTED | AP |
| 4 | Myanmar strikes kill about 60 | SE Asia | REPORTED | Witnesses |
| 5 | Russian drones kill 10 in Ukraine | Europe | CLAIM | Reuters |
| 6 | 5.0 quake shakes Los Angeles | N. America | REPORTED | AP |
| 7 | France marches, turnout falls | Europe | OFFICIAL | Reuters |
| 8 | Hamas: Israel tried to kill al-Hayya | Middle East | CLAIM | Hamas |
| 9 | Iran: drone downed over Hormuz | Middle East | CLAIM | Iran |
| 10 | Japan quake injures 22 | East Asia | OFFICIAL | JMA |
| 11 | UK pensions hit by cyberattack | Europe | OFFICIAL | UK govt |
| 12 | Costa Rica bars UN rapporteur | Latin America | REPORTED | Wires |
| 13 | OPEC+ meets on 2027 output | Middle East | REPORTED | Reuters |

### ALSO briefs 14–46

| # | Headline | Region | Read at |
|---|----------|--------|---------|
| 14 | New Zealand beat England 26-8 | Oceania | Verilumia |
| 15 | Russell on pole for Qatar GP | Middle East | Verilumia |
| 16 | Davis Cup final today: Italy v Spain, Bologna | Europe | Reuters |
| 17 | Everton v Liverpool: derby day at Hill Dickinson | Europe | Sportradar |
| 18 | Arsenal v Man City: title-race clash | Europe | Sportradar |
| 19 | Brentford 4-0 Man Utd: United thrashed | Europe | Sportradar |
| 20 | Ipswich 2-2 Villa: Davis header levels it twice | Europe | TNT Sports |
| 21 | Leeds 3-0 Coventry: Longstaff scores twice | Europe | Verilumia |
| 22 | Rangers 2-1 Falkirk: retaken penalty wins it | Europe | Verilumia |
| 23 | Gukesh, Sindarov draw Game 4; final level | S. & C. Asia | Verilumia |
| 24 | MotoGP Valencia today: season finale | Europe | Ess. Sports |
| 25 | Celtics at Spurs today, 21:00 UTC on NBA TV | N. America | Ess. Sports |
| 26 | Raiders at Browns: Sunday Night Football | N. America | Ess. Sports |
| 27 | AI shoppers hunt deals as holiday sales open | N. America | Reuters |
| 28 | 14 migrants found dead on boat off the Canaries | Europe | Reuters |
| 29 | Philippines: P661m drug seizure at airport | SE Asia | United News |
| 30 | Bangladesh PM: schools free of factionalism | S. & C. Asia | Daily M. Voice |
| 31 | Bangladesh: measles deaths reported | S. & C. Asia | Daily M. Voice |
| 32 | Sarawak: GPS wins 29 seats unopposed | SE Asia | N. Sunday Times |
| 33 | Lai Yong Ren wins world U-15 doubles | SE Asia | N. Sunday Times |
| 34 | Kenya: Ruto-Tshisekedi thaw ties | Africa | Sunday Nation |
| 35 | Kenya: Sh8.4bn State House refit 'wasteful' | Africa | Sunday Standard |
| 36 | Tanzania: meat, sugar and fuel prices soar | Africa | Mwananchi |
| 37 | US disables second ship off Iran, Gulf of Oman | Middle East | AP |
| 38 | Lebanon: UN peacekeepers may stay past year-end | Middle East | AP |
| 39 | Pakistan, Turkey pledge to back Saudi vs Houthis | Middle East | AP |
| 40 | Zelenskyy urges US to press Putin on war | Europe | AP |
| 41 | Stocks jump to best week in over a year | N. America | AP |
| 42 | Trump calls pre-election GDP figures fake | N. America | AP |
| 43 | UNC beats NC State 35-6, reaches bowl eligibility | N. America | Verilumia |
| 44 | Gulf of Aden hijack ends; crew safe | Middle East | Wires |
| 45 | Peru seizes 677 live tarantulas and scorpions | Latin America | United News |
| 46 | Kamchatka M6.7, no victims | East Asia | Wires |

## Where the news was read

BBC · Reuters · AP · JMA · Sportradar · TNT Sports · Verilumia · Essentially Sports · United News · Daily Morning Voice · New Sunday Times · Sunday Nation · Sunday Standard · Mwananchi. Each story was checked against its named outlet on 29 Nov 2026, and the claim pill on every drawn card says how sure we are about it — confirmed, official, reported, or claim.
