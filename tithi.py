"""Lunar days (tithi) from the Moon-Sun angle, pure Python. Dasvin/Chaudvin use the tithi at sunrise,
full and new moon any of sunrise, noon or evening."""
import math
from datetime import timedelta

SUD, VAD = "ਸੁਦੀ", "ਵਦੀ"  # bright half / dark half
DAYS = {10: ("ਦਸਵੀਂ", "#ff2d95"), 14: ("ਚੌਦਵੀਂ", "#b8ff1a")}  # funky: neon pink, neon lime


def _s(x):
    return math.sin(math.radians(x))


def elongation(jd):
    """Moon longitude minus Sun longitude, 0-360 degrees (Meeus, main terms)."""
    t = (jd - 2451545.0) / 36525
    d = 297.8501921 + 445267.1114034 * t
    m = 357.5291092 + 35999.0502909 * t
    mm = 134.9633964 + 477198.8675055 * t
    f = 93.2720950 + 483202.0175233 * t
    moon = (218.3164477 + 481267.88123421 * t + 6.288774 * _s(mm) + 1.274027 * _s(2 * d - mm)
            + .658314 * _s(2 * d) + .213618 * _s(2 * mm) - .185116 * _s(m) - .114332 * _s(2 * f)
            + .058793 * _s(2 * d - 2 * mm) + .057066 * _s(2 * d - m - mm)
            + .053322 * _s(2 * d + mm) + .045758 * _s(2 * d - m))
    sun = 280.46646 + 36000.76983 * t + 1.914602 * _s(m) + .019993 * _s(2 * m)
    return (moon - sun) % 360


def _tithi(d, hour):
    """Tithi 1-30 at a given IST hour of day d."""
    return int(elongation(d.toordinal() + 1721424.5 + (hour - 5.5) / 24) // 12) + 1


def tithi(d):
    """Tithi at sunrise in Punjab (about 5:30 in June, 7:15 in December, IST)."""
    return _tithi(d, 6.33 - .88 * math.cos(2 * math.pi * (d.timetuple().tm_yday - 172) / 365))


def _hit(d, n):
    """True if tithi n is running at sunrise, noon or 6 PM of day d."""
    return n in (tithi(d), _tithi(d, 12), _tithi(d, 18))


def moon(d):
    """(icon, name, hex colour) for Puranmashi / Masya, else None. Each tithi marks one day:
    the first day on which it is running at sunrise, noon or 6 PM."""
    prev = d - timedelta(1)
    for n, icon, name, col in ((15, "full", "ਪੂਰਨਮਾਸ਼ੀ", "#fff2a8"), (30, "new", "ਮੱਸਿਆ", "#9db4ff")):
        if _hit(d, n) and not _hit(prev, n):
            return icon, name, col


def lunar(d):
    """(name, half, hex colour) when d is a Dasvin or Chaudvin day, else None."""
    t = tithi(d)
    n = (t - 1) % 15 + 1
    if n in DAYS:
        return DAYS[n][0], SUD if t <= 15 else VAD, DAYS[n][1]
