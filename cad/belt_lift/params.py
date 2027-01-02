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
    # Type the outside size of the wrapped screen frame: that is the image, there is no border. Any width and height.
    frame_w: float = 2519.4         # Tyler's current screen, 113.8 in. 135 in: 2988.7
    frame_h: float = 1417.5         # 135 in: 1681.5
    # The size the box was FIRST built for. While frame_w x frame_h is the same or smaller, everything is laid out for the
    # frame. When the frame gets bigger, the first build stays as it is and insert sections go into the middle of every side.
    start_w: float = 2519.4
    start_h: float = 1417.5
    insert_min: float = 160.0       # shortest insert. Grow less than this and the whole box is laid out anew
    aspect_scope: float = 2.39
    # Screen fabric wrapped around a 1x3 frame laid flat: the image runs to the frame edge.
    frame_border: float = 0.0       # visible border outside the image, each side (0 = wrapped frame)
    frame_board_w: float = 63.5     # 1x3 actual width (behind the fabric)
    frame_depth: float = 19.05      # 1x3 actual thickness: wall side of the frame to the screen face
    screen_standoff: float = 38.1   # aluminum tube between the screen frame and the back of the box
    # ---------------- structure: 3D printed box (back, outer edge, screw-on front lid) on a ring of aluminum tube ----------------
    shell_t: float = 3.0            # printed box walls
    shell_max: float = 320.0        # longest top or bottom box section: H2S bed (340 x 320). Use 250 to print all of it on a P2S
    side_max: float = 250.0         # longest side box section: fits a P2S, so both printers can work
    side_ins_max: float = 320.0     # longest insert in a side: one 264 mm piece takes the sides from 113.8 to 135 in (H2S bed)
    lid_max: float = 250.0          # longest lid piece: fits a P2S (256 x 256)
    lid_ins_max: float = 320.0      # longest insert lid (H2S bed)
    joint_t: float = 4.0            # end flanges, bolted together with M4
    roll_clear: float = 2.5         # end flanges stay this far off the full fabric roll
    lid_flange_d: float = 12.0      # lid flange depth, tucked inside the outer wall
    lid_flange_t: float = 4.5
    wall_gap: float = 2.0           # felt pads between the box and the wall
    ring_w: float = 25.4            # 1 x 1.5 x 0.062 in 6063 tube, 1.5 in deep
    ring_wall: float = 1.575
    ring_stick: float = 910.0       # longest piece of ring tube: a 36 in stick (914 mm)
    tube_plug_len: float = 160.0    # printed plug, glued and screwed into the tube at each joint
    tube_plug_fit: float = 0.2      # room for glue, each side
    hinge_arm_w: float = 38.1       # steel flat bar, 1/8 x 1-1/2 in: from the top tube up to the hinge
    hinge_arm_t: float = 3.175
    hinge_len: float = 762.0        # two 1-1/2 x 30 in steel piano hinges
    module_pad: float = 3.0         # raises the corner and motor blocks off the back of the box, goes with bar_back_gap (0 at 8)
    # ---------------- flip-up (whole screen + masking swings up on a top hinge) ----------------
    flip: bool = True               # False: the ring screws straight to the studs
    rib_inset: float = 3.0          # tube ring outer face, inside the image edge
    ledger_t: float = 19.05         # wall ledger (1x4)
    ledger_w: float = 88.9
    hinge_gap: float = 3.0          # hinge arms to ledger: two leaves of a 1-1/2 in piano hinge
    knuckle_r: float = 3.0          # EST piano hinge knuckle radius; the pivot sits this far in front of the ledger face
    # gas struts, hidden behind the screen inside the side tubes (RecPro 20 in, 120 lb: 508 mm open, 305 mm closed)
    strut_n: float = 534.0          # N each
    strut_open: float = 508.0
    strut_closed: float = 305.0
    strut_wall: float = 205.0       # wall pivot, below the hinge line
    strut_stile: float = 525.0      # pivot on the side tube, below the hinge line
    strut_stop: float = 60.0        # deg, open position the struts and the chain are set for
    swing_max: float = 90.0         # deg, swing the clearance check covers
    rest_x: tuple = (-20.0, -10.0)  # rests for the free edge of the side lids, in from the image edge
    frame_screws: bool = True       # 10 mm holes in the box for the screws from the ring into the screen frame
    park_gap: float = 8.0           # bar top sits this far outside the image at 16:9 (3 mm below the cover edge). 7 is enough at 113.8 in
    image_overlap: float = 3.5      # bar overlaps the image edge by this at a preset (firmware can go down to about 1.5)

    # ---------------- velvet covers (stealth) ----------------
    # front lids, wrapped in black velvet
    cover_t: float = 3.0            # printed lid
    box_h: float = 61.0             # top and bottom lids. The floor is the roller: 6 gap + 54 roll + 3 free + 3 wall = 66 mm off the image
    trim_w: float = 72.0            # side lids. The floor is the motor block, 72 mm outside the image
    cover_edge_gap: float = 5.0     # cover edge stays this far outside the image (projector shadow)
    trim_inner: float = 5.0         # side trim inner edge, from the image edge (no screen border to hide behind)
    velvet_gap: float = 1.5         # printed top and bottom lids stop this short of the side lids: room for the wrapped velvet

    # ---------------- joints between the printed parts ----------------
    # Two versions of the same machine. "bolted": M4 bolts between the box sections, M3 screws and bolts on the lids.
    # "printed": dovetail keys between the box sections, and lids that click on. All other dimensions are shared, so a change
    # to anything else in this file or in parts.py reaches both. build.py makes both unless you name one.
    joints: str = "bolted"
    # dovetail keys, running front to back: a section slides onto its neighbour from behind
    key_root: float = 5.5           # width where the key leaves the part
    key_tip: float = 10.5           # width at its far end
    key_len: float = 5.0
    key_gap: float = 0.2            # clearance on every face, EST: print the test pieces first
    lid_key_root: float = 4.5       # the same between two lids, superglued
    lid_key_tip: float = 8.5
    lid_key_len: float = 4.0
    # lids: a bevel along the front edge of the wall and a small rib inside it, both at 45 deg, pull the lid's flange tight
    # against the wall as it goes on. Spring fingers click behind the rib and keep it there.
    snap_flange_d: float = 17.0     # depth of the flange; its 45 deg end drops behind the rib
    snap_bevel: float = 2.0         # bevel on the outside of the wall, and the matching lip on the lid: finds its way on even 1 mm off
    snap_seat: float = 0.3          # the wall stops this short of the lid, so the bevel and the rib touch first
    snap_fit: float = 0.05          # gap at the 45 deg faces and between flange and wall
    snap_rib_h: float = 1.6         # how far the rib stands in from the wall (the roller needs 2 mm to come out)
    snap_rib_t: float = 2.0         # rib thickness, front to back
    clips_rail: int = 3             # spring fingers on each top or bottom lid
    clips_side: int = 2             # and on each side lid, whose inner edge sits on fastener dots as well
    clip_w: float = 30.0
    clip_t: float = 1.4
    clip_bite: float = 0.95         # how far a finger reaches in behind the rib
    clip_pull: float = 0.25         # the finger is printed this much too short, so it keeps pulling the lid home, EST
    petg_e: float = 2000.0          # N/mm2, EST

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
    # printed 20T pulley and idler, both flat side toward the room and flat side down on the bed
    tooth_gap: float = 0.10         # extra room beside and under each belt tooth: a 0.4 mm nozzle fills in about 0.05 of it
    flange_od: float = 15.6         # flat side; the belt's back runs at 13.5 mm across
    belt_zone: float = 6.5          # between the flanges, at the foot of the belt
    pulley_belt_from_outer: float = 4.5  # belt center from the flat side
    hub_od: float = 17.0            # room for an M3 nut and 2 mm outside it
    pulley_len: float = 18.5
    hub_in_wall: float = 1.5        # the hub reaches this far into the 23 mm hole of the motor wall
    set_screw_up: float = 5.9       # M3 x 6 set screw, above the hub's end
    shaft_flat: float = 4.5         # motor shaft across its flat (EST: the listing says D-cut, not how deep)
    shaft_fit: float = 0.15         # bore over shaft
    idler_w: float = 9.0
    idler_room: float = 18.0        # what the corner block keeps free for the idler (it is flange_od across)
    # idler bearings: 2 x 693ZZ (3 x 8 x 4) on an M3 x 20
    brg_od: float = 8.0
    brg_w: float = 4.0
    brg_fit: float = 0.1            # bore over bearing: thumb press; a drop of superglue if it comes out loose

    # ---------------- motor (StepperOnline 17HS16-2004S1) ----------------
    motor_w: float = 42.3
    motor_len: float = 40.0
    motor_boss_d: float = 22.0
    motor_boss_h: float = 2.0
    motor_shaft_len: float = 23.0   # listing: 23 mm shaft, 21 mm D-cut
    motor_hole_pitch: float = 31.0
    motor_wall_t: float = 5.0

    # ---------------- carriage, bar shoe ----------------
    sock_bot: float = 12.0          # bottom socket length on the track
    cheek_t: float = 10.0           # roller cheek: a slot for the axle nut and a 3 mm wall behind it
    carriage_raise: float = 29.45   # carriage center above the bar center: lifts the track and its idler clear of the border's edge
    plate_t: float = 8.0
    plate_gap: float = 2.0          # carriage plate to track face
    bar_past_image: float = 22.0    # the bar ends 2 mm past the fabric
    # printed shoes in the front and back slots of the track
    shoe_len: float = 14.0          # each slide shoe along the track; 2 per arm, 4 per carriage
    shoe_pitch: float = 32.0        # shoe centers along the track
    arm_t: float = 3.0              # slide carriage front arm (countersunk screws, flush)
    arm_gap: float = 0.5            # front arm to track face: the shoe neck bottoms on the arm, so the front shoes are fixed
    arm_t_back: float = 4.0         # back arm, with spring seats
    arm_gap_back: float = 1.2       # back arm to track face: leaves 0.8 mm for the springs to take up wear
    # back shoe springs: a 20 mm long 304 SS spring (0.4 mm wire, 5 mm OD) cut in half. McMaster 2006N203 fits the same
    # seat (10.5 mm long, 5.4 OD, 0.49 N/mm)
    shoe_spring_od: float = 5.0
    shoe_spring_free: float = 10.0  # one half
    shoe_spring_set: float = 5.0    # squeezed length
    shoe_spring_k: float = 0.5      # EST, from the wire and coil size: the listing gives no rate
    shoe_spring_seat: float = 1.5   # seat depth in the back arm
    shoe_spring_seat_d: float = 6.2 # and its diameter: room for springs up to 5.6 OD
    # slide shoe wear (EST from igus linear tests on anodized aluminum, 0.11 MPa, 0.34 m/s)
    wear_um_km: float = 13.0        # PETG/ABS class; iglidur i180 filament tested at ~0.8
    wear_allow: float = 0.4         # mm of wear per shoe the springs can take up (0.8 mm between front and back)
    move_len: float = 0.20          # m per move (16:9 to scope at 135 in is 0.225)
    plate_half_z: float = 27.0
    head_len: float = 40.0
    belt_insert: float = 18.0       # each belt end goes this far into the head
    shoe_flange_t: float = 4.0
    shoe_plug_len: float = 40.0     # plug of the bar shoe, in a socket in the end of the bar's core
    shoe_plug_y: float = 8.2
    shoe_plug_z: float = 23.6
    shoe_plug_fit: float = 0.25     # socket over plug, each side
    magnet_d: float = 6.0           # 6 x 3 mm N52 disc magnet for the hall home sensor
    magnet_h: float = 3.0
    magnet_up: float = 4.3          # magnet center above the carriage's lower end, in its back face
    hall_gap: float = 3.5           # magnet face to sensor face: the carriage slides past the sensor

    # ---------------- mask bar: a printed core with aluminum strips glued along its top and bottom edges ----------------
    # The strips do the work and the core holds them 28 mm apart. They come from 36 in sticks, butted end to end. A short
    # piece of strip in a pocket of the core backs each joint, and the joints of the two edges never line up.
    bar_h: float = 38.1             # outside height, 1-1/2 in
    bar_d: float = 12.7             # outside depth, 1/2 in: the width of the strips
    bar_back_gap: float = 11.0      # bar back face in front of the screen face (fabric runs behind the bar). 8 is enough at 113.8 in, 135 in needs 11
    strip_t: float = 4.7625         # 6061-T6511 flat bar, 3/16 x 1/2 in
    strip_len: float = 900.0        # full pieces, all trimmed to the same length (a 36 in stick is 914 +/- 13)
    splice_len: float = 66.0        # the piece behind each joint: two come from the offcut of a short piece
    strip_gap: float = 0.3          # joint between two strips, filled with epoxy
    bar_glue: float = 0.15          # glue line, EST
    bar_stiff: float = 0.95         # share of the full stiffness left with the glue, the joints and the core in pieces
                                    # (2D finite element model: 0.97 with glue in the joints, 0.94 with none)
    bar_float: float = 3.0          # the strips stop this far short of one bar shoe, which slides in the core
    core_d: float = 12.3            # core depth: always a little inside the strips
    core_max: float = 240.0         # longest core piece: fits a P2S
    core_joint: float = 130.0       # core piece with a pocket for a splice, at least this long
    splice_room: float = 0.3        # room under the splice, so the strips always come to rest on the core
    core_gap: float = 0.5           # each core piece is this much shorter than its place, so the row never comes out too long
    core_fill: float = 0.38         # share of solid plastic in a core printed with 3 walls and 15% infill, EST
    cradles: int = 11               # printed cradles that hold a bar in its bow while the glue sets

    # ---------------- roller (Rollease RTEA5T14, 2 in) ----------------
    tube_od: float = 50.8
    tube_wall: float = 1.5875
    tube_rib_gap: float = 18.0      # the tube has 4 pairs of ribs inside: gap for each pair in the end plugs and the axle ring
    tube_rib_h: float = 4.5         # depth of those gaps. The listing gives no rib size (the model draws them 2 mm high, EST)
    tube_cut: float = 1820.0        # long piece of a roller, from its spring end (6 ft); the axle and the spring reach 1000 mm in
    roll_plug_len: float = 200.0    # printed plug in the roller's joint, with four pieces of the bar's strip glued into it
    fabric_t: float = 0.6           # EST: 12 oz duvetyne
    roll_max_d: float = 54.0        # fabric roll at full stroke (handoff sizer)
    tube_past_image: float = 20.0   # tube and fabric run 20 mm past each image edge (W + 40)
    roller_gap: float = 6.0         # full roll to the screen frame edge (the top roller sags toward the frame). 5 is enough at 113.8 in
    flange_t: float = 1.5           # end plug flange, outside the tube
    cheek_gap: float = 3.0          # end plug to the corner block's cheek

    # ---------------- roller springs: one long torsion spring inside each tube, like a classic roller shade ----------------
    # McMaster 9662K44 compression spring stock, 36 in long, used whole: open coils, so they never rub on each
    # other. One end grips a cone on the tube's end plug, the other a cone on a dead M8 axle. Turning the roller
    # before the fabric goes on winds it up; the number of turns sets the pull. Same parts top and bottom.
    spr_len: float = 36 * 25.4
    spr_od: float = 0.75 * 25.4
    spr_wire: float = 0.080 * 25.4
    spr_rate: float = 1.3 * 4.448 / 25.4   # N/mm pulled straight, from the listing: gives the number of coils
    spr_grip: float = 4.0           # coils held on the cone at each end
    spr_tol: float = 0.10           # EST spread of the torque per turn
    turns_top: float = 4.5          # turns wound in with the mask parked. About one of them comes by itself, from
    turns_bot: float = 1.0          # pulling the fabric off the roll and up around the bar
    axle_d: float = 8.0             # M8 x 1 m threaded rod (spring end), M8 x 40 hex bolt (plain end)
    axle_len: float = 1000.0
    nut_af: float = 13.0            # M8 hex nut (and bolt head), across flats: sits in the cheek slot, so the axle can't turn
    nut_h: float = 6.5
    nut_slot: float = 7.1           # slot depth
    end_play: float = 1.1           # room for the roller to shift at each end: nut heights and the tube's length vary
    bearing_od: float = 22.0        # 608
    bearing_w: float = 7.0

    # ---------------- loads (from the corrected research doc, rev 27) ----------------
    bar_fittings: float = 1.6       # N, carriages, shoes, screws and tape on one bar, EST
    fabric_gsm: float = 271.0       # 12 oz duvetyne
    motor_hold_nm: float = 0.45
    current_bot: float = 0.65       # share of the rated current for moves, bottom and top motors
    current_top: float = 0.40
    friction: float = 4.5           # EST, N per corner on spring-loaded slide shoes (4 shoes, about 3 N each, mu 0.3)

    # ---------------- general ----------------
    clr: float = 0.2                # printed fit clearance per side

    # ================= derived =================
    def __post_init__(self):
        if self.joints not in ("bolted", "printed"):
            raise ValueError(f'joints has to be "bolted" or "printed", not "{self.joints}"')

    @property
    def keyed(self):
        """True for the version with printed joints."""
        return self.joints == "printed"

    @property
    def W(self):
        return self.frame_w - 2 * self.frame_border

    @property
    def H(self):
        return self.frame_h - 2 * self.frame_border

    @property
    def diag_in(self):
        return math.hypot(self.W, self.H) / 25.4

    # ---- upgrade to a bigger screen: what the first build was made for, and what the inserts add ----
    @property
    def grow_w(self):
        """Width of the inserts in the top and bottom."""
        d = self.frame_w - self.start_w
        return d if d >= self.insert_min else 0.0

    @property
    def grow_h(self):
        d = self.frame_h - self.start_h
        return d if d >= self.insert_min else 0.0

    def inserts(self, grow, longest):
        """Lengths of the insert pieces that fill grow."""
        n = math.ceil(grow / longest - 1e-9)
        return [grow / n] * n if n else []

    @property
    def travel(self):
        """Mask travel 16:9 to scope, plus the overlap and the park gap."""
        t = max(0.0, self.H - self.W / self.aspect_scope) / 2           # 0 if the screen is wider than scope already
        return t + self.image_overlap + self.park_gap

    @property
    def pitch_d(self):
        return 2 * self.teeth / math.pi

    # layout of the bottom-right corner (seen from the room)
    @property
    def x_t(self):
        """Track center x: as close to the image as the bar end allows. The roller's cheek sits behind the carriage."""
        return -(self.bar_past_image + self.shoe_flange_t + self.plate_t + self.plate_gap + self.ext / 2)

    @property
    def y_bar0(self):
        return self.bar_back_gap

    @property
    def y_t(self):
        """Track center depth = mask bar center depth."""
        return self.bar_back_gap + self.bar_d / 2

    @property
    def y_fabric(self):
        """Mask fabric plane: just behind the bar (the bar pocket wraps it); 6 mm off the screen face."""
        return self.bar_back_gap - 2.0

    @property
    def z_tb(self):
        """Track bottom end: a 12 mm socket just below the parked carriage."""
        return self.z_c0 - self.plate_half_z - 2.0 - self.sock_bot

    @property
    def z_te(self):
        return self.z_tb + self.track_len

    @property
    def z_p(self):
        """Motor and pulley at the inner (top) end of the bottom track, beside the image."""
        return self.z_te + 10.0                             # 1.5 mm between the pulley's hub and the track

    @property
    def z_i(self):
        """Idler at the outer (bottom) end of the track."""
        return self.z_tb - 1.0 - self.idler_room / 2

    @property
    def y_motor_face(self):
        # the pulley's hub points toward the motor and ends inside the hole in the motor wall
        return self.y_t - (self.pulley_len - self.pulley_belt_from_outer - self.hub_in_wall) - self.motor_wall_t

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
    def strip_run(self):
        """Length of the strips along one edge of a mask bar."""
        return self.bar_len - self.bar_float

    @property
    def core_h(self):
        """Height of the bar's printed core, between the strips."""
        return self.bar_h - 2 * (self.strip_t + self.bar_glue)

    @property
    def y_roller(self):
        """Roller behind the parked bar: full roll front on the fabric plane."""
        return self.y_fabric - self.roll_max_d / 2

    @property
    def z_roller(self):
        """Full roll top below the image edge by roller_gap."""
        return -self.roller_gap - self.roll_max_d / 2

    @property
    def tube_len(self):
        return self.W + 2 * self.tube_past_image

    @property
    def x_tube_end(self):
        return -self.tube_past_image

    @property
    def x_cheek_in(self):
        """Face of the corner block's cheek that looks at the roller."""
        return self.x_tube_end - self.flange_t - self.cheek_gap

    @property
    def x_corner_out(self):
        """Outermost x of the corner blocks (screw ear): level with the motor block's outer rib."""
        return self.x_t - self.motor_w / 2 - 4.5

    @property
    def z_pivot(self):
        """Where the moving hinge leaf sits: on the steel arms over the box."""
        return self.H - self.z_out + self.hinge_arm_t

    @property
    def y_pivot(self):
        """Just in front of the ledger face, so nothing that swings can reach the ledger."""
        return self.y_real_wall + self.ledger_t + self.knuckle_r

    @property
    def z_hinge(self):
        """Hinge axis: midway between the two leaves."""
        return self.z_pivot + self.hinge_gap / 2

    @property
    def y_real_wall(self):
        return self.y_shell - self.shell_t - self.wall_gap

    @property
    def carriage_front(self):
        """Frontmost y of the carriage."""
        return self.y_t + self.ext / 2 + self.arm_gap + self.arm_t

    @property
    def carriage_back(self):
        """Back face of the carriage (the magnet sits in it)."""
        return self.y_t - self.ext / 2 - self.arm_gap_back - self.arm_t_back

    @property
    def cover_back_y(self):
        """Back face of the covers: 2 mm clear of the carriage, the bar and the block sockets."""
        block_front = self.y_t + self.ext / 2 + self.clr + 4.0
        bar_front = self.bar_back_gap + self.bar_d
        return math.ceil(10 * (max(self.carriage_front, block_front, bar_front) + 1.6) - 1e-6) / 10       # up to the next 0.1 mm

    @property
    def z_hall(self):
        """Hall sensor center: in the front of the cheek's upper lip, above the slot for the roller axle."""
        return self.z_roller + self.nut_af / 2 + 0.15 + 3.7

    @property
    def hall_off(self):
        """Magnet center above the sensor center with the bar parked."""
        return self.z_c0 - self.plate_half_z + self.magnet_up - self.z_hall

    @property
    def shoe_screw_dy(self):
        """Bar shoe screws, either side of the track center."""
        return 8.0

    @property
    def shoe_screw_z(self):
        """Bar shoe screws: above the bar, so a driver can reach them past it."""
        return (self.z_bar_top_park + self.z_c0 + self.plate_half_z) / 2

    @property
    def bar_weight(self):
        """N: strips, splices, core, and what rides on the bar's ends."""
        n = sum(map(len, strip_joints(self)))
        alu = self.bar_d * self.strip_t * (2 * self.strip_run + n * self.splice_len) * 2.7e-6
        core = self.core_d * self.core_h * self.strip_run * self.core_fill * 1.27e-6
        return (alu + core) * 9.81 + self.bar_fittings

    # ---- roller spring ----
    @property
    def spr_d(self):
        """Mean coil diameter."""
        return self.spr_od - self.spr_wire

    @property
    def spr_id(self):
        return self.spr_od - 2 * self.spr_wire

    @property
    def spr_coils(self):
        """Coils in the full length, from the listed straight-pull rate (G = 80,000 N/mm2)."""
        return 80000 * self.spr_wire ** 4 / (8 * self.spr_d ** 3 * self.spr_rate)

    @property
    def spr_pitch(self):
        return self.spr_len / self.spr_coils

    @property
    def spr_torque(self):
        """N mm for each turn wound in (E = 197,000 N/mm2)."""
        return 197000 * self.spr_wire ** 4 / (10.8 * self.spr_d * (self.spr_coils - 2 * self.spr_grip))

    def spr_turns(self, top: bool, travel=0.0):
        return (self.turns_top if top else self.turns_bot) + 2 * travel / (math.pi * (self.roll_max_d + self.tube_od + 2 * self.fabric_t))

    def tension(self, top: bool, tol=0.0, travel=0.0):
        """Fabric pull, N. It rises as the mask comes out and winds the spring further. tol: -0.1 = weak spring."""
        r0, r1 = self.roll_max_d / 2, self.tube_od / 2 + self.fabric_t      # radius the fabric leaves at, parked and fully out
        r = r0 + (r1 - r0) * travel / self.travel_max
        return self.spr_torque * (1 + tol) * self.spr_turns(top, travel) / r

    @property
    def frame_face_to_wall(self):
        return self.frame_depth + self.screen_standoff

    @property
    def y_shell(self):
        """Inside face of the printed back. The tube sits on it."""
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
    def n_rail0(self):
        """Box sections along the top (or bottom) of the first build, corners included. 9 leave room for both hinges."""
        return max(9, math.ceil((self.W - self.grow_w - 2 * self.x_out) / self.shell_max))

    @property
    def seg_rail(self):
        return (self.W - self.grow_w - 2 * self.x_out) / self.n_rail0

    @property
    def rail_secs(self):
        """Lengths of the box sections along the bottom from its right end (along the top from its left end). The inserts
        go in just before the four sections at the far end, so they never split a hinge."""
        a = self.n_rail0 - 4
        return [self.seg_rail] * a + self.inserts(self.grow_w, self.shell_max) + [self.seg_rail] * (self.n_rail0 - a)

    @property
    def n_rail(self):
        return len(self.rail_secs)

    @property
    def n_side0(self):
        """Box sections along a side of the first build, between the corners. No joint may land behind a motor block."""
        span = self.H - self.grow_h - 2 * self.ring_in
        lo, hi = self.z_te - 44.0 - 8.0, self.z_p + self.motor_w / 2 + 14.0
        n = max(4, math.ceil(span / self.side_max))
        while any(lo < self.ring_in + j * span / n < hi for j in range(1, n)):
            n += 1
            if n > 40:
                raise ValueError("the frame is too low for two motor blocks one above the other")
        return n

    @property
    def seg_side(self):
        return (self.H - self.grow_h - 2 * self.ring_in) / self.n_side0

    @property
    def side_secs(self):
        """Lengths of the box sections along the right side from its lower end (along the left side from its upper end).
        The inserts go in right after the motor section."""
        a = 2
        return [self.seg_side] * a + self.inserts(self.grow_h, self.side_ins_max) + [self.seg_side] * (self.n_side0 - a)

    @property
    def n_side(self):
        return len(self.side_secs)

    @property
    def motor_seg(self):
        """Which side section (counted from the corner) carries the motor block."""
        return int((self.z_p - self.ring_in) // self.seg_side)

    def corner_holes(self, x1):
        """Holes in a corner section that ends at x1: (x of its screws into the ring, x of its screen frame screw)."""
        return (self.rib_inset + self.ring_w / 2, 100.0, x1 - 30.0), 65.0

    def motor_post(self, z1):
        """Middle of the rest for the side lid's free edge, in a motor section that ends at z1."""
        return z1 - 25.0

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
        k = int((self.hinge_len - self.hinge_arm_w - 5) // self.seg_rail)
        c = self.x_out + (1.5 + k / 2) * self.seg_rail
        a, b = c - self.hinge_len / 2, c + self.hinge_len / 2
        return [(a, b), (self.W - b, self.W - a)]

    @property
    def z_unit_bottom(self):
        return self.z_i - self.idler_room / 2 - 4.0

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


def strip_joints(p: P):
    """Where the strips of a mask bar meet, mm from the bar's right end: (edge toward the image, edge toward the roller).
    Both edges are cut the same way and laid in opposite directions, so their joints don't line up. If they came too close
    for the pieces of core behind them, the full pieces are cut a little shorter."""
    run, n = p.strip_run, math.ceil(p.strip_run / p.strip_len) - 1
    if n < 1:
        return [], []
    full = p.strip_len
    if run - n * full < p.core_joint:                       # the piece that fills up the edge comes out too short
        full = (run - p.core_joint) / n
    elif full - (run - n * full) < p.core_joint:            # or almost as long as a full one
        full = (run + p.core_joint) / (n + 1)
    a = [k * full for k in range(1, n + 1)]
    return a, [run - x for x in reversed(a)]


def strip_cuts(p: P):
    """Cut list of the strips: [(pieces, length, what for)] for both mask bars and both rollers."""
    a, b = strip_joints(p)
    cuts = [(4 * len(a), a[0], "mask bars, full pieces")] if a else []
    cuts.append((4, b[0] if b else p.strip_run, "mask bars, the piece that fills up each edge"))
    if a:
        cuts.append((4 * len(a), p.splice_len, "mask bars, behind the joints"))
    if tube_joint(p):
        cuts.append((8, p.roll_plug_len, "roller joints"))
    return cuts


def core_pieces(p: P):
    """The bar's printed core from its right end, as (start, end, kind). Kinds: "end" (socket for the bar shoe), "plain",
    and "image" or "roller" (pocket for a splice toward that edge)."""
    a, b = strip_joints(p)
    near = min([abs(x - y) for x in a for y in b] + [9e9])
    half = (near if near < p.core_joint + 40.0 else p.core_joint) / 2       # two of them meet where joints come close
    out, x = [], 0.0
    for at, kind in sorted([(j, "image") for j in a] + [(j, "roller") for j in b]) + [(p.strip_run + half, None)]:
        room = at - half - x
        if room > 1.0:
            n = math.ceil(room / p.core_max)
            out += [(x + k * room / n, x + (k + 1) * room / n, "plain") for k in range(n)]
        if kind:
            out.append((at - half, at + half, kind))
            x = at + half
    out[0], out[-1] = (*out[0][:2], "end"), (*out[-1][:2], "end")
    return out


def sticks(cuts, stick, kerf=3.0):
    """How many sticks to buy for a list of lengths: longest first, each into the first stick with room."""
    left = []
    for c in sorted(cuts, reverse=True):
        k = next((i for i, r in enumerate(left) if r >= c), None)
        if k is None:
            left.append(stick - c - kerf)
        else:
            left[k] -= c + kerf
    return len(left)


def between(a, joints, b):
    """Lengths of the pieces from a to b with joints in between."""
    ends = [a, *joints, b]
    return [y - x for x, y in zip(ends, ends[1:])]


def ring_joints0(p: P):
    """Where the ring's tubes are joined in the first build: (x along the bottom tube, z along the side tubes). The pieces
    come from 36 in sticks. The first joint of each end sits behind a joint of the box sections, so the screws at the ends
    of those sections go into its plug as well. What lies between is cut into equal pieces."""
    def split(a, b):
        n = math.ceil((b - a) / p.ring_stick)
        return [a + k * (b - a) / n for k in range(1, n)]
    x0, x1 = p.x_out + 3 * p.seg_rail, p.W - p.grow_w - p.x_out - 3 * p.seg_rail
    z0, z1 = p.ring_in + 2 * p.seg_side, p.H - p.grow_h - p.ring_in
    return (x0, *split(x0, x1), x1), (z0, *split(z0, z1))


def ring_joints(p: P):
    """The same with the inserts of an upgrade in: x along the bottom tube (the top one is the bottom one turned, so W - x),
    z along both sides. The last joint of the bottom and the first one of the sides are screwed and not glued. That is where
    they come apart."""
    def grown(joints, k, grow):
        cut = p.inserts(grow, p.ring_stick)
        return (*joints[:k + 1], *(joints[k] + sum(cut[:i + 1]) for i in range(len(cut))), *(j + grow for j in joints[k + 1:]))
    x, z = ring_joints0(p)
    return grown(x, len(x) - 1, p.grow_w) if x else x, grown(z, 0, p.grow_h) if z else z


def ring_cuts(p: P):
    """Lengths of the ring's tubes: (pieces of the top or bottom tube, pieces of a side tube from the bottom up)."""
    x, z = ring_joints(p)
    return between(p.rib_inset, x, p.W - p.rib_inset), between(p.ring_in, z, p.H - p.ring_in)


def tube_joint(p: P):
    """Joint of a roller tube, mm from its spring end (0 = one piece)."""
    return p.tube_cut if p.tube_len > p.tube_cut else 0.0


def bar_ei(p: P):
    """Stiffness of a mask bar in N mm2, bending up and down and front to back. Only the strips count."""
    a, z = p.bar_d * p.strip_t, (p.bar_h - p.strip_t) / 2
    return 2 * 69000 * (a * z * z + p.bar_d * p.strip_t ** 3 / 12) * p.bar_stiff, 2 * 69000 * p.strip_t * p.bar_d ** 3 / 12


def bend_per_n(p: P, roller=False):
    """Mid-span bend in mm for each N spread evenly along the mask bar (or the roller tube), ends free to pivot."""
    if not roller:
        return 5 * p.bar_len ** 3 / (384 * bar_ei(p)[0])
    L, i = p.tube_len, math.pi / 64 * (p.tube_od ** 4 - (p.tube_od - 2 * p.tube_wall) ** 4) * 1.08
    bend, x = 5 * L ** 3 / (384 * 69000 * i), tube_joint(p)
    if x:                                                   # the joint turns a little: only the four strips in it count, over 40 mm
        r = p.tube_od / 2 - p.tube_wall - 1.0 - p.strip_t / 2
        turn = x * (L - x) / (2 * L) / (69000 * 2 * p.bar_d * p.strip_t * r * r / 40.0)
        bend += turn * min(x, L - x) / 2
    return bend


def roller_weight(p: P):
    """N: 0.5 lb/ft tube, about 0.6 m of fabric, and the half of the spring and its axle that hangs in the tube."""
    m = p.tube_len / 1000
    return (0.744 * m + p.fabric_gsm / 1000 * 0.6 * m + 0.35 + (0.2 if tube_joint(p) else 0.0)) * 9.81       # 0.2 kg: the joint


def bar_bow(p: P, top: bool):
    """The bow a mask bar is glued up with, toward the image, so that it hangs straight: (load on the bar toward its roller
    in N, bow in mm at mid span, bend left over in mm). The bottom bar's weight adds to the fabric pull, the top one's works
    against it. The pull changes over the travel, so the bow is set for the middle of it."""
    own = (p.bar_weight - p.bar_fittings) * (-1 if top else 1)
    q0, q1 = p.tension(top) + own, p.tension(top, 0.0, p.travel) + own
    return (q0 + q1) / 2, (q0 + q1) / 2 * bend_per_n(p), abs(q1 - q0) / 2 * bend_per_n(p)


def bare_bar(p: P, top: bool):
    """Where the middle of a glued mask bar should stand against a straight line when it hangs by its ends with no fabric on
    it: + is above the line (mm)."""
    sag = (p.bar_weight - p.bar_fittings) * bend_per_n(p)
    return (-1 if top else 1) * bar_bow(p, top)[1] - sag


def fabric_bow(p: P):
    """How far the fabric can bow toward the screen at mid width with the mask fully in. It is stuck on in place, so it
    starts even; the slack comes from the bar and the roller bending a little as the pull changes (shallow arc)."""
    slack = max((p.tension(t, 0.0, p.travel) - p.tension(t)) / 2 for t in (True, False)) * (bend_per_n(p) + bend_per_n(p, True))
    free = p.travel + p.z_bar_c - p.z_roller
    return math.sqrt(3 * free * slack / 8), slack


def clip_forces(p: P, mu=0.2):
    """A spring finger on a lid that clicks on: (N/mm2 where it bends, N to push it over the rib, N to pull it straight back
    out, N at the lid's inner edge that does the same by tipping the lid). EST: plain bending, friction mu."""
    n = p.snap_flange_d + p.snap_rib_t - p.snap_rib_h + p.clip_bite / 2 - 1.0      # free length, from the chamfer at its root
    f = p.petg_e * p.clip_w * p.clip_t ** 3 * p.clip_bite / (4 * n ** 3)
    ramp, out = 1 / 1.7, f * (1 + mu) / (1 - mu)
    lever = (p.box_h - p.shell_t) / (p.snap_flange_d - 1.5)                         # inner edge against the rib, about the front of the wall
    return (1.5 * p.petg_e * p.clip_t * p.clip_bite / n ** 2, f * (ramp + mu) / (1 - mu * ramp), out,
            out / (1 + lever * ((1 - mu) / (1 + mu) - mu)))


def magnet_gauss(p: P, gap, off=0.0):
    """Field of the N52 home magnet along its axis at the hall element, 0.5 mm under the sensor face and off mm to the
    side: the two pole faces, summed."""
    n, m, r, z0 = 12, 24, p.magnet_d / 2, gap + 0.5
    b = 0.0
    for z, sign in ((z0, 1), (z0 + p.magnet_h, -1)):
        for i in range(n):
            ri = (i + 0.5) * r / n
            for j in range(m):
                t = 2 * math.pi * (j + 0.5) / m
                d2 = z * z + (ri * math.cos(t) - off) ** 2 + (ri * math.sin(t)) ** 2
                b += sign * z / d2 ** 1.5 * ri * (r / n) * (2 * math.pi / m)
    return 1.43e4 / (4 * math.pi) * b


def checks(p: P):
    """Engineering checks, returned as (name, value, ok, note)."""
    out = []
    r = p.pitch_d / 2 / 1000
    slot_sp = p.ext - 2 * p.belt_inset
    out.append(("Pulley pitch dia vs slot spacing (mm)", f"{p.pitch_d:.2f} vs {slot_sp:.2f}",
                abs(p.pitch_d - slot_sp) < 1.5, "handoff rule: within 1.5 mm"))
    out.append(("Mask travel needed (mm)", f"{p.travel:.1f}", True,
                f"16:9 to {p.aspect_scope}:1 plus {p.image_overlap} overlap and {p.park_gap} park gap"))
    out.append(("Carriage travel available (mm)", f"{p.travel_max:.1f}", p.travel_max >= p.travel,
                f"400 mm track covers screens to about {p.travel_max / (p.travel / p.diag_in):.0f} in"))
    # roller springs
    t0 = {top: p.tension(top) for top in (True, False)}                  # parked
    t1 = {top: p.tension(top, 0.0, p.travel) for top in (True, False)}   # masked in
    out.append(("Roller spring, pull for each turn wound in (N)", f"{p.spr_torque / (p.roll_max_d / 2):.1f}", True,
                f"{p.spr_torque / 1000:.3f} N m per turn, {p.spr_coils:.0f} coils (EST from the listed rate). "
                f"Parked, {p.turns_top:g} turns are wound in at the top and {p.turns_bot:g} at the bottom; about 1 of them "
                f"comes from pulling the fabric up to the bar"))
    out.append(("Fabric pull, top, parked / masked in (N)", f"{t0[True]:.1f} / {t1[True]:.1f}", True, f"{p.turns_top:g} turns"))
    out.append(("Fabric pull, bottom, parked / masked in (N)", f"{t0[False]:.1f} / {t1[False]:.1f}", p.tension(False, -p.spr_tol) >= 3.0,
                f"{p.turns_bot:g} turn{'' if p.turns_bot == 1 else 's'}; at least 3 N parked with a weak spring"))
    fab = p.fabric_gsm / 1e6 * p.tube_len / 1000 * (p.travel + 60) * 9.81
    hang = p.bar_weight + fab / 2
    up = p.tension(True, -p.spr_tol) - hang
    out.append(("Top bar held up on a power cut, weak spring (N spare)", f"{up:.1f}", up > 0,
                f"parked, where the pull is lowest: spring {t0[True]:.1f} N nominal, bar and fabric {hang:.1f} N"))
    m_top = p.spr_torque * p.spr_turns(True, p.travel)
    c = p.spr_d / p.spr_wire
    stress = 32 * m_top / (math.pi * p.spr_wire ** 3) * (4 * c * c - c - 1) / (4 * c * (c - 1))
    weak = 1783 / p.spr_wire ** 0.19
    out.append(("Roller spring stress at full travel, top (N/mm2)", f"{stress:.0f}", stress < 0.7 * weak,
                f"{stress / weak * 100:.0f}% of the tensile strength of the weakest spring wire grade (A227); it barely cycles, so it should not tire"))
    bore = p.spr_id * (1 - p.spr_turns(True, p.travel) / p.spr_coils)
    out.append(("Wound spring bore around the 9.5 mm sleeve on the axle (mm)", f"{bore:.1f}", bore >= 10.5, "the coils close up as it winds"))
    press = 2 * (m_top / (2 * 2 / 3 * p.nut_af / math.sqrt(3) / 2)) / (p.nut_h * p.nut_af / math.sqrt(3) / 2)
    out.append(("Axle nut on the slot walls (N/mm2, peak)", f"{press:.0f}", press < 18, "PETG yields near 45; the cross screw ties the slot together"))
    # belt loads per corner
    load_t = max(abs(hang - t0[True]), abs(hang + fab / 2 - t1[True])) / 2
    load_b = (p.bar_weight + t1[False]) / 2
    for name, load, cur in (("Bottom corner", load_b, p.current_bot), ("Top corner", load_t, p.current_top)):
        m = p.motor_hold_nm * 0.6 * cur / ((load + p.friction) * r)
        out.append((f"{name}, {cur * 100:.0f}% current: torque margin", f"{m:.2f}x", m >= 1.5,
                    f"worst load {load:.1f} N + {p.friction} N friction on {p.teeth}T"))
    # printed pulley, with the bottom motor pulling as hard as it can at its running current
    cur = max(p.current_bot, p.current_top)
    torque = p.motor_hold_nm * cur
    land, tooth = 2 * math.pi * (p.pitch_d / 2 - p.belt_pld - 0.2) / p.teeth - 1.16 - 2 * p.tooth_gap, torque / r / 5
    bend = 6 * tooth * p.belt_tooth_h / 2 / (p.belt_w * land ** 2)
    out.append(("Printed pulley teeth, motor stalled (N/mm2)", f"{bend:.0f}", bend < 22,
                f"{torque / r:.0f} N of belt pull at {cur * 100:.0f}% current on 5 of the 10 teeth the belt wraps, each {land:.2f} mm wide; PETG yields near 45"))
    half = math.sqrt(2.5 ** 2 - (p.shaft_flat - 2.5) ** 2)
    press = 3 * torque * 1000 / (p.pulley_len * half ** 2)
    out.append(("Shaft flat in the printed bore, motor stalled (N/mm2, peak)", f"{press:.0f}", press < 30,
                f"without the set screw's help; {press * load_b * r / torque:.0f} while it holds the mask"))
    # mask bars
    b, t = bar_bow(p, False), bar_bow(p, True)
    out.append(("Bow glued into the mask bars, bottom / top (mm)", f"{b[1]:.1f} / {t[1]:.1f}", True,
                f"toward the image, at mid span. The bar's weight and the fabric pull ({b[0]:.0f} / {t[0]:.0f} N) take it out"))
    out.append(("Test after gluing: bar hung by its ends, middle off a straight line, bottom / top (mm)",
                f"{bare_bar(p, False):+.1f} / {bare_bar(p, True):+.1f}", True, "no fabric on it yet, + is above the line, image side the right way round"))
    left = max(b[2], t[2])
    out.append(("Bend left over as the pull changes over the travel (+/- mm)", f"{left:.2f}", left <= p.bar_len / 5000,
                f"1 part in {p.bar_len / left:,.0f} of the bar's length; the bow is set for the middle of the travel"))
    m, lever = b[0] * p.bar_len / 8, p.bar_h - p.strip_t
    glue = lambda extra: (m + extra * p.bar_len / 4) / lever / (p.splice_len / 2 * p.bar_d)
    out.append(("Glue on the strip splices, 50 N push on the middle of a bar (N/mm2)", f"{glue(50):.1f}", glue(50) < 5,
                f"{glue(0):.1f} in normal use; epoxy on scuffed aluminum breaks near 15 (EST)"))
    walls = 1.2 * 4 * ((p.core_d - 1.2) * (p.core_h - 1.2)) ** 2 / (2 * (p.core_d + p.core_h - 2.4))
    tip = 1.13 * math.pi / p.bar_len * math.sqrt(bar_ei(p)[1] * 730 * walls) / m
    out.append(("Mask bar tipping over sideways, load it would take", f"{tip:.1f}x", tip >= 2, "the core's three printed walls resist the twist"))
    side = 5 * (p.bar_weight - p.bar_fittings) * math.sin(math.radians(p.strut_stop)) * p.bar_len ** 3 / (384 * bar_ei(p)[1])
    out.append(("Mask bar front to back, swung open and unsupported (mm)", f"{side:.0f}", True,
                f"it lies against the parked fabric roll instead, {p.bar_back_gap - p.y_fabric:.0f} mm behind it"))
    # roller sag
    kr, wr = bend_per_n(p, True), roller_weight(p)
    s0 = kr * (wr + t0[True])
    out.append(("Top roller, gap left to the screen frame when parked (mm)", f"{p.roller_gap - s0:.1f}", p.roller_gap - s0 >= 1.5, f"sags {s0:.1f} mm of the {p.roller_gap:.0f} mm"))
    free = p.z_roller - p.roll_max_d / 2 - (p.z_out + p.shell_t)
    s1 = kr * (wr - t0[False])
    out.append(("Bottom roller, gap left to the box wall when parked (mm)", f"{free - s1:.1f}", free - s1 >= 1.0, f"sags {s1:.1f} mm of the {free:.0f} mm"))
    bow, slack = fabric_bow(p)
    out.append(("Fabric bow toward the screen at mid width (mm)", f"{bow:.1f}", bow < p.y_fabric,
                f"gap {p.y_fabric:.1f} mm; {slack:.2f} mm of slack from the changing pull, with the fabric fitted in place"))
    g0, g1 = magnet_gauss(p, p.hall_gap, p.hall_off), magnet_gauss(p, p.hall_gap, p.hall_off - 2.0)
    out.append(("Home magnet at the hall sensor, parked (gauss)", f"{g0:.0f}", g0 >= 350,
                f"A3144 needs 70 to 350 G to switch; {g1:.0f} G at the soft stop, 2 mm on"))
    km = p.wear_allow * 1000 / p.wear_um_km
    out.append(("Slide shoe wear life, PETG (moves the springs take up)", f"{km * 1000 / p.move_len:,.0f}", True,
                f"EST: {p.wear_allow} mm at {p.wear_um_km} um/km, {p.move_len} m per move"))
    f = (p.shoe_spring_free - p.shoe_spring_set) * p.shoe_spring_k
    out.append(("Back shoe spring force (N each)", f"{f:.1f}", f <= 3.6, "EST, from the wire size; 2.7 with McMaster 2006N203"))
    out.append(("Surround depth in front of the screen (mm)", f"{p.cover_back_y + p.cover_t:.1f}", True, f"carriage front {p.carriage_front:.1f} mm"))
    out.append(("Mask bar length, shoe to shoe (mm)", f"{p.bar_len:.0f}", True, f"strips {p.strip_run:.0f}, one shoe slides"))
    x = tube_joint(p)
    out.append(("Roller tube length (mm)", f"{p.tube_len:.0f}", True, f"{x:.0f} from the spring end and {p.tube_len - x:.0f}, joined inside" if x else "one piece"))
    rail, side = ring_cuts(p)
    strips = [c for n, c, _ in strip_cuts(p) for _ in range(n)]
    longest = max([x or p.tube_len] + rail + side + strips)
    out.append(("Longest piece of metal (mm)", f"{longest:.0f}", longest <= 2438,
                f"the rollers. Ring tubes {max(rail + side):.0f} at most ({sticks(2 * rail + 2 * side, 914.4)} sticks of 36 in), "
                f"strips {max(strips):.0f} ({sticks(strips, 902.0)} sticks)"))
    out.append(("Belt cut length per corner (mm)", f"{p.belt_cut:.0f}", True,
                f"loop {p.belt_loop:.0f}, 4 corners = {4 * p.belt_cut / 1000:.2f} m"))
    wt = p.shell_t + 0.4
    out.append(("Mechanism below the image edge (mm)", f"{-p.z_unit_bottom:.1f}", -p.z_unit_bottom <= -p.z_out - wt - 1,
                f"velvet border {-p.z_out:.0f} mm top and bottom"))
    out.append(("Mechanism outside the side image edge (mm)", f"{-p.x_corner_out:.1f}", -p.x_corner_out <= -p.x_out - wt - 1,
                f"velvet border {-p.x_out:.0f} mm at the sides"))
    roll_back = p.y_roller - p.roll_max_d / 2 - 1.0
    out.append(("Roller back to the back of the box (mm)", f"{roll_back - p.y_wall:.1f}", roll_back - p.y_wall >= 3,
                "roller sits behind the parked bar, partly behind the screen face"))
    motor_back = p.y_motor_face - p.motor_len
    out.append(("Motor back to the back of the box (mm)", f"{motor_back - p.y_wall:.1f}", motor_back - p.y_wall >= 5,
                f"mounting face {-p.y_wall:.1f} mm behind the screen face"))
    out.append(("Front of the surround, off the wall (mm)", f"{p.cover_back_y + p.cover_t - p.y_real_wall:.0f}", True, "printed box on aluminum tube"))
    secs = p.rail_secs + p.side_secs
    out.append(("Longest box section (mm)", f"{max(secs):.0f}", max(secs) <= 330,
                f"{2 * len(secs)} sections: " + ", ".join(f"{2 * sum(abs(s - c) < 0.05 for s in secs)} of {c:.0f} mm" for c in sorted({round(s, 1) for s in secs}, reverse=True))))
    if p.keyed:
        bend, push, hold, tip = clip_forces(p)
        n = p.clips_rail
        out.append(("Lid fingers, stress while they click on (N/mm2)", f"{bend:.0f}", bend < 18, "bent across the printed layers, where PETG breaks near 25 to 30 (EST)"))
        out.append(("Top or bottom lid: push to click it on / pull straight off (N)", f"{n * push:.0f} / {n * hold:.0f}", n * hold > 20, f"{n} fingers, EST; one lid with its velvet weighs about 1 N"))
        out.append(("The same lid, pulled at its inner edge until it lets go (N)", f"{n * tip:.0f}", n * tip > 5, "EST; that is how the strips come off, after the screw at each end"))
    out.append(("Shortest box section with a motor block in it (mm)", f"{p.seg_side:.0f}", p.motor_seg == 1 and p.seg_rail >= 238, "a smaller frame than about 2000 x 1000 mm has no room for the hinges or the motor blocks"))
    return out


if __name__ == "__main__":
    p = P()
    for n, v, ok, note in checks(p):
        print(f"{'OK ' if ok else 'FAIL'} {n}: {v}  ({note})")
