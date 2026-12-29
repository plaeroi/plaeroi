"""Build the local Silent Engineer SVGs using only the Python standard library."""
from html import escape
from pathlib import Path
from random import Random
import re
from math import pi, sin, cos
from xml.etree import ElementTree as ET

ASSETS = Path(__file__).resolve().parents[1] / "assets"
GRAY = ("090909","151515","292929","383838","505050","707070","909090","c9c9c9","e5e5e5","f5f5f5")
W = 720


def rect(x, y, w, h, tone):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#{GRAY[tone]}"/>'


def shape(d, tone, cls=""):
    return f'<path d="{d}" fill="#{GRAY[tone]}" class="{cls}"/>'


def line(d, tone, cls="", extra=""):
    return f'<path d="{d}" fill="none" stroke="#{GRAY[tone]}" class="{cls}" {extra}/>'


def group(svg, transform="", cls=""):
    return f'<g transform="{transform}" class="{cls}">{svg}</g>'


def label(x, y, text, size=16, tone=8):
    return f'<text x="{x}" y="{y}" fill="#{GRAY[tone]}" font-size="{size}" font-family="monospace">{escape(text)}</text>'


def write(name, h, title, body, css=""):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{h}" viewBox="0 0 720 {h}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<style>
{MOTION}
{css}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important;offset-path:none!important}}}}
</style>
<g shape-rendering="crispEdges">{rect(0,0,W,h,0)}{body}</g>
</svg>
'''
    ET.fromstring(svg)
    assert all(c[:2] == c[2:4] == c[4:] for c in re.findall(r'#([0-9a-f]{6})\b', svg))
    (ASSETS / f"silent-{name}.svg").write_text(svg, encoding="utf-8")


MOTION = """
.blink{opacity:0;animation:blink 8s steps(1) infinite}
.breathe{transform-origin:12px 29px;animation:breathe 4s steps(2,end) infinite alternate}
.turn{animation:turn 15s steps(1) infinite}
.bot{animation:hover 3s ease-in-out infinite alternate}
.arm-b,.gait-frame{opacity:0}
.gait-frame:first-of-type{opacity:1}
.arm-a{animation:arm-a 1.3s steps(1) infinite}.arm-b{animation:arm-b 1.3s steps(1) infinite}
.gait-frame{animation:gait .92s steps(1) var(--phase) infinite}
@keyframes blink{0%,93%,97%,100%{opacity:0}94%,96%{opacity:1}}
@keyframes breathe{to{transform:scaleY(.955)}}
@keyframes turn{0%,72%,92%,100%{transform:translateX(0)}73%,91%{transform:translateX(-2px)}}
@keyframes hover{to{transform:translateY(-4px)}}
@keyframes gait{0%{opacity:1}12.5%,100%{opacity:0}}
@keyframes arm-a{0%{opacity:1}50%,100%{opacity:0}}
@keyframes arm-b{0%{opacity:0}50%,100%{opacity:1}}
"""


def gait_frames():
    frames = []
    for index in range(8):
        angle = 2 * pi * index / 8
        parts = []
        for side, hip in ((-1,9),(1,17)):
            stride = sin(angle) * side
            lift = max(0,cos(angle)*side)
            knee = hip + round(3 * stride)
            ankle = hip + round(6 * stride)
            foot_y = 44 - round(3 * lift)
            shoulder = 5 if side < 0 else 21
            hand = shoulder - round(5 * stride)
            tone = 4 if side < 0 else 6
            parts.append(shape(
                f"M{hip-2} 36H{hip+2}L{knee+2} 40L{ankle+2} {foot_y}H{ankle+5}V{foot_y+2}H{ankle-2}L{knee-2} 40Z",
                tone,
            ))
            parts.append(shape(
                f"M{shoulder-1} 24H{shoulder+2}L{hand+2} 32V34H{hand-1}V32Z",
                tone,
            ))
        frames.append(f'<g class="gait-frame" style="--phase:-{115*index}ms">{"".join(parts)}</g>')
    return '<g class="gait">'+"".join(frames)+"</g>"


def person(pose="stand"):
    hair = shape("M5 3H7V1H19V3H22V6H24V13H21V18H5V14H2V7H5Z",1)
    face = shape("M8 6H20V10H22V15H19V19H9V17H6V9H8Z",6)
    fringe = shape("M4 6H7V3H19V5H22V8H17V10H13V8H10V12H6V16H4Z",2)
    fringe += shape("M6 5H9V3H16V4H12V6H9V8H6Z",4)+shape("M19 6H21V10H19Z",3)
    face += shape("M8 12H10V16H13V18H9V16H8Z",5)+rect(19,14,2,1,7)
    head = group(hair+face+fringe+rect(17,12,2,1,0)+rect(20,12,1,1,0)+group(rect(17,12,4,1,6),cls="blink"),cls="turn")
    coat = shape("M7 20H19V22H23V31H21V38H4V30H2V24H7Z",2)
    coat += shape("M7 21H10V24H13V28H11V32H8V36H5V28H7ZM17 21H20V24H21V32H17V30H14V27H17Z",4)
    coat += rect(13,31,2,6,1)+rect(17,30,3,2,6)
    coat += shape("M8 19H19V22H16V24H13V22H8Z",7)+shape("M12 22H15V29H13V26H12Z",6)
    coat += shape("M5 33H9V35H7V37H4Z",5)+rect(15,34,4,1,3)
    if pose == "walk":
        limbs = gait_frames()
    elif pose in ("read","type","inspect"):
        legs = "M7 37H22V42H17V46H12V41H7Z" if pose != "inspect" else "M6 37H12V46H6ZM15 37H21V46H15Z"
        reach = {"read":("M21 24H24V30H32V33H23V31H21Z","M21 24H24V28H30V25H33V30H25V32H21Z"),
                 "type":("M21 24H24V29H33V31H24V32H21Z","M21 24H24V28H30V30H34V32H24V30H21Z"),
                 "inspect":("M21 24H24V27H32V29H24V32H21Z","M21 24H24V23H31V25H24V31H21Z")}
        limbs = shape(legs,5)+group(shape(reach[pose][0],6),cls="arm-a")+group(shape(reach[pose][1],6),cls="arm-b")
    else:
        limbs = shape("M6 37H12V46H5V43H6ZM15 37H21V43H22V46H15Z",5)
    return group(coat,cls="breathe")+limbs+head


def robot():
    shell=shape("M3 2H14V4H17V12H14V14H3V12H0V4H3Z",5)
    shell+=rect(3,5,11,5,1)+rect(5,6,2,2,9)+rect(10,6,2,2,9)+rect(6,15,5,1,7)
    return group(shell,cls="bot")


def stars(rng, y0, y1, count=65):
    return "".join(rect(rng.randrange(16,704),rng.randrange(y0,y1),rng.choice((1,1,2)),1,rng.choice((4,5,6,7))) for _ in range(count))


def texture(rng, x, y, w, h, count, tones=(2,3)):
    return "".join(rect(rng.randrange(x,x+w,2),rng.randrange(y,y+h,2),2,2,rng.choice(tones)) for _ in range(count))


def landscape(rng, floor):
    layers = ""
    for base,tone,step,amplitude in ((floor-28,2,19,46),(floor-8,3,23,36)):
        profile=[(x,base-rng.randrange(12,amplitude,4)) for x in range(0,721,step)]
        dig="M0 "+str(floor)+"V"+str(profile[0][1])
        for x,y in profile[1:]:
            dig+=f"H{x}V{y}"
        layers+=shape(dig+f"H720V{floor}Z",tone)
    return layers


def observatory():
    rng=Random(37)
    scene=rect(10,12,700,237,1)+group(stars(rng,22,148),cls="stars")
    scene+=shape("M578 32H602V36H608V43H612V60H608V66H601V70H579V66H573V60H569V43H573V37H578Z",7)
    scene+=group(shape("M52 68H109V62H163V69H212V74H183V79H67V75H52ZM397 102H450V96H513V103H554V109H467V114H412V109H397Z",3),cls="cloud")
    scene+=shape("M10 177H36V164H59V150H79V135H101V119H120V109H139V124H161V139H192V155H223V171H261V199H10Z",2)
    scene+=shape("M90 135H101V120H120V109H139V124H151V133H132V126H121V131H107V138H90Z",4)
    scene+=shape("M420 170H447V154H471V136H494V121H516V106H539V116H553V132H576V150H613V167H648V199H420Z",2)
    scene+=shape("M494 128V121H516V106H539V116H553V132H537V123H524V118H515V125H506V128Z",5)
    # A high tail, swept wings and tapered nose establish left-to-right flight.
    aircraft = shape("M0 0H4L10 7H29L34 9H40L45 12H36L31 13H23L13 18H8L15 13H6L0 10H4Z",7)
    aircraft += shape("M16 8L10 3H14L24 8Z",5)+rect(31,9,4,1,2)
    aircraft += rect(42,11,2,1,9)+rect(3,7,4,1,8)
    scene+=group(group(aircraft,"translate(41 94)"),cls="transit")
    scene+=landscape(rng,199)
    for x in range(18,707,14):
        h=rng.randrange(7,29,4)
        scene+=rect(x,199-h,12,h,2)+group(rect(x+3,202-h,2,2,6)+rect(x+8,206-h,2,1,5),cls="light")
    rain="".join(line(f"M{x} {y}l-3 8",5) for x,y in ((rng.randrange(18,703),rng.randrange(22,181)) for _ in range(62)))
    scene+=group(rain,cls="rain")+group(shape("M18 186H150V181H294V185H353V191H184V194H39Z",5),cls="fog")
    scene+=shape("M8 10H712V17H8ZM9 10H18V205H9ZM233 10H242V205H233ZM475 10H483V205H475ZM702 10H711V205H702ZM8 198H712V211H8Z",4)
    scene+=rect(8,211,704,112,1)+texture(rng,12,216,694,100,170)
    scene+=line("M8 254H712M8 286H712M226 212L177 322M499 212L580 322",3)
    scene+=shape("M500 248H679V255H500ZM514 255H520V305H514ZM658 255H664V305H658Z",5)
    scene+=shape("M539 234H611L640 292H488Z",3,"monitor-light")
    scene+=rect(535,190,79,51,4)+rect(540,195,69,41,0)+rect(570,241,12,7,6)
    scene+=line("M545 223H557L562 210L569 229L580 206L587 221H604",8,"trace",'stroke-dasharray="9 5"')
    scene+=group(person(),"translate(367 198) scale(2)")+group(robot(),"translate(433 230) scale(2)")
    scene+=group(shape("M327 291H416V296H375V300H308V296H327ZM513 278H650V281H621V285H516Z",4),cls="reflection")
    scene+=label(29,282,"AAKASH",31,9)+label(30,304,"Aerospace Engineering × Computational Science",12,7)
    write("observatory",333,"Rain over a mountain city, seen from the observatory",scene,"""
.stars{animation:drift 68s ease-in-out infinite alternate}.cloud{animation:cloud 44s ease-in-out infinite alternate}
.rain{opacity:.28;animation:rain .82s linear infinite}.fog{opacity:.18;animation:fog 28s ease-in-out infinite alternate}
.light{animation:glint 7s ease-in-out infinite alternate}.light:nth-child(4n){animation-delay:-3s}
.transit{opacity:0;animation:transit 42s linear infinite}.monitor-light{opacity:.23;animation:glint 11s ease-in-out infinite alternate}.trace{animation:trace 3.5s linear infinite}.reflection{opacity:.4;animation:fog 8s ease-in-out infinite alternate}
@keyframes transit{0%,12%{transform:translateX(0);opacity:0}19%,71%{opacity:.8}80%,100%{transform:translateX(613px);opacity:0}}
@keyframes drift{to{transform:translateX(8px)}}@keyframes cloud{to{transform:translateX(54px)}}
@keyframes rain{to{transform:translate(-3px,8px)}}@keyframes fog{to{transform:translateX(18px);opacity:.3}}
@keyframes glint{to{opacity:.45}}@keyframes trace{to{stroke-dashoffset:-42}}
""")


def archive_portrait():
    coat = shape("M6 22H12V19H21V22H27V26H30V38H27V49H21V46H11V49H5V38H2V27H6Z", 1)
    coat += shape("M7 23H13V25H15V30H13V43H7V36H4V28H7ZM21 23H26V27H28V36H25V43H19V30H17V25H21Z", 3)
    coat += shape("M8 24H12V27H15V31H13V36H11V29H8ZM23 24H20V27H17V32H19V35H21V29H23Z", 5)
    coat += shape("M11 20H21V23H19V26H16V24H11Z M15 24H18V32H16V35H14V31H15Z", 7)
    coat += shape("M12 22H20V23H12ZM16 25H18V27H16Z", 8)
    coat += shape("M8 38H12V40H8ZM21 38H25V40H21Z", 6)
    coat += rect(15,37,2,2,6)+rect(15,41,2,2,5)
    coat += shape("M8 25H10V28H9V33H8ZM22 26H24V32H23V29H22Z",6)
    coat += shape("M7 42H10V45H8V47H6V44H7ZM21 42H24V44H26V47H23V45H21Z",4)
    coat += rect(21,34,3,2,4)+rect(22,34,1,1,8)

    legs = shape("M8 44H14V51H13V55H5V52H8ZM19 44H25V52H28V55H20V51H19Z", 4)
    legs += shape("M6 53H13V55H5V54H6ZM20 53H27V54H28V55H20Z", 6)

    # Shared jaw and hairline keep the three-quarter turn on model.
    hair = shape("M6 7H8V4H12V2H19V3H24V5H27V9H26V15H23V18H9V15H6Z",1)
    face = shape("M10 8H24V15H22V18H20V20H14V18H11V15H9V11H10Z",7)
    face += shape("M10 10H13V15H15V18H20V20H14V18H11V15H9V11H10Z",6)
    front = hair+face
    front += shape("M12 11H16V12H12ZM20 11H24V12H20Z",3)
    front += group(rect(14,13,2,2,0)+rect(21,13,2,2,0),cls="portrait-eyes")
    front += rect(17,17,4,1,4)+rect(18,15,1,1,5)
    side = hair+shape("M11 7H24V11H25V14H26V15H24V18H22V20H15V18H12V15H10V10H11Z",7)
    side += shape("M10 10H15V14H16V17H19V19H22V20H15V18H12V15H10Z",6)
    side += rect(19,11,5,1,3)+group(rect(21,13,2,2,0),cls="portrait-eyes")
    side += rect(21,17,3,1,4)
    # Wind catches the loose end while the collar stays anchored.
    scarf = shape("M12 21H5V23H0V26H-5V29H1V28H5V26H10V24H12Z", 6)
    scarf += shape("M10 21H5V23H0V25H4V24H8V23H10Z", 8)
    coat += shape("M5 29H8V31H5ZM5 32H8V33H5ZM16 33H20V34H16Z",7)
    coat += shape("M8 36H24V38H8Z",1)+rect(14,36,4,2,6)
    coat += shape("M7 38H9V44H6V46H4V43H6V40H7ZM22 39H24V44H26V46H23V44H22Z",4)
    fringe = shape("M5 10H4V8H7V5H10V3H15V1H20V3H25V5H28V8H24V7H21V9H17V11H15V8H13V10H10V13H7V11H5Z",2)
    fringe += shape("M7 8H9V5H13V4H18V3H22V5H17V6H13V8H10V9H7Z",4)
    fringe += rect(12,5,3,1,6)+rect(19,6,3,1,5)
    headset = rect(7,11,4,6,1)+rect(7,12,3,4,5)+rect(8,12,1,2,8)
    front += fringe+headset
    side += fringe+headset+line("M9 16V18H15",5)+rect(15,17,2,2,2)
    down = group(side,"translate(0 1) rotate(5 16 19)")
    wrist = shape("M24 26H27V29H30V33H34V36H29V34H25V31H24Z",6)+rect(30,33,3,1,8)
    wrist += shape("M24 26H27V29H29V34H25V31H24Z",3)+rect(28,32,2,2,7)
    heads = (group(front,cls="portrait-front")
             +group(group(side,"translate(33 0) scale(-1 1)"),cls="portrait-left")
             +group(side,cls="portrait-right")+group(down,cls="portrait-down"))
    return (legs+group(scarf,cls="scarf-tail")+group(coat,cls="archive-breathe")
            +group(heads,cls="glance")+group(wrist,cls="portrait-reach"))


def archive():
    scene=rect(8,8,704,210,1)+rect(8,8,704,32,2)+label(22,30,"about.txt / personal archive",16)
    scene+=rect(25,52,123,150,2)+texture(Random(182),29,56,116,142,95,(2,3))
    scene+=line("M25 201H148M164 56V200M25 64V52H37M136 52H148V64",5)
    scene+=rect(35,191,102,3,0)+group(archive_portrait(),"translate(46 55) scale(2.46)")
    shell = shape("M3 2H14V4H17V12H14V14H3V12H0V4H3Z",5)
    shell += rect(3,5,11,5,1)+rect(5,3,7,1,7)+rect(14,5,1,6,6)
    shell += group(rect(6,7,5,1,6),cls="robot-idle-eye")
    shell += group(rect(4,6,2,2,9)+rect(8,6,2,2,9),cls="robot-alert-eyes")
    shell += group(shape("M3 7H5V5H7V7H9V5H11V7H13V9H3Z",9),cls="robot-greet")
    shell += group(shape("M5 15H12V16H5Z M7 17H10V18H7Z",7),cls="robot-thrust")
    scene+=group(group(shell,cls="archive-robot"),"translate(125 133)")
    scene+=group(shape("M130 132H132V135H130Z M126 135H128V137H126Z M133 136H135V138H133Z",8),cls="robot-signal")
    scene+=label(186,80,"Aerospace engineering undergraduate",20,9)+label(186,111,"Physics · mathematics · computational science",15)
    scene+=label(186,146,"Scientific software and numerical simulation",15)+label(186,174,"Open engineering tools and automation",15)
    scene+=group(rect(187,187,10,3,8),cls="cursor")+group(rect(686,57,2,130,5),cls="index")
    write("archive",226,"The engineer looks around, blinks and reaches toward a small hovering companion",scene,"""
.cursor{animation:cursor 1.25s steps(1) infinite}.index{animation:index 10s ease-in-out infinite alternate}
.archive-breathe{transform-origin:16px 44px;animation:archive-breathe 3.4s steps(2,end) infinite alternate}
.portrait-eyes{animation:eye-close 5.3s steps(1,end) infinite;transform-box:fill-box;transform-origin:center}
@keyframes eye-close{0%,92%,96%,100%{transform:scaleY(1)}93%,95%{transform:scaleY(.4)}}
.scarf-tail{transform-origin:12px 21px;animation:breeze 5.6s ease-in-out infinite}
.glance{transform-origin:16px 19px;animation:glance 17s ease-in-out infinite}
@keyframes breeze{0%,100%{transform:rotate(-5deg)}34%{transform:rotate(16deg)}52%{transform:rotate(9deg)}69%{transform:rotate(21deg)}}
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
.portrait-reach{transform-origin:24px 27px;animation:reach 17s ease-in-out infinite}
.archive-robot{transform-origin:8px 8px;animation:robot-react 17s ease-in-out infinite}
.robot-idle-eye{animation:robot-idle 17s steps(1,end) infinite}
.robot-alert-eyes,.robot-greet,.robot-signal{opacity:0}
.robot-alert-eyes{animation:robot-alert 17s steps(1,end) infinite}
.robot-greet{animation:robot-greet 17s steps(1,end) infinite}
.robot-signal{animation:robot-signal 17s ease-in-out infinite}
.robot-thrust{animation:robot-thrust 1.6s ease-in-out infinite alternate}
@keyframes reach{0%,75%,94%,100%{opacity:0;transform:rotate(15deg) translateX(-3px)}80%,85%{opacity:1;transform:rotate(-9deg) translateX(1px)}89%{opacity:.6;transform:rotate(6deg) translateX(-1px)}}
@keyframes robot-react{
  0%,100%{transform:translate(0,0) rotate(0)}
  18%,67%{transform:translate(0,-2px) rotate(0)}
  48%{transform:translate(0,1px) rotate(0)}
  55%{transform:translate(-3px,-6px) rotate(-9deg)}
  59%{transform:translate(-3px,-3px) rotate(-5deg)}
  76%{transform:translate(0,-1px) rotate(0)}
  82%,86%{transform:translate(4px,2px) rotate(-7deg)}
  91%{transform:translate(1px,-5px) rotate(3deg)}
}
@keyframes robot-idle{0%,67%,90%,100%{opacity:1}51%,80%{opacity:0}}
@keyframes robot-alert{0%,67%,82%,100%{opacity:0}51%,80%{opacity:1}}
@keyframes robot-greet{0%,90%,100%{opacity:0}82%{opacity:1}}
@keyframes robot-signal{0%,82%,91%,100%{opacity:0}85%{opacity:.75;transform:translateY(-3px)}}
@keyframes robot-thrust{to{opacity:.35;transform:translateY(1px)}}
@keyframes cursor{50%{opacity:0}}@keyframes index{to{opacity:.3}}
@keyframes archive-breathe{to{transform:scaleY(1.035)}}
@keyframes portrait-front{0%,29%,68%,89%,100%{opacity:1}15%,48%,79%{opacity:0}}
@keyframes portrait-left{0%,29%,100%{opacity:0}15%{opacity:1}}
@keyframes portrait-right{0%,68%,100%{opacity:0}48%{opacity:1}}
@keyframes portrait-down{0%,89%,100%{opacity:0}79%{opacity:1}}
""")


def study():
    rng=Random(63)
    scene=rect(8,8,704,223,1)+rect(30,25,190,126,4)+rect(35,30,180,116,0)
    scene+=group(stars(rng,34,134,24),cls="rain",transform="translate(32 0) scale(.25 1)")
    scene+=rect(121,30,5,116,3)+rect(35,88,180,4,3)
    scene+=shape("M250 31H509V150H250Z",3)+line("M270 46H489V136H270Z",5)
    scene+=line("M285 83Q358 49 471 89Q386 107 285 83ZM280 68Q367 37 472 75M286 105Q367 124 472 101",8)
    scene+=line("M283 116H475M306 55V123M363 55V123M423 55V123",4)
    scene+=shape("M555 33H665V155H555ZM559 67H659V72H559ZM559 111H659V117H559Z",2)
    for y in (42,81,124):
        for x in range(565,654,9):
            scene+=rect(x,y+rng.randrange(0,8,2),6,19,rng.choice((4,5,6)))
    scene+=shape("M227 104H259L313 185H181Z",4,"lamp")+line("M234 184V119L249 98",7)+shape("M242 96H262V111H235V104H242Z",6)
    scene+=texture(rng,184,113,114,66,35,(4,5))
    scene+=rect(140,185,436,7,6)+rect(165,192,8,33,3)+rect(551,192,8,33,3)
    scene+=rect(345,176,55,8,7)+line("M373 175V184",3)
    scene+=shape("M373 175H399V184H373Z",8,"page")
    scene+=group(person("read"),"translate(284 127) scale(2)")+group(robot(),"translate(463 148) scale(1.5)")
    write("study",239,"A reader turns a page beneath a desk lamp surrounded by aircraft drawings and books",scene,"""
.rain{opacity:.45;animation:rain 1.4s linear infinite}.page{transform-origin:373px 179px;animation:page 7s ease-in-out infinite}.lamp{opacity:.38;animation:lamp 10s ease-in-out infinite alternate}
@keyframes rain{to{translate:0 6px}}@keyframes lamp{to{opacity:.55}}@keyframes page{0%,65%,100%{transform:scaleX(1)}77%{transform:scaleX(-.8)}88%{transform:scaleX(1)}}
""")


def workbench():
    scene=rect(8,8,704,244,1)
    for x in (26,256,486):
        scene+=rect(x,22,207,116,4)+rect(x+5,27,197,106,0)+rect(x+95,138,17,23,5)
    for x in range(44,226,15):
        scene+=line(f"M{x} 34V129",2)
    for y in range(43,128,13):
        scene+=line(f"M36 {y}H224",2)
    for i in range(4):
        scene+=line(f"M40 {53+i*15}Q94 {31+i*16} 131 {58+i*15}T220 {57+i*15}",6,"flow",'stroke-dasharray="8 5"')
    scene+=shape("M85 82Q118 57 181 77Q124 91 85 82Z",8)
    scene+=line("M276 104L331 41L415 52L445 106L363 126Z M276 104L415 52 M331 41L363 126 M415 52L363 126 M331 41L445 106",7,"mesh",'pathLength="100" stroke-dasharray="100"')
    scene+=line("M506 97H526L538 80L550 108L566 66L579 91L591 79H670",8,"flow",'stroke-dasharray="11 4"')
    scene+=label(505,51,"STATE ESTIMATE",12,6)+label(505,121,"OBSERVE / UPDATE",12,7)
    scene+=rect(22,161,675,9,6)+rect(45,170,12,66,3)+rect(659,170,12,66,3)
    scene+=label(28,229,"MODEL",14)+label(227,229,"COMPUTE",14)+label(476,229,"VERIFY",14)
    scene+=line("M28 239H691",4)+rect(28,237,16,5,8)
    scene+=group(person("type"),"translate(371 141) scale(2)")+group(robot(),"translate(588 173) scale(1.5)")
    write("workbench",260,"The engineer types at three monitors showing flow, a refining mesh and a changing state trace",scene,"""
.flow{animation:trace 4s linear infinite}.mesh{animation:mesh 8s ease-in-out infinite alternate}
@keyframes trace{to{stroke-dashoffset:-60}}@keyframes mesh{from{stroke-dashoffset:65}to{stroke-dashoffset:0}}
""")


def hangar():
    rng=Random(103)
    scene=rect(8,8,704,253,1)+texture(rng,18,20,684,228,240)
    scene+=line("M13 211V86L91 22H630L707 86V211M65 211V101L126 43H595L655 101V211M134 211V110L173 64H547L587 110V211",4)
    scene+=line("M9 211H711M9 238H711M164 260L246 211M559 260L478 211",5)
    scene+=line("M84 64H635",6)+line("M85 68H632",3)
    for x in (143,350,556):
        scene+=line(f"M{x} 38v17",5)+rect(x-23,55,46,4,7)
        scene+=shape(f"M{x-23} 59H{x+23}L{x+78} 211H{x-78}Z",3,"overhead")
    scene+=line("M103 222H176M546 222H616",6,"guide","stroke-dasharray='11 6'")
    for x in (30,612):
        scene+=rect(x,151,74,58,3)+rect(x+5,156,62,12,5)+rect(x+52,159,6,3,8)
        scene+=line(f"M{x+7} 175h57m-57 7h57m-57 7h57",4)
    plane=shape("M302 81H348V89H365V100H392V108H428V118H467V129H484V137H458V145H418V152H389V160H368V175H337V161H305V168H273V157H246V145H213V135H198V124H236V114H261V105H284V96H302Z",3)
    plane+=shape("M304 84H345V93H364V104H389V112H424V122H464V131H441V137H398V145H364V149H311V144H267V137H235V130H212V126H242V116H270V107H291V98H304Z",6)
    plane+=shape("M312 97H343V105H355V117H345V123H314V117H305V106H312Z",1)+rect(318,102,23,4,7)
    plane+=line("M224 130H275L297 122M354 122L398 135H466M282 146H398",5)
    rig=rect(282,59,117,12,5)+rect(303,63,73,4,8)
    cables=line("M321 71V92M341 71V92",7,"hoist-cable")
    yoke=rect(315,89,32,4,6)
    scene+=group(rig+cables+group(yoke+group(plane,cls="airframe"),cls="lift"),cls="gantry")
    scene+=group(shape("M225 198H310L367 204H415L456 211H198Z",2),cls="shadow")
    scene+=group(person("inspect"),"translate(496 135) scale(2)")+group(robot(),"translate(440 174) scale(2)")
    scene+=line("M441 204L464 182L489 171",8,"scanner",'stroke-dasharray="4 5"')
    write("hangar",269,"The engineer and inspection robot examine an aircraft under a traversing hangar crane",scene,"""
.gantry,.shadow{animation:travel 16s ease-in-out infinite alternate}.airframe{transform-origin:331px 91px;animation:sway 7s ease-in-out infinite}
.lift{animation:lift 7s ease-in-out infinite}.hoist-cable{transform-origin:331px 71px;animation:cable 7s ease-in-out infinite}
.scanner,.guide{animation:scan 2.8s linear infinite}.overhead{opacity:.34;animation:lamp 13s ease-in-out infinite alternate}
@keyframes lamp{to{opacity:.49}}
@keyframes travel{0%,9%{transform:translateX(-92px)}89%,100%{transform:translateX(92px)}}
@keyframes sway{0%,100%{transform:rotate(-2deg)}30%{transform:rotate(6deg)}73%{transform:rotate(-5deg)}}
@keyframes lift{0%,100%{transform:translateY(0)}30%{transform:translateY(14px)}73%{transform:translateY(-7px)}}
@keyframes cable{0%,100%{transform:scaleY(1)}30%{transform:scaleY(1.6667)}73%{transform:scaleY(.6667)}}@keyframes scan{to{stroke-dashoffset:-27}}
""")


def software():
    scene=rect(8,8,704,128,1)+rect(8,8,704,25,2)+label(22,26,"Software workstation",14)
    scene+=line("M240 48V118M478 48V118",4)
    for x,title,summary,tools in (
        (22,"01  /  COMPUTE","Numerical experiments","Python · TypeScript · JavaScript"),
        (253,"02  /  DESIGN","Geometry and modelling","SOLIDWORKS · CAD"),
        (490,"03  /  CONNECT","Interfaces and workflows","React · Node.js · Git · GitHub"),
    ):
        scene+=label(x,60,title,14,9)+label(x,85,summary,13,7)+label(x,110,tools,11,8)
    scene+=line("M22 123H698",4)+line("M22 123H698",7,"pipeline",'stroke-dasharray="12 44"')
    write("software",144,"A grayscale software terminal with three connected tool groups",scene,"""
.pipeline{animation:code 6s linear infinite}@keyframes code{to{stroke-dashoffset:-112}}
""")


def method():
    names=("Question","Understand","Formulate","Model","Compute","Analyze","Verify","Refine")
    scene=line("M48 42H671V75H48V42",4)+line("M48 75H671",3)
    for i,name in enumerate(names):
        x=48+i*89
        scene+=rect(x-4,38,8,8,7)+label(x-len(name)*3.4,27,name,11)
    scene+=group(rect(45,39,6,6,9),cls="cycle")
    write("method",87,"Eight engineering steps connected by a path that returns to the first question",scene,"""
.cycle{animation:cycle 12s linear infinite}
@keyframes cycle{0%{transform:translate(0,0)}70%{transform:translate(623px,0)}74%{transform:translate(623px,33px)}96%{transform:translate(0,33px)}100%{transform:translate(0,0)}}
""")


def horizon():
    rng=Random(147)
    scene=rect(8,8,704,183,1)+stars(rng,20,104)+landscape(rng,143)
    scene+=rect(8,152,704,31,2)+line("M8 152H712",5)+texture(rng,9,158,702,22,100,(3,4))
    scene+=group(shape("M18 130H199V125H298V129H400V135H217V139H20Z",4),cls="mist")
    crew=group(group(person("walk"),cls="walking")+group(person(),cls="waiting"),"translate(0 63) scale(2)")
    crew+=group(robot(),"translate(54 102) scale(2)")
    scene+=rect(568,129,69,18,3)+rect(579,124,45,5,4)+rect(592,136,6,3,7)+rect(607,136,6,3,6)
    scene+=group(group(crew,cls="facing"),cls="patrol")
    write("horizon",197,"The engineer and robot turn and walk back along a mountain overlook",scene,"""
.patrol{transform:translateX(310px);animation:patrol 38s linear infinite}
.facing{animation:facing 38s steps(1) infinite}.walking{opacity:0;animation:walking 38s steps(1) infinite}.waiting{animation:waiting 38s steps(1) infinite}.mist{opacity:.32;animation:mist 24s ease-in-out infinite alternate}
@keyframes patrol{0%,3%,97%,100%{transform:translateX(38px)}47%,53%{transform:translateX(607px)}}
@keyframes walking{0%,47%,97%,100%{opacity:0}3%,53%{opacity:1}}@keyframes waiting{0%,47%,97%,100%{opacity:1}3%,53%{opacity:0}}
@keyframes facing{0%,49%,100%{transform:translateX(0) scaleX(1)}50%,99%{transform:translateX(90px) scaleX(-1)}}
@keyframes mist{to{transform:translateX(29px);opacity:.53}}
""")


def activity():
    source=(ASSETS/"pixel-activity.svg").read_text(encoding="utf-8")
    cells=re.findall(r'<rect x="(\d+)" y="(\d+)" width="8" height="8" fill="(#[0-9a-fA-F]{6})"',source)
    count=re.search(r'PUBLIC CONTRIBUTIONS / (\d+) ACTIVE DAYS',source)[1]
    until=re.search(r'Snapshot through (\d{4}-\d{2}-\d{2})',source)[1]
    def level(cell):
        rgb=cell[2][1:]
        return max(int(rgb[i:i+2],16) for i in (0,2,4))
    colors=sorted(set(level(c) for c in cells))
    assert len(cells)>=300 and sum(level(c)>colors[0] for c in cells)==int(count)
    scene=label(28,26,"Public GitHub activity",16)+label(28,151,f"{count} active days · snapshot through {until}",15,7)
    for x,y,color in cells:
        scene+=rect(int(x)+32,int(y)-18,8,8,(2,4,6,8,9)[colors.index(level((x,y,color)))])
    scene+=group(group(robot(),"translate(58 31)")+shape("M61 43H72L78 119H56Z",8),cls="survey")
    write("activity",164,"Dated public contribution calendar, scanned by the recurring robot",scene,"""
.survey{opacity:.26;animation:survey 17s linear infinite alternate}
@keyframes survey{to{transform:translateX(568px);opacity:.46}}
""")


if __name__ == "__main__":
    for build in (observatory,archive,study,workbench,hangar,software,method,activity,horizon):
        build()
