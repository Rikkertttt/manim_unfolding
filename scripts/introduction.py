from manim import *
from manim_slides import Slide
import numpy as np

# ── Palette ────────────────────────────────────────────────────────────────────
C_DATA   = ManimColor("#C62828")   # red      – natural / detector
C_TRUTH  = ManimColor("#2E7D32")   # green    – natural / particle
C_SIM    = ManimColor("#E65100")   # orange   – synthetic / detector
C_GEN    = ManimColor("#1565C0")   # blue     – synthetic / particle
C_WEIGHT = ManimColor("#F9A825")   # yellow   – weights / highlights / arrows
C_GRAY   = ManimColor("#757575")
C_BG     = ManimColor("#1A1A2E")


def lt(color, amount=0.45):
    """Lighten a palette color for dark-background readability."""
    return interpolate_color(color, WHITE, amount)


def unit(angle):
    return np.array([np.cos(angle), np.sin(angle), 0.0])


def pulse(mob, color=C_WEIGHT, scale_factor=1.1, pulses=4, beat_time=1.2):
    """Repeat Indicate `pulses` times sequentially without changing slide count."""
    return Succession(*[
        Indicate(mob, color=color, scale_factor=scale_factor, run_time=beat_time)
        for _ in range(pulses)
    ])


def h_connect(start_mob, end_mob, color=WHITE, buff=0.12, y=None, **kw):
    """Create a strictly horizontal arrow between two mobjects at a shared y-level."""
    y_val = y if y is not None else start_mob.get_center()[1]
    if start_mob.get_center()[0] > end_mob.get_center()[0]:
        p0 = np.array([start_mob.get_left()[0], y_val, 0.0])
        p1 = np.array([end_mob.get_right()[0], y_val, 0.0])
    else:
        p0 = np.array([start_mob.get_right()[0], y_val, 0.0])
        p1 = np.array([end_mob.get_left()[0], y_val, 0.0])
    return Arrow(
        p0, p1,
        buff=buff,
        color=color,
        stroke_width=4.5,
        max_tip_length_to_length_ratio=0.22,
        **kw,
    )


def v_connect(top_mob, bot_mob, color=WHITE, buff=0.1, double=False, **kw):
    """Create a strictly vertical arrow aligned to the shared x-center."""
    x_val = top_mob.get_center()[0]
    p0 = np.array([x_val, top_mob.get_bottom()[1], 0.0])
    p1 = np.array([x_val, bot_mob.get_top()[1], 0.0])
    cls = DoubleArrow if double else Arrow
    return cls(
        p0, p1,
        buff=buff,
        color=color,
        stroke_width=4.5,
        max_tip_length_to_length_ratio=0.22,
        **kw,
    )


# ── Reusable Modular Components ────────────────────────────────────────────────
class ProcessBox(VGroup):
    """Standard rectangular node with optional subtitle above."""
    def __init__(self, label, color=C_GRAY, subtitle=None, w=1.85, h=0.85, fs=20):
        super().__init__()
        self.rect = RoundedRectangle(
            corner_radius=0.14, width=w, height=h,
            stroke_color=lt(color, 0.35), stroke_width=3,
            fill_color=color, fill_opacity=0.35,
        )
        self.text = Text(label, font_size=fs, color=WHITE, line_spacing=0.85).move_to(self.rect)
        self.add(self.rect, self.text)

        self.sub = None
        if subtitle:
            self.sub = Text(subtitle, font_size=15, color=lt(C_GRAY, 0.65))
            self.sub.next_to(self.rect, UP, buff=0.1)
            self.add(self.sub)

    @property
    def body(self):
        return self.rect


class BeamsIcon(VGroup):
    """Two thick grey beams colliding head-on."""
    def __init__(self, vertex=ORIGIN, length=0.72):
        super().__init__()
        for ang in (3 * PI / 4, -PI / 4):
            self.add(Arrow(
                vertex + length * unit(ang), vertex,
                buff=0, color=lt(C_GRAY, 0.55), stroke_width=6,
                max_tip_length_to_length_ratio=0.35,
            ))


class ParticleFanIcon(VGroup):
    """Straight particle-level tracks fanning out from an interaction vertex."""
    def __init__(self, color, with_beams=False):
        super().__init__()
        if with_beams:
            self.add(BeamsIcon())
        angles = np.linspace(-0.1, 0.8, 6)
        lengths = np.random.default_rng(42).uniform(0.5, 1.4, 6)
        tip_size = 0.16
        for ang, length in zip(angles, lengths):
            self.add(Arrow(
                ORIGIN, length * unit(ang),
                buff=0, color=color, stroke_width=3,
                max_tip_length_to_length_ratio=tip_size / length,
                max_stroke_width_to_length_ratio=10,
            ))
        self.center()


class DetectorDataIcon(VGroup):
    """Detector view: colliding beams, curved tracks, and a 3D cylindrical barrel patch."""
    def __init__(self, color):
        super().__init__()

        def warp(u, w):
            theta = -0.38 + 1.36 * w
            arc_x = 0.88 * np.cos(theta)
            arc_y = 1.06 * np.sin(theta)
            return np.array([
                0.32 + arc_x - 0.48 * u,
                0.15 + arc_y - 0.28 * u,
                0.0,
            ])

        # 1. Hit cells
        self.hit_cells = VGroup()
        for i, j in [(1, 2), (0, 3), (1, 0)]:
            u0, u1, w0, w1 = i / 3, (i + 1) / 3, j / 4, (j + 1) / 4
            pts = (
                [warp(u0 + (u1 - u0) * t, w0) for t in np.linspace(0, 1, 5)]
                + [warp(u1, w0 + (w1 - w0) * t) for t in np.linspace(0, 1, 5)]
                + [warp(u1 - (u1 - u0) * t, w1) for t in np.linspace(0, 1, 5)]
                + [warp(u0, w1 - (w1 - w0) * t) for t in np.linspace(0, 1, 5)]
            )
            self.hit_cells.add(Polygon(*pts, stroke_width=0, fill_color=color, fill_opacity=0.95))
        self.add(self.hit_cells)

        # 2. Grid lines
        for i in range(4):
            self.add(
                VMobject()
                .set_points_as_corners([warp(i / 3, k / 16) for k in range(17)])
                .set_stroke(lt(C_GRAY, 0.6), width=1.6)
            )
        for j in range(5):
            self.add(
                VMobject()
                .set_points_as_corners([warp(k / 8, j / 4) for k in range(9)])
                .set_stroke(lt(C_GRAY, 0.6), width=1.6)
            )

        # 3. Curved tracks with distinct curvatures / charge signs ending in each hit center
        arc_angles = [0.65, -1, -0.70]
        for cell, ang in zip(self.hit_cells, arc_angles):
            self.add(
                ArcBetweenPoints(
                    ORIGIN,
                    cell.get_center(),
                    angle=ang,
                    color=lt(C_GRAY, 0.7),
                    stroke_width=2.6,
                )
            )
            

        self.add(BeamsIcon())
        self.center()


class DetectorSimIcon(VGroup):
    """Simulated detector view: curved tracks and discrete hit cells floating between them."""
    def __init__(self, color):
        super().__init__()
        directions = [0.0, 0.4, 0.8, 1.2]
        arc_angles = [-0.65, -0.25, 0.35, -0.50]

        for dir_ang, curve_ang in zip(directions, arc_angles):
            self.add(
                ArcBetweenPoints(
                    ORIGIN,
                    unit(dir_ang),
                    angle=curve_ang,
                    color=color,
                    stroke_width=2.8,
                )
            )

        for px, py in [(0.92, 0.12), (0.78, 0.52), (1.0, 0.68), (0.52, 0.92)]:
            self.add(
                Square(side_length=0.14, stroke_width=0, fill_color=color, fill_opacity=1)
                .rotate(PI / 4)
                .move_to(np.array([px, py, 0.0]))
            )
        self.center()


def build_puffy_cloud(color, w=3.2, h=2.0):
    """Build a genuinely puffy cloud via boolean Union of overlapping circles."""
    puffs = [
        (0.00,  0.00, 0.44),
        (-0.34,  0.02, 0.30),
        (0.34,   0.02, 0.30),
        (-0.20,  0.24, 0.29),
        (0.03,   0.29, 0.32),
        (0.24,   0.22, 0.27),
        (-0.22, -0.22, 0.27),
        (0.02,  -0.25, 0.29),
        (0.23,  -0.21, 0.27),
    ]
    circles = [
        Circle(radius=r * h).move_to(np.array([x * w, y * h, 0.0]))
        for x, y, r in puffs
    ]
    cloud_shape = Union(*circles)
    cloud_shape.set_width(w)
    cloud_shape.center()
    cloud_shape.set_fill(color, opacity=0.24)
    cloud_shape.set_stroke(lt(color, 0.38), width=4)
    return cloud_shape


class WorldNode(VGroup):
    """Self-contained conceptual world ('Truth', 'Data', 'Generation', 'Simulation')."""
    def __init__(self, label, color, icon, kind="blob", w=3.0, h=1.85):
        super().__init__()
        self.color = color
        self.kind = kind
        self.stand = VGroup()

        if kind == "cloud":
            self.body = build_puffy_cloud(color, w=w * 1.08, h=h * 1.12)
        elif kind == "blob":
            self.body = RoundedRectangle(
                corner_radius=0.75, width=w, height=h,
                stroke_color=lt(color, 0.45), stroke_width=4,
                fill_color=color, fill_opacity=0.22,
            )
        elif kind == "monitor":
            self.body = RoundedRectangle(
                corner_radius=0.14, width=w, height=h * 0.85,
                stroke_color=lt(color, 0.3), stroke_width=4,
                fill_color=color, fill_opacity=0.22,
            )
            neck = Rectangle(width=0.26, height=0.16, stroke_width=0,
                             fill_color=lt(color, 0.3), fill_opacity=1).next_to(self.body, DOWN, buff=0)
            base = RoundedRectangle(corner_radius=0.05, width=0.95, height=0.09, stroke_width=0,
                                    fill_color=lt(color, 0.3), fill_opacity=1).next_to(neck, DOWN, buff=0)
            self.stand.add(neck, base)
        else:
            raise ValueError(f"Unknown WorldNode kind: {kind}")

        self.label = Text(label, font_size=25, weight=BOLD, color=lt(color, 0.48))
        top_offset = 0.46 if kind == "cloud" else 0.34
        self.label.move_to(self.body.get_top() + DOWN * top_offset)

        self.icon = icon.copy().scale(0.72)
        self.icon.move_to(self.body.get_center() + DOWN * 0.24)

        self.add(self.body, self.stand, self.label, self.icon)

    def center_body_on(self, point):
        self.shift(np.array(point) - self.body.get_center())
        return self

    def make_unfolded_badge(self, text="Unfolded"):
        badge_txt = Text(text, font_size=18, weight=BOLD, color=C_BG)
        pill = RoundedRectangle(
            corner_radius=0.16,
            width=badge_txt.width + 0.34,
            height=badge_txt.height + 0.16,
            stroke_color=WHITE,
            stroke_width=2,
            fill_color=C_WEIGHT,
            fill_opacity=1.0,
        )
        badge_txt.move_to(pill.get_center())
        badge = VGroup(pill, badge_txt)
        badge.move_to(self.body.get_top() + UP * 0.04)
        return badge


class TheoryChain(VGroup):
    """Modular sub-pipeline: Lagrangian -> Feynman diagrams -> Distributions."""
    def __init__(self, direction=RIGHT):
        super().__init__()
        self.s_lag = self._make_slot(self._lagrangian_icon(), "Lagrangian")
        self.s_fey = self._make_slot(self._feynman_icon(), "Feynman\ndiagrams")
        self.s_dis = self._make_slot(self._dist_icon(), "Distributions")

        self.slots = VGroup(self.s_lag, self.s_fey, self.s_dis).arrange(direction, buff=0.75, aligned_edge=UP)
        self.c1 = h_connect(self.s_lag[0], self.s_fey[0], color=lt(C_GRAY, 0.5), buff=0.08)
        self.c2 = h_connect(self.s_fey[0], self.s_dis[0], color=lt(C_GRAY, 0.5), buff=0.08)
        self.add(self.slots, self.c1, self.c2)
        self.center()

    @staticmethod
    def _make_slot(inner, label):
        rect = RoundedRectangle(
            corner_radius=0.14, width=1.45, height=1.2,
            stroke_color=lt(C_GRAY, 0.25), stroke_width=2.5,
            fill_color=C_GRAY, fill_opacity=0.25,
        )
        inner.move_to(rect.get_center())
        lab = Text(label, font_size=16, color=WHITE, line_spacing=0.85).next_to(rect, DOWN, buff=0.1)
        return VGroup(rect, inner, lab)

    @staticmethod
    def _lagrangian_icon():
        try:
            return MathTex(r"\mathcal{L}", font_size=56, color=WHITE)
        except Exception:
            return Text("L", font_size=42, color=WHITE)

    @staticmethod
    def _feynman_icon():
        v_l, v_r = np.array([-0.26, 0, 0]), np.array([0.26, 0, 0])
        return VGroup(
            Line(np.array([-0.52, 0.35, 0]), v_l, color=lt(C_TRUTH), stroke_width=2.5),
            Line(np.array([-0.52, -0.35, 0]), v_l, color=lt(C_TRUTH), stroke_width=2.5),
            FunctionGraph(lambda t: 0.06 * np.sin(28 * t), x_range=[-0.26, 0.26], color=lt(C_WEIGHT), stroke_width=2.5),
            Line(v_r, np.array([0.52, 0.35, 0]), color=lt(C_TRUTH), stroke_width=2.5),
            Line(v_r, np.array([0.52, -0.35, 0]), color=lt(C_TRUTH), stroke_width=2.5),
        )

    @staticmethod
    def _dist_icon():
        heights = [0.15, 0.36, 0.56, 0.40, 0.18]
        return VGroup(*[
            Rectangle(width=0.13, height=h, stroke_width=1, stroke_color=WHITE, fill_color=lt(C_GEN), fill_opacity=0.9)
            for h in heights
        ]).arrange(RIGHT, buff=0.03, aligned_edge=DOWN)


class ScaleHierarchy(VGroup):
    """Atoms -> Nuclei -> Subatomic particles zoom diagram."""
    def __init__(self):
        super().__init__()
        orbit1 = Ellipse(width=1.9, height=0.65, color=lt(C_GEN), stroke_width=2).rotate(PI / 6)
        orbit2 = Ellipse(width=1.9, height=0.65, color=lt(C_GEN), stroke_width=2).rotate(-PI / 6)
        self.atom = VGroup(
            orbit1, orbit2,
            Dot(orbit1.point_from_proportion(0.15), radius=0.06, color=WHITE),
            Dot(orbit2.point_from_proportion(0.62), radius=0.06, color=WHITE),
            Dot(ORIGIN, radius=0.12, color=lt(C_DATA)),
        )

        offsets = [(0, 0), (0.2, 0.09), (-0.18, 0.14), (0.05, -0.2), (-0.14, -0.11), (0.22, -0.14)]
        self.nucleus = VGroup(*[
            Circle(radius=0.15, stroke_width=0, fill_opacity=1,
                   fill_color=lt(C_DATA) if i % 2 else lt(C_GEN)).move_to(np.array([dx, dy, 0]))
            for i, (dx, dy) in enumerate(offsets)
        ])

        pts = [np.array([0, 0.36, 0]), np.array([-0.32, -0.18, 0]), np.array([0.32, -0.18, 0])]
        self.particles = VGroup(
            Line(pts[0], pts[1], color=lt(C_GRAY, 0.4), stroke_width=2),
            Line(pts[1], pts[2], color=lt(C_GRAY, 0.4), stroke_width=2),
            Line(pts[2], pts[0], color=lt(C_GRAY, 0.4), stroke_width=2),
            Dot(pts[0], radius=0.12, color=lt(C_SIM)),
            Dot(pts[1], radius=0.12, color=lt(C_TRUTH)),
            Dot(pts[2], radius=0.12, color=lt(C_WEIGHT)),
        )

        self.stages = []
        for mob, label, x in [(self.atom, "Atoms", -4.1), (self.nucleus, "Nuclei", 0.0), (self.particles, "Subatomic particles", 4.1)]:
            mob.move_to(RIGHT * x)
            lab = Text(label, font_size=26, color=WHITE).next_to(mob, DOWN, buff=0.45)
            self.stages.append(VGroup(mob, lab))

        self.a1 = Arrow(np.array([-2.8, 0, 0]), np.array([-1.0, 0, 0]), buff=0, color=C_WEIGHT, stroke_width=4.5)
        self.a2 = Arrow(np.array([1.0, 0, 0]), np.array([2.8, 0, 0]), buff=0, color=C_WEIGHT, stroke_width=4.5)
        self.z1 = Text("zoom in", font_size=18, color=C_WEIGHT).next_to(self.a1, UP, buff=0.1)
        self.z2 = Text("zoom in", font_size=18, color=C_WEIGHT).next_to(self.a2, UP, buff=0.1)

        self.add(*self.stages, self.a1, self.a2, self.z1, self.z2)


# ── Histogram Component for Math Slides ────────────────────────────────────────
class LabeledHistogram(VGroup):
    """
    Histogram with centered symbolic bin labels ('...', 'j-2', 'j-1', 'j', 'j+1', 'j+2', '...')
    and an optional bin-value label (e.g. '\\mu_j') placed directly above the center bin.
    """
    def __init__(
        self,
        heights,
        index_char="j",
        color=C_TRUTH,
        title=None,
        x_label="x",
        center_bin_label=None,
        max_h=1.35,
        bar_w=0.40,
        n_side=2,
        ellipsis_color=C_GRAY,
        label_angle=35 * DEGREES,
    ):
        super().__init__()
        n_inner = 2 * n_side + 1
        assert len(heights) == n_inner + 2

        offsets = ["" if k == 0 else f"{k:+d}" for k in range(-n_side, n_side + 1)]
        labels = ["..."] + [f"{index_char}{off}" for off in offsets] + ["..."]

        total_w = len(heights) * bar_w
        self.baseline = Line(
            LEFT * (total_w / 2 + 0.14),
            RIGHT * (total_w / 2 + 0.14),
            color=lt(C_GRAY, 0.45),
            stroke_width=2.5,
        ).set_z_index(2)

        self.bars = VGroup()
        self.bin_labels = VGroup()
        self.bar_by_name = {}

        mc = max(heights) if max(heights) > 0 else 1.0
        for idx, (val, lab_str) in enumerate(zip(heights, labels)):
            is_dots = lab_str == "..."
            bar_color = lt(ellipsis_color, 0.15) if is_dots else lt(color, 0.25)
            h = max((val / mc) * max_h, 0.04)
            x = (idx - (len(heights) - 1) / 2) * bar_w

            rect = Rectangle(
                width=bar_w,
                height=h,
                fill_color=bar_color,
                fill_opacity=0.45 if is_dots else 0.82,
                stroke_color=lt(C_GRAY, 0.4) if is_dots else WHITE,
                stroke_width=1.4,
            )
            rect.move_to(np.array([x, h / 2, 0.0]))
            # Keep active colored bars above the gray '...' bars so white borders never get overlapped
            rect.set_z_index(-1 if is_dots else 1)

            self.bars.add(rect)
            self.bar_by_name[lab_str] = rect

            if is_dots:
                lbl = Text("...", font_size=16, color=lt(C_GRAY, 0.5))
                lbl.move_to(rect.get_bottom() + DOWN * 0.20)
            else:
                lbl = MathTex(lab_str, font_size=19, color=WHITE)
                lbl.rotate(label_angle)
                lbl.move_to(rect.get_bottom() + DOWN * 0.25)

            self.bin_labels.add(lbl)

        self.add(self.bars, self.baseline, self.bin_labels)

        if title:
            self.title_mob = Text(title, font_size=24, weight=BOLD, color=lt(color, 0.48))
            self.title_mob.next_to(self.bars, UP, buff=0.22)
            self.add(self.title_mob)

        if x_label:
            self.x_mob = MathTex(x_label, font_size=22, color=lt(C_GRAY, 0.6))
            self.x_mob.next_to(self.baseline, RIGHT, buff=0.10)
            self.add(self.x_mob)

        self.center_bin_mob = None
        if center_bin_label:
            center_bar = self.bar_by_name[index_char]
            self.center_bin_mob = MathTex(center_bin_label, font_size=24, color=WHITE)
            self.center_bin_mob.next_to(center_bar, UP, buff=0.10)
            self.add(self.center_bin_mob)

    def get_bar(self, name):
        return self.bar_by_name[name]

def make_demo_heights(n_side=2):
    x = np.linspace(0, 1, 2 * n_side + 1)
    h_truth = (
        0.60 * np.exp(-((x - 0.25) ** 2) / 0.02)
        + 0.90 * np.exp(-((x - 0.65) ** 2) / 0.015)
        + 0.30 * np.exp(-((x - 0.85) ** 2) / 0.01)
    )
    h_meas = (
        0.85 * np.exp(-((x - 0.20) ** 2) / 0.025)
        + 0.50 * np.exp(-((x - 0.55) ** 2) / 0.02)
        + 0.75 * np.exp(-((x - 0.80) ** 2) / 0.012)
    )
    norm = lambda h: 0.15 + 0.85 * (h - h.min()) / (h.max() - h.min())
    return [0.15, *norm(h_truth), 0.10], [0.12, *norm(h_meas), 0.08]


def build_box_story_end_state():
    """Reconstruct the exact final state of BoxStory so subsequent slides transition seamlessly."""
    X_PART, X_MID, X_DET = -4.25, 0.0, 4.25
    Y_NAT, Y_SYN = 1.45, -1.35

    nat_band = Rectangle(width=14.2, height=2.4, stroke_width=0, fill_color=C_GRAY, fill_opacity=0.10).move_to(UP * Y_NAT)
    syn_band = Rectangle(width=14.2, height=2.4, stroke_width=0, fill_color=C_GEN, fill_opacity=0.09).move_to(UP * Y_SYN)

    head_det = Text("Detector-level", font_size=26, weight=BOLD, color=lt(C_GRAY, 0.65)).move_to(np.array([X_DET, 3.15, 0]))
    head_part = Text("Particle-level", font_size=26, weight=BOLD, color=lt(C_GRAY, 0.65)).move_to(np.array([X_PART, 3.15, 0]))

    row_nat = Text("Natural", font_size=22, weight=BOLD, color=lt(C_GRAY, 0.55)).rotate(PI / 2).move_to(np.array([-6.65, Y_NAT, 0]))
    row_syn = Text("Synthetic", font_size=22, weight=BOLD, color=lt(C_GRAY, 0.55)).rotate(PI / 2).move_to(np.array([-6.65, Y_SYN, 0]))

    truth = WorldNode("Truth", C_TRUTH, ParticleFanIcon(lt(C_TRUTH), with_beams=True), kind="cloud", w=2.9, h=1.8).center_body_on([X_PART, Y_NAT, 0])
    unfolded_badge = truth.make_unfolded_badge("Unfolded")
    truth.add(unfolded_badge)

    data = WorldNode("Data", C_DATA, DetectorDataIcon(lt(C_DATA, 0.2)), kind="blob", w=2.9, h=1.8).center_body_on([X_DET, Y_NAT, 0])
    gen  = WorldNode("Generation", C_GEN, ParticleFanIcon(lt(C_GEN)), kind="monitor", w=2.9, h=1.8).center_body_on([X_PART, Y_SYN, 0])
    sim  = WorldNode("Simulation", C_SIM, DetectorSimIcon(lt(C_SIM)), kind="monitor", w=2.9, h=1.8).center_body_on([X_DET, Y_SYN, 0])

    det  = ProcessBox("Detector", C_GRAY, subtitle="resolution · acceptance").move_to([X_MID, Y_NAT, 0])
    dsim = ProcessBox("Detector\nsimulation", C_GRAY, subtitle="Geant4", fs=19).move_to([X_MID, Y_SYN, 0])

    a_truth_det = h_connect(truth.body, det.body, y=Y_NAT)
    a_det_data  = h_connect(det.body, data.body, y=Y_NAT)
    a_gen_dsim  = h_connect(gen.body, dsim.body, y=Y_SYN)
    a_dsim_sim  = h_connect(dsim.body, sim.body, y=Y_SYN)

    cmp_arrow = v_connect(data.body, sim.body, color=C_WEIGHT, buff=0.1, double=True)
    cmp_lbl = Text("compare", font_size=20, weight=BOLD, color=C_WEIGHT).next_to(cmp_arrow, RIGHT, buff=0.14)

    unf_start = data.body.get_bottom() + LEFT * 0.65 + DOWN * 0.08
    unf_end   = truth.body.get_bottom() + RIGHT * 0.4 + DOWN * 0.1
    unf_arrow = CurvedArrow(unf_start, unf_end, angle=-0.7, color=C_WEIGHT, stroke_width=5)
    unf_lbl = Text("unfolding", font_size=24, weight=BOLD, color=C_WEIGHT).next_to(unf_arrow, ORIGIN, buff=0.06)

    return {
        "nat_band": nat_band, "syn_band": syn_band,
        "head_det": head_det, "head_part": head_part,
        "row_nat": row_nat, "row_syn": row_syn,
        "truth": truth, "unfolded_badge": unfolded_badge,
        "data": data, "gen": gen, "sim": sim,
        "det": det, "dsim": dsim,
        "a_truth_det": a_truth_det, "a_det_data": a_det_data,
        "a_gen_dsim": a_gen_dsim, "a_dsim_sim": a_dsim_sim,
        "cmp_arrow": cmp_arrow, "cmp_lbl": cmp_lbl,
        "unf_arrow": unf_arrow, "unf_lbl": unf_lbl,
    }


# ── Base Slide ─────────────────────────────────────────────────────────────────
class BaseSlide(Slide):
    skip_reversing = True
    _cap = None
    _plays = 0

    def setup(self):
        self.camera.background_color = C_BG

    def play(self, *args, **kwargs):
        self._plays += 1
        super().play(*args, **kwargs)

    def next_slide(self, *args, **kwargs):
        if self._plays == 0:
            self.wait(0.1)
        self._plays = 0
        super().next_slide(*args, **kwargs)

    def cap(self, text, fs=24, y=-3.42):
        """
        Clean sequential subtitle transition: old caption exits completely
        before the new caption enters, preventing overlapping text mud.
        """
        txt = Text(text, font_size=fs, color=WHITE, line_spacing=0.92)
        if txt.width > 12.2:
            txt.set_width(12.2)

        pill = SurroundingRectangle(
            txt,
            corner_radius=0.14,
            buff=0.16,
            stroke_color=lt(C_GRAY, 0.25),
            stroke_width=1.5,
            fill_color=interpolate_color(C_BG, BLACK, 0.35),
            fill_opacity=0.88,
        )
        new_cap = VGroup(pill, txt).move_to(UP * y).set_z_index(10)

        if self._cap is None:
            anim = FadeIn(new_cap, shift=UP * 0.12, run_time=0.35)
        else:
            anim = Succession(
                FadeOut(self._cap, shift=DOWN * 0.08, run_time=0.18),
                FadeIn(new_cap, shift=UP * 0.12, run_time=0.25),
            )
        self._cap = new_cap
        return [anim]


# ── 1. Title ───────────────────────────────────────────────────────────────────
class TitleSlide(BaseSlide):
    def construct(self):
        left = Dot(LEFT * 7, radius=0.12, color=lt(C_GEN))
        right = Dot(RIGHT * 7, radius=0.12, color=lt(C_SIM))
        trail_l = TracedPath(left.get_center, stroke_color=lt(C_GEN), stroke_width=5, dissipating_time=0.6)
        trail_r = TracedPath(right.get_center, stroke_color=lt(C_SIM), stroke_width=5, dissipating_time=0.6)
        self.add(trail_l, trail_r, left, right)
        self.play(left.animate.move_to(ORIGIN), right.animate.move_to(ORIGIN), run_time=1.4, rate_func=rush_into)
        self.remove(left, right)

        rng = np.random.default_rng(3)
        n = 16
        angles = np.linspace(0, TAU, n, endpoint=False) + rng.uniform(-0.15, 0.15, n)
        lengths = rng.uniform(2.4, 3.8, n)
        tracks = VGroup(*[Line(ORIGIN, l * unit(a), color=lt(C_TRUTH), stroke_width=3) for a, l in zip(angles, lengths)])
        tips = VGroup(*[Dot(l * unit(a), radius=0.06, color=lt(C_WEIGHT)) for a, l in zip(angles, lengths)])
        self.play(
            Flash(ORIGIN, color=C_WEIGHT, flash_radius=1.0, line_length=0.5, num_lines=16, run_time=0.8),
            LaggedStart(*[Create(t) for t in tracks], lag_ratio=0.04, run_time=1.2),
        )
        self.play(FadeIn(tips, lag_ratio=0.05), run_time=0.5)

        title = Text("Seeing Beyond the Detector", font_size=62, weight=BOLD, color=WHITE)
        title.set_color_by_gradient(lt(C_GEN), WHITE, lt(C_TRUTH))
        title.move_to(UP * 0.35).set_z_index(5)
        bar = Line(LEFT, RIGHT, color=C_WEIGHT, stroke_width=6).set_width(3).next_to(title, DOWN, buff=0.15).set_z_index(5)
        sub = Text("An introduction to unfolding", font_size=28, color=lt(C_GRAY, 0.6)).next_to(bar, DOWN, buff=0.25).set_z_index(5)
        backdrop = BackgroundRectangle(VGroup(title, bar, sub), color=C_BG, fill_opacity=0.82, buff=0.4).set_z_index(4)
        self.play(FadeIn(backdrop), Write(title), run_time=1.2)
        self.play(GrowFromCenter(bar), FadeIn(sub, shift=UP * 0.2))
        self.wait(0.1)


# ── 2. The Big Question ────────────────────────────────────────────────────────
class BigQuestion(BaseSlide):
    def construct(self):
        q = Text("How do we learn about the\nfundamental processes of our universe?",
                 font_size=44, weight=BOLD, color=WHITE, line_spacing=0.95)
        self.play(Write(q), run_time=1.8)
        self.next_slide()

        hierarchy = ScaleHierarchy().move_to(UP * 0.2)
        self.play(
            q.animate.scale(0.6).to_edge(UP, buff=0.45),
            *self.cap("To find out, we have to look at the smallest scales:\n"
                      "at subatomic particles and their interactions."),
        )
        self.play(FadeIn(hierarchy.stages[0], scale=0.85))
        self.play(GrowArrow(hierarchy.a1), FadeIn(hierarchy.z1))
        self.play(FadeIn(hierarchy.stages[1], scale=0.85))
        self.play(GrowArrow(hierarchy.a2), FadeIn(hierarchy.z2))
        self.play(FadeIn(hierarchy.stages[2], scale=0.85))
        self.next_slide()

        self.play(
            *self.cap("But we cannot observe and classify these interactions directly,\n"
                      "so we have to infer what happened some other way."),
            pulse(hierarchy.particles, color=C_WEIGHT, scale_factor=1.3),
        )
        self.wait(0.1)


# ── 3. Smashing Particles at CERN ──────────────────────────────────────────────
class AtCERN(BaseSlide):
    def construct(self):
        center = UP * 0.35
        radius = 2.1
        ring = VGroup(
            Circle(radius=radius + 0.14, color=lt(C_GRAY, 0.25), stroke_width=3).move_to(center),
            Circle(radius=radius - 0.14, color=lt(C_GRAY, 0.25), stroke_width=3).move_to(center),
        )
        lhc = Text("LHC", font_size=56, weight=BOLD, color=WHITE).move_to(center + UP * 0.22)
        cern = Text("CERN", font_size=28, color=lt(C_GRAY, 0.6)).next_to(lhc, DOWN, buff=0.12)

        self.play(Create(ring), run_time=1.1)
        self.play(
            FadeIn(lhc, shift=DOWN * 0.2), FadeIn(cern),
            *self.cap("To study subatomic particles, we use accelerators\nlike the LHC at CERN."),
        )
        self.next_slide()

        arc_a = Arc(radius=radius, start_angle=PI, angle=-PI, arc_center=center)
        arc_b = Arc(radius=radius, start_angle=-PI, angle=PI, arc_center=center)
        da = Dot(arc_a.get_start(), radius=0.1, color=lt(C_GEN))
        db = Dot(arc_b.get_start(), radius=0.1, color=lt(C_SIM))
        ta = TracedPath(da.get_center, stroke_color=lt(C_GEN), stroke_width=5, dissipating_time=0.7)
        tb = TracedPath(db.get_center, stroke_color=lt(C_SIM), stroke_width=5, dissipating_time=0.7)
        self.add(ta, tb, da, db)
        self.play(
            MoveAlongPath(da, arc_a), MoveAlongPath(db, arc_b),
            *self.cap("We smash particles into each other at very high energies."),
            run_time=2.4, rate_func=rush_into,
        )
        self.remove(da, db)

        collision_pt = center + radius * RIGHT
        rng = np.random.default_rng(11)
        n = 14
        angles = np.linspace(0, TAU, n, endpoint=False) + rng.uniform(-0.15, 0.15, n)
        lengths = rng.uniform(0.85, 1.45, n)
        tracks = VGroup(*[Line(collision_pt, collision_pt + l * unit(a), color=lt(C_TRUTH), stroke_width=3) for a, l in zip(angles, lengths)])
        tips = VGroup(*[Dot(collision_pt + l * unit(a), radius=0.05, color=lt(C_WEIGHT)) for a, l in zip(angles, lengths)])
        self.play(
            Flash(collision_pt, color=C_WEIGHT, flash_radius=0.7, num_lines=14, run_time=0.8),
            LaggedStart(*[Create(t) for t in tracks], lag_ratio=0.04, run_time=1.0),
        )
        self.play(FadeIn(tips, lag_ratio=0.05), run_time=0.4)
        self.next_slide()

        self.play(
            *self.cap("The intermediate interactions inside these collisions give us\n"
                      "insightful details about our universe."),
            pulse(VGroup(tracks, tips), color=C_WEIGHT, scale_factor=1.1),
        )
        self.next_slide()

        q = Text("?", font_size=68, weight=BOLD, color=C_WEIGHT).move_to(collision_pt)
        self.play(
            FadeOut(tracks), FadeOut(tips), FadeIn(q, scale=0.5),
            *self.cap("But these interactions are never visible to us directly.\n"
                      "We can only look at the products they leave behind."),
        )
        self.wait(0.1)


# ── 4. Truth, Data, Theory, Generation, Simulation ─────────────────────────────
class BoxStory(BaseSlide):
    def construct(self):
        X_PART, X_MID, X_DET = -4.25, 0.0, 4.25
        Y_NAT, Y_SYN = 1.45, -1.35

        # 1. Background Scaffolding
        nat_band = Rectangle(width=14.2, height=2.4, stroke_width=0, fill_color=C_GRAY, fill_opacity=0.10).move_to(UP * Y_NAT)
        syn_band = Rectangle(width=14.2, height=2.4, stroke_width=0, fill_color=C_GEN, fill_opacity=0.09).move_to(UP * Y_SYN)

        head_det = Text("Detector-level", font_size=26, weight=BOLD, color=lt(C_GRAY, 0.65)).move_to(np.array([X_DET, 3.15, 0]))
        head_part = Text("Particle-level", font_size=26, weight=BOLD, color=lt(C_GRAY, 0.65)).move_to(np.array([X_PART, 3.15, 0]))

        row_nat = Text("Natural", font_size=22, weight=BOLD, color=lt(C_GRAY, 0.55)).rotate(PI / 2).move_to(np.array([-6.65, Y_NAT, 0]))
        row_syn = Text("Synthetic", font_size=22, weight=BOLD, color=lt(C_GRAY, 0.55)).rotate(PI / 2).move_to(np.array([-6.65, Y_SYN, 0]))
        scaffolding = VGroup(nat_band, syn_band, head_det, head_part, row_nat, row_syn)

        # 2. Modular World Nodes
        truth = WorldNode("Truth", C_TRUTH, ParticleFanIcon(lt(C_TRUTH), with_beams=True), kind="cloud", w=2.9, h=1.8).center_body_on([X_PART, Y_NAT, 0])
        data  = WorldNode("Data", C_DATA, DetectorDataIcon(lt(C_DATA, 0.2)), kind="blob", w=2.9, h=1.8).center_body_on([X_DET, Y_NAT, 0])
        gen   = WorldNode("Generation", C_GEN, ParticleFanIcon(lt(C_GEN)), kind="monitor", w=2.9, h=1.8).center_body_on([X_PART, Y_SYN, 0])
        sim   = WorldNode("Simulation", C_SIM, DetectorSimIcon(lt(C_SIM)), kind="monitor", w=2.9, h=1.8).center_body_on([X_DET, Y_SYN, 0])

        # 3. Intermediate Processing Nodes
        det  = ProcessBox("Detector", C_GRAY, subtitle="resolution · acceptance").move_to([X_MID, Y_NAT, 0])
        dsim = ProcessBox("Detector\nsimulation", C_GRAY, subtitle="Geant4", fs=19).move_to([X_MID, Y_SYN, 0])

        # 4. Strictly Horizontal Arrows
        a_truth_det = h_connect(truth.body, det.body, y=Y_NAT)
        a_det_data  = h_connect(det.body, data.body, y=Y_NAT)
        a_gen_dsim  = h_connect(gen.body, dsim.body, y=Y_SYN)
        a_dsim_sim  = h_connect(dsim.body, sim.body, y=Y_SYN)

        # 5. Modular Theory Chain
        chain = TheoryChain(direction=LEFT)
        chain.shift(np.array([1.95, Y_SYN - chain.s_dis[0].get_center()[1], 0.0]))
        mc_arrow = h_connect(chain.s_dis[0], gen.body, color=C_WEIGHT, y=Y_SYN)
        mc_lbl = Text("Monte Carlo", font_size=18, color=C_WEIGHT).next_to(mc_arrow, UP, buff=0.1)

        # ── Beat 0: Scaffolding + Truth ────────────────────────────────────────
        self.play(FadeIn(scaffolding))
        self.play(
            FadeIn(truth, scale=0.9),
            *self.cap("Somewhere in each collision, something happens that we would love to know\n"
                      "exactly: the particles it produced. We call this the truth."),
        )
        self.next_slide()

        # ── Beat 1: Detector ───────────────────────────────────────────────────
        self.play(
            GrowArrow(a_truth_det), FadeIn(det),
            *self.cap("But we can never see it perfectly. Our detectors, essentially massive cameras,\n"
                      "are limited by resolution and geometric acceptance."),
        )
        self.next_slide()

        # ── Beat 2: Data ───────────────────────────────────────────────────────
        self.play(
            GrowArrow(a_det_data), FadeIn(data, shift=RIGHT * 0.25),
            *self.cap("Our measurements get smeared, or lose information altogether.\n"
                      "This imperfect detector output we call data."),
        )
        self.next_slide()

        # ── Beat 3: Theory Chain ───────────────────────────────────────────────
        self.play(
            FadeIn(chain.s_lag, shift=UP * 0.2),
            *self.cap("To infer what the truth may be, we build theories: a Lagrangian gives\n"
                      "Feynman diagrams, which give the distributions we expect."),
        )
        self.play(GrowArrow(chain.c1), FadeIn(chain.s_fey, shift=UP * 0.2))
        self.play(GrowArrow(chain.c2), FadeIn(chain.s_dis, shift=UP * 0.2))
        self.next_slide()

        # ── Beat 4: Generation ─────────────────────────────────────────────────
        self.play(
            GrowArrow(mc_arrow), FadeIn(mc_lbl),
            *self.cap("Monte Carlo event generators (Pythia, Herwig, Sherpa) sample events\n"
                      "from this theory. This synthetic truth we call the generation."),
        )
        self.play(FadeIn(gen, shift=LEFT * 0.25))
        self.play(FadeOut(VGroup(chain, mc_arrow, mc_lbl)))
        self.next_slide()

        # ── Beat 5: Detector Simulation -> Simulation ──────────────────────────
        self.play(
            GrowArrow(a_gen_dsim), FadeIn(dsim),
            *self.cap("The generation has no detector effects, so we cannot compare it to data yet.\n"
                      "A detector simulation (Geant4) smears it like a real detector."),
        )
        self.play(GrowArrow(a_dsim_sim), FadeIn(sim, shift=RIGHT * 0.25))
        self.next_slide()

        # ── Beat 6: Quantitative Comparison ────────────────────────────────────
        cmp_arrow = v_connect(data.body, sim.body, color=C_WEIGHT, buff=0.1, double=True)
        cmp_lbl = Text("compare", font_size=20, weight=BOLD, color=C_WEIGHT).next_to(cmp_arrow, RIGHT, buff=0.14)
        self.play(
            GrowArrow(cmp_arrow), FadeIn(cmp_lbl),
            *self.cap("The smeared generation is the simulation. Now theory and measurement\n"
                      "can be compared quantitatively at detector level."),
        )
        self.next_slide()

        # ── Beat 7: Motivation Pulse on Truth ──────────────────────────────────
        self.play(
            pulse(truth, color=C_WEIGHT, scale_factor=1.06),
            *self.cap("Now suppose we want to preserve results for future reuse, compare with other detectors,\n"
                      "or let theorists test new models directly against our observations."),
        )
        self.next_slide()

        # ── Beat 8: Unfolding ──────────────────────────────────────────────────
        unf_start = data.body.get_bottom() + LEFT * 0.65 + DOWN * 0.08
        unf_end   = truth.body.get_bottom() + RIGHT * 0.4 + DOWN * 0.1
        unf_arrow = CurvedArrow(unf_start, unf_end, angle=-0.7, color=C_WEIGHT, stroke_width=5)
        unf_lbl = Text("unfolding", font_size=24, weight=BOLD, color=C_WEIGHT).next_to(unf_arrow, ORIGIN, buff=0.06)

        unfolded_badge = truth.make_unfolded_badge("Unfolded")

        self.play(
            Create(unf_arrow), FadeIn(unf_lbl),
            *self.cap("In all these cases we need the underlying truth. The statistical method of\n"
                      "unfolding corrects the data for detector effects, giving the unfolded truth."),
        )
        self.play(FadeIn(unfolded_badge, scale=0.7, shift=DOWN * 0.1))
        truth.add(unfolded_badge)
        self.wait(0.1)


# ── 5. Math Setup: Truth Histogram -> Detector -> Smeared Data Histogram & R ────
class MathSetup(BaseSlide):
    def construct(self):
        s = build_box_story_end_state()

        all_mobs = VGroup(
            s["nat_band"], s["syn_band"],
            s["head_det"], s["head_part"],
            s["row_nat"], s["row_syn"],
            s["truth"], s["data"], s["gen"], s["sim"],
            s["det"], s["dsim"],
            s["a_truth_det"], s["a_det_data"],
            s["a_gen_dsim"], s["a_dsim_sim"],
            s["cmp_arrow"], s["cmp_lbl"],
            s["unf_arrow"], s["unf_lbl"],
        )
        self.add(all_mobs)
        self.wait(0.1)

        # ── Beat 1: Zoom into Natural & tighten column spacing ────────────────
        to_fade_out = VGroup(
            s["syn_band"], s["row_syn"],
            s["gen"], s["sim"], s["dsim"],
            s["a_gen_dsim"], s["a_dsim_sim"],
            s["cmp_arrow"], s["cmp_lbl"],
            s["unfolded_badge"], s["unf_arrow"], s["unf_lbl"],
            s["det"].sub,
        )
        s["truth"].remove(s["unfolded_badge"])
        s["det"].remove(s["det"].sub)

        X_LEFT, X_MID, X_RIGHT = -3.45, 0.20, 3.85
        Y_BAND = 1.35
        Y_HEAD = 3.05

        s["nat_band"].generate_target()
        s["nat_band"].target.set_width(13.2).move_to(np.array([X_MID, Y_BAND, 0]))

        s["row_nat"].generate_target()
        s["row_nat"].target.move_to(np.array([-6.05, Y_BAND, 0]))

        s["truth"].generate_target()
        s["truth"].target.center_body_on([X_LEFT, Y_BAND, 0])

        s["det"].generate_target()
        s["det"].target.move_to([X_MID, Y_BAND, 0])

        s["data"].generate_target()
        s["data"].target.center_body_on([X_RIGHT, Y_BAND, 0])

        s["head_part"].generate_target()
        s["head_part"].target.move_to([X_LEFT, Y_HEAD, 0])

        s["head_det"].generate_target()
        s["head_det"].target.move_to([X_RIGHT, Y_HEAD, 0])

        new_a1 = h_connect(s["truth"].target.body, s["det"].target.body, y=Y_BAND)
        new_a2 = h_connect(s["det"].target.body, s["data"].target.body, y=Y_BAND)

        self.play(
            FadeOut(to_fade_out, run_time=0.65),
            MoveToTarget(s["nat_band"]),
            MoveToTarget(s["row_nat"]),
            MoveToTarget(s["truth"]),
            MoveToTarget(s["det"]),
            MoveToTarget(s["data"]),
            MoveToTarget(s["head_part"]),
            MoveToTarget(s["head_det"]),
            Transform(s["a_truth_det"], new_a1),
            Transform(s["a_det_data"], new_a2),
            *self.cap("Let's zoom in on the natural world and look at the simple math\n"
                      "of what the detector does to a distribution."),
            run_time=1.1,
        )
        self.next_slide()

        # ── Beat 2: Replace Truth cloud with the Truth histogram (index j) ─────
        h_truth, h_meas = make_demo_heights(n_side=2)
        truth_hist = LabeledHistogram(
            h_truth,
            index_char="j",
            color=C_TRUTH,
            title=None,
            x_label="x",
            center_bin_label=r"\mu_j",
            max_h=1.35,
            bar_w=0.40,
            n_side=2,
        )
        # Center by `.bars` (ignoring the protruding `x` label) so left/right gaps match
        truth_hist.shift(
            np.array([X_LEFT, Y_BAND - 0.04, 0.0]) - truth_hist.bars.get_center()
        )

        truth_header = Text("Truth", font_size=26, weight=BOLD, color=lt(C_TRUTH, 0.48))
        truth_header.move_to([X_LEFT, Y_HEAD, 0])

        new_a_truth_det = h_connect(truth_hist.baseline, s["det"].body, y=Y_BAND)

        self.play(
            FadeOut(s["truth"], scale=0.85),
            ReplacementTransform(s["head_part"], truth_header),
            FadeIn(truth_hist, scale=0.9),
            Transform(s["a_truth_det"], new_a_truth_det),
            *self.cap("Consider a histogram of some observable x with M bins.\n"
                      "This is our truth histogram, indexed by j."),
        )
        self.next_slide()

        # ── Beat 3: Put the bin entries into a vector \mu ──────────────────────
        Y_VEC = -1.25
        mu_vec = MathTex(
            r"\boldsymbol{\mu} = \begin{pmatrix} \mu_1 \\ \vdots \\ \mu_j \\ \vdots \\ \mu_M \end{pmatrix} \in \mathbb{R}^M",
            font_size=28,
            color=WHITE,
        )
        mu_vec.move_to(np.array([X_LEFT - 0.25, Y_VEC, 0.0]))

        bar_j = truth_hist.get_bar("j")
        bar_j.set_z_index(5)
        self.play(
            Indicate(bar_j, color=C_WEIGHT, scale_factor=1.14),
            Indicate(truth_hist.center_bin_mob, color=C_WEIGHT, scale_factor=1.18),
            FadeIn(mu_vec, shift=DOWN * 0.2),
            *self.cap("The expected number of events in each bin forms a vector μ,\n"
                      "which is what we ultimately want to estimate."),
        )
        self.next_slide()

        # ── Beat 4: Copy Truth histogram -> shrink into Detector -> emerge as smeared Data
        data_hist = LabeledHistogram(
            h_meas,
            index_char="i",
            color=C_DATA,
            title=None,
            x_label="x",
            center_bin_label=r"\nu_i",
            max_h=1.35,
            bar_w=0.40,
            n_side=2,
        )
        data_hist.shift(
            np.array([X_RIGHT, Y_BAND - 0.04, 0.0]) - data_hist.bars.get_center()
        )

        data_header = Text("Data", font_size=26, weight=BOLD, color=lt(C_DATA, 0.48))
        data_header.move_to([X_RIGHT, Y_HEAD, 0])

        new_a_det_data = h_connect(s["det"].body, data_hist.baseline, y=Y_BAND)

        traveling_bars = truth_hist.bars.copy().set_z_index(6)
        self.add(traveling_bars)

        self.play(
            traveling_bars.animate.scale(0.14).move_to(s["det"].get_center()).set_opacity(0.35),
            Indicate(s["det"].rect, color=C_WEIGHT, scale_factor=1.08),
            FadeOut(s["data"], scale=0.85),
            ReplacementTransform(s["head_det"], data_header),
            Transform(s["a_det_data"], new_a_det_data),
            *self.cap("Passing through the detector smears the observable across bins,\n"
                      "producing a distorted detector-level histogram indexed by i."),
            run_time=1.1,
        )

        self.play(
            ReplacementTransform(traveling_bars, data_hist.bars),
            FadeIn(data_hist.baseline),
            FadeIn(data_hist.bin_labels),
            FadeIn(data_hist.x_mob),
            FadeIn(data_hist.center_bin_mob),
            run_time=0.9,
        )
        self.next_slide()

        # ── Beat 5: Copy \mu across to \nu (expected data, same dimension M) ───
        nu_vec = MathTex(
            r"\boldsymbol{\nu} = \begin{pmatrix} \nu_1 \\ \vdots \\ \nu_i \\ \vdots \\ \nu_M \end{pmatrix} \in \mathbb{R}^M",
            font_size=28,
            color=WHITE,
        )
        nu_vec.move_to(np.array([X_RIGHT + 0.25, Y_VEC, 0.0]))

        mu_copy = mu_vec.copy()
        bar_i = data_hist.get_bar("i")
        bar_i.set_z_index(5)

        self.play(
            ReplacementTransform(mu_copy, nu_vec),
            Indicate(bar_i, color=C_WEIGHT, scale_factor=1.14),
            Indicate(data_hist.center_bin_mob, color=C_WEIGHT, scale_factor=1.18),
            *self.cap("Each detector bin i has an expected event count νᵢ, forming\n"
                      "the expected data vector ν (of the same dimension M)."),
            run_time=1.1,
        )
        self.next_slide()

        # ── Beat 6: Response Matrix R between \mu and \nu + Summation Formula ──
        r_box = RoundedRectangle(
            corner_radius=0.14,
            width=1.15,
            height=0.85,
            stroke_color=lt(C_WEIGHT, 0.35),
            stroke_width=3,
            fill_color=C_WEIGHT,
            fill_opacity=0.22,
        ).move_to(np.array([X_MID, Y_VEC, 0.0]))
        r_lbl = MathTex(r"R", font_size=36, color=WHITE).move_to(r_box.get_center())
        r_node = VGroup(r_box, r_lbl)

        a_mu_r = h_connect(mu_vec, r_box, color=C_WEIGHT, buff=0.14, y=Y_VEC)
        a_r_nu = h_connect(r_box, nu_vec, color=C_WEIGHT, buff=0.14, y=Y_VEC)

        eq_sum_tex = MathTex(
            r"\nu_i = \sum_{j=1}^{M} R_{ij}\,\mu_j",
            font_size=28,
            color=WHITE,
        )
        eq_sum_bg = SurroundingRectangle(
            eq_sum_tex,
            corner_radius=0.10,
            buff=0.10,
            stroke_color=lt(C_GRAY, 0.25),
            stroke_width=1.2,
            fill_color=C_BG,
            fill_opacity=0.94,
        )
        eq_sum = VGroup(eq_sum_bg, eq_sum_tex).next_to(r_node, UP, buff=0.16).set_z_index(6)

        self.play(
            FadeIn(r_node, scale=0.85),
            GrowArrow(a_mu_r),
            GrowArrow(a_r_nu),
            FadeIn(eq_sum, shift=DOWN * 0.1),
            Indicate(bar_j, color=C_WEIGHT, scale_factor=1.10),
            Indicate(bar_i, color=C_WEIGHT, scale_factor=1.10),
            *self.cap("Events migrate between bins during measurement. Each expected bin νᵢ\n"
                      "is a weighted sum over all true bins μⱼ via the response matrix R."),
            run_time=1.2,
        )
        self.next_slide()

        # ── Beat 7: Compact Vector Representation \nu = R \mu ─────────────────
        eq_vec_tex = MathTex(
            r"\boldsymbol{\nu} = R\boldsymbol{\mu}",
            font_size=32,
            color=lt(C_WEIGHT, 0.35),
        )
        eq_vec_bg = SurroundingRectangle(
            eq_vec_tex,
            corner_radius=0.10,
            buff=0.10,
            stroke_color=lt(C_WEIGHT, 0.3),
            stroke_width=1.2,
            fill_color=C_BG,
            fill_opacity=0.94,
        )
        eq_vec = VGroup(eq_vec_bg, eq_vec_tex).move_to(eq_sum.get_center()).set_z_index(6)

        r_dim = MathTex(
            r"R \in \mathbb{R}^{M \times M}",
            font_size=24,
            color=lt(C_GRAY, 0.65),
        ).next_to(r_node, DOWN, buff=0.16)

        self.play(
            ReplacementTransform(eq_sum, eq_vec),
            FadeIn(r_dim, shift=UP * 0.1),
            *self.cap("Written compactly in matrix-vector form, the detector acts as a\n"
                      "linear operator R mapping truth μ to expected data ν."),
        )
        self.next_slide()

        # ── Beat 8: What R_{ij} Actually Is (Conditional Probability + Migration)
        src_pt = bar_j.get_center()
        dst_left = data_hist.get_bar("i-1").get_center() + UP * 0.42
        dst_mid = bar_i.get_center()
        dst_right = data_hist.get_bar("i+1").get_center() + DOWN * 0.34

        # Upper arc clears R_{ij}; lower arc stays below the middle arrowhead
        mig_left = CurvedArrow(
            src_pt,
            dst_left,
            angle=-0.46,
            color=lt(C_WEIGHT, 0.35),
            stroke_width=2.0,
            tip_length=0.14,
        ).set_stroke(opacity=0.72).set_z_index(7)

        mig_main = CurvedArrow(
            src_pt,
            dst_mid,
            angle=-0.16,
            color=C_WEIGHT,
            stroke_width=2.8,
            tip_length=0.17,
        ).set_z_index(8)

        mig_right = CurvedArrow(
            src_pt,
            dst_right,
            angle=0.26,
            color=lt(C_WEIGHT, 0.35),
            stroke_width=2.0,
            tip_length=0.14,
        ).set_stroke(opacity=0.72).set_z_index(7)

        mig_lbl = MathTex(r"R_{ij}", font_size=26, color=C_WEIGHT).next_to(mig_main, UP, buff=0.04).set_z_index(8)

        prob_tex = MathTex(
            r"R_{ij} = P(\text{measured in bin } i \mid \text{true in bin } j)",
            font_size=27,
            color=WHITE,
        )
        prob_card = SurroundingRectangle(
            prob_tex,
            corner_radius=0.14,
            buff=0.20,
            stroke_color=lt(C_WEIGHT, 0.35),
            stroke_width=2.2,
            fill_color=interpolate_color(C_BG, BLACK, 0.25),
            fill_opacity=0.95,
        )
        prob_group = VGroup(prob_card, prob_tex).move_to(np.array([X_MID, -2.35, 0.0])).set_z_index(8)

        self.play(
            FadeOut(VGroup(s["det"], s["a_truth_det"], s["a_det_data"]), run_time=0.45),
            FadeOut(r_dim, run_time=0.3),
            Create(mig_left),
            Create(mig_main),
            Create(mig_right),
            FadeIn(mig_lbl, shift=DOWN * 0.1),
            FadeIn(prob_group, shift=UP * 0.15),
            *self.cap("Each entry Rᵢⱼ is the conditional probability that an event truly\n"
                      "in bin j gets reconstructed in bin i of the detector histogram."),
            run_time=1.3,
        )
        self.wait(0.1)