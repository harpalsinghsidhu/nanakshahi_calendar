"""Material-style building blocks: rounded tonal tiles and press-aware buttons."""
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.label import Label


class Tile(Label):
    """Label on a rounded, tinted surface. pill=True gives fully rounded ends."""

    def __init__(self, fill=(0, 0, 0, 0), radius=24, pill=False, wrap=False, **kw):
        self.fill, self.rad, self.pill = fill, radius, pill
        super().__init__(**kw)
        with self.canvas.before:
            self._c = Color(*fill)
            self._r = RoundedRectangle()
        self.bind(pos=self._u, size=self._u)
        if wrap:  # inner padding for wrapped text
            self.bind(size=lambda w, s: setattr(w, "text_size", (s[0] - dp(28), s[1])))
        self._u()

    def paint(self, fill):
        self.fill = fill
        self._u()

    def _u(self, *a):
        self._r.pos, self._r.size = self.pos, self.size
        self._r.radius = [self.height / 2 if self.pill else dp(self.rad)]
        f = self.fill
        if getattr(self, "state", "normal") == "down":  # pressed: stronger tint
            f = (*f[:3], min(1, f[3] + .25))
        self._c.rgba = f


class Btn(ButtonBehavior, Tile):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(state=self._u)

    def set_moon(self, kind):
        """Small corner icon: 'full' = pale disc, 'new' = dark disc with a light rim."""
        if not kind:
            return
        full = kind == "full"
        with self.canvas.after:
            Color(1, .96, .75, 1) if full else Color(.02, .02, .08, 1)
            self._me = Ellipse()
            Color(0, 0, 0, .55) if full else Color(.9, .92, 1, 1)
            self._ml = Line(width=dp(1))
        self.bind(pos=self._m, size=self._m)
        self._m()

    def _m(self, *a):
        r = dp(6)
        cx, cy = self.right - r - dp(5), self.top - r - dp(5)
        self._me.pos, self._me.size = (cx - r, cy - r), (2 * r, 2 * r)
        self._ml.circle = (cx, cy, r)
