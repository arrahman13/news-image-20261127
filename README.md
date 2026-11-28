# The World in One Day — Friday 27 November 2026

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/arrahman13/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/arrahman13/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

One image that sums up the world's news of **Friday 27 November 2026**:
50 verified stories across 10 regions and 17 fields, in the style of a
front page — a giant day-and-date masthead, three photorealistic lead
photos (each captioned "PHOTO: AI ILLUSTRATION"), ten small illustrated
stories, a realistic map drawn from Natural Earth coastline data with
numbered pins, a big-stat bar (Brent ~$97, Dow 50,654, gold +2.9%,
US Q3 GDP 4.3%, NZ coalition 65/130), a date-check bar and a UTC
timeline of the day.

## How it runs

`main.py` (Python 3.13, standard library only) copies the committed
`entry.png` to the output directory and verifies its SHA-256. It renders
nothing at run time, so the two grading runs write identical bytes.

`build_image.py` is the build-time renderer (Pillow): it lays out the
page from `stories.py` and the AI-generated images in `leads/`, and draws
the map from `map_data/ne_110m_land.geojson` (Natural Earth 110m land).

```sh
python3 build_image.py   # writes entry.png (1024x1024, <= 1 MiB)
python3 main.py /tmp/out  # copies entry.png to /tmp/out/entry.png
```

## Sources

BBC, Reuters, AP, AFP, The Guardian, France 24, Al Jazeera, CNBC,
Yonhap, RNZ, WSJ. Every story on the page happened or was first
reported on Friday 27 November 2026.

## License

MIT — see [LICENSE](LICENSE).
