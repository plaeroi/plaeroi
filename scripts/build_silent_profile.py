"""Rebuild the nine monochrome profile scenes with python scripts/build_silent_profile.py."""

import re
from datetime import date
from html import escape
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path
from random import Random
from xml.etree import ElementTree as ET

ASSETS = Path(__file__).resolve().parents[1] / "assets"
GRAY = tuple(
    f"{value:02x}" * 3 for value in (9, 21, 41, 56, 80, 112, 144, 201, 229, 245)
)


def rect(x, y, w, h, tone):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#{GRAY[tone]}"/>'


def shape(d, tone, cls=""):
    return f'<path d="{d}" fill="#{GRAY[tone]}" class="{cls}"/>'


def line(d, tone, cls="", extra=""):
    return f'<path d="{d}" fill="none" stroke="#{GRAY[tone]}" class="{cls}" {extra}/>'


def group(svg, transform="", cls=""):
    attr = (f' transform="{transform}"' if transform else "") + (
        f' class="{cls}"' if cls else ""
    )
    return f"<g{attr}>{svg}</g>"


def place(svg, x, y, scale=1):
    return group(svg, f"translate({x} {y}) scale({scale})")


def label(x, y, text, size=16, tone=8, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" fill="#{GRAY[tone]}" font-size="{size}" '
        f'text-anchor="{anchor}" font-family="Consolas, monospace">{escape(text)}</text>'
    )


def light(x, y, rx, ry, opacity):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" opacity="{opacity}" fill="url(#light)"/>'


def clip(body, name, x, y, w, h):
    return (
        f'<clipPath id="{name}">{rect(x, y, w, h, 9)}</clipPath>'
        f'<g clip-path="url(#{name})">{body}</g>'
    )


def write(name, h, title, body, css=""):
    # One self-contained image per location. Each pose has a motion-free default.
    styles = [css]
    if 'class="coat"' in body:
        styles.append(CHARACTER)
    if "moonlit" in body:
        styles.append(WEATHER)
    if 'class="float"' in body:
        styles.append(ROBOT)
    if 'class="relay"' in body:
        styles.append(RELAY)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{h}" viewBox="0 0 720 {h}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<defs><radialGradient id="light"><stop stop-color="#f5f5f5"/><stop offset="1" stop-color="#f5f5f5" stop-opacity="0"/></radialGradient></defs>
<style>{"".join(styles)}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<g shape-rendering="crispEdges">{rect(0, 0, 720, h, 0)}{body}</g>
</svg>
'''
    svg = svg.replace(' class=""', "")
    ET.fromstring(svg)
    assert all(c[:2] == c[2:4] == c[4:] for c in re.findall(r"#([0-9a-f]{6})\b", svg))
    (ASSETS / f"silent-{name}.svg").write_text(svg, encoding="utf-8")


def flecks(rng, x, y, w, h, count, tone, size=1):
    return shape(
        "".join(
            f"M{rng.randrange(x, x + w)} {rng.randrange(y, y + h)}h{size}v{size}h-{size}Z"
            for _ in range(count)
        ),
        tone,
    )


# A short travelling dash and a round leading point reuse the rail animation
# from the original interdisciplinary diagram. Normalize every route to 100.
RELAY = """
.relay{animation:relay var(--duration,6s) linear var(--delay,0s) infinite}
@keyframes relay{0%{stroke-dashoffset:10;opacity:0}12%,87%{opacity:1}100%{stroke-dashoffset:-90;opacity:0}}
"""


def route(d, duration=6, delay=0, width=4, track=3):
    rail = line(d, track, extra='stroke-width="1.5"')
    timing = f'style="--duration:{duration}s;--delay:{delay}s"'
    attrs = 'pathLength="100" stroke-linecap="round"'
    glow = line(
        d, 6, "relay", f'{attrs} stroke-width="2" stroke-dasharray="0 91 9 0" {timing}'
    )
    tip = line(
        d,
        9,
        "relay",
        f'{attrs} stroke-width="{width}" stroke-dasharray=".05 99.95" {timing}',
    )
    return rail + glow + tip


ROBOT = """
.float{transform-origin:9px 8px;animation:float 5.4s ease-in-out infinite}
.optics{transform-origin:8px 7px;animation:focus 7.7s ease-in-out infinite}
.jet{animation:jet 1.8s ease-in-out infinite alternate}
@keyframes float{
  0%,100%{transform:translate(0,0) rotate(-2deg)}
  32%{transform:translate(-1px,-3px) rotate(3deg)}
  61%{transform:translate(1px,-1px) rotate(-3deg)}
  83%{transform:translate(0,-2px) rotate(1deg)}
}
@keyframes focus{
  0%,22%,90%,100%{transform:translateX(0)}
  27%,61%{transform:translateX(-1px)}
  64%{transform:translateX(-1px) scaleY(.15)}
  67%{transform:translateX(-1px)}
  74%,85%{transform:translateX(2px)}
}
@keyframes jet{from{opacity:.4}to{opacity:1;transform:translateY(1px)}}
"""


def robot_shell():
    return (
        shape("M2 3H5V1H13V3H16V5H18V11H15V14H3V12H0V5H2Z", 5)
        + rect(4, 2, 9, 2, 8)
        + rect(1, 5, 16, 6, 0)
        + rect(5, 12, 8, 1, 7)
        + rect(0, 6, 1, 4, 7)
        + rect(17, 6, 1, 4, 7)
        + group(rect(6, 15, 6, 1, 8) + rect(8, 17, 2, 1, 5), cls="jet")
    )


def robot():
    eyes = group(rect(4, 6, 2, 3, 9) + rect(10, 6, 2, 3, 9), cls="optics")
    return group(robot_shell() + eyes, cls="float")


CHARACTER = """
.coat{transform-origin:16px 43px;animation:breathe 3.8s ease-in-out infinite alternate}
.scarf{transform-origin:11px 22px;animation:wave 4.5s ease-in-out infinite alternate}
.eyes{transform-box:fill-box;transform-origin:center;animation:blink 5.6s steps(1) infinite}
@keyframes breathe{to{transform:scaleY(1.045)}}
@keyframes wave{0%{transform:rotate(-6deg)}55%{transform:rotate(17deg)}100%{transform:rotate(6deg)}}
@keyframes blink{0%,94%,99%,100%{transform:scaleY(1)}95%,98%{transform:scaleY(.25)}96%,97%{transform:scaleY(0)}}
"""


def portrait_head(profile=False):
    # The same side-swept fringe, ear cup and mic identify the engineer in every room.
    hair = shape(
        "M5 7H3V5H7V3H11V1H16V0H21V2H25V4H27V7H29V11H27V15H24V18H21V20H10V18H7V16H5V12H3V9H5Z",
        0,
    )
    if profile:
        face = shape("M12 6H23V9H25V13H27V15H25V18H23V20H16V18H13V16H10V10H12Z", 7)
        face += shape("M11 9H15V15H17V18H23V20H16V18H12V16H10Z", 6)
        face += rect(20, 10, 5, 1, 2) + rect(21, 16, 3, 1, 4)
        eyes = rect(22, 12, 2, 2, 0)
    else:
        face = shape(
            "M10 7H24V10H26V15H24V17H22V19H20V20H15V19H12V17H10V15H9V11H10Z", 7
        )
        face += shape("M10 10H13V15H15V18H21V19H18V20H15V19H12V17H10Z", 6)
        face += shape("M13 10H16V11H13ZM20 10H24V11H20ZM17 17H20V16H21V17H20V18H17Z", 3)
        face += rect(18, 14, 1, 1, 5) + rect(23, 13, 2, 2, 8)
        eyes = rect(14, 12, 2, 2, 1) + rect(21, 12, 2, 2, 1)
    fringe = shape(
        "M5 8H7V5H11V3H16V2H20V3H24V5H26V7H28V9H24V7H21V8H18V11H16V8H14V10H11V13H8V11H5Z",
        2,
    )
    fringe += shape(
        "M6 8H9V5H13V4H18V3H21V5H17V6H14V8H10V9H6ZM19 7H22V6H24V7H22V8H19Z", 4
    )
    fringe += rect(11, 5, 3, 1, 6) + rect(17, 3, 3, 1, 5)
    headset = (
        rect(6, 10, 5, 7, 0)
        + rect(6, 11, 4, 5, 4)
        + rect(6, 12, 1, 3, 8)
        + rect(8, 12, 1, 2, 6)
    )
    headset += line("M8 16V18H15", 4) + rect(14, 17, 2, 1, 2)
    return hair + face + group(eyes, cls="eyes") + fringe + headset


def jacket(*, free_arm=False):
    tail = shape("M13 20H6V22H1V25H-5V29H-2V28H4V26H9V24H13Z", 6)
    tail += shape("M11 21H6V23H2V25H5V24H9V23H11Z", 8)
    coat = shape(
        "M9 21H24V23H27V26H29V34H26V42H28V47H21V45H11V47H4V42H6V36H3V26H6V23H9Z", 0
    )
    coat += shape(
        "M8 23H13V25H15V42H9V44H6V42H8V35H5V26H8ZM20 23H25V27H27V35H24V42H26V44H20Z", 2
    )
    coat += shape(
        "M8 24H11V27H14V32H12V29H10V26H7V30H5V26H8ZM20 26H22V24H26V26H23V29H21V32H19Z",
        5,
    )
    coat += shape("M10 20H23V23H20V25H16V28H14V25H11V23H10Z", 6)
    coat += shape("M10 20H22V22H17V23H13V22H10ZM14 25H16V31H14Z", 8)
    coat += rect(8, 37, 16, 2, 1) + rect(14, 37, 4, 2, 6) + rect(15, 33, 2, 1, 5)
    coat += (
        shape("M20 30H25V31H23V32H22V31H20Z", 8)
        + rect(6, 32, 3, 1, 6)
        + rect(6, 34, 3, 1, 5)
    )
    coat += shape("M4 31H6V36H8V38H5V36H4Z", 5) + rect(6, 37, 2, 2, 6)
    if not free_arm:
        coat += shape("M26 30H28V35H26V38H24V36H26Z", 5) + rect(24, 37, 2, 2, 6)
    coat += rect(20, 40, 4, 3, 4) + rect(21, 40, 2, 1, 7)
    return group(tail, cls="scarf") + group(coat, cls="coat")


def boots():
    return (
        shape("M8 44H14V51H13V55H5V52H8ZM19 44H25V52H28V55H20V51H19Z", 1)
        + shape("M6 53H13V55H5V54H6ZM20 53H27V54H28V55H20Z", 6)
        + rect(9, 45, 2, 6, 5)
        + rect(22, 45, 2, 6, 5)
    )


def seated():
    seat = shape("M0 31H4V44H28V48H16V57H23V59H5V57H12V48H0Z", 4)
    legs = shape("M9 42H30V51H33V55H25V46H9Z", 5)
    hand = (
        shape("M24 27H27V33H37V36H24Z", 4)
        + rect(34, 33, 5, 3, 7)
        + rect(30, 33, 2, 3, 6)
    )
    return (
        seat
        + legs
        + jacket()
        + group(portrait_head(True), cls="nod")
        + group(hand, cls="hand")
    )


WEATHER = """
.moonlit{animation:stars 9s ease-in-out infinite alternate}
.clouds{animation:cloud 44s ease-in-out infinite alternate}
.valley{animation:mist 21s ease-in-out infinite alternate}
.water{animation:ripple 4.5s ease-in-out infinite alternate}
@keyframes stars{to{opacity:.3}}
@keyframes cloud{to{transform:translateX(52px)}}
@keyframes mist{from{opacity:.25}to{transform:translateX(-22px);opacity:.55}}
@keyframes ripple{to{transform:translateX(4px);opacity:.43}}
"""


def mountain(rng, base, peaks, tone, snow):
    """Build a stepped ridge, with a light side and a shaded side to each peak."""
    ridge, facets = [], []
    for (x0, y0), (x1, y1) in pairwise(peaks):
        for x in range(x0, x1, 3):
            y = round((y0 + (y1 - y0) * (x - x0) / (x1 - x0)) / 2) * 2 + rng.choice(
                (-2, 0, 0, 2)
            )
            ridge.append(f"H{x}V{y}")
            if snow and y1 < y0 and y < base - 37:
                facets.append(f"M{x} {y}h3v{rng.randrange(1, 7) * 2}h-3Z")
    return shape(f"M0 {base}" + "".join(ridge) + f"H720V{base}Z", tone) + shape(
        "".join(facets) or "M0 0", tone + 1
    )


def panorama(seed, floor, moon_x, moon_y):
    rng = Random(seed)
    sky = rect(0, 0, 720, floor, 1) + light(moon_x, moon_y, 175, 147, 0.24)
    sky += flecks(rng, 0, 4, 720, floor - 48, 78, 5)
    sky += group(flecks(rng, 0, 6, 720, floor - 58, 31, 8, 2), cls="moonlit")
    sky += place(
        shape(
            "M-10 -20H10V-17H15V-13H18V-8H21V8H18V13H15V17H10V20H-10V17H-15V13H-18V8H-21V-8H-18V-13H-15V-17H-10Z",
            8,
        )
        + shape("M-17 0H-9V-6H-3V5H-10V9H-17ZM2 7H11V13H2ZM7 -14H12V-9H7Z", 7),
        moon_x,
        moon_y,
    )
    clouds = ""
    for x, y in ((-10, 35), (162, 82), (423, 46), (560, 68)):
        clouds += place(
            shape("M0 9H22V6H47V3H72V0H94V4H108V7H143V10H170V12H88V14H14V12H0Z", 3)
            + rect(33, 14, 87, 1, 5)
            + rect(80, 17, 55, 1, 4),
            x,
            y,
        )
    sky += group(clouds, cls="clouds")
    sky += mountain(
        rng,
        floor,
        [
            (0, floor - 59),
            (55, floor - 42),
            (136, floor - 94),
            (173, floor - 66),
            (197, floor - 73),
            (289, floor - 32),
            (384, floor - 64),
            (428, floor - 51),
            (502, floor - 82),
            (601, floor - 24),
            (671, floor - 57),
            (720, floor - 53),
        ],
        4,
        True,
    )
    sky += mountain(
        rng,
        floor,
        [
            (0, floor - 31),
            (94, floor - 56),
            (217, floor - 14),
            (304, floor - 38),
            (381, floor - 15),
            (447, floor - 31),
            (527, floor - 19),
            (643, floor - 63),
            (720, floor - 33),
        ],
        2,
        False,
    )
    sky += group(
        shape(
            f"M0 {floor - 33}h150v3h137v4h159v4h-177v3H0ZM410 {floor - 37}h128v-4h206v10H410Z",
            5,
        ),
        cls="valley",
    )
    lights = ""
    for x in range(0, 720, 9):
        h = rng.randrange(3, 19)
        sky += rect(x, floor - h, 8, h, 1)
        lights += rect(x + 2, floor - h + 2, 2, 1, rng.choice((5, 6, 8)))
        if h > 9:
            sky += rect(x + 5, floor - h + 5, 1, 2, 6)
    sky += group(lights, cls="moonlit") + rect(0, floor, 720, 28, 2)
    glints = "".join(
        f"M{moon_x - rng.randrange(8, 43)} {floor + y}h{rng.randrange(10, 54)}v1h-13Z"
        for y in range(1, 25, 2)
    )
    return sky + group(
        shape(glints, 6) + flecks(rng, 4, floor + 1, 707, 22, 100, 4, 2), cls="water"
    )


def rain(rng, name, x, y, width, height):
    # Repeat the same strip one tile higher so the loop has no visible reset.
    drops = "".join(
        f"M{rng.randrange(width)} {rng.randrange(height)}l-3 10"
        for _ in range(width // 9)
    )
    layer = line(drops, 6) + place(line(drops, 6), 8, -height)
    return clip(place(group(layer, cls="rain"), x, y), name, x, y, width, height), (
        ".rain{opacity:.25;animation:shower 2.25s linear infinite}"
        f"@keyframes shower{{to{{transform:translate(-8px,{height}px)}}}}"
    )


def observatory():
    scene = panorama(37, 194, 563, 63)
    aircraft = shape(
        "M0 0H4L10 7H29L34 9H40L45 12H36L31 13H23L13 18H8L15 13H6L0 10H4Z", 8
    )
    aircraft += (
        shape("M16 8L10 3H14L24 8Z", 5) + rect(31, 9, 4, 1, 2) + rect(42, 11, 2, 1, 9)
    )
    aircraft += line("M-75 9H3M-46 12H6", 4)
    # A short flight of linked stars draws the companion's gaze above the peaks.
    scene += route("M232 49L265 24L307 41L342 22L378 35L416 17", 10, -3, 3, 2)
    for x, y in ((232, 49), (265, 24), (307, 41), (342, 22), (378, 35), (416, 17)):
        scene += rect(x - 1, y - 1, 3, 3, 7)
    scene += group(place(aircraft, 10, 82), cls="transit")
    drops, css = rain(Random(1), "window", 0, 0, 720, 220)
    scene += drops
    for x in (0, 201, 449, 709):
        scene += rect(x, 0, 11, 223, 0) + rect(x + 10, 0, 2, 218, 4)
        scene += place(shape("M0 0H37L11 27H0Z", 0) + line("M12 22L33 1", 4), x, 0)
    scene += rect(0, 0, 720, 8, 0) + rect(0, 220, 720, 132, 0) + rect(0, 220, 720, 3, 5)
    for x in (25, 230, 476):
        scene += rect(x, 229, 170, 2, 3) + rect(x, 234, 142, 1, 2)
    scene += shape("M492 263H687V269H492ZM501 269H510V332H501ZM668 269H676V332H668Z", 3)
    scene += light(583, 246, 116, 97, 0.19)
    scene += (
        rect(525, 195, 92, 57, 4)
        + rect(528, 198, 86, 51, 0)
        + rect(563, 252, 11, 11, 5)
    )
    scene += line(
        "M533 226H547L556 217L565 235L578 208L588 225H607",
        8,
        "trace",
        'stroke-dasharray="8 4"',
    )
    scene += line("M536 208H553M536 211H545M536 241H600", 4)
    scene += (
        rect(623, 227, 32, 35, 2) + rect(629, 233, 21, 10, 1) + rect(633, 238, 12, 2, 7)
    )
    scene += rect(536, 260, 68, 3, 6) + rect(498, 251, 13, 12, 5)
    scene += group(
        shape(
            "M362 306H437V309H407V313H383V315H340V312H362ZM537 295H621V298H587V303H546Z",
            2,
        ),
        cls="water",
    )
    body = boots() + jacket() + group(portrait_head(True), cls="watch")
    scene += place(body, 365, 184, 2.2) + place(
        group(robot(), cls="spotter"), 449, 224, 1.75
    )
    scene += (
        label(24, 282, "AAKASH", 40, 9)
        + label(26, 309, "Aerospace Engineering", 19, 7)
        + label(26, 332, "× Computational Science", 19, 7)
    )
    write(
        "observatory",
        350,
        "A night flight over the peaks beyond the observatory",
        scene,
        css
        + """
.transit{animation:transit 29s linear -10s infinite;opacity:0}
.watch{transform-origin:16px 19px;animation:follow 29s ease-in-out -10s infinite}
.trace{animation:trace 3.5s linear infinite}
@keyframes transit{0%{transform:translate(-60px,0);opacity:0}9%,84%{opacity:1}93%,100%{transform:translate(805px,-57px);opacity:0}}
.spotter{transform-origin:9px 8px;animation:spot 29s ease-in-out -10s infinite}
@keyframes spot{
  0%,29%,84%,100%{transform:translate(0,0)}
  36%{transform:translate(-6px,-1px) rotate(-8deg)}
  42%{transform:translate(-5px,-5px) rotate(4deg)}
  52%{transform:translate(0,-22px) rotate(-12deg)}
  66%{transform:translate(12px,-26px) rotate(9deg)}
  77%{transform:translate(8px,-5px) rotate(5deg)}
}
@keyframes follow{
  0%,32%,86%,100%{transform:rotate(0)}
  39%,43%{transform:rotate(9deg)}
  53%,67%{transform:rotate(-13deg)}
  76%{transform:rotate(-4deg)}
}
@keyframes trace{to{stroke-dashoffset:-36}}
""",
    )


def archive():
    front, side = portrait_head(), portrait_head(True)
    heads = (
        group(front, cls="portrait-front")
        + group(group(side, "translate(33 0) scale(-1 1)"), cls="portrait-left")
        + group(side, cls="portrait-right")
        + group(group(side, "rotate(8 16 19)"), cls="portrait-down")
    )
    # The elbow stays at the jacket cuff. The palm rises to meet the robot.
    forearm = shape("M24 30H29V36H28V38H24Z", 4) + rect(24, 35, 5, 2, 6)
    palm = shape("M24 37H28V40H27V42H24V41H23V39H24Z", 7) + rect(23, 39, 1, 2, 9)
    forearm += group(palm, cls="palm")
    portrait = (
        boots()
        + jacket(free_arm=True)
        + group(heads, cls="glance")
        + group(forearm, cls="portrait-reach")
    )
    scene = rect(0, 0, 720, 240, 1) + rect(0, 0, 720, 2, 4)
    scene += rect(14, 14, 184, 212, 2) + light(118, 100, 115, 127, 0.27)
    scene += flecks(Random(182), 18, 16, 175, 205, 125, 4, 1)
    scene += line("M15 42V15H42M171 15H197V42M15 198V225H42M171 225H197V198", 6)
    scene += (
        light(98, 161, 78, 57, 0.1)
        + rect(30, 208, 141, 3, 0)
        + place(portrait, 44, 32, 3.2)
    )
    shell = robot_shell()
    shell += group(rect(5, 7, 8, 1, 7), cls="robot-idle-eye")
    shell += group(rect(4, 6, 2, 3, 9) + rect(10, 6, 2, 3, 9), cls="robot-alert-eyes")
    shell += group(
        shape("M3 8H4V6H7V8H8V9H6V8H5V9H3ZM10 8H11V6H14V8H15V9H13V8H12V9H10Z", 9),
        cls="robot-greet",
    )
    scene += place(group(shell, cls="archive-robot"), 158, 123, 1.65)
    scene += group(
        light(161, 121, 30, 30, 0.46)
        + line(
            "M155 111L151 106M162 108V101M169 111L174 106", 9, extra='stroke-width="2"'
        ),
        cls="robot-signal",
    )
    scene += label(225, 46, "about.txt", 20, 7) + group(
        rect(340, 44, 12, 3, 8), cls="cursor"
    )
    scene += route("M226 63H385L393 55H457L465 63H689", 8, -1, 4) + label(
        225, 103, "Aerospace engineering", 29, 9
    )
    scene += label(225, 132, "Undergraduate", 22, 7)
    scene += label(225, 174, "Physics, mathematics & simulation", 20)
    scene += label(225, 203, "Open scientific software", 20)

    write(
        "archive",
        226,
        "The engineer looks around, blinks and reaches toward a small hovering companion",
        scene,
        """
.cursor{animation:cursor 1.25s steps(1) infinite}
@keyframes cursor{50%{opacity:0}}
.glance{transform-origin:16px 19px;animation:glance 17s ease-in-out infinite}
@keyframes glance{
  0%,12%,33%,45%,72%,76%,93%,100%{transform:translate(0,0)}
  15%,29%{transform:translate(-1px,1px) scaleX(.9)}
  19%,25%{transform:translate(-2px,0) rotate(-4deg)}
  48%,68%{transform:translate(1px,1px) scaleX(.9)}
  52%,64%{transform:translate(2px,0) rotate(4deg)}
  79%,89%{transform:translate(1px,1px) scaleX(.94)}
  83%,86%{transform:translate(1px,1px) rotate(2deg)}
}
.portrait-front{animation:portrait-front 17s steps(1,end) infinite}
.portrait-left,.portrait-right,.portrait-down,.portrait-reach{opacity:0}
.portrait-left{animation:portrait-left 17s steps(1,end) infinite}
.portrait-right{animation:portrait-right 17s steps(1,end) infinite}
.portrait-down{animation:portrait-down 17s steps(1,end) infinite}
.portrait-reach{transform-origin:26px 31px;animation:reach 17s ease-in-out infinite;opacity:1}
.palm{transform-origin:26px 37px;animation:palm 17s ease-in-out infinite}
.archive-robot{transform-origin:9px 8px;animation:robot-react 17s ease-in-out infinite}
.robot-idle-eye{animation:robot-idle 17s steps(1,end) infinite}
.robot-alert-eyes,.robot-greet,.robot-signal{opacity:0}
.robot-alert-eyes{animation:robot-alert 17s steps(1,end) infinite}
.robot-greet{animation:robot-greet 17s steps(1,end) infinite}
.robot-signal{animation:robot-signal 17s ease-in-out infinite}
/* Start just before the first look. The entire exchange shares one clock. */
.glance,.portrait-front,.portrait-left,.portrait-right,.portrait-down,.portrait-reach,
.palm,.archive-robot,.robot-idle-eye,.robot-alert-eyes,.robot-greet,.robot-signal{animation-delay:-7s}
@keyframes reach{
  0%,70%,95%,100%{transform:rotate(6deg)}
  74%{transform:rotate(-14deg)}
  80%,85%{transform:rotate(-84deg)}
  87%{transform:rotate(-76deg)}
  90%{transform:rotate(-87deg)}
}
@keyframes palm{0%,77%,93%,100%{transform:rotate(0)}81%,88%{transform:rotate(-17deg)}}
@keyframes robot-react{
  0%,100%{transform:translate(0,0)}
  15%{transform:translate(-3px,-3px) rotate(-4deg)}
  26%{transform:translate(0,-7px) rotate(-9deg)}
  41%{transform:translate(1px,1px) rotate(3deg)}
  51%{transform:translate(-3px,-5px) rotate(-8deg)}
  56%{transform:translate(-7px,-12px) rotate(-13deg)}
  61%{transform:translate(-6px,-9px) rotate(-5deg)}
  70%{transform:translate(0,-4px) rotate(3deg)}
  78%{transform:translate(0,-12px) rotate(-7deg)}
  82%,85%{transform:translate(-7px,-8px)}
  88%{transform:translate(-3px,-16px) rotate(8deg)}
  92%{transform:translate(1px,-11px) rotate(-3deg)}
}
@keyframes robot-idle{0%,30%,94%,100%{opacity:1}17%,50%{opacity:0}}
@keyframes robot-alert{0%,30%,59%,82%,100%{opacity:0}17%,50%,61%,90%{opacity:1}}
@keyframes robot-greet{0%,90%,100%{opacity:0}82%{opacity:1}}
@keyframes robot-signal{0%,81%,88%,100%{opacity:0}83%{opacity:.9}87%{opacity:.15;transform:translateY(-6px)}}
@keyframes portrait-front{0%,29%,68%,90%,100%{opacity:1}15%,48%,79%{opacity:0}}
@keyframes portrait-left{0%,29%,100%{opacity:0}15%{opacity:1}}
@keyframes portrait-right{0%,68%,100%{opacity:0}48%{opacity:1}}
@keyframes portrait-down{0%,90%,100%{opacity:0}79%{opacity:1}}
""",
    )


def study():
    rng = Random(54)
    scene = rect(0, 0, 720, 248, 1) + rect(18, 12, 211, 156, 4)
    scene += clip(
        place(panorama(11, 180, 241, 64), 24, 17, 0.7), "view", 24, 17, 199, 145
    )
    drops, css = rain(rng, "pane", 24, 17, 199, 145)
    scene += drops + rect(115, 17, 6, 145, 1) + rect(24, 85, 199, 5, 1)
    scene += rect(246, 15, 256, 113, 3) + rect(251, 20, 246, 103, 2)
    scene += line("M269 37H474M269 102H474M305 24V119M390 24V119M445 24V119", 4)
    scene += line("M272 73Q312 45 379 61L472 76Q330 89 272 73Z", 8)
    scene += line(
        "M272 53Q340 22 472 65M272 88Q315 107 472 86",
        6,
        "flow",
        'stroke-dasharray="7 5"',
    )
    scene += label(393, 44, "α", 16, 7)
    for y in (9, 61, 113):
        scene += rect(519, y, 181, 49, 0) + rect(515, y + 47, 189, 5, 4)
        for x in range(526, 688, 12):
            height = rng.randrange(24, 47)
            scene += rect(x, y + 47 - height, 10, height, rng.choice((2, 3, 4, 5)))
            scene += rect(x + 2, y + 55 - height, 6, 2, 6) + rect(
                x + 2, y + 41, 6, 1, 6
            )
    scene += light(380, 183, 217, 130, 0.3)
    scene += shape("M410 99H458L509 183H335Z", 6, "lamp")
    scene += line("M495 182L511 120L451 82", 6, extra='stroke-width="4"')
    scene += shape("M427 80H453V88H461V102H411V96H418V87H427Z", 4) + rect(
        414, 102, 44, 4, 9
    )
    scene += group(flecks(rng, 398, 112, 63, 60, 21, 8), cls="dust")
    scene += (
        rect(36, 184, 655, 7, 5)
        + rect(35, 191, 656, 6, 2)
        + rect(68, 197, 9, 44, 3)
        + rect(654, 197, 9, 44, 3)
    )
    for x, y in ((154, 178), (162, 171), (151, 164)):
        scene += rect(x, y, 71, 6, 4) + rect(x + 4, y + 2, 67, 2, 7)
    scene += line("M356 198H492M350 205H484", 2)
    scene += shape("M351 180L380 173L389 177L423 172V183H351Z", 6)
    scene += line("M350 179L376 171L389 176L424 170", 8)
    scene += shape("M389 176L423 169V173L389 181Z", 9, "page")
    scene += place(seated(), 289, 115, 2) + place(
        group(robot(), cls="reader"), 549, 144, 1.65
    )
    write(
        "study",
        244,
        "Reading under a desk lamp as rain passes the window",
        scene,
        css
        + """
.flow{animation:stream 6s linear infinite}.page{transform-origin:389px 178px;animation:page 8s ease-in-out infinite}
.lamp{opacity:.24;animation:lamp 9s ease-in-out infinite alternate}.dust{opacity:.46;animation:dust 7s ease-in-out infinite alternate}
.nod{transform-origin:16px 19px;animation:read 8s ease-in-out infinite}
.hand{transform-origin:22px 28px;animation:hand 8s ease-in-out infinite}
.reader{transform-origin:9px 8px;animation:read-along 16s ease-in-out -6s infinite}
@keyframes read-along{
  0%,21%,100%{transform:translate(0,0)}
  32%{transform:translate(-35px,-9px) rotate(-6deg)}
  46%,72%{transform:translate(-74px,-8px) rotate(-10deg)}
  78%{transform:translate(-79px,-13px) rotate(-4deg)}
  85%{transform:translate(-70px,-17px) rotate(4deg)}
}
@keyframes read{0%,42%,80%,100%{transform:rotate(8deg)}55%{transform:rotate(-4deg)}}
@keyframes stream{to{stroke-dashoffset:-48}}@keyframes lamp{to{opacity:.34}}
@keyframes dust{to{transform:translate(7px,-11px);opacity:.15}}
@keyframes hand{0%,51%,82%,100%{transform:rotate(0)}62%{transform:rotate(-14deg)}73%{transform:rotate(-6deg)}}
@keyframes page{0%,56%{transform:scaleX(1)}64%{transform:skewY(-38deg) scaleX(.5)}72%,95%{transform:scaleX(-1)}96%{opacity:0;transform:scaleX(-1)}97%{opacity:0;transform:scaleX(1)}100%{opacity:1}}
""",
    )


def workbench():
    scene = rect(0, 0, 720, 254, 1) + light(356, 84, 348, 163, 0.24)
    for x in (20, 256, 492):
        scene += rect(x, 18, 208, 119, 4) + rect(x + 4, 22, 200, 111, 0)
        scene += rect(x + 96, 137, 17, 36, 4) + rect(x + 68, 168, 74, 5, 5)
        scene += rect(x + 188, 134, 7, 2, 8)
        scene += line(f"M{x + 117} 137q13 34 45 33", 2)
    for y in range(34, 125, 12):
        offset = round(29 * sin((y - 25) / 107 * pi))
        direction = -1 if y <= 78 else 1
        height = y + direction * offset
        d = f"M29 {y}C64 {y} 74 {height} 112 {height}S180 {y} 220 {y}"
        scene += line(d, 3) + line(
            d, 8, "flow", 'pathLength="120" stroke-dasharray="2 28" stroke-width="2"'
        )
    scene += shape("M66 79Q90 55 190 79Q103 91 66 79Z", 7)
    for i in range(11):
        x = 271 + i * 17
        y = 31 + i * 9
        scene += line(f"M{x} 31L{x - 7} 76L{x} 121M270 {y}H443", 3)
        if i < 10:
            scene += line(
                f"M{x} 31l10 45l7 45M{x + 9} 31l-7 45l7 45",
                6,
                "mesh",
                'pathLength="100" stroke-dasharray="100"',
            )
    scene += line("M502 77H686M502 47H686M502 107H686", 3)
    trace = ""
    for i in range(3):
        trace += line(f"M{504 + i * 96} 78q24 -69 48 0t48 0", 7)
        for j in range(8):
            y = 78 - round(35 * sin(j * pi / 4)) + ((j * 5) % 11) - 5
            trace += rect(504 + i * 96 + j * 12, y, 3, 3, 9)
    scene += clip(group(trace, cls="signal"), "scope", 504, 29, 182, 95)
    scene += rect(0, 174, 720, 9, 5) + rect(0, 183, 720, 6, 2)
    scene += (
        rect(327, 170, 107, 4, 7) + rect(483, 150, 18, 24, 3) + rect(485, 151, 14, 2, 6)
    )
    scene += line("M501 155h8v11h-8", 6)
    scene += place(seated(), 276, 112, 1.85) + place(
        group(robot(), cls="analyst"), 556, 142, 1.5
    )
    for x in (33, 616):
        scene += rect(x, 190, 69, 55, 2) + line(f"M{x} 205h69m-69 17h69", 0)
        scene += rect(x + 23, 196, 22, 2, 5) + rect(x + 23, 213, 22, 2, 5)
    write(
        "workbench",
        252,
        "Flow around an airfoil, a refining mesh and observations on a moving curve",
        scene,
        """
.flow{animation:trace 4s linear infinite}.mesh{animation:mesh 5s ease-in-out infinite alternate}
.signal{animation:signal 5s linear infinite}
.hand{transform-origin:24px 29px;animation:typing 3s ease-in-out infinite}
.analyst{transform-origin:9px 8px;animation:review 9s ease-in-out infinite}
@keyframes review{
  0%,100%{transform:translate(0,0)}
  28%{transform:translate(-45px,-7px) rotate(-6deg)}
  43%{transform:translate(-69px,-2px) rotate(-10deg)}
  60%{transform:translate(-68px,-6px) rotate(-3deg)}
  80%{transform:translate(-17px,-8px) rotate(6deg)}
}
.nod{animation:look 9s ease-in-out infinite;transform-origin:16px 18px}
@keyframes trace{to{stroke-dashoffset:-60}}@keyframes mesh{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
@keyframes signal{to{transform:translateX(-96px)}}@keyframes typing{
  0%,24%,46%,62%,100%{transform:rotate(0)}
  12%,35%{transform:rotate(-8deg)}
  54%{transform:rotate(-5deg)}
  78%,87%{transform:rotate(-2deg)}
}
@keyframes look{0%,100%{transform:rotate(-7deg)}37%,49%{transform:rotate(6deg)}}
""",
    )


def hangar():
    scene = rect(0, 0, 720, 278, 1) + light(363, 135, 325, 196, 0.23)
    scene += rect(89, 20, 542, 184, 3)
    scene += "".join(rect(89, y, 542, 2, 2) for y in range(24, 204, 9))
    scene += rect(358, 20, 4, 184, 2)
    for x in (0, 720):
        wall = shape("M0 205V0H173V8L63 96V205Z", 0)
        wall += line(
            "M14 203V79L105 4M44 203V93L146 4M14 79L44 93L52 49L79 63L91 15L121 28M14 79L44 130L14 165L44 200",
            4,
            extra='stroke-width="3"',
        )
        wall += rect(32, 146, 96, 60, 2) + rect(31, 144, 98, 5, 6)
        wall += line("M32 144v-23h94v23M32 132h94M64 121v22M94 121v22", 6)
        wall += line("M42 161h76M42 168h76M42 175h76M42 182h76", 4)
        scene += group(wall, "translate(720 0) scale(-1 1)" if x else "")
    for x in (152, 360, 568):
        scene += shape(f"M{x - 15} 27h30l74 178h-178Z", 7, "beam")
        scene += rect(x - 20, 18, 40, 9, 1) + rect(x - 16, 26, 32, 3, 9)
    scene += rect(0, 205, 720, 73, 1) + line("M0 205H720M0 236H720M0 262H720", 4)
    for x in range(100, 681, 86):
        scene += line(f"M{x} 206L{x + (x - 360) // 2} 278", 3)
    scene += line("M5 248H715", 5, "guide", 'stroke-dasharray="17 15" stroke-width="2"')
    scene += rect(75, 44, 570, 9, 1) + rect(75, 50, 570, 2, 6)
    # Front elevation. The wing, engine nacelle and tail are mirrored at the fuselage.
    half = shape(
        "M0 139L50 126L76 73H84L78 129L153 140L179 131L176 148L102 151L37 162H0Z", 2
    )
    half += shape(
        "M0 135L54 123L73 85L64 134L151 141L172 135L168 144L82 147L35 154H0Z", 6
    )
    half += shape("M0 133L52 122L72 84L56 125L18 138L150 142L92 143L0 141Z", 8)
    half += line("M78 134L82 146M119 140L120 145M51 130L65 127", 4)
    half += shape("M29 144H57L66 153V167L60 177H33L26 168V152Z", 5)
    half += shape("M35 148H55L62 154V166L56 173H36L30 166V154Z", 0)
    half += line("M34 159H57M46 150V170M37 152L55 168M37 168L55 152", 3)
    half += rect(43, 157, 6, 6, 6)
    plane = half + group(half, "scale(-1 1)")
    plane += shape("M-9 91H9L21 106L29 134L19 163L9 171H-9L-19 163L-29 134L-21 106Z", 5)
    plane += shape("M0 92H9L20 108L26 135L15 155H0Z", 7)
    plane += shape("M-11 100H11L18 117L10 123H-10L-18 117Z", 1)
    plane += shape("M-8 103H9L14 114H7L3 106H-9Z", 6) + rect(-1, 101, 2, 21, 3)
    plane += shape("M-14 132H14L8 152H-8Z", 8) + rect(-5, 151, 10, 3, 6)
    rig = rect(-59, 42, 118, 18, 2) + rect(-41, 47, 82, 5, 7) + rect(-22, 56, 44, 9, 4)
    cables = line("M-18 62V88M18 62V88", 8, "hoist-cable", 'stroke-width="2"')
    yoke = rect(-25, 86, 50, 6, 5)
    rig += cables + group(yoke + group(plane, cls="airframe"), cls="lift")
    shadow = shape("M-172 211L-33 208H31L172 211L26 218H-27Z", 0)
    scene += place(group(shadow + rig, cls="gantry"), 345, 0)
    scene += place(
        group(
            boots() + jacket() + group(portrait_head(True), cls="inspect"),
            "scale(-1 1)",
        ),
        611,
        148,
        1.8,
    )
    probe = shape("M4 8L-38 -16L-41 0Z", 7, "scan") + robot()
    scene += place(group(probe, cls="probe"), 481, 174, 1.9)
    write(
        "hangar",
        278,
        "Twin nacelles, swept wings and a travelling hoist in the inspection bay",
        scene,
        """
.gantry{animation:travel 13s ease-in-out infinite alternate;transform:translateX(10px)}
.airframe{transform-origin:0 90px;animation:sway 8s ease-in-out infinite}
.lift{animation:lift 8s ease-in-out infinite}.hoist-cable{transform-origin:0 62px;animation:cable 8s ease-in-out infinite}
.guide{animation:guide 5s linear infinite}.beam{opacity:.14;animation:lamp 8s ease-in-out infinite alternate}
.inspect{transform-origin:16px 18px;animation:inspect 8s ease-in-out infinite}
@keyframes inspect{0%,100%{transform:rotate(-8deg)}35%{transform:rotate(6deg)}75%{transform:rotate(-14deg)}}
.probe{transform-origin:9px 8px;animation:probe 8s ease-in-out infinite}
.probe .float{animation:none}
.scan{opacity:.28;transform-origin:4px 8px;animation:scan 8s ease-in-out infinite}
@keyframes probe{
  0%,100%{transform:translate(0,0)}
  27%{transform:translate(17px,8px) rotate(6deg)}
  39%{transform:translate(20px,5px) rotate(-8deg)}
  72%{transform:translate(-14px,-2px) rotate(6deg)}
}
@keyframes lamp{to{opacity:.22}}@keyframes guide{to{stroke-dashoffset:-64}}
@keyframes travel{0%,9%{transform:translateX(-92px)}89%,100%{transform:translateX(92px)}}
@keyframes sway{0%,100%{transform:rotate(-2deg)}30%{transform:rotate(5deg)}73%{transform:rotate(-4deg)}}
@keyframes lift{0%,100%{transform:translateY(0)}30%{transform:translateY(13px)}73%{transform:translateY(-8px)}}
@keyframes cable{0%,100%{transform:scaleY(1)}30%{transform:scaleY(1.5)}73%{transform:scaleY(.6923)}}
@keyframes scan{0%,100%{transform:rotate(0);opacity:.28}22%,44%{opacity:0}70%{transform:rotate(26deg);opacity:.38}}
""",
    )


def software():
    scene = rect(0, 0, 720, 155, 1)
    scene += line("M239 15V140M480 15V140", 3)
    # A rotating wireframe cube projected at twelve angles, with hidden edges dimmed.
    frames = []
    for i in range(12):
        angle = i * pi / 24
        points = []
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    u = x * cos(angle) - z * sin(angle)
                    v = z * cos(angle) + x * sin(angle)
                    points.append((round(360 + 24 * u), round(59 + 20 * y + 10 * v)))
        edges = ""
        for j, (x, y) in enumerate(points):
            for axis in (1, 2, 4):
                if j & axis:
                    continue
                x1, y1 = points[j | axis]
                edges += f"M{x} {y}L{x1} {y1}"
        frames.append(
            f'<g class="cube" style="animation-delay:-{(12 - i) % 12 * 0.5}s">'
            + line(edges, 8, extra='stroke-width="2"')
            + "</g>"
        )
    scene += group("".join(frames))
    scene += line(
        "M88 35L61 61L88 85M142 35L169 61L142 85M127 23L103 97",
        7,
        extra='stroke-width="4"',
    )
    scene += group(rect(165, 87, 17, 4, 9), cls="cursor")
    for end_y, delay in ((32, 0), (90, -2.5)):
        scene += route(f"M532 61H563L578 {end_y}H643", 5, delay, 5, 4)
    for x, y in ((530, 61), (645, 32), (645, 90)):
        scene += rect(x - 8, y - 8, 16, 16, 6) + rect(x - 5, y - 5, 10, 10, 1)
    for x, title in ((115, "Code"), (360, "Geometry"), (594, "Interfaces")):
        scene += label(x, 134, title, 21, 8, "middle")
    write(
        "software",
        155,
        "A cursor, rotating engineering geometry and linked interfaces",
        scene,
        """
.cube{opacity:0;animation:cube 6s steps(1) infinite}.cube:first-child{opacity:1}
.cursor{animation:cursor 1.5s steps(1) infinite}
@keyframes cube{0%{opacity:1}8.333333%{opacity:0}}
@keyframes cursor{60%{opacity:.2}}
""",
    )


def method():
    steps = (
        "Question",
        "Understand",
        "Formulate",
        "Model",
        "Compute",
        "Analyze",
        "Verify",
        "Refine",
    )
    scene = ""
    coords = [
        (96, 45),
        (272, 45),
        (448, 45),
        (624, 45),
        (624, 96),
        (448, 96),
        (272, 96),
        (96, 96),
    ]
    loop = "M96 45H624Q650 45 650 70Q650 96 624 96H96Q70 96 70 70Q70 45 96 45Z"
    scene += line(loop, 4, extra='stroke-width="2"')
    scene += line(
        loop,
        7,
        "cycle",
        'pathLength="100" stroke-dasharray="0 96 4 0" stroke-width="2"',
    )
    for i, (x, y) in enumerate(coords):
        scene += label(x, y - 15 if i < 4 else y + 29, steps[i], 20, 8, "middle")
        # A slow pulse follows the path past each stop, including the two bends.
        phase = (i % 4) * 176 / 1220 + (0.5 if i >= 4 else 0)
        scene += f'<circle cx="{x}" cy="{y}" r="6" fill="#151515" stroke="#909090" stroke-width="2"/>'
        scene += f'<circle class="stop" cx="{x}" cy="{y}" r="4" fill="#f5f5f5" style="animation-delay:-{(1 - phase) * 14:.3f}s"/>'
    scene += line(
        loop,
        9,
        "cycle",
        'pathLength="100" stroke-dasharray=".05 99.95" stroke-width="7" stroke-linecap="round"',
    )
    scene += shape("M351 40L361 45L351 50ZM369 91L359 96L369 101Z", 7)
    write(
        "method",
        145,
        "A question becomes a model, a check and a better question",
        scene,
        """
.cycle{animation:cycle 14s linear infinite}
.stop{opacity:.3;animation:visit 14s linear infinite}
@keyframes visit{0%,100%{opacity:1}8%,97%{opacity:.24}}
@keyframes cycle{to{stroke-dashoffset:-100}}
""",
    )


def horizon():
    scene = panorama(147, 150, 182, 49)
    scene += shape("M0 156L112 167H410L519 147H563V139H660V145L720 124V230H0Z", 1)
    scene += shape(
        "M545 143V117H555V105H561V99H570V93H595V96H603V102H610V109H615V117H625V143Z", 3
    )
    scene += shape("M555 117V109H560V104H568V100H581V96H589V103H582V111H580V117Z", 6)
    scene += (
        rect(547, 117, 78, 4, 0) + rect(552, 128, 43, 3, 7) + rect(604, 124, 12, 19, 0)
    )
    scene += rect(0, 194, 720, 30, 2) + rect(0, 192, 720, 2, 5)
    scene += flecks(Random(62), 0, 197, 720, 26, 130, 3, 2)
    for x in range(0, 720, 65):
        scene += line(f"M{x} 195l-12 29", 1)
    scene += line("M0 177H720", 3)
    for x in range(12, 720, 57):
        scene += rect(x, 176, 2, 15, 3)
    # A planted foot moves 12 sprite pixels in half a cycle. Match travel to that speed.
    frames = []
    for i in range(12):
        limbs = ""
        for side in (-1, 1):
            phase = (i + (6 if side == 1 else 0)) % 12
            swing = phase > 6
            stride = phase * 2 - 18 if swing else 6 - phase * 2
            ankle = 16 + stride
            knee = 16 + stride // 2 + (3 if swing else 0)
            foot = 53 - round(4 * sin((phase - 6) * pi / 6)) if swing else 53
            tone = 5 if side == 1 else 3
            limbs += shape(
                f"M14 42H18L{knee + 2} 48L{ankle + 2} {foot}h3v2h-8L{knee - 2} 48Z",
                tone,
            )
            hand = 16 - stride
            limbs += shape(f"M14 26H18L{hand + 2} 37h-4Z", tone)
        frames.append(
            f'<g class="stride" style="animation-delay:-{(12 - i) % 12 * 80}ms">{limbs}</g>'
        )
    walk = group(jacket() + portrait_head(True), cls="bob") + group("".join(frames))
    still = boots() + jacket() + group(portrait_head(True), cls="look-back")
    body = group(walk, cls="moving") + group(still, cls="paused")
    crew = rect(4, 85, 46, 3, 0) + place(body, 0, 0, 1.55)
    companion = place(group(robot(), cls="escort"), 52, 31, 1.55)
    scene += place(group(group(crew, cls="facing") + companion, cls="patrol"), 0, 107)
    write(
        "horizon",
        224,
        "Walking with a companion toward the mountain observatory",
        scene,
        """
.stride{opacity:0;animation:step .96s steps(1) infinite}.stride:first-child{opacity:1}
.bob{animation:bob .48s ease-in-out infinite}.patrol{transform:translateX(320px);animation:travel 33.6s linear -6s infinite}
.escort{transform-origin:9px 8px;animation:escort 33.6s ease-in-out -6s infinite}
.look-back{transform-origin:16px 19px;animation:look-back 16.8s ease-in-out -6s infinite}
@keyframes look-back{0%,100%{transform:rotate(-22deg)}5%,95%{transform:rotate(0)}}
@keyframes escort{
  0%,50%,100%{transform:translate(-26px,-42px)}
  2%,47%{transform:translate(1px,-6px) rotate(-9deg)}
  5%,24%,45%{transform:translate(3px,0)}
  13%,33%{transform:translate(13px,-6px) rotate(7deg)}
  19%,39%{transform:translate(4px,1px) rotate(-5deg)}
  49%{transform:translate(-3px,-32px) rotate(-16deg)}
  51%{transform:translate(-50px,-32px) rotate(14deg)}
  53%,97%{transform:translate(-55px,-6px) rotate(9deg)}
  56%,73%,92%{transform:translate(-56px,0)}
  64%,83%{transform:translate(-65px,-5px) rotate(-8deg)}
  99%{transform:translate(-50px,-32px) rotate(15deg)}
}
.facing{transform-origin:25px 0;animation:face 33.6s steps(1) -6s infinite}
.moving{opacity:0;animation:move 33.6s steps(1) -6s infinite}.paused{animation:pause 33.6s steps(1) -6s infinite}
@keyframes step{0%{opacity:1}8.333333%{opacity:0}}
@keyframes bob{50%{transform:translateY(-1px)}}
@keyframes travel{0%,3%,97%,100%{transform:translateX(52px)}47%,53%{transform:translateX(625px)}}
@keyframes move{0%,47%,97%,100%{opacity:0}3%,53%{opacity:1}}
@keyframes pause{0%,47%,97%,100%{opacity:1}3%,53%{opacity:0}}
@keyframes face{0%,100%{transform:scaleX(1)}50%{transform:scaleX(-1)}}
""",
    )


def activity():
    # Only the public day levels are stored. Dates are consecutive, starting on Sunday.
    start, end, levels = (
        (ASSETS.parent / "scripts" / "public-calendar.txt").read_text().split()
    )
    first = date.fromisoformat(start)
    assert (
        first.weekday() == 6
        and len(levels) == (date.fromisoformat(end) - first).days + 1
    )
    assert set(levels) <= set("01234") and 350 <= len(levels) <= 371
    days = len(levels) - levels.count("0")
    scene = label(24, 33, "GitHub activity", 22)
    scene += label(695, 33, f"{days} active days", 20, 7, "end")
    scene += label(24, 178, f"{start}  —  {end}", 17, 7)
    for level, tone in enumerate((2, 5, 6, 7, 9)):
        cells = ""
        for i, value in enumerate(levels):
            if value == str(level):
                cells += f"M{43 + 12 * (i // 7)} {63 + 12 * (i % 7)}h9v9h-9Z"
        if cells:
            scene += shape(cells, tone)
    scanner = place(robot(), 40, 43) + shape("M44 61H52L59 144H37Z", 7, "shine")
    scene += line("M47 152H671", 3)
    scanner += rect(46, 150, 4, 4, 8)
    scene += group(scanner, cls="survey")
    write(
        "activity",
        196,
        "Public contribution calendar from " + start + " through " + end,
        scene,
        """
.survey{animation:survey 20s ease-in-out infinite alternate}.shine{opacity:.18}
@keyframes survey{to{transform:translateX(623px)}}
""",
    )


if __name__ == "__main__":
    for build in (
        observatory,
        archive,
        study,
        workbench,
        hangar,
        software,
        method,
        activity,
        horizon,
    ):
        build()
