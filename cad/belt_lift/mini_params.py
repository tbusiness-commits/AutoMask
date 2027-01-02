"""Small test version of the belt lift: every size that differs from params.py.

The corners (motor, belt, track section, carriage, pulleys, roller ends, corner and motor blocks, box joints, clicking lids)
are the full-size ones, built by parts.py from the numbers in params.py. Only the spans between them shrink, and what is
aluminum, steel or wood at full size is printed here (mini_parts.py). So never change a corner size in this file: change it in
params.py, and it reaches the full-size machine and this one.
"""
from dataclasses import dataclass
import math

from params import P


@dataclass
class Mini(P):
    # ---------------- screen ----------------
    frame_w: float = 640.0          # 16:9, 28.9 in. The height is about the least that leaves room for two motor blocks
    frame_h: float = 360.0          # one above the other on each side (330 mm)
    start_w: float = 640.0
    start_h: float = 360.0
    joints: str = "printed"         # the keys and the lids that click on are what needs testing most, and it takes the fewest screws
    frame_screws: bool = False      # the screen frame and the tube ring are one printed frame here

    rest_x: tuple = (-17.0, -8.0)   # the heads of the bar shoe screws pass beside it from 51 mm of travel, and reach -19

    # ---------------- track ----------------
    track_len: float = 168.0        # printed V-slot, or a piece cut from a spare 400 mm one
    v_open: float = 9.16            # width of the V at the face of a 2020 V-slot
    v_neck: float = 6.2             # and where it ends
    v_lip: float = 1.8              # face to the underside of the lips
    v_cavity: float = 11.0          # inside width
    v_straight: float = 3.44        # depth where the inside starts to taper, 45 deg
    v_core: float = 6.1             # depth of the slot
    v_bore: float = 4.2             # hole down the middle

    # ---------------- rollers: one of the full-size springs cut in two, one axle rod sawn in half ----------------
    spr_len: float = 390.0          # the full-size spring is 914.4 mm: two of these come out of one
    spr_rate: float = 1.3 * 4.448 / 25.4 * 36 * 25.4 / 390.0
    axle_len: float = 499.0         # M8 x 1 m, sawn in half
    turns_top: float = 1.0          # both rollers: what pulling the fabric up to the bar winds in by itself
    tube_wall_p: float = 1.5        # printed tube (the aluminum one is 1.59)
    tube_rib_t: float = 1.2         # its ribs take the real end plugs
    tube_rib_y: float = 8.0         # off the middle of each pair
    tube_rib_in: float = 2.0        # how far they stand in
    n_tube: int = 3                 # pieces in a tube
    coupler_len: float = 50.0       # joins two of them, glued
    coupler_fit: float = 0.2

    # ---------------- mask bar, all printed ----------------
    n_bar: int = 3                  # pieces in a bar, all the same
    bar_play: float = 1.0           # the bar is this much shorter than the place between its two shoes
    peg_len: float = 85.0           # glued in the sockets of two pieces
    petg_bar: float = 1200.0        # N/mm2, EST: PETG at 4 walls and 40% infill

    # ---------------- frame: screen frame and tube ring in one ----------------
    frame_end: float = 250.0        # the corner pieces of the top and bottom run this far; what is left is the middle piece
    pilot_d: float = 3.2            # for a #8 screw in PETG
    pilot_h: float = 11.0
    wire_d: float = 14.0            # cables from the side box to the space behind the screen

    # ---------------- hinge and stand ----------------
    knuckle_r: float = 5.0
    hinge_gap: float = 5.2
    leaf_t: float = 4.0
    pin_len: float = 30.0           # M4 x 30
    knuckle_w: float = 13.0         # each of the two knuckles on the pin
    ledger_x: float = 160.0         # the ledger starts and ends this far in from the image edges
    ledger_w: float = 50.0
    post_w: float = 25.0
    post_d: float = 40.0
    post_lap: float = 40.0          # the two halves of a post overlap this much
    table: float = 39.0             # table to the underside of the box
    foot_h: float = 25.0
    foot_w: float = 37.0
    foot_back: float = 112.0        # behind and in front of the screen face
    foot_front: float = 213.0       # far enough forward that it stands with the screen swung open to 90 deg
    prop_deg: float = 60.0          # the prop holds the screen open here

    # ================= derived =================
    @property
    def n_rail0(self):
        return 4

    @property
    def hinge_segs(self):
        return [1, 2]

    @property
    def n_side0(self):
        return 2                                            # both hold a motor block

    def corner_holes(self, x1):
        return (self.rib_inset + self.ring_w / 2, x1 - 30.0), None

    def motor_post(self, z1):
        return self.ring_in + 41.6                          # above the bar at full travel, below the motor block

    @property
    def bar_run(self):
        return self.bar_len - self.bar_play

    @property
    def bar_piece(self):
        return self.bar_run / self.n_bar

    @property
    def tube_piece(self):
        return self.tube_len / self.n_tube

    @property
    def bar_weight(self):
        """N: the printed bar at 40% infill (EST, 0.65 of solid) and what rides on its ends."""
        return self.bar_run * self.bar_d * self.bar_h * 0.65 * 1.27e-6 * 9.81 + self.bar_fittings

    @property
    def z_post_hole(self):
        """Screws from the posts into the ledger, either side of its middle."""
        return 12.0

    # the hinge is drawn at the bottom unit and turned to the top, like everything else there
    @property
    def post_x(self):
        """Middle of the posts, from the image edge."""
        return self.ledger_x + 16.0

    @property
    def z_ledger(self):
        return self.z_pivot + self.hinge_gap

    @property
    def z_table(self):
        return self.z_out - self.table

    @property
    def y_post(self):
        """Back and front face of the posts."""
        return self.y_real_wall - self.post_d, self.y_real_wall

    @property
    def post_len(self):
        """One half of a post."""
        return (self.z_ledger + self.ledger_w - (self.z_table + 5.0) + self.post_lap) / 2

    @property
    def z_lap(self):
        """Middle of the overlap."""
        return (self.z_ledger + self.ledger_w + self.z_table + 5.0) / 2


def bar_bend(p: Mini, q):
    """Bend at mid span (mm) for a load q (N) spread along the bar, with the two pegs carrying alone over 6 mm at each joint."""
    L, i, ip = p.bar_run, p.bar_d * p.bar_h ** 3 / 12, p.shoe_plug_y * p.shoe_plug_z ** 3 / 12
    u = L / p.n_bar                                         # a joint, from the end
    turn = q / 2 * u * (1 - u / L) * 6.0 / (p.petg_bar * ip)
    return 5 * q * L ** 3 / (384 * p.petg_bar * i) + turn * u


def mini_checks(p: Mini, mass=None, zc=None):
    """Engineering checks for the small version, as (name, value, ok, note)."""
    out, r = [], p.pitch_d / 2 / 1000
    out.append(("Mask travel needed (mm)", f"{p.travel:.1f}", True, f"16:9 to {p.aspect_scope}:1 plus {p.image_overlap} overlap and {p.park_gap} park gap"))
    out.append(("Carriage travel available (mm)", f"{p.travel_max:.1f}", p.travel_max >= p.travel, "between the soft stops, less 2 mm each end"))
    t0, t1 = p.tension(False), p.tension(False, 0.0, p.travel)
    out.append(("Fabric pull, parked / masked in (N)", f"{t0:.1f} / {t1:.1f}", p.tension(False, -p.spr_tol) >= 3.0,
                f"{p.spr_coils:.0f} coils, 1 turn from pulling the fabric up to the bar. The same at the top and the bottom; full size 6 to 27 N"))
    fab = p.fabric_gsm / 1e6 * p.tube_len / 1000 * (p.travel + 60) * 9.81
    hang = p.bar_weight + fab / 2
    up = p.tension(True, -p.spr_tol) - hang
    out.append(("Top bar held up on a power cut, weak spring (N spare)", f"{up:.1f}", up > 0, f"spring {t0:.1f} N, bar and fabric {hang:.1f} N"))
    for name, load, cur in (("Bottom corner", (p.bar_weight + t1) / 2, p.current_bot), ("Top corner", max(t0 - hang, t1 - hang) / 2, p.current_top)):
        m = p.motor_hold_nm * 0.6 * cur / ((load + p.friction) * r)
        out.append((f"{name}, {cur * 100:.0f}% current: torque margin", f"{m:.2f}x", m >= 1.5, f"worst load {load:.1f} N + {p.friction} N friction"))
    b = bar_bend(p, p.bar_weight + t1)
    out.append(("Printed mask bar, bend at mid span (mm)", f"{b:.1f}", b <= 2.0, "EST, bottom bar masked in. The image overlap is 3.5 mm"))
    s1 = 5 * (t1 + 6.0) * p.tube_len ** 3 / (384 * 2000 * math.pi / 64 * (p.tube_od ** 4 - (p.tube_od - 2 * p.tube_wall_p) ** 4))
    out.append(("Printed roller, bend at mid span (mm)", f"{s1:.1f}", s1 <= p.roller_gap - 1.5, f"EST; {p.roller_gap:.0f} mm gap to the frame"))
    xr = axle_end(p)
    out.append(("Axle past the bearing in the tube (mm)", f"{xr:.0f}", xr >= 12, "room for the last nut"))
    out.append(("Front of the surround, off the wall or the posts (mm)", f"{p.cover_back_y + p.cover_t - p.y_real_wall:.0f}", True, "same as full size"))
    out.append(("Belt cut length per corner (mm)", f"{p.belt_cut:.0f}", True, f"4 corners = {4 * p.belt_cut / 1000:.2f} m"))
    out.append(("Longest print (mm)", f"{max(p.foot_back + p.foot_front, p.post_len):.0f}", p.foot_back + p.foot_front <= 330, "the feet of the stand, H2S bed"))
    if mass:
        t = math.radians(90)
        arm = p.z_hinge - zc
        y = p.y_pivot + arm * math.sin(t) + 15 * math.cos(t)
        y60 = p.y_pivot + arm * math.sin(math.radians(60)) + 15 * 0.5
        own = 1.2
        for deg, yy, least in ((60, y60, 25.0), (90, y, 5.0)):
            cg = (mass * yy + own * 20.0) / (mass + own)
            out.append((f"Swung open {deg} deg: center of gravity behind the front of the feet (mm)", f"{p.foot_front - cg:.0f}", p.foot_front - cg >= least,
                        f"{mass:.1f} kg swings (EST), stand about {own} kg"))
    return out


def axle_end(p: Mini):
    """How far the axle reaches past the bearing that carries its inner end."""
    import parts as pt
    x_tip = pt.plug_bearing_x(p)[0] - 1.0 - 2 * p.nut_h
    return x_tip + p.axle_len - (pt.axle_ring_x(p) + p.bearing_w)


if __name__ == "__main__":
    for n, v, ok, note in mini_checks(Mini()):
        print(f"{'OK ' if ok else 'FAIL'} {n}: {v}  ({note})")
