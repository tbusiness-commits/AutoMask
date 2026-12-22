"""Belt-lift masking: every dimension in one place.

Units: mm and N. The model is built at the bottom-RIGHT corner as seen from the
room (left and right are always as seen from the seats). Coordinates:
  x = along the screen width, 0 at that image edge, + toward the room's left
  y = depth, 0 at the screen face (front of the screen frame), + toward the audience
  z = height, 0 at the bottom image edge, + up
The top unit is the bottom unit turned 180 deg about the y axis through the
screen center, so the same printed parts serve all four corners (left and
right hand versions of the corner parts).

Values marked EST are estimates: measure your own part and change them here.
"""
from dataclasses import dataclass
import math


@dataclass
class P:
    # ---------------- screen and room ----------------
    diag_in: float = 113.8          # screen diagonal, inches (Tyler's current screen)
    aspect_screen: float = 16 / 9
    aspect_scope: float = 2.39
    # Screen fabric wrapped around a 1x3 frame laid flat: the image runs to the frame edge.
    frame_border: float = 0.0       # visible border outside the image, each side (0 = wrapped frame)
    frame_board_w: float = 63.5     # 1x3 actual width (behind the fabric)
    frame_depth: float = 19.05      # 1x3 actual thickness: wall side of the frame to the screen face
    screen_standoff: float = 38.1   # 1x2 spacers on edge between the screen frame and the carrier rails
    # ---------------- flip-up carrier (whole screen + masking swings up on a top hinge) ----------------
    flip: bool = True               # False: corner blocks screw straight to the wall
    carrier_t: float = 19.05        # 1x4 poplar or pine laid flat (actual 0.75 x 3.5 in)
    carrier_w: float = 88.9         # stiles (1x4)
    rail_w: float = 139.7           # top and bottom rails (1x6): wide enough to reach behind the screen frame
    knuckle_r: float = 5.0          # hinge knuckle radius; the pivot sits this far in front of the carrier face
    swing_max: float = 90.0         # deg, swing the clearance check covers
    park_gap: float = 7.0           # bar top sits this far outside the image at 16:9 (2 mm below the cover edge)
    image_overlap: float = 3.0      # bar overlaps the image edge by this at a preset (covers ~3 mm bar sag at 135 in)

    # ---------------- velvet covers (stealth) ----------------
    # 1x6 primed MDF (actual 0.75 x 5.5 in) ripped to width, wrapped in black velvet
    cover_t: float = 19.05
    box_h: float = 82.0             # top/bottom boards: 1x6 ripped to 82 mm
    trim_w: float = 110.0           # side boards: 1x6 ripped to 110 mm
    cover_edge_gap: float = 5.0     # cover edge stays this far outside the image (projector shadow)
    trim_inner: float = 5.0         # side trim inner edge, from the image edge (no screen border to hide behind)

    # ---------------- 2020 V-slot track ----------------
    track_len: float = 400.0        # buy 400 mm precut: no cutting
    ext: float = 20.0
    # slot cavity (OpenBuilds V-slot 20x20), EST from public drawings: print the fit test first
    slot_neck_w: float = 5.0        # neck through the slot opening (opening ~5.7 to 6.2)
    slot_lip: float = 1.9           # face to underside of the slot lips
    slot_cavity_w: float = 10.4     # cavity width under the lips (11.0 nominal minus clearance)
    slot_straight: float = 3.3      # depth where the cavity walls start to taper (45 deg)
    slot_core: float = 6.0          # face to the 8 mm core

    # ---------------- GT2 belt and pulleys ----------------
    teeth: int = 20                 # GT2 20T, pitch dia 12.73 vs 12.8 slot spacing
    belt_w: float = 6.0
    belt_t: float = 1.38
    belt_tooth_h: float = 0.75
    belt_pld: float = 0.254         # pitch line to tooth land
    belt_inset: float = 3.6         # belt pitch line inside the slot face
    pulley_od: float = 16.0         # Adafruit 1251 / generic 20T 5 mm bore: 16 OD x 16 long
    pulley_len: float = 16.0
    pulley_belt_from_outer: float = 4.5  # EST: belt center from the pulley's outer (flange) end
    idler_od: float = 18.0          # generic 20T toothed idler, 5 mm bore, 6 mm belt (EST 18 x 9)
    idler_w: float = 9.0

    # ---------------- motor (StepperOnline 17HS16-2004S1) ----------------
    motor_w: float = 42.3
    motor_len: float = 40.0
    motor_boss_d: float = 22.0
    motor_boss_h: float = 2.0
    motor_shaft_len: float = 23.0   # listing: 23 mm shaft, 21 mm D-cut
    motor_hole_pitch: float = 31.0
    motor_wall_t: float = 5.0

    # ---------------- V wheels (Mini V, POM) ----------------
    wheel_od: float = 15.23
    wheel_w: float = 8.8
    wheel_cc_across: float = 31.9   # center to center across 20 mm V-slot (51.9 on 2040, OpenBuilds)
    wheel_pitch_z: float = 40.0     # wheel spacing along the track
    wheel_slot: float = 1.0         # +/- adjustment slot on the back wheels (no eccentric needed)

    # ---------------- carriage, bar shoe ----------------
    sock_bot: float = 12.0          # bottom socket length on the track
    cheek_t: float = 8.0            # roller cheek thickness
    carriage_raise: float = 6.5     # carriage center above the bar center (lowest wheel ~2 mm below the bar)
    plate_t: float = 8.0
    plate_gap: float = 2.0          # carriage plate to track face
    plate_half_y: float = 22.5      # wheel carriage
    # ---------------- carriage guide ----------------
    guide: str = "slides"           # "slides": printed shoes in the front/back slots (shallow), "wheels": Mini V wheels
    shoe_len: float = 14.0          # each slide shoe along the track; 2 per arm, 4 per carriage
    shoe_pitch: float = 32.0        # shoe centers along the track
    arm_t: float = 3.0              # slide carriage arm over the front/back track face
    arm_gap: float = 0.5            # arm to track face (the shoe screw pulls the shoe out against the slot lips)
    # slide shoe wear (EST from igus linear tests on anodized aluminum, 0.11 MPa, 0.34 m/s)
    wear_um_km: float = 13.0        # PETG/ABS class; iglidur i180 filament tested at ~0.8
    wear_allow: float = 0.3         # mm of wear before the shoe screws need a quarter turn
    move_len: float = 0.20          # m per move (16:9 to scope at 135 in is 0.225)
    plate_half_z: float = 27.0
    head_len: float = 40.0
    belt_insert: float = 18.0       # each belt end goes this far into the head
    shoe_flange_t: float = 4.0
    shoe_plug_len: float = 30.0
    magnet_d: float = 5.0           # 5 x 2 mm N52 disc magnet for the hall home sensor
    magnet_h: float = 2.0

    # ---------------- hem bar (OnlineMetals 1203: 1 x 2 x 0.065 6063) ----------------
    bar_h: float = 38.1
    bar_d: float = 25.4
    bar_wall: float = 1.575
    bar_back_gap: float = 6.0       # bar back face in front of the screen face (fabric runs behind the bar)

    # ---------------- roller (Rollease RTEA5T14, 2 in) ----------------
    tube_od: float = 50.8
    tube_wall: float = 1.5875
    fabric_t: float = 0.6           # EST: 12 oz duvetyne
    roll_max_d: float = 54.0        # fabric roll at full stroke (handoff sizer)
    tube_past_image: float = 20.0   # tube and fabric run 20 mm past each image edge (W + 40)

    # ---------------- roller springs (McMaster clip-on constant-force) ----------------
    # top: 2 x 1845N8 (1.75 lb, 0.5 in wide, ID 0.63 in) per end on a 47 mm drum
    # bottom: 1 x 1845N3 (0.6 lb, 0.25 in wide, ID 0.45 in) per end on a 37 mm drum
    drum_d_top: float = 47.0
    drum_d_bot: float = 37.0
    spring_lb_top: float = 1.75
    spring_n_top: int = 2           # springs per roller end
    spring_lb_bot: float = 0.6
    spring_n_bot: int = 1
    coil_id_top: float = 0.63 * 25.4
    coil_id_bot: float = 0.45 * 25.4
    coil_od_max: float = 0.80 * 25.4
    drum_len: float = 27.0
    dowel_d: float = 8.0            # 8 x 30 mm steel dowel pin = roller stub axle
    dowel_len: float = 30.0
    bearing_od: float = 22.0        # 608
    bearing_w: float = 7.0

    # ---------------- loads (from the corrected research doc, rev 27) ----------------
    bar_weight: float = 16.8        # N, bar + fittings, EST at 135 in (1 x 1.5 x 0.062 tube, 0.51 kg/m)
    ballast_top: float = 7.6        # N, 1/4 in steel rod in the top bar (keeps the top load as before)
    motor_hold_nm: float = 0.45
    friction_wheels: float = 2.0    # EST, N per corner on Mini V wheels
    friction_slides: float = 3.5    # EST, N per corner on preloaded slide shoes

    # ---------------- general ----------------
    clr: float = 0.2                # printed fit clearance per side

    # ================= derived =================
    @property
    def W(self):
        return self.diag_in * 25.4 * 0.8716

    @property
    def H(self):
        return self.diag_in * 25.4 * 0.4904

    @property
    def travel(self):
        """Mask travel 16:9 to scope, plus the overlap and the park gap."""
        t = (self.H - self.W / self.aspect_scope) / 2
        return t + self.image_overlap + self.park_gap

    @property
    def pitch_d(self):
        return 2 * self.teeth / math.pi

    # layout of the bottom-right corner (seen from the room)
    @property
    def x_t(self):
        """Track center x: the carriage plate clears the roller cheek by 3 mm."""
        return self.x_cheek_in - self.cheek_t - 3.0 - self.plate_t - self.plate_gap - self.ext / 2

    @property
    def y_bar0(self):
        return self.bar_back_gap

    @property
    def y_t(self):
        """Track center depth = hem bar center depth."""
        return self.bar_back_gap + self.bar_d / 2

    @property
    def y_fabric(self):
        """Mask fabric plane: just behind the bar (the bar pocket wraps it); 4 mm off the screen face."""
        return self.bar_back_gap - 2.0

    @property
    def z_tb(self):
        """Track bottom end: a 12 mm socket just below the parked carriage."""
        low = self.z_c0 - self.plate_half_z
        if self.guide == "wheels":
            low = min(low, self.z_c0 - self.wheel_pitch_z / 2 - self.wheel_od / 2)
        return low - 2.0 - self.sock_bot

    @property
    def z_te(self):
        return self.z_tb + self.track_len

    @property
    def z_p(self):
        """Motor and pulley at the inner (top) end of the bottom track, beside the image."""
        return self.z_te + 2.0 + self.pulley_od / 2

    @property
    def z_i(self):
        """Idler at the outer (bottom) end of the track."""
        return self.z_tb - 1.0 - self.idler_od / 2

    @property
    def y_motor_face(self):
        # pulley hub toward the motor, 1 mm clear of the motor wall
        return self.y_t - (self.pulley_len - self.pulley_belt_from_outer) - 1.0 - self.motor_wall_t

    @property
    def z_bar_top_park(self):
        return -self.park_gap

    @property
    def z_bar_c(self):
        """Hem bar center at park."""
        return self.z_bar_top_park - self.bar_h / 2

    @property
    def z_c0(self):
        """Carriage center at park: raised on the bar so the track can end higher."""
        return self.z_bar_c + self.carriage_raise

    @property
    def x_plate_in(self):
        return self.x_t + self.ext / 2 + self.plate_gap

    @property
    def x_plate_out(self):
        return self.x_plate_in + self.plate_t

    @property
    def x_bar_end(self):
        return self.x_plate_out + self.shoe_flange_t

    @property
    def bar_len(self):
        return self.W - 2 * self.x_bar_end

    @property
    def y_roller(self):
        """Roller behind the parked bar: full roll front on the fabric plane."""
        return self.y_fabric - self.roll_max_d / 2

    @property
    def z_roller(self):
        """Full roll top 3 mm below the image edge."""
        return -3.0 - self.roll_max_d / 2

    @property
    def z_spool(self):
        return self.z_roller - 37.0

    @property
    def tube_len(self):
        return self.W + 2 * self.tube_past_image

    @property
    def x_tube_end(self):
        return -self.tube_past_image

    @property
    def x_cheek_in(self):
        return self.x_tube_end - 3.0 - self.drum_len - 3.0

    @property
    def x_corner_out(self):
        """Outermost x of the corner blocks (wall screw ear)."""
        return self.x_t - (self.ext / 2 + self.clr + 4.0) - 12.0

    @property
    def z_pivot(self):
        """Hinge line: top edge of the carrier, level with the top of the velvet surround."""
        return self.H + self.cover_edge_gap + self.box_h

    @property
    def y_pivot(self):
        return self.y_wall + self.knuckle_r

    @property
    def y_real_wall(self):
        return self.y_wall - (self.carrier_t if self.flip else 0.0)

    @property
    def friction_per_corner(self):
        return self.friction_slides if self.guide == "slides" else self.friction_wheels

    @property
    def carriage_front(self):
        """Frontmost y of the carriage."""
        if self.guide == "slides":
            return self.y_t + self.ext / 2 + self.arm_gap + self.arm_t
        return self.y_t + self.wheel_cc_across / 2 + self.wheel_od / 2

    @property
    def cover_back_y(self):
        """Back face of the covers: 2 mm clear of the carriage, the bar and the block sockets."""
        block_front = self.y_t + self.ext / 2 + self.clr + 4.0
        bar_front = self.bar_back_gap + self.bar_d
        return round(max(self.carriage_front, block_front, bar_front) + 1.6, 1)

    @property
    def shoe_screw_dy(self):
        """Bar shoe screws, either side of the track center."""
        return 8.0 if self.guide == "slides" else 17.0

    @property
    def frame_face_to_wall(self):
        return self.frame_depth + self.screen_standoff

    @property
    def y_wall(self):
        return -self.frame_face_to_wall

    @property
    def z_unit_bottom(self):
        return self.z_i - self.idler_od / 2 - 4.0

    @property
    def belt_loop(self):
        return 2 * abs(self.z_p - self.z_i) + self.teeth * 2.0

    @property
    def belt_cut(self):
        return self.belt_loop - self.head_len + 2 * self.belt_insert

    # carriage limits
    @property
    def z_bumper_bot_top(self):
        return self.z_c0 - self.plate_half_z - 2.0

    @property
    def z_bumper_top_bot(self):
        return self.z_te - 30.0 - 7.0

    @property
    def travel_max(self):
        """Usable carriage travel between the two soft bumpers, minus 2 mm each end."""
        plate_top_park = self.z_c0 + self.plate_half_z
        return self.z_bumper_top_bot - plate_top_park - 2.0


def checks(p: P):
    """Engineering checks, returned as (name, value, ok, note)."""
    out = []
    r = p.pitch_d / 2 / 1000
    hold = p.motor_hold_nm
    slot_sp = p.ext - 2 * p.belt_inset
    out.append(("Pulley pitch dia vs slot spacing (mm)", f"{p.pitch_d:.2f} vs {slot_sp:.2f}",
                abs(p.pitch_d - slot_sp) < 1.5, "handoff rule: within 1.5 mm"))
    out.append(("Mask travel needed (mm)", f"{p.travel:.1f}", True,
                f"16:9 to {p.aspect_scope}:1 plus {p.image_overlap} overlap and {p.park_gap} park gap"))
    out.append(("Carriage travel available (mm)", f"{p.travel_max:.1f}", p.travel_max >= p.travel,
                f"400 mm track covers screens to about {p.travel_max / (p.travel / p.diag_in):.0f} in"))
    # roller spring tension on the fabric (handoff formula)
    roll = (p.tube_od + p.roll_max_d) / 2
    t_top = p.spring_n_top * 2 * p.spring_lb_top * 4.448 * p.drum_d_top / roll
    t_bot = p.spring_n_bot * 2 * p.spring_lb_bot * 4.448 * p.drum_d_bot / roll
    out.append(("Fabric tension top / bottom (N)", f"{t_top:.1f} / {t_bot:.1f}", t_bot >= 3.0,
                "handoff: top 27.4, bottom 3.7, min 3"))
    # belt loads per corner
    top_load = (p.bar_weight + p.ballast_top - t_top) / 2   # + = belt pushes down
    bot_load = (p.bar_weight + t_bot) / 2
    for name, load, cur in (("Bottom corner, no spring", bot_load, 0.6),
                            ("Bottom corner, no spring", bot_load, 0.7),
                            ("Top corner", abs(top_load), 0.4)):
        avail = hold * 0.6 * cur
        need = (load + p.friction_per_corner) * r
        m = avail / need
        out.append((f"{name}, {int(cur * 100)}% current: torque margin", f"{m:.2f}x", m >= 1.5,
                    f"load {load:.1f} N + {p.friction_per_corner} N friction on {p.teeth}T"))
    # spring extension
    for lab, d in (("top", p.drum_d_top), ("bottom", p.drum_d_bot)):
        turns = p.travel_max / (math.pi * (p.tube_od + p.fabric_t)) + 1.0
        ext_in = turns * math.pi * d / 25.4
        out.append((f"Roller spring extension at max travel, {lab} (in)", f"{ext_in:.1f}", ext_in <= 24,
                    "1845N3 / 1845N8 extend 24 in"))
    # hem bar sag, bottom bar, ends free to pivot (worst case); this screen and 135 in
    h, d, t = p.bar_h, p.bar_d, p.bar_wall
    A = h * d - (h - 2 * t) * (d - 2 * t)
    I = (d * h ** 3 - (d - 2 * t) * (h - 2 * t) ** 3) / 12
    for lab, L in ((f"{p.diag_in:.1f} in", p.bar_len), ("135 in", p.bar_len + (135 - p.diag_in) * 25.4 * 0.8716)):
        w = A * L * 2.7e-6 * 9.81 + t_bot
        sag = 5 * w * L ** 3 / (384 * 69000 * I)
        out.append((f"Bottom bar sag at mid span, {lab} (mm)", f"{sag:.1f}", sag <= p.image_overlap,
                    f"mask overlaps the image by {p.image_overlap} mm"))
    if p.guide == "slides":
        km = p.wear_allow * 1000 / p.wear_um_km
        out.append(("Slide shoe wear life, PETG (moves before a re-preload)", f"{km * 1000 / p.move_len:,.0f}", True,
                    f"EST: {p.wear_allow} mm at {p.wear_um_km} um/km, {p.move_len} m per move"))
    out.append(("Surround depth in front of the screen (mm)", f"{p.cover_back_y + p.cover_t:.1f}", True,
                f"{p.guide}: carriage front {p.carriage_front:.1f} mm"))
    out.append(("Hem bar length (mm)", f"{p.bar_len:.0f}", True, "cut 1 to 2 mm short; shoes capture it"))
    out.append(("Roller tube length (mm)", f"{p.tube_len:.0f}", True, "W + 40, same as handoff"))
    out.append(("Belt cut length per corner (mm)", f"{p.belt_cut:.0f}", True,
                f"loop {p.belt_loop:.0f}, 4 corners = {4 * p.belt_cut / 1000:.2f} m"))
    unit_h = -p.z_unit_bottom
    cov_tb = p.cover_edge_gap + p.box_h
    out.append(("Mechanism below the image edge (mm)", f"{unit_h:.0f}", unit_h <= cov_tb - 2,
                f"velvet border {cov_tb:.0f} mm top and bottom"))
    side_w = -p.x_corner_out
    cov_s = p.trim_inner + p.trim_w
    out.append(("Mechanism outside the side image edge (mm)", f"{side_w:.0f}", side_w <= cov_s - 2,
                f"velvet border {cov_s:.0f} mm at the sides"))
    roll_back = p.y_roller - p.roll_max_d / 2 - 1.0
    out.append(("Roller back to wall (mm)", f"{roll_back - p.y_wall:.1f}", roll_back - p.y_wall >= 3,
                "roller sits behind the parked bar, partly behind the screen face"))
    motor_back = p.y_motor_face - p.motor_len
    out.append(("Motor back to wall (mm)", f"{motor_back - p.y_wall:.1f}", motor_back - p.y_wall >= 5,
                f"{'carrier face' if p.flip else 'wall'} {p.frame_face_to_wall:.1f} mm behind the screen face: 1x3 frame + spacers"))
    return out


if __name__ == "__main__":
    p = P()
    for n, v, ok, note in checks(p):
        print(f"{'OK ' if ok else 'FAIL'} {n}: {v}  ({note})")
