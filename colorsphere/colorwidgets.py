"""
colorsphere.colorwidgets
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Author: Anders Holst (anders.holst@ri.se), 2024

Useful widgets, such as various types of buttons, for use with the color sphere when creating interactve user interfaces with it.

"""

import matplotlib.pyplot as plt
import matplotlib as mpl


def gray(gr):
    x = max(0.0, min(1.0, gr))
    p = (pow(x, 1.0 / 2.4) * 1.055 - 0.055) if x > 0.0031308 else x * 12.92
    return (p, p, p)


class CCWidget(object):
    def __init__(self, fig, rect):
        self.fig = fig
        self.ax = fig.add_axes(rect, frame_on=False, xticks=[], yticks=[])
        self.rect = rect

    def get_width(self):
        return self.fig.canvas.get_width_height()[0] * self.rect[2]

    def get_height(self):
        return self.fig.canvas.get_width_height()[1] * self.rect[3]

    def get_pixpt(self):
        return 72.0 / self.fig.dpi

    def show(self):
        self.ax.set_visible(True)
        self.fig.canvas.draw()

    def hide(self):
        self.ax.set_visible(False)
        self.fig.canvas.draw()

    def refresh(self):
        self.fig.canvas.flush_events()


class CCText(CCWidget):
    def __init__(self, fig, pos, txt, relfonthgt):
        super(CCText, self).__init__(fig, (0, 0, 1, 1))
        self.relfontheight = relfonthgt
        self.text = plt.Text(pos[0], pos[1], txt, ha='center', va='center')
        self.resize()
        self.ax.add_artist(self.text)

    def resize(self):
        fontsz = min(self.get_width(), self.get_height()) * self.relfontheight * self.get_pixpt()
        self.text.set_fontsize(fontsz)


class CCSample(CCWidget):
    def __init__(self, fig, rect, bg, sfunc, colfunc, btup=False, kdict=False):
        super(CCSample, self).__init__(fig, rect)
        self.bg = bg
        self.select_func = sfunc
        self.color_func = colfunc
        self.button_tuple = btup
        self.key_dict = kdict
        self.hsl = None
        self.oldhsl = None
        self.dragpos = False
        self.sqr = plt.Rectangle(
            (0, 0), 1.0, 1.0, linewidth=2*self.get_pixpt(), edgecolor=(0, 0, 0), facecolor=bg
        )
        self.sqr2 = plt.Rectangle(
            (0, 0), 1.0, 1.0, linewidth=0, edgecolor=(0, 0, 0), fill=False
        )
        self.ax.add_artist(self.sqr2)
        self.ax.add_artist(self.sqr)

    def remove(self):
        self.sqr2.remove()
        self.sqr.remove()
        self.ax.remove()

    def set_color(self, hsl, ev=None):
        if hsl:
            self.hsl = hsl
        else:
            self.hsl = self.oldhsl
        self.sqr.set_facecolor(self.color_func(*self.hsl) if self.hsl else self.bg)

    def select(self):
        self.oldhsl = self.hsl
        if self.oldhsl:
            self.sqr2.set_linewidth(8*self.get_pixpt())
            self.sqr2.set_facecolor(self.color_func(*self.oldhsl))
            self.sqr2.set_fill(True)
            self.sqr.set_linewidth(0)
            self.sqr.set_bounds((0.2,0.2,0.6,0.6))
            self.sqr.set_fill(True)
        else:
            self.sqr.set_linewidth(8*self.get_pixpt())
        self.select_func(self)

    def unselect(self):
        if self.oldhsl:
            self.sqr2.set_linewidth(2*self.get_pixpt())
            self.sqr2.set_facecolor(self.color_func(*self.hsl))
            self.sqr.set_fill(False)
        else:
            self.sqr.set_linewidth(2*self.get_pixpt())

    def button_press_event(self, event):
        if self.button_tuple and self.button_tuple[0]:
            self.button_tuple[0](event, self)

    def motion_notify_event(self, event):
        if self.button_tuple and self.button_tuple[1]:
            self.button_tuple[1](event, self)

    def button_release_event(self, event):
        if self.button_tuple and self.button_tuple[2]:
            self.button_tuple[2](event, self)

    def key_press_event(self, event):
        if self.key_dict and event.key in self.key_dict:
            self.key_dict[event.key](event, self)


class CCEffect(CCWidget):
    def __init__(self, fig, rect, bg, label, toggle, func1, func2, data=None, condition_func=None):
        super(CCEffect, self).__init__(fig, rect)
        self.toggle = toggle
        self.func1 = func1
        self.func2 = func2
        self.condfunc = condition_func
        self.data = data
        self.label = label
        self.gr0 = bg
        self.gr1 = gray(0.25)
        self.gr2 = gray(0.4)
        self.gr3 = gray(0.65)
        self.gr4 = gray(0.75)
        self.circ1 = mpl.patches.Ellipse(
            (0.5, 0.5), 0.8, 0.8, linewidth=0, edgecolor=self.gr2, facecolor=self.gr0
        )
        self.circ2 = mpl.patches.Ellipse(
            (0.5, 0.5), 0.8, 0.8, linewidth=0, edgecolor=self.gr1, fill=False
        )
        self.circ3 = mpl.patches.Ellipse(
            (0.5, 0.5), 0.8, 0.8, linewidth=0, edgecolor=self.gr3, fill=False
        )
        self.circ4 = mpl.patches.Ellipse(
            (0.5, 0.5), 0.8, 0.8, linewidth=0, edgecolor=self.gr2, fill=False)
        self.txt = plt.Text(0.5, 0.5, label, ha='center', va='center')
        self.ax.add_artist(self.circ1)
        self.ax.add_artist(self.circ2)
        self.ax.add_artist(self.circ3)
        self.ax.add_artist(self.circ4)
        self.ax.add_artist(self.txt)
        self.pressed = False
        self.active = True
        self.resize()
        self.redraw()

    def resize(self):
        self.size = min(self.get_width(), self.get_height())
        xoff = (1.0 - self.size/self.get_width()) / 2
        yoff = (1.0 - self.size/self.get_height()) / 2
        dpix = self.size/15
        dx = dpix/self.get_width()
        dy = dpix/self.get_height()
        self.toff = -0.3*dy
        for circ in [self.circ1, self.circ2, self.circ3, self.circ4]:
            circ.width = 1.0 - 4*dx - 2*xoff
            circ.height = 1.0 - 4*dy - 2*yoff
        self.circ2.set_center((0.5+dx/3, 0.5-dy/3))
        self.circ3.set_center((0.5-dx/3, 0.5+dy/3))
        self.circ1.set_linewidth(2*dpix*self.get_pixpt())
        for circ in [self.circ2, self.circ3]:
            circ.set_linewidth(dpix*self.get_pixpt())
        self.circ4.set_linewidth(dpix*self.get_pixpt() / 1.5)
        self.txt.set_fontsize(self.size/7*self.get_pixpt())

    def redraw(self):
        if self.pressed:
            self.circ1.set_facecolor(self.gr4)
            self.txt.set_position((0.5, 0.5 + self.toff))
        else:
            self.circ1.set_facecolor(self.gr0)
            self.txt.set_position((0.5, 0.5))

    def update_cond(self):
        if self.condfunc:
            if self.condfunc(self.data):
                if not self.active:
                    self.active = True
                    self.txt.set_color((0, 0, 0))
            else:
                if self.active:
                    self.active = False
                    self.txt.set_color(self.gr1)

    def unpress(self):
        self.pressed = False
        self.redraw()

    def button_press_event(self, event):
        if not self.active:
            return
        if self.pressed and self.toggle:
            self.pressed = False
        else:
            self.pressed = True
            self.redraw()
            if self.func1:
                self.refresh()
                self.func1(self.data)

    def button_release_event(self, event):
        if not self.active:
            return
        if not self.pressed or not self.toggle:
            self.pressed = False
            if self.func2:
                self.func2(self.data)
            self.redraw()


class CCButton(CCWidget):
    def __init__(self, fig, rect, bg, label, toggle, func1, func2, data=None, condition_func=None):
        super(CCButton, self).__init__(fig, rect)
        self.toggle = toggle
        self.func1 = func1
        self.func2 = func2
        self.condfunc = condition_func
        self.data = data
        self.label = label
        self.gr0 = bg
        self.gr1 = gray(0.25)
        self.gr2 = gray(0.4)
        self.gr3 = gray(0.65)
        self.gr4 = gray(0.75)
        pth = mpl.path.Path(((0.5, 0.5),(0.5, 0.5)), (mpl.path.Path.MOVETO, mpl.path.Path.LINETO))
        self.pa1 = mpl.patches.PathPatch(
            pth, linewidth=0, edgecolor=self.gr2, facecolor=self.gr0
        )
        self.pa2 = mpl.patches.PathPatch(
            pth, linewidth=0, edgecolor=self.gr1, fill=False
        )
        self.pa3 = mpl.patches.PathPatch(
            pth, linewidth=0, edgecolor=self.gr3, fill=False
        )
        self.pa4 = mpl.patches.PathPatch(
            pth, linewidth=0, edgecolor=self.gr2, fill=False)
        self.txt = plt.Text(0.5, 0.5, label, ha='center', va='center')
        self.ax.add_artist(self.pa1)
        self.ax.add_artist(self.pa2)
        self.ax.add_artist(self.pa3)
        self.ax.add_artist(self.pa4)
        self.ax.add_artist(self.txt)
        self.pressed = False
        self.active = True
        self.resize()

    def make_path(self, marg, rnd, off, ar):
        x1, x2 = (marg+off)/ar, (marg+rnd+off)/ar
        x3, x4 = 1.0-(marg+rnd-off)/ar, 1.0-(marg-off)/ar
        y1, y2 = marg-off, marg+rnd-off
        y3, y4 = 1.0-marg-rnd-off, 1.0-marg-off
        c = [mpl.path.Path.MOVETO, mpl.path.Path.CURVE3, mpl.path.Path.CURVE3,
             mpl.path.Path.LINETO, mpl.path.Path.CURVE3, mpl.path.Path.CURVE3,
             mpl.path.Path.LINETO, mpl.path.Path.CURVE3, mpl.path.Path.CURVE3,
             mpl.path.Path.LINETO, mpl.path.Path.CURVE3, mpl.path.Path.CURVE3,
             mpl.path.Path.LINETO]
        v = ((x3, y4), (x4, y4), (x4, y3), (x4, y2), (x4, y1), (x3, y1),
             (x2, y1), (x1, y1), (x1, y2), (x1, y3), (x1, y4), (x2, y4), (x3, y4))
        return mpl.path.Path(v, c)

    def resize(self):
        self.size = self.get_height()
        self.ar = self.get_width() / self.get_height()
        dpix = self.size/15
        dx = dpix/self.get_width()
        dy = dpix/self.get_height()
        self.toff = -0.3*dy
        self.pa1.set_path(self.make_path(0.1, 0.25, 0.0, self.ar))
        self.pa2.set_path(self.make_path(0.1, 0.25, dy/3, self.ar))
        self.pa3.set_path(self.make_path(0.1, 0.25, -dy/3, self.ar))
        self.pa4.set_path(self.make_path(0.1, 0.25, 0.0, self.ar))
        self.pa1.set_linewidth(2*dpix*self.get_pixpt())
        for pa in [self.pa2, self.pa3]:
            pa.set_linewidth(dpix*self.get_pixpt())
        self.pa4.set_linewidth(dpix*self.get_pixpt() / 1.5)
        self.txt.set_fontsize(self.size/4*self.get_pixpt())
    
    def redraw(self):
        if self.pressed:
            self.pa1.set_facecolor(self.gr4)
            self.txt.set_position((0.5, 0.5 + self.toff))
        else:
            self.pa1.set_facecolor(self.gr0)
            self.txt.set_position((0.5, 0.5))

    def update_cond(self):
        if self.condfunc:
            if self.condfunc(self.data):
                if not self.active:
                    self.active = True
                    self.txt.set_color((0, 0, 0))
            else:
                if self.active:
                    self.active = False
                    self.txt.set_color(self.gr1)

    def button_press_event(self, event):
        if not self.active:
            return
        if self.pressed and self.toggle:
            self.pressed = False
        else:
            self.pressed = True
            self.redraw()
            if self.func1:
                self.refresh()
                self.func1(self.data)
                if not self.func2 and not self.toggle: # Release may be lost
                    self.pressed = False
                    self.redraw()

    def button_release_event(self, event):
        if not self.active:
            return
        if not self.pressed or not self.toggle:
            self.pressed = False
            if self.func2:
                self.func2(self.data)
            self.redraw()


class CCGlyph(CCWidget):
    def __init__(self, fig, rect, pathdescr, toggle, func1, func2, data=None):
        super(CCGlyph, self).__init__(fig, rect)
        self.descr = pathdescr
        self.toggle = toggle
        self.func1 = func1
        self.func2 = func2
        self.data = data
        self.pressed = False
        self.gr1 = gray(0.25)
        self.gr2 = gray(0.4)
        self.gr3 = gray(0.65)
        self.gr4 = gray(0.75)
        pth = mpl.path.Path(((0.5, 0.5),(0.5, 0.5)), (mpl.path.Path.MOVETO, mpl.path.Path.LINETO))
        self.pa1 = mpl.patches.PathPatch(
            pth, linewidth=0, edgecolor=self.gr2, fill=False
        )
        self.pa2 = mpl.patches.PathPatch(
            pth, linewidth=0, edgecolor=self.gr1, fill=False
        )
        self.pa3 = mpl.patches.PathPatch(
            pth, linewidth=0, edgecolor=self.gr3, fill=False
        )
        self.pa4 = mpl.patches.PathPatch(
            pth, linewidth=0, edgecolor=self.gr2, fill=False)
        self.ax.add_artist(self.pa1)
        self.ax.add_artist(self.pa2)
        self.ax.add_artist(self.pa3)
        self.ax.add_artist(self.pa4)
        self.resize()

    def make_path(self, marg, off, ar):
        if ar >= 1.0:
            scx = (1.0 - 2*marg)/ar
            offx = (1.0 - 1.0/ar)/2 + (marg + off)/ar
            scy = (1.0 - 2*marg)
            offy = marg - off
        else:
            scx = (1.0 - 2*marg)
            offx = marg + off
            scy = ar*(1.0 - 2*marg)
            offy = (1.0 - ar)/2 + (marg - off)*ar
        c = [ [mpl.path.Path.MOVETO, mpl.path.Path.LINETO, mpl.path.Path.CURVE3][t[0]] for t in self.descr ]
        v = [ (offx + scx*t[1], offy + scy*t[2]) for t in self.descr ]
        return mpl.path.Path(v, c)

    def resize(self):
        self.size = min(self.get_width(), self.get_height())
        self.ar = self.get_width() / self.get_height()
        dpix = self.size/15
        dx = dpix/self.get_width()
        dy = dpix/self.get_height()
        self.pa1.set_path(self.make_path(0.1, 0.0, self.ar))
        self.pa2.set_path(self.make_path(0.1, dy/3, self.ar))
        self.pa3.set_path(self.make_path(0.1, -dy/3, self.ar))
        self.pa4.set_path(self.make_path(0.1, 0.0, self.ar))
        self.pa1.set_linewidth(2*dpix*self.get_pixpt())
        for pa in [self.pa2, self.pa3]:
            pa.set_linewidth(dpix*self.get_pixpt())
        self.pa4.set_linewidth(dpix*self.get_pixpt()) #  / 1.5

    def redraw(self):
        if self.pressed:
            self.pa2.set_edgecolor(self.gr3)
            self.pa3.set_edgecolor(self.gr1)
        else:
            self.pa2.set_edgecolor(self.gr1)
            self.pa3.set_edgecolor(self.gr3)

    def button_press_event(self, event):
        if self.toggle and self.pressed:
            self.pressed = False
        else:
            self.pressed = True
            self.redraw()
            if self.func1:
                self.refresh()
                self.func1(self.data)

    def button_release_event(self, event):
        if not self.toggle or not self.pressed:
            self.pressed = False
            self.redraw()
            if self.func2:
                self.refresh()
                self.func2(self.data)


class CCSlider(CCWidget):
    def __init__(
        self,
        fig,
        rect,
        bg,
        label,
        vmin,
        vmax,
        val,
        callback,
        step=None,
        orientation="horizontal",
        fmt="{:.2f}",
        continuous=True,
        data=None,
    ):
        super().__init__(fig, rect)
        self.label = label
        self.vmin = float(vmin)
        self.vmax = float(vmax)
        self.step = step
        self.orientation = orientation
        self.fmt = fmt
        self.continuous = continuous
        self.callback = callback
        self.data = data
        self.pressed = False
        self.val = self._clamp_and_snap(val)

        self.gr0 = bg
        self.gr1 = gray(0.25)
        self.gr2 = gray(0.4)
        self.gr3 = gray(0.65)
        self.gr4 = gray(0.75)

        # Recessed track (dark shadow, light highlight, groove fill, active fill)
        self.track_bg = mpl.patches.Rectangle(
            (0, 0), 1, 1, linewidth=0, facecolor=self.gr1, edgecolor=self.gr1
        )
        self.track_hi = mpl.patches.Rectangle(
            (0, 0), 1, 1, linewidth=0, facecolor=self.gr3, edgecolor=self.gr3
        )
        self.track_in = mpl.patches.Rectangle(
            (0, 0), 1, 1, linewidth=0, facecolor=self.gr2, edgecolor=self.gr2
        )
        self.track_fill = mpl.patches.Rectangle(
            (0, 0), 1, 1, linewidth=0, facecolor=self.gr3, edgecolor=self.gr3
        )

        # Beveled circular knob (matching CCEffect style)
        self.knob1 = mpl.patches.Ellipse(
            (0.5, 0.5), 0.1, 0.1, linewidth=0, edgecolor=self.gr2, facecolor=self.gr0
        )
        self.knob2 = mpl.patches.Ellipse(
            (0.5, 0.5), 0.1, 0.1, linewidth=0, edgecolor=self.gr1, fill=False
        )
        self.knob3 = mpl.patches.Ellipse(
            (0.5, 0.5), 0.1, 0.1, linewidth=0, edgecolor=self.gr3, fill=False
        )
        self.knob4 = mpl.patches.Ellipse(
            (0.5, 0.5), 0.1, 0.1, linewidth=0, edgecolor=self.gr2, fill=False
        )

        self.label_txt = plt.Text(0.0, 0.8, label or "", ha="left", va="center")
        self.val_txt = plt.Text(1.0, 0.8, "", ha="right", va="center")

        for artist in [
            self.track_hi,
            self.track_bg,
            self.track_in,
            self.track_fill,
            self.knob1,
            self.knob2,
            self.knob3,
            self.knob4,
            self.label_txt,
            self.val_txt,
        ]:
            self.ax.add_artist(artist)

        self.resize()
        self.redraw()

    def _clamp_and_snap(self, val):
        v = max(self.vmin, min(self.vmax, float(val)))
        if self.step:
            v = self.vmin + round((v - self.vmin) / self.step) * self.step
            v = max(self.vmin, min(self.vmax, v))
        return v

    def _val_to_frac(self, val):
        if self.vmax == self.vmin:
            return 0.0
        return (val - self.vmin) / (self.vmax - self.vmin)

    def _pos_to_val(self, event):
        ax_pos = self.ax.transAxes.inverted().transform((event.x, event.y))
        coord = ax_pos[0] if self.orientation == "horizontal" else ax_pos[1]
        if self.t1 == self.t0:
            frac = 0.0
        else:
            frac = (coord - self.t0) / (self.t1 - self.t0)
        frac = max(0.0, min(1.0, frac))
        return self._clamp_and_snap(self.vmin + frac * (self.vmax - self.vmin))

    def get_value(self):
        return self.val

    def set_value(self, val, trigger=False):
        new_val = self._clamp_and_snap(val)
        changed = new_val != self.val
        self.val = new_val
        self.redraw()
        if trigger and changed and self.callback:
            self.callback(self.val, self.data)

    def resize(self):
        w = max(1.0, self.get_width())
        h = max(1.0, self.get_height())
        pixpt = self.get_pixpt()
        has_text = bool(self.label or self.fmt)

        if self.orientation == "horizontal":
            self.track_center = 0.32 if has_text else 0.5
            knob_d_px = min(w * 0.4, h * (0.42 if has_text else 0.72))
            self.kw = knob_d_px / w
            self.kh = knob_d_px / h
            self.dpix = max(1.0, knob_d_px / 10.0)
            self.dx = self.dpix / w
            self.dy = self.dpix / h
            self.t0 = self.kw * 0.5 + 2.0 * self.dx
            self.t1 = 1.0 - self.t0
            th = max(3.0, knob_d_px * 0.28) / h
            bevel_y = max(1.0, self.dpix * 0.5) / h
            bevel_x = max(1.0, self.dpix * 0.5) / w

            ty = self.track_center - th * 0.5
            tlen = max(0.0, self.t1 - self.t0)
            self.track_bg.set_bounds(self.t0 - bevel_x, ty + bevel_y, tlen + 2 * bevel_x, th)
            self.track_hi.set_bounds(self.t0 + bevel_x, ty - bevel_y, tlen, th)
            self.track_in.set_bounds(self.t0, ty, tlen, th)
            self._track_bounds = (self.t0, ty, tlen, th)

            font_px = max(7.0, h * 0.30)
            self.label_txt.set_position((self.t0, 0.78))
            self.label_txt.set_ha("left")
            self.label_txt.set_fontsize(font_px * pixpt)
            self.val_txt.set_position((self.t1, 0.78))
            self.val_txt.set_ha("right")
            self.val_txt.set_fontsize(font_px * pixpt)
        else:
            self.track_center = 0.5
            knob_d_px = min(h * 0.4, w * 0.55)
            self.kw = knob_d_px / w
            self.kh = knob_d_px / h
            self.dpix = max(1.0, knob_d_px / 10.0)
            self.dx = self.dpix / w
            self.dy = self.dpix / h
            self.t0 = (0.14 if has_text else 0.0) + self.kh * 0.5 + 2.0 * self.dy
            self.t1 = (0.86 if has_text else 1.0) - self.kh * 0.5 - 2.0 * self.dy
            tw = max(3.0, knob_d_px * 0.28) / w
            bevel_x = max(1.0, self.dpix * 0.5) / w
            bevel_y = max(1.0, self.dpix * 0.5) / h

            tx = self.track_center - tw * 0.5
            tlen = max(0.0, self.t1 - self.t0)
            self.track_bg.set_bounds(tx - bevel_x, self.t0 + bevel_y, tw, tlen)
            self.track_hi.set_bounds(tx + bevel_x, self.t0 - bevel_y, tw, tlen)
            self.track_in.set_bounds(tx, self.t0, tw, tlen)
            self._track_bounds = (tx, self.t0, tw, tlen)

            font_px = max(7.0, min(w * 0.28, h * 0.08))
            self.label_txt.set_position((0.5, 0.94))
            self.label_txt.set_ha("center")
            self.label_txt.set_fontsize(font_px * pixpt)
            self.val_txt.set_position((0.5, 0.06))
            self.val_txt.set_ha("center")
            self.val_txt.set_fontsize(font_px * pixpt)

        for knob in [self.knob1, self.knob2, self.knob3, self.knob4]:
            knob.width = self.kw
            knob.height = self.kh
        self.knob1.set_linewidth(1.5 * self.dpix * pixpt)
        self.knob2.set_linewidth(self.dpix * pixpt)
        self.knob3.set_linewidth(self.dpix * pixpt)
        self.knob4.set_linewidth(self.dpix * pixpt / 1.5)
        self.redraw()

    def redraw(self):
        frac = self._val_to_frac(self.val)
        pos = self.t0 + frac * (self.t1 - self.t0)
        if self.orientation == "horizontal":
            cx, cy = pos, self.track_center
            t0, ty, tlen, th = self._track_bounds
            self.track_fill.set_bounds(t0, ty, tlen * frac, th)
        else:
            cx, cy = self.track_center, pos
            tx, t0, tw, tlen = self._track_bounds
            self.track_fill.set_bounds(tx, t0, tw, tlen * frac)

        self.knob1.set_center((cx, cy))
        self.knob2.set_center((cx + self.dx / 3.0, cy - self.dy / 3.0))
        self.knob3.set_center((cx - self.dx / 3.0, cy + self.dy / 3.0))
        self.knob4.set_center((cx, cy))
        self.knob1.set_facecolor(self.gr4 if self.pressed else self.gr0)

        if self.fmt:
            self.val_txt.set_text(self.fmt.format(self.val))
        else:
            self.val_txt.set_text("")

        self.fig.canvas.draw_idle()

    def button_press_event(self, event):
        if event.button != 1:
            return
        self.pressed = True
        new_val = self._pos_to_val(event)
        changed = new_val != self.val
        self.val = new_val
        self.redraw()
        self.refresh()
        if self.continuous and changed and self.callback:
            self.callback(self.val, self.data)

    def motion_notify_event(self, event):
        if not self.pressed:
            return
        new_val = self._pos_to_val(event)
        if new_val != self.val:
            self.val = new_val
            self.redraw()
            self.refresh()
            if self.continuous and self.callback:
                self.callback(self.val, self.data)

    def button_release_event(self, event):
        if not self.pressed:
            return
        self.pressed = False
        new_val = self._pos_to_val(event)
        self.val = new_val
        self.redraw()
        self.refresh()
        if not self.continuous and self.callback:
            self.callback(self.val, self.data)

    def scroll_event(self, event):
        delta = self.step if self.step else (self.vmax - self.vmin) / 100.0
        if event.button == "up":
            self.set_value(self.val + delta, trigger=True)
        elif event.button == "down":
            self.set_value(self.val - delta, trigger=True)

    def key_press_event(self, event):
        delta = self.step if self.step else (self.vmax - self.vmin) / 100.0
        if event.key in ("right", "up"):
            self.set_value(self.val + delta, trigger=True)
        elif event.key in ("left", "down"):
            self.set_value(self.val - delta, trigger=True)



