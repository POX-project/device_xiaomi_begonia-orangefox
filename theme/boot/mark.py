"""POX mark geometry and motion. js/mark.js is the same maths for the web; change both together.

s: 0 = the logo, 1 = the O has slid shut into a third bar.
h: height of each piece (left bar, middle bar, O), 1 = full.
"""
import math

NAVY, MINT, CORAL, LIGHT = (3, 1, 100), (0, 229, 153), (255, 75, 62), (245, 247, 253)
CX, CY, HALF = 1226.93, 1229.4, 617.9     # centre and half height of the mark in logo units
SLIDE, RECENTRE = 638.8, 319.4            # how far the O closes, and the shift that keeps it centred

FPS = 60
HOLD, INTRO, LOOP, OUTRO = 12, 78, 78, 78


def _y(h):
    k = min(1, 2 * HALF * h / 420)        # keep the corner cuts true until the piece is very short
    return CY - HALF * h, CY + HALF * h, k


def bar(x, h):
    t, b, k = _y(h)
    return [(x + 162.3 * k, t), (x + 212.05, t), (x + 212.05, b), (x + 162.4 * k, b),
            (x, b - 236.7 * k), (x, t + 170.8 * k)]


def ring(s, h):
    t, b, k = _y(h)
    left, dx, r = 1071.5, SLIDE * s, 1 - s
    mix = lambda a, c: a + (c - a) * s
    outer = [(left + 164.2 * k, t), (mix(1766.69, 1283.55), t), (1922.36 - dx, t + 236.65 * k * r),
             (1922.36 - dx, b - 169.7 * k * r), (mix(1761.44, 1283.55), b), (left + 160.4 * k, b),
             (left, b - 236.8 * k), (left, t + 169.5 * k)]
    lo = 1284.76
    hi = max(lo, 1708.5 - dx)
    if hi <= lo or t + 199.5 >= CY:
        return outer, None
    up, dn = (lambda o: min(CY, t + o)), (lambda o: max(CY, b - o))
    def cuts(a, c):                       # the two corner cuts meet in the middle as the hole narrows
        c -= dx
        return (a, c) if a < c else ((lo + hi) / 2,) * 2
    (tl, tr), (bl, br) = cuts(1316.74, 1657.65), cuts(1336.11, 1674.93)
    hole = [(lo, up(235.1)), (lo, dn(275.7)), (bl, dn(199.8)), (br, dn(199.8)),
            (hi, dn(235.2)), (hi, up(275.5)), (tr, up(199.5)), (tl, up(199.5))]
    return outer, hole


def clamp(u): return max(0.0, min(1.0, u))


def ease(u, p=3.0):
    u = clamp(u)
    return .5 * (2 * u) ** p if u < .5 else 1 - .5 * (2 - 2 * u) ** p


def pulse(u):
    """Squash, then a small stretch. Starts and ends at rest with no speed, so the loop has no seam."""
    if not 0 < u < 1: return 0.0
    return math.sin(math.pi * u) ** 2 * (math.cos(math.pi * u) + .42)


def wave(f):
    """The pulse runs right to left: the O lands and pushes the other two."""
    return [1 - .66 * pulse((f - d) / 57) for d in (20, 10, 0)]


def intro(f):
    if f < HOLD: return 0.0, [1, 1, 1]
    f -= HOLD
    draw_back = -.05 * math.sin(math.pi * clamp(f / 20)) ** 2
    return draw_back + ease((f - 10) / 50, 3.2), [1, 1, 1]


def loop(f): return 1.0, wave(f)


def outro(f):
    s = 1 - ease(f / 38, 3.2)
    return s, [1 - ease((f - 48 - d) / 20, 2.6) for d in (0, 3, 6)]


def off(f):
    """Shutdown: the O slides shut, then the bars switch off one by one."""
    return ease((f - 8) / 38, 3.2), [1 - ease((f - 50 - d) / 20, 2.6) for d in (12, 6, 0)]


def pose(part, f): return {'intro': intro, 'loop': loop, 'outro': outro, 'off': off, 'dark': lambda f: (1, [0, 0, 0])}[part](f)
