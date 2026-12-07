# The World in One Day — Monday 7 December 2026

[![make.fun](https://make.fun/badge/news-image-20261207.svg)](https://make.fun/bounty/news-image-20261207)
[![rank](https://make.fun/badge/news-image-20261207/gunawanp-ux/news-image-20261207/rank.svg)](https://make.fun/bounty/news-image-20261207)
[![reward](https://make.fun/badge/news-image-20261207/gunawanp-ux/news-image-20261207/reward.svg)](https://make.fun/bounty/news-image-20261207)

Entry for the [make.fun bounty "Sum up 7 December's world news in one image"](https://make.fun/bounty/news-image-20261207) (news-image-20261207, $100 pool, 50 paid places).

> Note: the badge URLs above use the placeholder repo `gunawanp-ux/news-image-20261207`;
> update the owner/name in the URLs if the repository is published under a different name.

## What it is

A newspaper front page for Monday 7 December 2026: a masthead, three hero
stories, two wide second-row stories, and a 5 x 8 grid — 45 distinct stories
from that day, across politics, conflict, sport, tech, business, culture,
science, health and law. Each story carries a category tag and a small
hand-drawn pictogram (flag, burst, trophy, chip, chart, globe, and so on).

`main.py` is a pure Python 3.13 standard-library program: it draws the page
with a hand-written 5x7 bitmap font and a tiny PNG encoder (no Pillow, no
network, no randomness), so two runs write byte-identical output.

## How to run

```sh
mkdir -p /output
python3 main.py            # writes /output/entry.png (1024x1024, ~50 KB)
```

Or point it elsewhere:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## The 45 stories (all first reported Monday 7 December 2026)

| # | Story | Source |
|---|-------|--------|
| 1 | Eisenkot forms government, set to oust Netanyahu | BBC / Al Jazeera |
| 2 | US F-16 downed by friendly fire near Strait of Hormuz | BBC |
| 3 | Houthi drone hits Riyadh skyscraper | The Guardian |
| 4 | Israeli strike kills Hamas military chief in Gaza | SimpleLife.news / IDF |
| 5 | Russian strikes wound 24 in Zaporizhzhia | Reuters / La Repubblica |
| 6 | Nigeria attacks death toll rises to 80 | SimpleLife.news |
| 7 | Pakistan: huge car bomb kills 8 at mine | NDTV / Al Jazeera |
| 8 | Two Ebola workers killed in Congo attack | WHO / SimpleLife.news |
| 9 | Schumer will not seek re-election | SimpleLife.news |
| 10 | Man held at Bondi Beach before anniversary event | The Daily Jagran |
| 11 | Sri Lanka arrests 120 in scam crackdown | The Daily Jagran |
| 12 | MI6 chief warns of AI peril, Russia war | The Daily Jagran |
| 13 | US audits H-1B visa and PERM programmes | The Daily Jagran |
| 14 | Meta: teen ban cut 1.5m Australian accounts | Meta / SimpleLife.news |
| 15 | Man City chiefs 'knew of revenue scheme' | Premier League / SimpleLife.news |
| 16 | US sets records in all nine swim relays | SimpleLife.news |
| 17 | Verstappen wins Abu Dhabi GP finale | Reuters |
| 18 | Norris penalty hands Red Bull third place | Formula1.com / Paddock Note |
| 19 | Antonelli crowned 2026 F1 world champion | Reuters / Racing Clothesline |
| 20 | Hadjar takes maiden F1 pole in Abu Dhabi | Reuters / The Times |
| 21 | Gukesh-Sindarov chess Game 10 ends in draw | The Indian Express |
| 22 | Canada beat Jamaica 3-1 for CONCACAF title | The Daily Jagran |
| 23 | NZ women beat Australia 41-10 in sevens | Newstalk ZB / iHeart |
| 24 | India U-19 women sweep England 5-0 | Jagran Josh |
| 25 | US Army executes Fort Hood shooter | CuriousCats.ai / Reuters |
| 26 | IPL: Punjab trade Shedge to Gujarat Titans | The Daily Jagran |
| 27 | Wall Street starts 23-hour trading in Asia | BBC / My News Reader |
| 28 | India: RBI raises repo rate to 6% | Jagran Josh |
| 29 | Japan central bank 'to raise rate to 1.5%' | Jagran Josh |
| 30 | Reunification side tops Cyprus vote | France 24 / My News Reader |
| 31 | South Korea: US intel-sharing curbs eased | Reuters |
| 32 | US to oversee AI cryptography work | France 24 / My News Reader |
| 33 | China finds flaws at 60% of AI firms | KimKJ AI Briefing |
| 34 | Anthropic shares jump 31.7% | KimKJ AI Briefing |
| 35 | NeurIPS 2026 under way in Sydney | KimKJ AI Briefing |
| 36 | Vibe-coding app Anything shuts down | TechCrunch |
| 37 | Apple 'may build AI-agent App Store' | The Verge |
| 38 | YouTube to demonetise AI music | Tech news tracker |
| 39 | SpaceX launches classified spy satellites | Space news tracker |
| 40 | Nobel laureates hail AI 'new beginning' | Phys.org |
| 41 | Kevin Godley, 10cc drummer, dies aged 81 | The Guardian |
| 42 | Harry Potter TV show reveals new plot lines | BBC |
| 43 | Oscar race 'unpredictable' say critics | Variety / My News Reader |
| 44 | Le Pen to meet Meloni in Rome | Jagran Josh |
| 45 | NZ Labour wins recount; Luxon takes finance | Jagran Josh / Newstalk ZB |

## License

MIT — see [LICENSE](LICENSE).
