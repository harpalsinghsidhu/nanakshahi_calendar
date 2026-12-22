import calendar
from datetime import date
from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex as hx
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from nanakshahi import MONTHS, GMONTHS, WSHORT, WFULL, pn, to_ns, event_on, next_event
from theme import Sky
from tithi import lunar, moon
from ui import Tile, Btn

FONT = "fonts/NotoSansGurmukhi-Regular.ttf"


def txt(cls, size, **kw):
    kw.setdefault("halign", "center")
    return cls(font_name=FONT, font_size=sp(size), markup=True, **kw)


def en(s):  # Latin text needs the default font; the Gurmukhi font has no Latin glyphs
    return f"[font=Roboto]{s}[/font]"


class Root(FloatLayout):
    def __init__(self, **kw):
        super().__init__(**kw)
        t = date.today()
        self.y, self.m, self.sel = t.year, t.month, t
        self.sky = Sky(t.month)
        self.add_widget(self.sky)
        ui = BoxLayout(orientation="vertical", spacing=dp(8),
                       padding=[dp(12), dp(34), dp(12), dp(12)])
        self.hero = txt(Tile, 16, radius=28, wrap=True, valign="middle",
                        size_hint_y=None, height=dp(124))
        nav = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        self.prev, self.nxt = self.arrow("<", -1), self.arrow(">", 1)
        self.title = txt(Tile, 17)
        self.chip = txt(Btn, 14, text="ਅੱਜ", pill=True, size_hint_x=None, width=dp(64),
                        on_release=lambda *_: self.go_today())
        for w in (self.prev, self.title, self.chip, self.nxt):
            nav.add_widget(w)
        week = GridLayout(cols=7, size_hint_y=None, height=dp(24))
        self.wd = [txt(Label, 12, text=w) for w in WSHORT]
        for w in self.wd:
            week.add_widget(w)
        self.grid = GridLayout(cols=7, rows=6, spacing=dp(4))
        self.info = txt(Tile, 14, radius=28, wrap=True, halign="left", valign="middle",
                        size_hint_y=None, height=dp(136))
        for w in (self.hero, nav, week, self.grid, self.info):
            ui.add_widget(w)
        self.add_widget(ui)
        self.refresh()

    def arrow(self, s, n):
        return Btn(text=s, font_size=sp(24), bold=True, pill=True, size_hint_x=None,
                   width=dp(52), on_release=lambda *_: self.shift(n))

    def shift(self, n):
        i = self.y * 12 + self.m - 1 + n
        self.y, self.m = i // 12, i % 12 + 1
        self.sky.set_month(self.m)
        self.refresh()

    def go_today(self):
        t = date.today()
        self.y, self.m, self.sel = t.year, t.month, t
        self.sky.set_month(t.month)
        self.refresh()

    def pick(self, d):
        self.sel = d
        self.refresh()

    def on_touch_up(self, t):  # swipe left/right to change month
        r = super().on_touch_up(t)
        dx = t.x - t.ox
        if abs(dx) > dp(90) and abs(t.y - t.oy) < dp(60):
            self.shift(-1 if dx > 0 else 1)
        return r

    def refresh(self):
        t, ac = date.today(), self.sky.accent
        rgb, top = tuple(self.sky.col), tuple(self.sky.top_c)
        surf = (*top[:3], .62)
        # season-coloured Material surfaces, tonal buttons and the filled "today" chip
        self.hero.paint(surf)
        self.info.paint(surf)
        for b in (self.prev, self.nxt):
            b.paint((*rgb, .2))
            b.color = (*rgb, 1)
        self.chip.paint((*rgb, 1))
        self.chip.color = top
        self.wd[0].color = (*rgb, 1)  # Sundays tinted, like Android calendars

        ny, nm, nd = to_ns(t)
        self.hero.text = (
            f"[size=13sp]ਅੱਜ[/size]\n[size=42sp][b][color={ac}]{MONTHS[nm]} {pn(nd)}[/color][/b][/size]\n"
            f"[size=14sp]{pn(ny)} ਨਾਨਕਸ਼ਾਹੀ · {WFULL[t.weekday()]} {pn(t.day)} "
            f"{GMONTHS[t.month - 1]} {pn(t.year)}[/size]")
        first = to_ns(date(self.y, self.m, 1))
        last = to_ns(date(self.y, self.m, calendar.monthrange(self.y, self.m)[1]))
        rng = MONTHS[first[1]] if first[1] == last[1] else f"{MONTHS[first[1]]} – {MONTHS[last[1]]}"
        self.title.text = (f"[b]{GMONTHS[self.m - 1]} {pn(self.y)}[/b]\n"
                           f"[size=12sp][color={ac}]{self.sky.name}  ·  {rng}[/color][/size]")

        self.grid.clear_widgets()
        weeks = calendar.Calendar(6).monthdatescalendar(self.y, self.m)
        weeks += [[None] * 7] * (6 - len(weeks))
        for wk in weeks:
            for d in wk:
                if d is None or d.month != self.m:
                    self.grid.add_widget(Widget())
                    continue
                _, m2, n2 = to_ns(d)
                ev = event_on(d)
                sub = MONTHS[m2] if n2 == 1 else pn(n2)
                bg, col = (1, 1, 1, .07), (1, 1, 1, 1)
                if ev:
                    bg = (*rgb, .18)
                if d == t:
                    bg, col = (*rgb, 1), top  # today: filled, dark text on accent
                elif d == self.sel:
                    bg = (*rgb, .4)
                lu = lunar(d)
                if lu:  # Dasvin / Chaudvin: neon fill, same on every season
                    bg, col = (*hx(lu[2])[:3], 1 if d == self.sel else .85), (.05, .05, .1, 1)
                dot = "" if d == t else f" [color={'#0d0d1a' if lu else ac}]•[/color]"
                cell = Btn(
                    markup=True, halign="center", radius=14, fill=bg, color=col,
                    text=f"[b]{d.day}[/b]{dot if ev else ''}\n"
                         f"[font={FONT}][size=11sp]{sub}[/size][/font]",
                    on_release=lambda *_, d=d: self.pick(d))
                mo = moon(d)
                cell.set_moon(mo[0] if mo else None)  # full / new moon icon
                self.grid.add_widget(cell)

        d = self.sel
        sy, sm, sn = to_ns(d)
        ev = event_on(d)
        head = (f"[color={ac}][b]{MONTHS[sm]} {pn(sn)}, {pn(sy)}[/b][/color] · "
                f"{pn(d.day)} {GMONTHS[d.month - 1]}")
        if ev:
            body = f"ਇਤਿਹਾਸ ਵਿੱਚ ਇਹ ਦਿਨ\n[b]{ev[0]}[/b]\n[size=12sp]{en(ev[1])}[/size]"
        else:
            nd2, ne = next_event(d)
            body = (f"ਅਗਲਾ ਦਿਨ, {pn((nd2 - d).days)} ਦਿਨ ਬਾਅਦ\n[b]{ne[0]}[/b]\n"
                    f"[size=12sp]{en(ne[1])}[/size]")
        lu, mo = lunar(d), moon(d)
        tag = "".join(f"  [color={c}]{en('•')} {n}[/color]" for n, c in (
            ([(f"{lu[0]} · {lu[1]}", lu[2])] if lu else []) + ([(mo[1], mo[2])] if mo else [])))
        tag = f"\n[b]{tag.strip()}[/b]" if tag else ""
        self.info.text = f"{head}\n{body}{tag}"


class NanakshahiApp(App):
    def build(self):
        Window.clearcolor = (0, 0, 0, 1)
        return Root()


if __name__ == "__main__":
    NanakshahiApp().run()
