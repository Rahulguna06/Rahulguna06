import datetime
import json
import os
import urllib.request
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "Rahulguna06")
YEAR = int(os.environ.get("CONTRIB_YEAR", "2027"))
TOKEN = os.environ["GITHUB_TOKEN"]
OUT_PATH = os.environ.get("OUT_PATH", "assets/vice-edition/06-2027-contrib-grid.svg")

COLORS = ["#1B1033", "#5E1D75", "#B51F75", "#FF2A85", "#00F0FF"]


def fetch_calendar():
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({
        "query": query,
        "variables": {
            "login": USER,
            "from": f"{YEAR}-01-01T00:00:00Z",
            "to": f"{YEAR}-12-31T23:59:59Z",
        },
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "vice-contrib-2027",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def level_for(count):
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 5:
        return 2
    if count <= 15:
        return 3
    return 4


def build_svg(counts, total):
    start = datetime.date(YEAR, 1, 1)
    end = datetime.date(YEAR, 12, 31)
    sun_offset = (start.weekday() + 1) % 7  # Sun=0 .. Sat=6

    ox, oy = 76, 80
    cell, gap = 16, 4
    step = cell + gap

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    month_labels = []
    for m in range(1, 13):
        d = datetime.date(YEAR, m, 1)
        doy = (d - start).days
        col = (doy + sun_offset) // 7
        mx = ox + col * step
        month_labels.append(
            f'<text x="{mx}" y="{oy - 12}" font-family="Consolas, monospace" font-size="11.5" '
            f'font-weight="700" fill="#C9BCE3">{months[m - 1]}</text>'
        )

    day_labels = []
    for row, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        ly = oy + row * step + 12
        day_labels.append(
            f'<text x="{ox - 12}" y="{ly}" text-anchor="end" font-family="Consolas, monospace" '
            f'font-size="11.5" font-weight="700" fill="#9E8DC2">{label}</text>'
        )

    rects = []
    cur = start
    while cur <= end:
        doy = (cur - start).days
        col = (doy + sun_offset) // 7
        row = (cur.weekday() + 1) % 7
        x = ox + col * step
        y = oy + row * step
        cnt = counts.get(cur.isoformat(), 0)
        lvl = level_for(cnt)
        fill = COLORS[lvl]
        tip = escape(f"{cur.isoformat()}: {cnt} contribution{'s' if cnt != 1 else ''}")
        extra = ""
        if lvl == 4:
            extra = (
                ' stroke="#FFC857" stroke-width="1.2" class="peak"'
            )
        elif lvl == 0:
            extra = ' stroke="#2A174A" stroke-width="0.6"'
        rects.append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3.5" fill="{fill}"{extra}>'
            f'<title>{tip}</title></rect>'
        )
        cur += datetime.timedelta(days=1)

    legend_x = 964
    legend_y = 232
    legend_boxes = "".join(
        f'<rect x="{legend_x + 42 + i * 20}" y="{legend_y - 11}" width="13" height="13" rx="3" fill="{c}"/>'
        for i, c in enumerate(COLORS)
    )

    updated = datetime.datetime.now(datetime.timezone.utc).strftime("%b %d, %Y %H:%M UTC")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 258" width="1200" height="258" role="img" aria-label="{USER} {YEAR} Vice-City Contribution Grid">
  <defs>
    <linearGradient id="vbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#090316"/>
      <stop offset="55%" stop-color="#17072E"/>
      <stop offset="100%" stop-color="#280938"/>
    </linearGradient>
    <linearGradient id="vline" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FF2A85"/>
      <stop offset="50%" stop-color="#00F0FF"/>
      <stop offset="100%" stop-color="#FFC857"/>
    </linearGradient>
    <clipPath id="vclip"><rect x="0" y="0" width="1200" height="258" rx="14"/></clipPath>
  </defs>
  <style>
    @keyframes peakGlow {{ 0%, 100% {{ opacity: 0.92; }} 50% {{ opacity: 1; stroke: #00F0FF; }} }}
    .peak {{ animation: peakGlow 2.4s ease-in-out infinite; }}
  </style>
  <g clip-path="url(#vclip)">
    <rect width="1200" height="258" fill="url(#vbg)"/>
    <rect x="0" y="0" width="1200" height="44" fill="#060210" fill-opacity="0.82"/>
    <rect x="0" y="43" width="1200" height="2" fill="url(#vline)"/>
    <circle cx="28" cy="22" r="5" fill="#FF2A85" class="peak"/>
    <text x="44" y="27" font-family="Consolas, monospace" font-size="13" font-weight="700" letter-spacing="2.4" fill="#FFFFFF">{YEAR} SEASON // VICE-CITY CONTRIBUTION GRID</text>
    <text x="1170" y="27" text-anchor="end" font-family="Consolas, monospace" font-size="13" font-weight="700" letter-spacing="1.6" fill="#00F0FF">{total} CONTRIBUTIONS IN {YEAR}</text>
    {"".join(month_labels)}
    {"".join(day_labels)}
    {"".join(rects)}
    <text x="76" y="{legend_y}" font-family="Consolas, monospace" font-size="10.5" letter-spacing="1.2" fill="#9E8DC2">FRESH START: JAN 1, {YEAR}  ·  AUTO-UPDATED DAILY  ·  {escape(updated)}</text>
    <text x="{legend_x}" y="{legend_y}" font-family="Consolas, monospace" font-size="10.5" fill="#9E8DC2">Less</text>
    {legend_boxes}
    <text x="{legend_x + 150}" y="{legend_y}" font-family="Consolas, monospace" font-size="10.5" fill="#9E8DC2">More</text>
    <rect x="0.75" y="0.75" width="1198.5" height="256.5" rx="13.5" fill="none" stroke="url(#vline)" stroke-width="1.5"/>
  </g>
</svg>
'''


def main():
    cal = fetch_calendar()
    counts = {}
    for w in cal["weeks"]:
        for d in w["contributionDays"]:
            counts[d["date"]] = d["contributionCount"]
    total = sum(counts.values())
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(build_svg(counts, total))
    print(f"Wrote {OUT_PATH}: {total} contributions in {YEAR}")


if __name__ == "__main__":
    main()
