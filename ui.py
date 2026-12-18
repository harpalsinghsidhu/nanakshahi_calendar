"""Material-style building blocks: rounded tonal tiles and press-aware buttons."""
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.label import Label 


class Tile(Label):
    """Label on a rounded, tinted surface. pill=True gives fully rounded ends."""
   
    def __init__(self, fill=(0, 0, 0, 0), radius=24, pill=False, wrap=False, **kw):
        super().__init__(**kw)
        self.fill, self.rad, self.pill = fill, radius, pill
        with self.canvas.before:
            self._c = Color(*fill)
            self._r = RoundedRectangle()
        self.bind(pos=self._u, size=self._u)
        if wrap:  # left-aligned text with inner padding
            self.bind(size=lambda w, s: setattr(w, "text_size", (s[0] - dp(28), s[1])))
            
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
        
