# The World in One Page — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akbare12/news05-b50-teal-alsomap/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/akbare12/news05-b50-teal-alsomap/reward.svg)](https://make.fun/bounty/news-image-20261205)

One 1024×1024 broadsheet summarising Saturday 5 December 2026:
30 numbered stories, 13 pictured scenes, a KPI strip, a pinned world
map, an ALSO list and a DATE CHECK box separating 4 Dec finals and
disputed claims from confirmed same-day news. Status pills mark
CONFIRMED / REPORTED / CLAIM / SCHEDULED on every pictured story.

## Layout

Dark-teal masthead with the date in serif, red ticker, KPI strip,
three hero panels (Kyiv/Kaniv barrage, Gambia marble vote, Fort Hood
scheduled execution), ten pictured cards, a dark ALSO column (14–30)
on the left and the pinned map with DATE CHECK on the right.

## Build

`gen.py` renders `entry.png` with Pillow at build time.
`main.py` is stdlib-only and copies `entry.png` into
`$MAKEFUN_OUTPUT_DIR` (default `out/`), so it runs in the
stdlib-only grader with a read-only repo checkout.
