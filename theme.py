"""Seasonal background: gradient + drifting particles, chosen by Gregorian month."""
import random 
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.graphics.texture import Texture
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex as hx

# month: (season name, gradient top, gradient bottom, accent, particle kind)
THEMES = {
    1: ("ਸਿਆਲ", "#0f1b2d", "#2a3f5f", "#cfe8ff", "snow"),
    2: ("ਬਸੰਤ", "#2b1d3a", "#7a4a6e", "#ffd23f", "petal"),
    3: ("ਬਹਾਰ", "#12301f", "#4f7a35", "#ffe36e", "petal"),
    4: ("ਵਿਸਾਖੀ", "#3a2a05", "#b9851a", "#ffd54a", "glow"),
    5: ("ਗਰਮੀ", "#4a1a05", "#d2631b", "#ffe08a", "glow"),
    6: ("ਲੂ", "#4d1608", "#e0791f", "#fff0a0", "glow"),
    7: ("ਸਾਵਣ", "#0b1f2a", "#1f5a6b", "#9fe3ff", "rain"),
    8: ("ਬਰਸਾਤ", "#0c2420", "#2b7a62", "#a6ffe0", "rain"),
    9: ("ਸ਼ਰਦ", "#2a1c10", "#8a5a2b", "#ffc27a", "leaf"),
    10: ("ਪਤਝੜ", "#2b130b", "#9a3f1a", "#ffb347", "leaf"),
    11: ("ਧੁੰਦ", "#1a1f2b", "#4a5468", "#e0e6f2", "fog"),
    12: ("ਸਿਆਲ", "#0d1626", "#27385a", "#bfe0ff", "snow"),
}
# kind: (count, vx range, vy range, size range, shape)
KINDS = {
    "snow": (45, (-8, 8), (-30, -15), (3, 6), "o"),
    "petal": (30, (10, 30), (-25, -12), (5, 9), "p"),
    "glow": (30, (-5, 5), (6, 18), (2, 4), "o"),
    "rain": (60, (-20, -20), (-420, -300), (1, 1), "l"),
    "leaf": (28, (15, 40), (-35, -15), (6, 10), "p"),
    "fog": (8, (10, 25), (-2, 2), (80, 140), "o"),
}


def gradient(top, bot):
    t = Texture.create(size=(1, 2), colorfmt="rgba")
    t.blit_buffer(bytes(int(c * 255) for c in bot + top), colorfmt="rgba", bufferfmt="ubyte")
    t.mag_filter = "linear"
    return t
    
    
class Sky(Widget):
    def __init__(self, month, **kw):
        super().__init__(**kw)
        self.set_month(month)
        self.bind(size=lambda *a: self.set_month(self.month))
        Clock.schedule_interval(self.tick, 1 / 30)
        
    def set_month(self, m):
        self.month = m
        self.name, top, bot, self.accent, self.kind = THEMES[m]
        self.tex = gradient(hx(top), hx(bot))
        self.col = hx(self.accent)[:3]
        self.top_c = hx(top)  # dark tone: card surfaces and text on accent
        self.ps = [self.spawn(True) for _ in range(KINDS[self.kind][0])]
        
    def spawn(self, init=False):
        _, rx, ry, rs, _ = KINDS[self.kind]
        w, h = max(self.width, 1), max(self.height, 1)
        vy = random.uniform(*ry)
        y = random.uniform(0, h) if init else (h + 20 if vy < 0 else -20)
        return [random.uniform(0, w), y, random.uniform(*rx), vy, random.uniform(*rs)]
        
    def tick(self, dt):
        w, h = self.size 
        shape = KINDS[self.kind][4]
        self.canvas.clear()
        with self.canvas:
            Color(1, 1, 1, 1)
            Rectangle(texture=self.tex, pos=self.pos, size=self.size)
            if self.kind == "glow": # soft sun in the corner
                for k, a in ((.62, .08), (.42, .12), (.24, .2)):
                    Color(*self.col, a)
                    Ellipse(pos=(w * .95 - w * k, h * .97 - w * k), size=(w * k, w * k))
            Color(*self.col, .07 if self.kind == "fog" else .6)
            for i, p in enumerate(self.ps):
                p[0] += p[2] * dt
                p[1] += p[3] * dt
                if not -40 < p[1] < h + 40 or not -40 < p[0] < w + 40:
                    self.ps[i] = p = self.spawn()
                if shape == "o":
                    Ellipse(pos=(p[0], p[1]), size=(p[4], p[4]))
                elif shape == "p":
                    Ellipse(pos=(p[0], p[1]), size=(p[4] * 1.6, p[4]))
                else:
                    Line(points=[p[0], p[1], p[0] + p[2] * .04, p[1] + p[3] * .04], width=1)
                    
                    

