#!/usr/bin/env python3
"""Draw the contribution calendar as a night field of lights that a small robot walks under and collects.

Usage: draw_contributions.py calendar.json out.svg

calendar.json is GitHub's GraphQL answer for
user.contributionsCollection.contributionCalendar.weeks.contributionDays
{date contributionLevel weekday}. Run daily by .github/workflows/contributions.yml.
"""
import json
import sys
import xml.etree.ElementTree as ET

W, H = 860, 300
PITCH, TOP = 14.2, 112          # spacing of the days, and the y of the first row
GROUND, SC = 276, 1.15          # the thread the robot walks on, and the robot's scale
LOOP, WALK, FALL = 32, 28, 0.55  # seconds: one loop, the walk across, a light's fall into the lantern
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
RADIUS = [0, 2.7, 3.4, 4.2, 5.0]
GLOW = [0, 0.62, 0.78, 0.9, 1]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
SILK, DARK, RED, MINT = "#f6efe2", "#15173a", "#e5484d", "#5fe0c0"

# "commits, collected" as single pen strokes (path, length), traced from EMS Allure (SIL Open Font License)
TITLE = [
    ("M71.1 38.5C71.1 38.1 70.9 36.5 70.9 36.1C70.5 36.0 69.9 35.1 68.7 35.3C67.5 35.5 65.4 35.9 63.5 37.3C61.5 38.7 58.5 42.3 57.1 43.8C55.8 45.2 56.0 44.9 55.5 45.8C54.9 46.7 54.3 48.1 54.1 49.1C53.9 50.0 54.2 50.7 54.4 51.4C54.7 52.2 54.3 53.2 55.5 53.6C56.6 54.1 59.0 54.4 61.1 54.1C63.2 53.9 66.1 52.9 68.0 51.9C69.9 51.0 71.3 49.5 72.5 48.4C73.6 47.2 74.6 45.7 75.0 45.1", 54),
    ("M87.2 36.8C86.7 36.5 85.5 35.1 84.4 35.3C83.2 35.5 81.6 36.8 80.3 38.0C78.9 39.2 77.3 41.0 76.3 42.4C75.4 43.8 74.9 44.9 74.5 46.3C74.0 47.7 73.1 49.6 73.6 50.9C74.1 52.3 76.7 53.9 77.4 54.5C78.2 54.2 80.6 53.7 82.1 52.8C83.7 51.9 85.4 50.6 86.6 49.1C87.7 47.6 88.6 45.0 89.1 43.8C89.6 42.5 89.5 42.4 89.6 41.7C89.7 41.0 89.6 40.0 89.6 39.7C89.4 39.7 88.7 39.7 88.6 39.7", 51),
    ("M85.7 46.5C85.8 47.0 86.1 48.8 86.6 49.5C87.0 50.3 87.6 50.9 88.2 51.1C88.9 51.3 89.7 51.3 90.5 50.9C91.2 50.6 91.7 50.0 92.7 49.1C93.6 48.1 95.5 45.8 96.1 45.1", 16),
    ("M96.1 45.1C96.8 44.5 99.4 42.5 100.3 41.2C101.3 40.0 101.6 38.3 101.9 37.7C100.9 40.3 96.9 50.8 95.9 53.5C96.6 52.8 98.0 51.4 99.8 49.4C101.7 47.4 105.1 43.2 106.8 41.4C108.6 39.5 109.4 39.1 110.4 38.3C111.4 37.5 112.3 37.1 112.9 36.8C113.5 36.5 113.9 36.7 114.1 36.6C114.2 36.9 114.5 37.6 114.5 38.2C114.4 38.7 114.7 38.4 113.8 40.2C112.9 42.0 109.8 47.7 109.0 49.2C110.0 48.4 113.2 45.9 115.0 44.5C116.7 43.1 118.0 41.8 119.6 40.9C121.1 40.0 123.5 39.5 124.3 39.2C123.9 39.7 122.8 40.8 121.9 42.6C121.1 44.4 119.7 48.2 119.4 49.9C119.1 51.6 119.5 52.3 120.1 53.0C120.7 53.6 122.0 54.3 123.3 54.0C124.6 53.7 126.4 52.7 128.1 51.3C129.7 49.8 132.3 46.1 133.2 45.1", 116),
    ("M133.2 45.1C133.9 44.5 136.5 42.5 137.4 41.2C138.4 40.0 138.7 38.3 139.0 37.7C138.0 40.3 134.0 50.8 133.0 53.5C133.7 52.8 135.1 51.4 136.9 49.4C138.8 47.4 142.2 43.2 143.9 41.4C145.7 39.5 146.5 39.1 147.5 38.3C148.5 37.5 149.4 37.1 150.0 36.8C150.6 36.5 151.0 36.7 151.2 36.6C151.3 36.9 151.6 37.6 151.6 38.2C151.5 38.7 151.8 38.4 150.9 40.2C150.0 42.0 146.9 47.7 146.1 49.2C147.1 48.4 150.3 45.9 152.1 44.5C153.8 43.1 155.1 41.8 156.7 40.9C158.2 40.0 160.6 39.5 161.4 39.2C161.0 39.7 159.9 40.8 159.0 42.6C158.2 44.4 156.8 48.2 156.5 49.9C156.2 51.6 156.6 52.3 157.2 53.0C157.8 53.6 159.1 54.3 160.4 54.0C161.7 53.7 163.5 52.7 165.2 51.3C166.8 49.8 169.4 46.1 170.3 45.1", 116),
    ("M170.3 45.1C170.9 44.6 173.2 43.6 174.0 42.3C174.9 41.0 175.0 38.1 175.2 37.3C174.3 39.5 170.7 47.7 170.0 50.4C169.2 53.2 170.2 53.1 171.0 53.8C171.8 54.5 173.5 55.1 174.9 54.7C176.2 54.2 178.0 52.4 179.1 51.3C180.3 50.2 181.1 49.1 181.9 48.0C182.6 47.0 183.4 45.6 183.7 45.1", 45),
    ("M178.6 29.3C178.4 29.6 177.4 31.0 177.1 31.3", 3),
    ("M183.7 45.1C184.2 44.7 185.7 43.6 186.5 42.9C187.2 42.2 187.5 41.9 188.3 40.9C189.1 39.9 190.2 38.6 191.4 36.8C192.5 35.0 194.4 31.9 195.3 30.3C196.3 28.8 196.9 27.9 197.2 27.5C196.9 27.4 195.6 27.1 195.3 27.1C193.8 30.4 187.7 42.8 186.0 46.8C184.2 50.9 185.0 50.3 185.1 51.4C185.2 52.6 186.2 53.4 186.5 53.8C187.2 53.8 189.2 54.3 190.7 53.5C192.3 52.7 194.4 50.5 195.8 49.1C197.3 47.7 198.8 45.8 199.4 45.1", 70),
    ("M188.3 36.3C190.2 36.2 197.5 35.9 199.4 35.8", 11),
    ("M199.4 45.1C199.8 44.8 201.0 44.0 201.6 43.3C202.2 42.6 202.5 41.9 203.0 40.9C203.5 39.9 203.9 38.5 204.7 37.3C205.4 36.1 205.8 34.8 207.4 33.7C209.1 32.7 213.0 31.4 214.5 30.9C216.1 30.3 216.1 30.5 216.9 30.5C217.8 30.5 219.2 30.9 219.6 31.0C219.7 31.3 220.0 32.1 220.0 32.7C220.0 33.3 219.8 34.0 219.6 34.4C219.4 34.9 218.9 35.1 218.8 35.3", 32),
    ("M204.0 40.2C204.2 40.6 204.0 41.6 205.0 42.4C206.0 43.2 208.7 44.2 209.8 45.1C210.9 46.0 211.5 46.9 211.8 47.7C212.1 48.6 212.1 49.3 211.6 50.2C211.2 51.1 210.3 52.3 209.3 53.1C208.2 54.0 206.4 54.8 205.4 55.3C204.3 55.9 203.7 56.3 202.8 56.5C201.9 56.8 200.3 56.8 199.7 56.7C199.1 56.6 199.3 56.4 199.2 56.0C199.1 55.6 199.1 54.6 199.2 54.1C199.4 53.7 200.1 53.3 200.2 53.1", 32),
    ("M223.0 51.9C223.2 52.3 223.9 53.5 224.1 53.8C223.9 54.1 223.7 54.3 222.9 55.5C222.0 56.8 219.6 60.4 218.9 61.3", 11),
    ("M262.3 38.5C262.3 38.1 262.2 36.5 262.1 36.1C261.8 36.0 261.1 35.1 259.9 35.3C258.7 35.5 256.6 35.9 254.7 37.3C252.7 38.7 249.7 42.3 248.4 43.8C247.0 45.2 247.2 44.9 246.7 45.8C246.2 46.7 245.5 48.1 245.3 49.1C245.1 50.0 245.4 50.7 245.6 51.4C245.9 52.2 245.6 53.2 246.7 53.6C247.8 54.1 250.2 54.4 252.3 54.1C254.4 53.9 257.4 52.9 259.3 51.9C261.2 51.0 262.5 49.5 263.7 48.4C264.8 47.2 265.8 45.7 266.2 45.1", 54),
    ("M278.4 36.8C278.0 36.5 276.7 35.1 275.6 35.3C274.4 35.5 272.8 36.8 271.5 38.0C270.1 39.2 268.5 41.0 267.6 42.4C266.6 43.8 266.1 44.9 265.7 46.3C265.2 47.7 264.4 49.6 264.8 50.9C265.3 52.3 268.0 53.9 268.6 54.5C269.4 54.2 271.8 53.7 273.4 52.8C274.9 51.9 276.6 50.6 277.8 49.1C278.9 47.6 279.8 45.0 280.3 43.8C280.8 42.5 280.7 42.4 280.8 41.7C280.9 41.0 280.8 40.0 280.8 39.7C280.6 39.7 279.9 39.7 279.8 39.7", 51),
    ("M276.9 46.5C277.1 47.0 277.4 48.8 277.8 49.5C278.2 50.3 278.8 50.9 279.5 51.1C280.1 51.3 280.9 51.3 281.7 50.9C282.4 50.6 282.9 50.0 283.9 49.1C284.8 48.1 286.7 45.8 287.3 45.1", 16),
    ("M287.7 45.5C288.7 44.7 291.6 43.0 293.9 40.7C296.3 38.4 299.6 34.8 301.9 31.9C304.2 29.0 306.3 25.3 307.7 23.2C309.1 21.1 310.0 20.3 310.3 19.3C310.6 18.2 309.7 17.1 309.6 16.7C309.0 16.6 307.1 15.9 305.9 16.2C304.6 16.5 303.6 16.9 302.1 18.6C300.7 20.3 298.8 23.3 297.0 26.3C295.2 29.3 292.8 33.6 291.2 36.6C289.6 39.6 288.3 42.0 287.5 44.3C286.7 46.6 286.2 48.8 286.3 50.4C286.3 52.0 287.0 53.0 287.8 53.6C288.7 54.2 290.1 54.2 291.4 54.0C292.7 53.7 294.1 53.1 295.5 52.1C296.9 51.1 298.6 49.0 299.5 47.9C300.5 46.7 301.1 45.6 301.4 45.1", 103),
    ("M301.7 45.5C302.8 44.7 305.7 43.0 308.0 40.7C310.4 38.4 313.7 34.8 316.0 31.9C318.3 29.0 320.4 25.3 321.8 23.2C323.2 21.1 324.1 20.3 324.4 19.3C324.7 18.2 323.8 17.1 323.7 16.7C323.1 16.6 321.2 15.9 320.0 16.2C318.7 16.5 317.7 16.9 316.2 18.6C314.8 20.3 312.9 23.3 311.1 26.3C309.3 29.3 306.9 33.6 305.3 36.6C303.7 39.6 302.4 42.0 301.6 44.3C300.7 46.6 300.3 48.8 300.4 50.4C300.4 52.0 301.1 53.0 301.9 53.6C302.8 54.2 304.2 54.2 305.5 54.0C306.8 53.7 308.2 53.1 309.6 52.1C310.9 51.1 312.6 49.0 313.6 47.9C314.6 46.7 315.2 45.6 315.5 45.1", 103),
    ("M320.8 45.8C321.5 45.5 323.8 44.3 325.2 43.6C326.6 42.9 328.0 42.4 328.9 41.6C329.9 40.7 330.6 39.4 330.8 38.5C331.0 37.6 330.2 36.5 330.1 36.1C329.6 36.0 328.5 35.2 326.9 35.8C325.3 36.3 322.1 38.6 320.6 39.5C319.1 40.4 318.9 40.5 318.1 41.4C317.2 42.2 316.1 43.6 315.3 44.6C314.6 45.6 314.0 46.6 313.6 47.5C313.3 48.4 313.1 49.4 313.3 50.2C313.4 51.1 313.5 51.9 314.5 52.6C315.4 53.3 316.9 54.5 318.9 54.5C320.9 54.5 324.7 53.3 326.4 52.6C328.0 52.0 327.8 51.4 328.8 50.6C329.7 49.8 331.2 48.6 332.2 47.7C333.1 46.8 333.9 45.6 334.2 45.1", 66),
    ("M349.0 38.5C349.0 38.1 348.8 36.5 348.8 36.1C348.4 36.0 347.8 35.1 346.6 35.3C345.3 35.5 343.3 35.9 341.3 37.3C339.4 38.7 336.4 42.3 335.0 43.8C333.7 45.2 333.8 44.9 333.3 45.8C332.8 46.7 332.1 48.1 332.0 49.1C331.8 50.0 332.1 50.7 332.3 51.4C332.5 52.2 332.2 53.2 333.3 53.6C334.4 54.1 336.8 54.4 338.9 54.1C341.0 53.9 344.0 52.9 345.9 51.9C347.8 51.0 349.2 49.5 350.4 48.4C351.5 47.2 352.5 45.7 352.9 45.1", 54),
    ("M352.9 45.1C353.3 44.7 354.8 43.6 355.6 42.9C356.4 42.2 356.6 41.9 357.5 40.9C358.3 39.9 359.3 38.6 360.5 36.8C361.7 35.0 363.5 31.9 364.5 30.3C365.4 28.8 366.0 27.9 366.3 27.5C366.0 27.4 364.8 27.1 364.5 27.1C362.9 30.4 356.8 42.8 355.1 46.8C353.4 50.9 354.1 50.3 354.2 51.4C354.3 52.6 355.4 53.4 355.6 53.8C356.3 53.8 358.3 54.3 359.8 53.5C361.4 52.7 363.5 50.5 364.9 49.1C366.4 47.7 367.9 45.8 368.5 45.1", 70),
    ("M357.5 36.3C359.3 36.2 366.7 35.9 368.5 35.8", 11),
    ("M373.8 45.8C374.5 45.5 376.9 44.3 378.2 43.6C379.6 42.9 381.0 42.4 381.9 41.6C382.9 40.7 383.6 39.4 383.8 38.5C384.0 37.6 383.3 36.5 383.1 36.1C382.6 36.0 381.5 35.2 379.9 35.8C378.4 36.3 375.1 38.6 373.6 39.5C372.2 40.4 372.0 40.5 371.1 41.4C370.2 42.2 369.1 43.6 368.4 44.6C367.6 45.6 367.0 46.6 366.7 47.5C366.3 48.4 366.2 49.4 366.3 50.2C366.5 51.1 366.6 51.9 367.5 52.6C368.4 53.3 369.9 54.5 371.9 54.5C373.9 54.5 377.8 53.3 379.4 52.6C381.1 52.0 380.8 51.4 381.8 50.6C382.7 49.8 384.3 48.6 385.2 47.7C386.1 46.8 386.9 45.6 387.2 45.1", 66),
    ("M406.6 38.2C406.4 37.8 405.9 36.3 405.2 35.8C404.6 35.3 404.2 34.9 402.8 35.1C401.5 35.3 399.0 36.0 397.1 37.0C395.2 37.9 393.2 39.3 391.5 40.7C389.8 42.1 387.9 44.1 386.9 45.5C385.9 46.9 385.7 48.1 385.5 49.2C385.3 50.4 385.2 51.5 385.9 52.3C386.5 53.1 389.0 53.8 389.6 54.1C390.2 53.7 391.7 52.8 393.2 51.6C394.6 50.4 396.6 48.7 398.4 47.0C400.2 45.3 402.0 43.1 403.9 41.4C405.8 39.7 407.5 38.8 409.8 37.0C412.1 35.1 415.1 32.6 417.6 30.3C420.2 28.0 423.5 24.9 425.0 23.0C426.4 21.1 426.1 20.0 426.3 18.9C426.5 17.9 426.2 17.1 426.2 16.7C425.7 16.6 424.6 15.8 423.4 16.1C422.3 16.3 420.4 17.3 419.2 18.1C418.0 18.9 417.5 19.4 416.5 20.8C415.4 22.3 413.8 24.9 412.7 26.8C411.6 28.6 411.1 29.3 409.8 32.0C408.5 34.8 406.0 40.1 404.7 43.3C403.5 46.5 402.7 49.1 402.2 51.4C401.7 53.8 401.4 55.9 401.5 57.4C401.6 58.9 402.2 59.7 402.8 60.3C403.5 60.9 404.5 61.1 405.2 61.1C406.0 61.1 406.9 60.6 407.3 60.5", 150),
]


def read_weeks(path):
    answer = json.load(open(path))
    try:
        weeks = answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    except (KeyError, TypeError):
        sys.exit(f"no contribution calendar in {path}: {json.dumps(answer)[:300]}")
    weeks = [w["contributionDays"] for w in weeks if w["contributionDays"]]
    if not weeks:
        sys.exit(f"the contribution calendar in {path} is empty")
    return weeks


def draw(weeks):
    n = len(weeks)
    x0 = (W - (n - 1) * PITCH) / 2
    span = (n - 1) * PITCH
    lantern_y = GROUND - (32.5 - 13.5) * SC
    drift = span / WALK * FALL      # how far the robot gets while a light is falling

    dim, defs, lights, sparks, months = [], [], [], [], []
    for w, days in enumerate(weeks):
        x = x0 + w * PITCH
        lit = []
        for day in days:
            y = TOP + day["weekday"] * PITCH
            level = LEVEL[day["contributionLevel"]]
            if level == 0:
                dim.append(f"M{x:.1f} {y:.1f}h.01")
                continue
            if level > 1:
                lit.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{RADIUS[level] + 3.6}" opacity=".16"/>')
            lit.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{RADIUS[level]}" opacity="{GLOW[level]}"/>')
        if lit:
            wait = f"--d:{WALK * w / max(n - 1, 1):.2f}s"
            defs.append(f'<g id="w{w}">{"".join(lit)}</g>')
            lights.append(f'<use class="wk" style="{wait}" href="#w{w}"/>')
            sparks.append(f'<use class="sp" style="{wait};transform-origin:{x + drift:.1f}px {lantern_y:.1f}px" href="#w{w}"/>')
        month = int(days[0]["date"][5:7])
        if w == 0 or month != int(weeks[w - 1][0]["date"][5:7]):
            if months and w - months[-1][0] < 3:
                months.pop()        # a sliver of a month at the left edge would collide with the next label
            months.append((w, f'<text x="{x - 3:.1f}" y="{TOP - 16}">{MONTHS[month - 1]}</text>'))

    total = sum(length for _, length in TITLE) or 1
    t, title = 0.2, []
    for d, length in TITLE:
        dur = max(0.05, 0.9 * length / total)
        title.append(f'<path class="ink" pathLength="1" style="animation-delay:{t:.2f}s;animation-duration:{dur:.2f}s" d="{d}"/>')
        t += dur

    nl = "\n      "
    alt = ("Commits, collected: a year of contributions drawn as a field of lights, "
           "with a small red robot walking underneath and gathering them in a lantern.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">{alt}</title>
  <style>
    text {{ font-family: "Avenir Next", Avenir, "Segoe UI", system-ui, sans-serif; font-size: 11.5px; fill: #a7a1c9; }}
    .ink {{ animation: draw 1s linear backwards; }}
    .fade {{ animation: appear 1s ease-out .6s backwards; }}
    .wk {{ fill: #fff8ea; animation: take {LOOP}s linear var(--d) infinite; }}
    .sp {{ fill: {MINT}; opacity: 0; animation: fall {LOOP}s ease-in var(--d) infinite; }}
    .walk {{ animation: walk {LOOP}s linear infinite, show {LOOP}s linear infinite; }}
    .hop {{ animation: hop .36s ease-in-out infinite alternate; }}
    .step {{ animation: step .36s ease-in-out infinite alternate; }}
    .full {{ animation: full {LOOP}s linear infinite; }}
    .eye {{ transform-box: fill-box; transform-origin: center; animation: blink 5s linear infinite; }}
    @keyframes draw {{ from {{ stroke-dasharray: 1.02 1.02; stroke-dashoffset: 1.02; opacity: 0; }} 3% {{ opacity: 1; }} to {{ stroke-dasharray: 1.02 1.02; stroke-dashoffset: 0; }} }}
    @keyframes appear {{ from {{ opacity: 0; }} }}
    @keyframes take {{ 0% {{ fill: {MINT}; }} 4% {{ fill: #8fe9d2; }} 80% {{ fill: #8fe9d2; }} 86%, 100% {{ fill: #fff8ea; }} }}
    @keyframes fall {{ 0% {{ opacity: 1; transform: none; }} {FALL / LOOP * 100:.2f}% {{ opacity: .9; transform: scale(.04); }} {FALL / LOOP * 100 + 0.1:.2f}%, 100% {{ opacity: 0; transform: scale(.04); }} }}
    @keyframes walk {{ 0% {{ transform: translateX(-{span:.1f}px); }} {WALK / LOOP * 100:.2f}%, 100% {{ transform: none; }} }}
    @keyframes show {{ 0% {{ opacity: 0; }} 1.5% {{ opacity: 1; }} 91% {{ opacity: 1; }} 95%, 100% {{ opacity: 0; }} }}
    @keyframes full {{ 0% {{ opacity: .15; }} {WALK / LOOP * 100:.2f}%, 100% {{ opacity: 1; }} }}
    @keyframes hop {{ to {{ transform: translateY(-1.4px); }} }}
    @keyframes step {{ from {{ transform: rotate(-17deg); }} to {{ transform: rotate(17deg); }} }}
    @keyframes blink {{ 0%, 94%, 100% {{ transform: scaleY(1); }} 97% {{ transform: scaleY(.1); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="night" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#11153a"/>
      <stop offset="1" stop-color="#231a48"/>
    </linearGradient>
    <radialGradient id="dawn" gradientUnits="userSpaceOnUse" cx="770" cy="{H + 40}" r="430">
      <stop offset="0" stop-color="#ffb27a" stop-opacity=".42"/>
      <stop offset=".3" stop-color="#d9708c" stop-opacity=".23"/>
      <stop offset=".65" stop-color="#6a428f" stop-opacity=".1"/>
      <stop offset="1" stop-color="#231a48" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
    <filter id="soft" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="3"/></filter>
    {nl.join(defs)}
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#night)"/>
    <rect width="{W}" height="{H}" fill="url(#dawn)"/>
    <g class="fade">
      {nl.join(label for _, label in months)}
    </g>
    <path class="fade" fill="none" stroke="{SILK}" stroke-opacity=".3" stroke-width="2.6" stroke-linecap="round" d="{"".join(dim)}"/>
    <g class="fade">
      {nl.join(lights)}
    </g>
    <g>
      {nl.join(sparks)}
    </g>
    <path fill="none" stroke="{SILK}" stroke-opacity=".7" d="M0 {GROUND}H{W}"/>

    <g transform="translate({x0 + span - 19 * SC:.1f} {GROUND - 32.5 * SC:.1f})"><g class="walk"><g transform="scale({SC})"><g class="hop">
      <g class="step" style="transform-origin:-5px 24px"><path stroke="{SILK}" stroke-width="2.2" stroke-linecap="round" d="M-5 24v6"/><rect x="-7" y="28.5" width="6" height="4" rx="1.6" fill="{SILK}"/></g>
      <g class="step" style="transform-origin:5px 24px;animation-delay:-.36s"><path stroke="{SILK}" stroke-width="2.2" stroke-linecap="round" d="M5 24v6"/><rect x="3" y="28.5" width="6" height="4" rx="1.6" fill="{SILK}"/></g>
      <path stroke="{SILK}" stroke-width="2.2" stroke-linecap="round" d="M0 -24V-17"/>
      <path stroke="{SILK}" stroke-width="2.6" stroke-linecap="round" d="M-11 10L-16 19"/>
      <circle cx="0" cy="-26.4" r="2.8" fill="{RED}"/>
      <rect x="-15.6" y="-10.5" width="31.2" height="7" rx="2" fill="{SILK}"/>
      <rect x="-13" y="-17" width="26" height="20" rx="6" fill="{RED}"/>
      <rect x="-3" y="2" width="6" height="5" fill="{SILK}"/>
      <rect x="-11" y="6" width="22" height="18" rx="5" fill="{RED}"/>
      <rect x="-9.5" y="-13.2" width="19" height="12.2" rx="4" fill="{DARK}"/>
      <g class="eye" fill="#fff8ea"><circle cx="-2.8" cy="-7.2" r="2.3"/><circle cx="5.6" cy="-7.2" r="2.3"/></g>
      <rect x="-7.2" y="9.4" width="14.4" height="11.4" rx="2.6" fill="{DARK}"/>
      <path stroke="{SILK}" stroke-width="2.6" stroke-linecap="round" d="M11 10L19 6.5"/>
      <path stroke="{SILK}" stroke-width=".9" d="M19 6.5V9"/>
      <circle class="full" cx="19" cy="13.5" r="7" fill="{MINT}" opacity=".7" filter="url(#soft)"/>
      <rect x="15.4" y="9" width="7.2" height="9" rx="2.6" fill="{DARK}" stroke="{SILK}" stroke-width=".9"/>
      <circle class="full" cx="19" cy="13.5" r="2.3" fill="#8fe9d2"/>
    </g></g></g></g>

    <g fill="none" stroke="{SILK}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
      {nl.join(title)}
    </g>
  </g>
</svg>
'''


def main():
    src, out = sys.argv[1:3]
    weeks = read_weeks(src)
    svg = draw(weeks)
    # refuse to publish a broken picture: it must parse, and show every day it was given
    root = ET.fromstring(svg)
    lit = {str(g) for g in GLOW[1:]}
    shown = svg.count("h.01") + sum(c.get("opacity") in lit for c in root.iter("{http://www.w3.org/2000/svg}circle"))
    assert shown == sum(len(days) for days in weeks), (shown, sum(len(days) for days in weeks))
    open(out, "w").write(svg)
    print(f"{out}: {len(weeks)} weeks, {shown} days, {len(svg)} bytes")


if __name__ == "__main__":
    main()
