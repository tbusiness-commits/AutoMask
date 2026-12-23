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
    screen_standoff: float = 38.1   # aluminum tube (or the 1x2 rib) between the screen frame and the back of the box
    # ---------------- structure ----------------
    # "printed": 3D printed box around the mechanism (back, outer edge, screw-on front lid) on a ring of
    # aluminum tube. "wood": the earlier 1x6 backing frame with MDF fronts.
    structure: str = "printed"
    shell_t: float = 3.0            # printed box walls
    shell_max: float = 320.0        # longest box section: H2S bed (340 x 320). Use 250 to print all of it on a P2S
    lid_max: float = 250.0          # longest lid piece: fits a P2S (256 x 256)
    joint_t: float = 4.0            # end flanges, bolted together with M4
    joint_h: float = 21.0           # flange height off the outer wall (stays 5 mm under the roller)
    lid_flange_d: float = 12.0      # lid flange depth, tucked inside the outer wall
    lid_flange_t: float = 4.5
    wall_gap: float = 2.0           # felt pads between the box and the wall
    ring_w: float = 25.4            # 1 x 1.5 x 0.062 in 6063 tube (same stock as the hem bars), 1.5 in deep
    ring_wall: float = 1.575
    hinge_arm_w: float = 38.1       # steel flat bar, 1/8 x 1-1/2 in: from the top tube up to the hinge
    hinge_arm_t: float = 3.175
    hinge_len: float = 762.0        # two 1-1/2 x 30 in steel piano hinges
    module_pad: float = 0.0         # raises the corner and motor blocks off the back of the box (2 mm at 135 in)
    # ---------------- flip-up carrier (whole screen + masking swings up on a top hinge) ----------------
    flip: bool = True               # False: corner blocks screw straight to the wall
    carrier_t: float = 19.05        # 1x6 poplar or pine laid flat (actual 0.75 x 5.5 in)
    carrier_w: float = 139.7        # stiles (1x6): wide enough to reach behind the screen frame
    rail_w: float = 139.7           # top and bottom rails (1x6)
    rib_t: float = 19.05            # 1x2 on edge, glued and screwed to the carrier all the way round
    rib_inset: float = 3.0          # rib outer face, inside the image edge
    ledger_w: float = 88.9          # wall ledger (1x4)
    hinge_gap: float = 3.0          # rail top edge to ledger: two leaves of a 1-1/2 in piano hinge
    knuckle_r: float = 3.0          # EST piano hinge knuckle radius; the pivot sits this far in front of the carrier face
    # gas struts, hidden behind the screen inside the side tubes (RecPro 20 in, 120 lb: 508 mm open, 305 mm closed)
    strut_n: float = 534.0          # N each
    strut_open: float = 508.0
    strut_closed: float = 305.0
    strut_wall: float = 205.0       # wall pivot, below the hinge line
    strut_stile: float = 525.0      # pivot on the side tube, below the hinge line
    strut_stop: float = 60.0        # deg, open position the struts and the chain are set for
    swing_max: float = 90.0         # deg, swing the clearance check covers
    park_gap: float = 7.0           # bar top sits this far outside the image at 16:9 (2 mm below the cover edge)
    image_overlap: float = 3.5      # bar overlaps the image edge by this at a preset (covers the bar sag, 3.4 mm worst case at 135 in)

    # ---------------- velvet covers (stealth) ----------------
    # front lids, wrapped in black velvet
    cover_t: float = 3.0            # printed lid (wood version: 19.05)
    box_h: float = 83.0             # top/bottom fronts (wood version: 1x6 ripped to 82 mm)
    trim_w: float = 110.0           # side fronts
    cover_edge_gap: float = 5.0     # cover edge stays this far outside the image (projector shadow)
    trim_inner: float = 5.0         # side trim inner edge, from the image edge (no screen border to hide behind)
    velvet_gap: float = 1.5         # printed top and bottom lids stop this short of the side lids: room for the wrapped velvet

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
    arm_t: float = 3.0              # slide carriage front arm (countersunk screws, flush)
    arm_gap: float = 0.5            # front arm to track face: the shoe neck bottoms on the arm, so the front shoes are fixed
    arm_t_back: float = 4.0         # back arm, with spring seats
    arm_gap_back: float = 1.2       # back arm to track face: leaves 0.8 mm for the springs to take up wear
    # back shoe springs: McMaster 2006N203, 302 SS, 10.5 mm long, 5.4 OD, 0.49 N/mm, max 3.6 N
    shoe_spring_od: float = 5.4
    shoe_spring_free: float = 10.5
    shoe_spring_set: float = 5.0    # squeezed length
    shoe_spring_k: float = 0.49
    shoe_spring_seat: float = 1.5   # seat depth in the back arm
    # slide shoe wear (EST from igus linear tests on anodized aluminum, 0.11 MPa, 0.34 m/s)
    wear_um_km: float = 13.0        # PETG/ABS class; iglidur i180 filament tested at ~0.8
    wear_allow: float = 0.4         # mm of wear per shoe the springs can take up (0.8 mm between front and back)
    move_len: float = 0.20          # m per move (16:9 to scope at 135 in is 0.225)
    plate_half_z: float = 27.0
    head_len: float = 40.0
    belt_insert: float = 18.0       # each belt end goes this far into the head
    shoe_flange_t: float = 4.0
    shoe_plug_len: float = 30.0
    magnet_d: float = 6.0           # 6 x 3 mm N52 disc magnet for the hall home sensor
    magnet_h: float = 3.0
    hall_dy: float = -9.5           # sensor and magnet, from the track center
    hall_drop: float = 3.0          # sensor face below the top of the soft stop (stays clear when the stop squashes)

    # ---------------- hem bar (OnlineMetals 1203: 1 x 2 x 0.065 6063) ----------------
    bar_h: float = 38.1
    bar_d: float = 25.4
    bar_wall: float = 1.575
    bar_back_gap: float = 8.0       # bar back face in front of the screen face (fabric runs behind the bar)

    # ---------------- roller (Rollease RTEA5T14, 2 in) ----------------
    tube_od: float = 50.8
    tube_wall: float = 1.5875
    fabric_t: float = 0.6           # EST: 12 oz duvetyne
    roll_max_d: float = 54.0        # fabric roll at full stroke (handoff sizer)
    tube_past_image: float = 20.0   # tube and fabric run 20 mm past each image edge (W + 40)
    roller_gap: float = 5.0         # full roll to the screen frame edge (the top roller sags toward the frame)

    # ---------------- roller springs (McMaster clip-on constant-force) ----------------
    # The same 2 x 1845N4 (0.8 lb, 0.312 in wide, ID 0.5 in, 13,000 cycles) on the same 47 mm drum at
    # every roller end. What sets the pull is which way the strip bends onto the drum:
    #   bottom roller: same way as its coil    -> factor (1 - Rcoil/Rdrum)^2, light pull
    #   top roller:    backward (S path)       -> factor (1 + Rcoil/Rdrum)^2, strong pull
    # The catalog load is for pulling the strip out straight, so it can't be used as is.
    drum_d: float = 47.0
    spring_lb: float = 0.8
    spring_tol: float = 0.10        # listing: +/- 0.08 lb
    spring_n: int = 2               # springs per roller end
    coil_id: float = 0.50 * 25.4
    coil_od_max: float = 0.655 * 25.4
    spring_w: float = 0.312 * 25.4  # strip width
    spring_t: float = 0.005 * 25.4  # strip thickness
    spring_len: float = 24.0 * 25.4
    drum_len: float = 27.0
    dowel_d: float = 8.0            # 8 x 30 mm steel dowel pin = roller stub axle
    dowel_len: float = 30.0         # slides in from the outside once the roller is up
    bearing_od: float = 22.0        # 608
    bearing_w: float = 7.0

    # ---------------- loads (from the corrected research doc, rev 27) ----------------
    bar_fittings: float = 1.2       # N, carriages, shoes and screws on one bar, EST
    fabric_gsm: float = 271.0       # 12 oz duvetyne
    ballast_top: float = 0.0        # N, not needed with the 1 x 1.5 in bar and the 1845N4 springs
    motor_hold_nm: float = 0.45
    friction_wheels: float = 2.0    # EST, N per corner on Mini V wheels
    friction_slides: float = 4.5    # EST, N per corner on spring-loaded slide shoes (4 shoes, about 3 N each, mu 0.3)

    # ---------------- general ----------------
    clr: float = 0.2                # printed fit clearance per side

    def __post_init__(self):
        if self.structure == "wood":
            self.cover_t, self.box_h, self.module_pad = 19.05, 82.0, 0.0
            self.strut_wall, self.strut_stile = 262.0, 577.0        # 8 kg heavier: needs the longer lever

    # ================= derived =================
    @property
    def printed(self):
        return self.structure == "printed"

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
        """Mask fabric plane: just behind the bar (the bar pocket wraps it); 6 mm off the screen face."""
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
        """Full roll top below the image edge by roller_gap."""
        return -self.roller_gap - self.roll_max_d / 2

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
        """Where the moving hinge leaf sits: on the steel arms over the box (wood: the carrier's top edge)."""
        return self.H + self.cover_edge_gap + self.box_h + (self.hinge_arm_t if self.printed else 0.0)

    @property
    def y_pivot(self):
        """Just in front of the ledger face, so nothing that swings can reach the ledger."""
        return self.y_real_wall + self.carrier_t + self.knuckle_r

    @property
    def z_hinge(self):
        """Hinge axis: midway between the two leaves."""
        return self.z_pivot + self.hinge_gap / 2

    @property
    def y_real_wall(self):
        if self.printed:
            return self.y_shell - self.shell_t - self.wall_gap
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
    def shoe_screw_z(self):
        """Bar shoe screws: above the bar on the slide carriage, so a driver can reach them past the bar."""
        if self.guide == "slides":
            return (self.z_bar_top_park + self.z_c0 + self.plate_half_z) / 2
        return self.z_c0

    @property
    def hall_gap(self):
        """Magnet face to sensor face with the bar parked."""
        return 2.0 + self.hall_drop + 0.2

    @property
    def bar_weight(self):
        return bar_section(self)[0] * self.bar_len * 2.7e-6 * 9.81 + self.bar_fittings

    def tension(self, top: bool, tol=0.0):
        """Fabric tension from both roller ends, N. tol shifts the spring load (-0.1 = weak springs)."""
        rc, rd = self.coil_id / 2, self.drum_d / 2
        f = (1 + rc / rd) ** 2 if top else (1 - rc / rd) ** 2
        roll = (self.tube_od + self.roll_max_d) / 2
        return 2 * self.spring_n * self.spring_lb * 4.448 * (1 + tol) * f * self.drum_d / roll

    @property
    def frame_face_to_wall(self):
        return self.frame_depth + self.screen_standoff

    @property
    def y_shell(self):
        """Inside face of the printed back (wood: the carrier's front face). The tube sits on it."""
        return -self.frame_face_to_wall

    @property
    def y_wall(self):
        """Face the corner and motor blocks sit on."""
        return self.y_shell + self.module_pad

    # ---- printed box and tube ring ----
    @property
    def z_out(self):
        """Outer face of the bottom box."""
        return -(self.cover_edge_gap + self.box_h)

    @property
    def x_out(self):
        """Outer face of the right side box."""
        return -(self.trim_inner + self.trim_w)

    @property
    def ring_in(self):
        """Inner face of the tube ring, from the image edge; the printed back ends here."""
        return self.rib_inset + self.ring_w

    @property
    def n_rail(self):
        """Box sections along the top (or bottom), corners included."""
        return math.ceil((self.W - 2 * self.x_out) / self.shell_max)

    @property
    def seg_rail(self):
        return (self.W - 2 * self.x_out) / self.n_rail

    @property
    def n_side(self):
        """Box sections along a side, between the corners. No joint may land behind a motor block."""
        span = self.H - 2 * self.ring_in
        lo, hi = self.z_te - 44.0 - 8.0, self.z_p + self.motor_w / 2 + 14.0
        n = max(4, math.ceil(span / self.shell_max))
        while any(lo < self.ring_in + j * span / n < hi for j in range(1, n)):
            n += 1
        return n

    @property
    def seg_side(self):
        return (self.H - 2 * self.ring_in) / self.n_side

    @property
    def motor_seg(self):
        """Which side section (counted from the corner) carries the motor block."""
        return int((self.z_p - self.ring_in) // self.seg_side)

    @property
    def hinge_segs(self):
        """Top sections that carry a steel hinge arm at their middle. Two 30 in hinges, each starting at the
        section next to a corner: hinges near the ends halve the droop compared with one in the middle."""
        k = int((self.hinge_len - self.hinge_arm_w - 5) // self.seg_rail)
        n = self.n_rail
        return sorted(set(range(1, 2 + k)) | set(range(n - 2 - k, n - 1)))

    @property
    def hinge_spans(self):
        """x ranges of the piano hinges."""
        if not self.printed:
            return [((self.W - 1829.0) / 2, (self.W + 1829.0) / 2)]         # one 72 in hinge
        k = int((self.hinge_len - self.hinge_arm_w - 5) // self.seg_rail)
        c = self.x_out + (1.5 + k / 2) * self.seg_rail
        a, b = c - self.hinge_len / 2, c + self.hinge_len / 2
        return [(a, b), (self.W - b, self.W - a)]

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


def bar_section(p: P):
    """Hem bar area (mm2) and second moment for bending up and down (mm4)."""
    h, d, t = p.bar_h, p.bar_d, p.bar_wall
    return h * d - (h - 2 * t) * (d - 2 * t), (d * h ** 3 - (d - 2 * t) * (h - 2 * t) ** 3) / 12


def coupled_sag(p: P, diag):
    """Handoff section 8.1 model: roller and bar joined by the fabric, ends free to pivot.
    Returns (top roller sag, bottom fabric slack at mid width) in mm."""
    W = diag * 25.4 * 0.8716
    lb, lr = W + p.bar_len - p.W, W + 2 * p.tube_past_image
    e = 69000.0
    A, ib = bar_section(p)
    ir = math.pi / 64 * (p.tube_od ** 4 - (p.tube_od - 2 * p.tube_wall) ** 4) * 1.08
    wb = A * lb * 2.7e-6 * 9.81 + p.bar_fittings
    wr = 0.744 * lr / 1000 * 9.81 + p.fabric_gsm / 1e6 * lr / 1000 * 600 * 9.81   # 0.5 lb/ft tube + ~0.6 m of fabric
    k = 5 * lr ** 3 / 384
    top = k * (wr + wb + p.ballast_top) / (e * (ir + ib))
    f = (wr * ib - wb * ir) / (ir + ib)
    slack = max(0.0, -f) * k * (ir + ib) / (e * ir * ib)
    return top, slack


def fabric_belly(p: P, diag, slack):
    """How far slack fabric can bow toward the screen at mid width with the mask fully in (shallow arc)."""
    free = p.travel * diag / p.diag_in + p.z_bar_c - p.z_roller
    return math.sqrt(3 * free * slack / 8)


def magnet_gauss(p: P, gap):
    """On-axis field of the N52 home magnet at the hall element, 0.5 mm under the sensor face."""
    z, d, r = gap + 0.5, p.magnet_h, p.magnet_d / 2
    return 1.43e4 / 2 * ((d + z) / math.hypot(r, d + z) - z / math.hypot(r, z))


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
    # roller spring tension on the fabric (spring wound on a drum, not pulled out straight)
    t_top, t_bot = p.tension(True), p.tension(False)
    out.append(("Fabric tension top / bottom (N)", f"{t_top:.1f} / {t_bot:.1f}", p.tension(False, -p.spring_tol) >= 3.0,
                "same springs, wound backward at the top; min 3 with weak springs"))
    fab = p.fabric_gsm / 1e6 * p.tube_len / 1000 * (p.travel + 60) * 9.81
    hang = p.bar_weight + p.ballast_top + fab / 2
    up = p.tension(True, -p.spring_tol) - hang
    out.append(("Top bar held up on a power cut, weakest springs (N spare)", f"{up:.1f}", up > 0,
                f"springs {t_top:.1f} N nominal, bar and fabric {hang:.1f} N"))
    # belt loads per corner
    top_load = (hang - t_top) / 2                           # + = belt holds the bar up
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
    turns = p.travel_max / (math.pi * (p.tube_od + p.fabric_t)) + 1.0
    ext_in = turns * math.pi * p.drum_d / 25.4
    out.append(("Roller spring extension at max travel (in)", f"{ext_in:.1f}", ext_in <= 24, "1845N4 extends 24 in"))
    sag_top, slack = coupled_sag(p, p.diag_in)
    sag_top_135, slack_135 = coupled_sag(p, 135)
    out.append(("Top roller sag toward the screen frame (mm)", f"{sag_top:.1f}", p.roller_gap - sag_top >= 2,
                f"gap {p.roller_gap:.1f} mm; {sag_top_135:.1f} mm at 135 in"))
    belly, belly_135 = fabric_belly(p, p.diag_in, slack), fabric_belly(p, 135, slack_135)
    out.append(("Bottom fabric bow toward the screen at mid width (mm)", f"{belly:.1f}", belly < p.y_fabric,
                f"gap {p.y_fabric:.1f} mm; slack {slack:.1f} mm because the bar is less stiff than the roller. "
                f"At 135 in: {belly_135:.1f} mm, see the README for the 135 in settings"))
    g_park, g_touch = magnet_gauss(p, p.hall_gap), magnet_gauss(p, p.hall_gap - 2.0)
    out.append(("Home magnet at the hall sensor, parked (gauss)", f"{g_park:.0f}", g_park >= 350,
                f"A3144 needs 70 to 350 G to switch; {g_touch:.0f} G at the soft stop"))
    # hem bar sag, bottom bar, ends free to pivot (worst case); this screen and 135 in
    A, I = bar_section(p)
    for lab, L in ((f"{p.diag_in:.1f} in", p.bar_len), ("135 in", p.bar_len + (135 - p.diag_in) * 25.4 * 0.8716)):
        w = A * L * 2.7e-6 * 9.81 + t_bot
        sag = 5 * w * L ** 3 / (384 * 69000 * I)
        out.append((f"Bottom bar sag at mid span, {lab} (mm)", f"{sag:.1f}", sag <= p.image_overlap,
                    f"mask overlaps the image by {p.image_overlap} mm"))
    if p.guide == "slides":
        km = p.wear_allow * 1000 / p.wear_um_km
        out.append(("Slide shoe wear life, PETG (moves the springs take up)", f"{km * 1000 / p.move_len:,.0f}", True,
                    f"EST: {p.wear_allow} mm at {p.wear_um_km} um/km, {p.move_len} m per move"))
        f = (p.shoe_spring_free - p.shoe_spring_set) * p.shoe_spring_k
        out.append(("Back shoe spring force (N each)", f"{f:.1f}", f <= 3.6, "2006N203, max 3.6 N"))
    out.append(("Surround depth in front of the screen (mm)", f"{p.cover_back_y + p.cover_t:.1f}", True,
                f"{p.guide}: carriage front {p.carriage_front:.1f} mm"))
    out.append(("Hem bar length (mm)", f"{p.bar_len:.0f}", True, "cut 1 to 2 mm short; shoes capture it"))
    out.append(("Roller tube length (mm)", f"{p.tube_len:.0f}", True, "W + 40, same as handoff"))
    out.append(("Belt cut length per corner (mm)", f"{p.belt_cut:.0f}", True,
                f"loop {p.belt_loop:.0f}, 4 corners = {4 * p.belt_cut / 1000:.2f} m"))
    unit_h = -p.z_unit_bottom
    cov_tb = p.cover_edge_gap + p.box_h
    wt = p.shell_t + 0.4 if p.printed else 2.0
    out.append(("Mechanism below the image edge (mm)", f"{unit_h:.1f}", unit_h <= cov_tb - wt - 1,
                f"velvet border {cov_tb:.0f} mm top and bottom"))
    side_w = -p.x_corner_out
    cov_s = p.trim_inner + p.trim_w
    out.append(("Mechanism outside the side image edge (mm)", f"{side_w:.1f}", side_w <= cov_s - wt - 1,
                f"velvet border {cov_s:.0f} mm at the sides"))
    roll_back = p.y_roller - p.roll_max_d / 2 - 1.0
    out.append(("Roller back to wall (mm)", f"{roll_back - p.y_wall:.1f}", roll_back - p.y_wall >= 3,
                "roller sits behind the parked bar, partly behind the screen face"))
    motor_back = p.y_motor_face - p.motor_len
    out.append(("Motor back to wall (mm)", f"{motor_back - p.y_wall:.1f}", motor_back - p.y_wall >= 5,
                f"mounting face {-p.y_wall:.1f} mm behind the screen face"))
    out.append(("Front of the surround, off the wall (mm)", f"{p.cover_back_y + p.cover_t - p.y_real_wall:.0f}", True,
                "printed box on aluminum tube" if p.printed else "wood backing and MDF fronts: 132"))
    if p.printed:
        out.append(("Longest box section (mm)", f"{max(p.seg_rail, p.seg_side):.0f}", max(p.seg_rail, p.seg_side) <= 330,
                    f"{2 * p.n_rail + 2 * p.n_side} sections: {2 * p.n_rail} of {p.seg_rail:.0f} mm (H2S), {2 * p.n_side} of {p.seg_side:.0f} mm"))
    return out


if __name__ == "__main__":
    p = P()
    for n, v, ok, note in checks(p):
        print(f"{'OK ' if ok else 'FAIL'} {n}: {v}  ({note})")
