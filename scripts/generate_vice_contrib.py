import datetime
import json
import os
import urllib.request
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "Rahulguna06")
YEAR = int(os.environ.get("CONTRIB_YEAR", "2027"))
TOKEN = os.environ["GITHUB_TOKEN"]
OUT_GRID = os.environ.get("OUT_PATH", "assets/vice-edition/06-2027-contrib-grid.svg")
OUT_HUD = os.environ.get("OUT_HUD_PATH", "assets/vice-edition/02-character-hud.svg")

COLORS = ["#1B1033", "#5E1D75", "#B51F75", "#FF2A85", "#00F0FF"]
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fetch_profile_data():
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        repositories(privacy: PUBLIC, ownerAffiliations: OWNER) {
          totalCount
        }
        pullRequests(states: MERGED) {
          totalCount
        }
        contributionsCollection {
          contributionCalendar {
            totalContributions
          }
        }
        yearData: contributionsCollection(from: $from, to: $to) {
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
            "User-Agent": "vice-profile-sync",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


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


def fmt_short(iso_date):
    d = datetime.date.fromisoformat(iso_date)
    return f"{MONTH_NAMES[d.month - 1].upper()} {d.day}"


def compute_stats(counts):
    start = datetime.date(YEAR, 1, 1)
    end = datetime.date(YEAR, 12, 31)
    total = sum(counts.values())
    days_in_year = (end - start).days + 1

    now_date = datetime.datetime.now(datetime.timezone.utc).date()
    ref_date = max(start, min(end, now_date))
    today_cnt = counts.get(ref_date.isoformat(), 0)
    today_lbl = fmt_short(ref_date.isoformat())

    active_days = sum(1 for c in counts.values() if c > 0)

    best_cnt = 0
    best_lbl = "NONE"
    for dt, c in sorted(counts.items()):
        if c > best_cnt:
            best_cnt = c
            best_lbl = fmt_short(dt)

    streak = 0
    cur = ref_date
    if counts.get(cur.isoformat(), 0) == 0 and cur > start:
        cur -= datetime.timedelta(days=1)
    while cur >= start and counts.get(cur.isoformat(), 0) > 0:
        streak += 1
        cur -= datetime.timedelta(days=1)

    monthly = {}
    for dt, c in counts.items():
        if c > 0:
            m = datetime.date.fromisoformat(dt).month
            monthly[m] = monthly.get(m, 0) + c
    if monthly:
        monthly_text = " · ".join(f"{MONTH_NAMES[m - 1].upper()} {monthly[m]}" for m in sorted(monthly))
    else:
        monthly_text = "NO CONTRIBUTIONS YET"

    return {
        "total": total,
        "days_in_year": days_in_year,
        "today_cnt": today_cnt,
        "today_lbl": today_lbl,
        "active_days": active_days,
        "best_cnt": best_cnt,
        "best_lbl": best_lbl,
        "streak": streak,
        "monthly_text": monthly_text,
    }


def build_grid_svg(counts):
    start = datetime.date(YEAR, 1, 1)
    end = datetime.date(YEAR, 12, 31)
    sun_offset = (start.weekday() + 1) % 7
    st = compute_stats(counts)

    ox, oy = 76, 158
    cell, gap = 16, 4
    step = cell + gap

    month_labels = []
    for m in range(1, 13):
        d = datetime.date(YEAR, m, 1)
        doy = (d - start).days
        col = (doy + sun_offset) // 7
        mx = ox + col * step
        month_labels.append(
            f'<text x="{mx}" y="{oy - 10}" font-family="Consolas, monospace" font-size="11.5" '
            f'font-weight="700" fill="#C9BCE3">{MONTH_NAMES[m - 1]}</text>'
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
            extra = ' stroke="#FFC857" stroke-width="1.3" class="peak"'
        elif lvl == 0:
            extra = ' stroke="#2A174A" stroke-width="0.6"'
        rects.append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3.5" fill="{fill}"{extra}>'
            f'<title>{tip}</title></rect>'
        )
        cur += datetime.timedelta(days=1)

    legend_x = 964
    legend_y = 312
    legend_boxes = "".join(
        f'<rect x="{legend_x + 42 + i * 20}" y="{legend_y - 11}" width="13" height="13" rx="3" fill="{c}"/>'
        for i, c in enumerate(COLORS)
    )

    updated = datetime.datetime.now(datetime.timezone.utc).strftime("%b %d, %Y %H:%M UTC")
    streak_unit = "DAY" if st["streak"] == 1 else "DAYS"
    kpi_y = 58
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 332" width="1200" height="332" role="img" aria-label="{USER} {YEAR} Vice-City Contribution Grid — {st["total"]} contributions">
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
    <clipPath id="vclip"><rect x="0" y="0" width="1200" height="332" rx="14"/></clipPath>
  </defs>
  <style>
    @keyframes peakGlow {{ 0%, 100% {{ opacity: 0.92; }} 50% {{ opacity: 1; stroke: #00F0FF; }} }}
    .peak {{ animation: peakGlow 2.4s ease-in-out infinite; }}
  </style>
  <g clip-path="url(#vclip)">
    <rect width="1200" height="332" fill="url(#vbg)"/>
    <rect x="0" y="0" width="1200" height="44" fill="#060210" fill-opacity="0.84"/>
    <rect x="0" y="43" width="1200" height="2" fill="url(#vline)"/>
    <circle cx="28" cy="22" r="5" fill="#FF2A85" class="peak"/>
    <text x="44" y="27" font-family="Consolas, monospace" font-size="13" font-weight="700" letter-spacing="2.4" fill="#FFFFFF">{YEAR} SEASON // VICE-CITY CONTRIBUTION GRID</text>
    <text x="1170" y="27" text-anchor="end" font-family="Consolas, monospace" font-size="11.5" font-weight="700" letter-spacing="1.6" fill="#FFC857">FRESH START: JAN 1, {YEAR}</text>

    <rect x="44" y="{kpi_y}" width="266" height="68" rx="9" fill="#0E0520" stroke="#00F0FF" stroke-opacity="0.65" stroke-width="1.3"/>
    <text x="64" y="{kpi_y + 22}" font-family="Consolas, monospace" font-size="10.5" font-weight="700" letter-spacing="1.8" fill="#00F0FF">TOTAL {YEAR}</text>
    <text x="64" y="{kpi_y + 55}" font-family="'Segoe UI Black', 'Arial Black', Arial, sans-serif" font-size="30" font-weight="900" fill="#FFFFFF">{st["total"]}</text>
    <text x="172" y="{kpi_y + 52}" font-family="Consolas, monospace" font-size="11" font-weight="700" fill="#90E0EF">CONTRIBUTIONS</text>

    <rect x="326" y="{kpi_y}" width="266" height="68" rx="9" fill="#0E0520" stroke="#FFC857" stroke-opacity="0.65" stroke-width="1.3"/>
    <text x="346" y="{kpi_y + 22}" font-family="Consolas, monospace" font-size="10.5" font-weight="700" letter-spacing="1.8" fill="#FFC857">TODAY · {escape(st["today_lbl"])}</text>
    <text x="346" y="{kpi_y + 55}" font-family="'Segoe UI Black', 'Arial Black', Arial, sans-serif" font-size="30" font-weight="900" fill="#FFFFFF">{st["today_cnt"]}</text>
    <text x="454" y="{kpi_y + 52}" font-family="Consolas, monospace" font-size="11" font-weight="700" fill="#FFE066">COMMITS &amp; PRs</text>

    <rect x="608" y="{kpi_y}" width="266" height="68" rx="9" fill="#0E0520" stroke="#FF2A85" stroke-opacity="0.65" stroke-width="1.3"/>
    <text x="628" y="{kpi_y + 22}" font-family="Consolas, monospace" font-size="10.5" font-weight="700" letter-spacing="1.8" fill="#FF79B0">BEST DAY · {escape(st["best_lbl"])}</text>
    <text x="628" y="{kpi_y + 55}" font-family="'Segoe UI Black', 'Arial Black', Arial, sans-serif" font-size="30" font-weight="900" fill="#FFFFFF">{st["best_cnt"]}</text>
    <text x="736" y="{kpi_y + 52}" font-family="Consolas, monospace" font-size="11" font-weight="700" fill="#FFB3C6">SINGLE-DAY PEAK</text>

    <rect x="890" y="{kpi_y}" width="266" height="68" rx="9" fill="#0E0520" stroke="#00F5D4" stroke-opacity="0.65" stroke-width="1.3"/>
    <text x="910" y="{kpi_y + 22}" font-family="Consolas, monospace" font-size="10.5" font-weight="700" letter-spacing="1.8" fill="#00F5D4">ACTIVE DAYS ({YEAR})</text>
    <text x="910" y="{kpi_y + 55}" font-family="'Segoe UI Black', 'Arial Black', Arial, sans-serif" font-size="30" font-weight="900" fill="#FFFFFF">{st["active_days"]}</text>
    <text x="984" y="{kpi_y + 52}" font-family="Consolas, monospace" font-size="11" font-weight="700" fill="#80FFDB">/ {st["days_in_year"]} · {st["streak"]} {streak_unit}</text>

    {"".join(month_labels)}
    {"".join(day_labels)}
    {"".join(rects)}

    <text x="76" y="{legend_y}" font-family="Consolas, monospace" font-size="10.5" letter-spacing="1.2" fill="#C9BCE3">MONTHLY: {escape(st["monthly_text"])}  ·  UPDATED {escape(updated)}</text>
    <text x="{legend_x}" y="{legend_y}" font-family="Consolas, monospace" font-size="10.5" fill="#9E8DC2">Less</text>
    {legend_boxes}
    <text x="{legend_x + 150}" y="{legend_y}" font-family="Consolas, monospace" font-size="10.5" fill="#9E8DC2">More</text>
    <rect x="0.75" y="0.75" width="1198.5" height="330.5" rx="13.5" fill="none" stroke="url(#vline)" stroke-width="1.5"/>
  </g>
</svg>
'''


def build_hud_svg(annual_contribs, year_contribs, merged_prs, public_repos):
    xp_bar = min(228, max(24, int(228 * min(1.0, annual_contribs / 500))))
    pr_label = f"{merged_prs} MERGED PRs · {public_repos} REPOS"
    updated = datetime.datetime.now(datetime.timezone.utc).strftime("%b %Y").upper()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 260" width="1200" height="260" role="img" aria-label="Player Loadout and Verified Engineering Stats">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0B041B"/>
      <stop offset="55%" stop-color="#17082E"/>
      <stop offset="100%" stop-color="#280938"/>
    </linearGradient>
    <linearGradient id="barPink" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FF2A85"/>
      <stop offset="100%" stop-color="#FF9F43"/>
    </linearGradient>
    <linearGradient id="barCyan" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#00B8FF"/>
      <stop offset="100%" stop-color="#00F5D4"/>
    </linearGradient>
    <linearGradient id="barGold" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#F59E0B"/>
      <stop offset="100%" stop-color="#FFE066"/>
    </linearGradient>
    <linearGradient id="barPurple" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#9B5DE5"/>
      <stop offset="100%" stop-color="#FF2A85"/>
    </linearGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#00F0FF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#00F0FF" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#00F0FF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="clip">
      <rect x="0" y="0" width="1200" height="260" rx="14"/>
    </clipPath>
  </defs>

  <style>
    @keyframes sweepX {{ 0% {{ transform: translateX(-260px); }} 100% {{ transform: translateX(1260px); }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.7; }} 50% {{ opacity: 1; }} }}
    .sw {{ animation: sweepX 6.5s linear infinite; }}
    .pl {{ animation: pulse 2.2s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#clip)">
    <rect width="1200" height="260" fill="url(#bg)"/>
    <g fill="#FF2A85" opacity="0.12">
      <circle cx="40" cy="40" r="1.5"/><circle cx="120" cy="40" r="1.5"/><circle cx="200" cy="40" r="1.5"/>
      <circle cx="280" cy="40" r="1.5"/><circle cx="360" cy="40" r="1.5"/><circle cx="440" cy="40" r="1.5"/>
      <circle cx="520" cy="40" r="1.5"/><circle cx="600" cy="40" r="1.5"/><circle cx="680" cy="40" r="1.5"/>
      <circle cx="760" cy="40" r="1.5"/><circle cx="840" cy="40" r="1.5"/><circle cx="920" cy="40" r="1.5"/>
      <circle cx="1000" cy="40" r="1.5"/><circle cx="1080" cy="40" r="1.5"/><circle cx="1160" cy="40" r="1.5"/>
    </g>

    <rect x="0" y="0" width="1200" height="44" fill="#070212" fill-opacity="0.72"/>
    <rect x="0" y="43" width="1200" height="1.5" fill="#00F0FF" opacity="0.45"/>
    <circle cx="28" cy="22" r="5" fill="#00F0FF" class="pl"/>
    <text x="44" y="27" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="13" font-weight="700" letter-spacing="2.8" fill="#FFFFFF">REEL 02 // CHARACTER STATS &amp; LOADOUT</text>
    <text x="1168" y="27" text-anchor="end" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="11.5" letter-spacing="2" fill="#FF9AC6">AUTO-SYNCED LIVE · {escape(updated)}</text>

    <rect x="30" y="68" width="268" height="142" rx="10" fill="#100622" fill-opacity="0.9" stroke="#FF2A85" stroke-opacity="0.6" stroke-width="1.4"/>
    <text x="50" y="96" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="11" font-weight="700" letter-spacing="2" fill="#FF79B0">LEETCODE ARSENAL</text>
    <text x="50" y="138" font-family="'Impact', 'Arial Black', 'Segoe UI', sans-serif" font-size="40" fill="#FFFFFF">100</text>
    <text x="136" y="134" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="12" font-weight="700" fill="#FFC857">SOLVED</text>
    <text x="50" y="160" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="11" fill="#C9BCE3">23 EASY · 58 MED · 19 HARD</text>
    <rect x="50" y="176" width="228" height="10" rx="5" fill="#2A1244"/>
    <rect x="50" y="176" width="0" height="10" rx="5" fill="url(#barPink)">
      <animate attributeName="width" values="0;206;206" keyTimes="0;0.35;1" dur="4.2s" fill="freeze"/>
    </rect>
    <text x="50" y="200" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="10" fill="#9E8DC2">58 VERBATIM JAVA IN REPO</text>

    <rect x="320" y="68" width="268" height="142" rx="10" fill="#100622" fill-opacity="0.9" stroke="#00F0FF" stroke-opacity="0.6" stroke-width="1.4"/>
    <text x="340" y="96" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="11" font-weight="700" letter-spacing="2" fill="#00F0FF">GITHUB XP</text>
    <text x="340" y="138" font-family="'Impact', 'Arial Black', 'Segoe UI', sans-serif" font-size="40" fill="#FFFFFF">{annual_contribs}</text>
    <text x="430" y="134" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="12" font-weight="700" fill="#00F5D4">CONTRIBS</text>
    <text x="340" y="160" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="11" fill="#C9BCE3">{escape(pr_label)}</text>
    <rect x="340" y="176" width="228" height="10" rx="5" fill="#122B3B"/>
    <rect x="340" y="176" width="0" height="10" rx="5" fill="url(#barCyan)">
      <animate attributeName="width" values="0;{xp_bar};{xp_bar}" keyTimes="0;0.4;1" dur="4.2s" fill="freeze"/>
    </rect>
    <text x="340" y="200" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="10" fill="#9E8DC2">{year_contribs} IN {YEAR} SEASON</text>

    <rect x="610" y="68" width="268" height="142" rx="10" fill="#100622" fill-opacity="0.9" stroke="#FFC857" stroke-opacity="0.65" stroke-width="1.4"/>
    <text x="630" y="96" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="11" font-weight="700" letter-spacing="2" fill="#FFC857">ACHIEVEMENTS</text>
    <text x="630" y="138" font-family="'Impact', 'Arial Black', 'Segoe UI', sans-serif" font-size="40" fill="#FFFFFF">3</text>
    <text x="668" y="134" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="12" font-weight="700" fill="#FFE066">UNLOCKED</text>
    <text x="630" y="160" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="11" fill="#C9BCE3">PULL SHARK x2 · YOLO</text>
    <rect x="630" y="176" width="228" height="10" rx="5" fill="#35250B"/>
    <rect x="630" y="176" width="0" height="10" rx="5" fill="url(#barGold)">
      <animate attributeName="width" values="0;164;164" keyTimes="0;0.45;1" dur="4.2s" fill="freeze"/>
    </rect>
    <text x="630" y="200" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="10" fill="#9E8DC2">QUICKDRAW · BRONZE SHARK</text>

    <rect x="900" y="68" width="270" height="142" rx="10" fill="#100622" fill-opacity="0.9" stroke="#B565FF" stroke-opacity="0.65" stroke-width="1.4"/>
    <text x="920" y="96" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="11" font-weight="700" letter-spacing="2" fill="#C792FF">HACKATHON RANK</text>
    <text x="920" y="138" font-family="'Impact', 'Arial Black', 'Segoe UI', sans-serif" font-size="40" fill="#FFFFFF">5×</text>
    <text x="980" y="134" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="12" font-weight="700" fill="#FF79B0">FINALIST</text>
    <text x="920" y="160" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="11" fill="#C9BCE3">NATIONAL COMPETITIONS</text>
    <rect x="920" y="176" width="230" height="10" rx="5" fill="#2A1244"/>
    <rect x="920" y="176" width="0" height="10" rx="5" fill="url(#barPurple)">
      <animate attributeName="width" values="0;212;212" keyTimes="0;0.5;1" dur="4.2s" fill="freeze"/>
    </rect>
    <text x="920" y="200" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="10" fill="#9E8DC2">FULL-STACK · EDGE AI · IOT</text>

    <rect x="30" y="224" width="1140" height="22" rx="4" fill="#070212" fill-opacity="0.72"/>
    <text x="48" y="239" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="10.5" letter-spacing="1.6" fill="#00F0FF">ACTIVE BUILDER:</text>
    <text x="176" y="239" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="10.5" letter-spacing="1.2" fill="#E3D9F5">JAVA · TYPESCRIPT · REACT 19 · NODE.JS · THREE.JS · MEDIAPIPE · ESP32-S3 · TFLITE MICRO</text>
    <text x="1154" y="239" text-anchor="end" font-family="'Cascadia Code', 'JetBrains Mono', Consolas, monospace" font-size="10.5" fill="#FFC857" class="pl">● ONLINE</text>

    <rect class="sw" x="0" y="44" width="220" height="216" fill="url(#sweep)"/>
    <rect x="0.75" y="0.75" width="1198.5" height="258.5" rx="13.5" fill="none" stroke="#FF2A85" stroke-opacity="0.55" stroke-width="1.5"/>
  </g>
</svg>
'''


def main():
    user = fetch_profile_data()
    annual_contribs = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    public_repos = user["repositories"]["totalCount"]
    merged_prs = user["pullRequests"]["totalCount"]

    counts = {}
    for w in user["yearData"]["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            counts[d["date"]] = d["contributionCount"]
    year_contribs = sum(counts.values())

    os.makedirs(os.path.dirname(OUT_GRID), exist_ok=True)
    with open(OUT_GRID, "w", encoding="utf-8") as f:
        f.write(build_grid_svg(counts))

    os.makedirs(os.path.dirname(OUT_HUD), exist_ok=True)
    with open(OUT_HUD, "w", encoding="utf-8") as f:
        f.write(build_hud_svg(annual_contribs, year_contribs, merged_prs, public_repos))

    print(f"Synced: annual={annual_contribs}, {YEAR}={year_contribs}, prs={merged_prs}, repos={public_repos}")


if __name__ == "__main__":
    main()
