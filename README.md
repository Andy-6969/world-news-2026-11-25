# World Desk · Wednesday 25 November 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![make.fun rank](https://make.fun/badge/news-image-20261125/Andy-6969/world-news-2026-11-25/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![make.fun reward](https://make.fun/badge/news-image-20261125/Andy-6969/world-news-2026-11-25/reward.svg)](https://make.fun/bounty/news-image-20261125)

An illustrated front page for the 25 November 2026 [make.fun news-image bounty](https://make.fun/bounty/news-image-20261125). The edition follows proposed U.S. tariffs, Asia's chip selloff, and Pakistan's first astronaut from Jiuquan to Tiangong. Nine geographic desks carry the rest of the day's reporting.

![The illustrated world-news front page for 25 November 2026](entry.png)

## Run

Run the standard-library entrypoint with Node.js 22. The grader receives the bundled PNG at /output/entry.png. Set MAKEFUN_OUTPUT_DIR to run it elsewhere.

    $env:MAKEFUN_OUTPUT_DIR = 'out'
    node main.ts

The program reads a fixed image and writes the same bytes on every run. The checked-in artwork makes the contest build independent of fonts, Pillow, and the network.

## Editorial sources and artwork

The renderer uses [edition.json](edition.json), which records the source for each headline. The edition includes events that occurred or were first reported on 25 November in the relevant local time zone. Tariffs remain proposals, and claims by parties to a conflict are attributed.

The three lead panels are original generated editorial illustrations. The layout, spot illustrations, and typesetting are rendered by [render.py](render.py). To regenerate the Windows edition, run the following with Python 3.13, Pillow, and the system Cambria, Arial Narrow, and Segoe UI fonts installed.

    py -3.13 render.py

The code and original artwork are available under the [MIT License](LICENSE).
