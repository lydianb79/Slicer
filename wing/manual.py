"""Texts, build steps, colours and parts list of the Slicer Wing manual. tools/docs.py turns this into docs/index.html and README.md."""
import numpy as np, params as P, bom
W, O, H, K, B, G = (.93, .94, .96), (.93, .29, .06), (.17, .19, .23), (.10, .47, .86), (.06, .06, .07), (.66, .69, .73)
NAME, SPAN, OTHER = 'Slicer Wing', '540 mm', ('Slicer Puller Plane', 'puller')
BATTERY = ((145, 88), (120, 84))                             # mass g, position of the 850 and the 650 pack
LEAD = 'A 540 mm printed FPV wing built around two carbon tubes and one 5-inch prop.'
WHAT = 'The Slicer Wing is a tailless pusher. The camera looks forward from clean air, the battery sits in the middle, and the motor pushes from the back.'
HOLDS = 'Two one-piece carbon tubes run through left wing, body, power core, body and right wing. The motor is bolted to the power core, so its push goes straight into the carbon. The core cannot leave the body while the tubes are in, and the tubes cannot slide out once the wings are screwed on.</p><p>Every glued part finds its place by itself: a tongue centres each fin, and a foot sets each horn.'
SETTINGS = 'Wings: 3 walls and 4 % gyroid, with 25 to 35 % around the spar root, servo and fin pins. Body: 2 walls. Power core: 6 walls and 45 %.</p><p>Keep the 3 wing walls. With 2 walls the calculated flutter speed drops close to top speed.'
SAMPLE = ('fins (pair)', 2, 'one fin')                        # part to print first with a new filament
SERVOS = ('2 servos', 'left and right')
README = 'A 540 mm printed FPV wing for 6S, made for the Bambu Lab A1. Two one-piece carbon tubes run through the wings, the body and the power core that carries the motor.'
NOTE650 = ' A 650 mAh pack has to sit right at the front, against the nose. If the plane is still tail-heavy, add a few grams in the nose.'
HOME = dict(yaw=142, pitch=26, dist=820, t=[178, 0, 10]); XRAY = ['shell', 'canopy', 'nose', 'wing', 'fin']
NAMES = {'wing_R': 'right wing', 'wing_L': 'left wing', 'elevon': ('elevon', 'elevons'), 'fin': ('fin', 'fins'), 'shell': 'body', 'canopy': 'canopy', 'nose': 'nose', 'core': 'power core', 'joiner': 'wing joiner', 'cam_clip': 'camera clip', 'horn': ('horn', 'horns'), 'cover': ('servo cover', 'servo covers')}
# name: colour, explode offset, label
C = {'wing': (W, (0, 120, 0), 'Wing'), 'elevon': (O, (85, 120, 0), 'Elevon'), 'fin': (O, (20, 205, 0), 'Fin'), 'cover': (W, (0, 120, -62), 'Servo cover'), 'horn': (K, (85, 120, 42), 'Elevon horn'),
 'nose': (O, (-95, 0, 0), 'Nose'), 'shell': (H, (0, 0, 0), 'Body'), 'canopy': (H, (0, 0, 105), 'Canopy'), 'core': (K, (105, 0, 48), 'Power core'), 'joiner': (K, (0, 0, -62), 'Wing joiner'), 'cam_clip': (K, (-55, 0, 0), None),
 'camera': (B, (-155, 0, 0), 'Camera'), 'o4': ((.35, .37, .4), (-50, 0, -48), 'O4 Lite video unit'), 'battery': ((.93, .74, .12), (0, 0, 58), '6S battery'), 'fc': ((.07, .42, .25), (0, 0, 50), 'Wing Mini'), 'esc': ((.42, .16, .5), (30, 0, -50), 'ESC'),
 'motor': (G, (160, 0, 48), 'Motor'), 'prop': (B, (195, 0, 48), 'Propeller'), 'nut': (G, (222, 0, 48), None), 'spar_main': (B, (0, 0, -62), 'Main spar, 8 mm'), 'spar_rear': (B, (0, 0, -62), 'Rear spar, 5 mm'), 'servo': ((.16, .18, .5), (0, 120, -36), 'Servo'),
 'rod': (G, (40, 120, 62), 'Pushrod'), 'wire': (G, (85, 300, 0), 'Hinge wire'), 'pins': (B, (10, 165, 0), None), 'finrod': (B, (20, 205, -65), None), 'screw_wing': (G, (0, 120, -90), None), 'screw_canopy': (G, (0, 0, 135), None), 'screw_nose': (G, (-60, 40, 0), None), 'screws_motor': (G, (125, 0, 48), None)}
wingset = ['wing', 'servo', 'cover', 'elevon', 'horn', 'wire', 'fin', 'pins', 'finrod', 'rod']
rodL = P.xle(P.ARM_Y)+P.HINGE*P.chord(P.ARM_Y)-(P.SERVO_X0+P.SERVO_SHAFT); wireL = 211*np.hypot(1, P.SWEEP-P.HINGE*P.DC)
STEPS = [
 dict(title='Bolt the motor to the power core', add=['core', 'motor', 'screws_motor'], move={'motor': [70, 0, 0, 0, .5], 'screws_motor': [-60, 0, 0, .55, .5]}, cam=[125, 28, 330, [245, 0, 0]], need='power core, motor, 4 screws M3x10, 1 threaded insert M3',
  text=['Press the insert into the small round boss on the core with a soldering iron at about 200 °C.', 'Put the motor on the flat end face and fit the screws from the inside.', 'The screws reach 4 mm into the motor. Check that they do not touch the windings.']),
 dict(title='Solder the ESC to the motor', add=['esc'], move={'esc': [-80, 0, -10, 0, .8]}, cam=[140, 38, 360, [235, 0, 0]], need='ESC, capacitor, solder',
  text=['Lead the three motor wires through the gap under the end face.', 'Solder them to the ESC and add the capacitor at the power pads.', 'Test the spin direction now, without a prop.']),
 dict(title='Slide the core into the body', add=['shell'], ghost=['shell'], move={b: [-215, 0, 0, .1, 1] for b in ('core', 'motor', 'screws_motor', 'esc')}, cam=[140, 26, 560, [150, 0, 0]], dur=6, need='body, core with motor and ESC',
  text=['Push the core in from the front, motor first.', 'It stops by itself when the tapered tail grips it and the motor sticks out at the back.', 'Tape the ESC to the floor with thin foam tape.']),
 dict(title='Lock it with the carbon tubes', add=['spar_main', 'spar_rear', 'joiner'], ghost=['shell'], move={'spar_main': [0, 300, 0, 0, .55], 'spar_rear': [0, 300, 0, .3, .55], 'joiner': [0, 190, 0, .6, .5]}, cam=[150, 34, 680, [190, 30, 0]], dur=6, need='tube 8x6x330, tube 5x3x290, wing joiner with 2 inserts M3',
  text=['Press an insert into each end of the joiner, flush with the bottom.', 'Slide both tubes and the joiner through body and core. Centre them.', 'The motor is now locked to the carbon.']),
 dict(title='Fit the servos into the wings', add=['wing', 'servo', 'cover'], only=['wing', 'servo', 'cover'], right=1, move={'servo': [0, 0, -60, 0, .55], 'cover': [0, 0, -60, .6, .5]}, cam=[150, -32, 470, [205, 130, 0]], dur=6, need='2 wings, 2 servos with arms, 2 covers, 6 screws M2x6',
  text=['Centre the servo electrically and fit the arm so it points straight up.', 'Thread the cable through the tunnel to the wing root.', 'Push the servo in from below. Its two mounting ears slide into the side pockets and hold it. Add a little hot glue so it cannot rattle.', 'Screw the cover on flush with 3 screws.']),
 dict(title='Glue on the fins', add=['fin', 'pins', 'finrod'], only=wingset, right=1, move={'pins': [0, 50, 0, 0, .5], 'fin': [0, 95, 0, .3, .5], 'finrod': [0, 0, -60, .8, .4]}, cam=[120, 24, 480, [240, 210, 20]], need='2 fins, 4 carbon pins 3x18, 2 carbon rods 3x40, CA glue',
  text=['Try it without glue first. The tongue on the wing tip slides into the pocket of the fin and centres it. It sits right when the gap is closed all round.', 'Glue the two pins into the wing tip, down to the bottom of their holes.', 'Put glue on the tongue and the whole rim, press the fin on until the gap closes and hold it until it sets.', 'Glue the 40 mm rod into the fin from below. It keeps the fin on even if a print layer cracks.']),
 dict(title='Hang the elevons', add=['elevon', 'horn', 'wire'], only=wingset, right=1, move={'horn': [75, 0, 40, 0, .4], 'elevon': [75, 0, 0, .3, .45], 'wire': [60, 220, 0, .65, .6]}, cam=[52, 30, 520, [260, 175, 0]], dur=7, need=f'2 elevons, 2 horns, 2 spring steel wires 1.0 mm, {wireL+8:.0f} mm long',
  text=['Glue the horn into the elevon slot from above. Push until its foot sits flat: that sets the height and keeps it upright.', 'Push the elevon forward onto the four hinge tabs.', 'Slide the wire in through the hole in the fin. Bend the last 6 mm over and tape it down.', 'The elevon has to drop under its own weight.']),
 dict(title='Slide the wings on', add=['screw_wing'], move={**{b: [0, 190, 0, 0, .75] for b in wingset if b != 'rod'}, 'screw_wing': [0, 0, -60, .8, .4]}, cam=[158, -26, 1150, [210, 0, 0]], dur=6, need='2 countersunk screws M3x6',
  text=['Feed the servo cable through the body first.', 'Slide each wing over the tubes until it sits tight against the body.', 'Fasten one screw per wing from below. Hand tight is enough.']),
 dict(title='Connect the pushrods', add=['rod'], move={'rod': [0, 0, 55, 0, .8]}, cam=[125, 42, 420, [225, 100, 10]], need=f'2 steel rods 1.5 mm, {rodL:.0f} mm from hole to hole',
  text=['Bend the ends so they fit without any play.', 'With the servo centred, the elevon sits 1 mm above neutral.']),
 dict(title='Install the flight controller', add=['fc'], ghost=['shell'], move={'fc': [0, 0, 75, 0, .8]}, cam=[150, 48, 420, [150, 0, 0]], need='Wing Mini, receiver, soft foam tape',
  text=['Stick it to the floor in front of the tubes, arrow towards the nose.', 'Connect battery lead, ESC, servos and receiver as in the wiring plan.']),
 dict(title='Load the nose', add=['nose', 'camera', 'cam_clip', 'o4'], only=['nose', 'camera', 'cam_clip', 'o4'], ghost=['nose'], move={'camera': [75, 0, 0, 0, .5], 'cam_clip': [0, 45, 0, .45, .3], 'o4': [75, 0, 0, .65, .5]}, cam=[130, 24, 230, [30, 0, 0]], dur=6, need='nose with 2 inserts M3, O4 Lite, camera clip',
  text=['Push the camera in from behind until the lens sits in the front opening.', 'Lock it with the clip through the side slot. The cable runs through the notch.', 'Slide the video unit into its two rails.']),
 dict(title='Attach the nose', add=['screw_nose'], move={**{b: [-85, 0, 0, 0, .7] for b in ('nose', 'camera', 'cam_clip', 'o4')}, 'screw_nose': [0, 45, 0, .8, .35]}, cam=[150, 20, 430, [70, 0, 0]], need='2 button-head screws M3x6',
  text=['Lead the video cable back to the flight controller and connect it.', 'Push the nose into the body and fasten one screw per side.']),
 dict(title='Battery and canopy', add=['battery', 'canopy', 'screw_canopy'], move={'battery': [0, 0, 80, 0, .5], 'canopy': [-4, 0, 80, .5, .5], 'screw_canopy': [0, 0, 60, 1.0, .25]}, cam=[148, 30, 560, [130, 0, 0]], dur=6, need='6S battery, hook-and-loop strip, 1 countersunk screw M3x8',
  text=['Fix the battery with hook-and-loop strip on the floor.', 'Hook the canopy under the front ring, lower it and fasten the screw.', 'Balance the plane before you screw it shut.']),
 dict(title='Prop on last', add=['prop', 'nut'], move={'prop': [70, 0, 0, 0, .6], 'nut': [80, 0, 0, .5, .5]}, cam=[48, 22, 720, [210, 0, 10]], need='APC prop, ring for 5 mm shaft, lock nut M5',
  text=['Fit the prop only when everything else is set up and tested.', 'The lettering faces the nose.', 'From now on, treat the plane as live whenever a battery is connected.'])]
BOM = bom.MOTOR+bom.SERVO(2)+[('1+', 'Battery 6S, 650 to 860 mAh, 100 C or more', 'At most 66 x 46 x 31 mm, plug and cable not counted. Tattu R-Line V5 850 (60 x 30 x 45 mm, 145 g) fits and can slide 6 mm for balance. A 66 mm pack can only slide 2 mm.'),
 ('1', 'Carbon tube 8 x 6 mm, 330 mm long', 'Pultruded or wrapped. One piece.'),
 ('1', 'Carbon tube 5 x 3 mm, 290 mm long', 'One piece.'),
 ('4', 'Carbon rod 3 mm, 18 mm long', 'Pins between fin and wing.'),
 ('2', 'Carbon rod 3 mm, 40 mm long', 'Upright in the fin root.'),
 ('2', f'Spring steel wire 1.0 mm, {wireL+8:.0f} mm long', 'Elevon hinges.'),
 ('2', 'Steel wire 1.5 mm, about 90 mm long', f'Pushrods, {rodL:.0f} mm between the bends.'),
 ('5', 'Threaded insert M3 x 4 mm', 'For a 4.0 mm hole.'),
 ('4', 'Socket screw M3x10', 'Motor.'),
 ('2', 'Countersunk screw M3x6', 'Wings.'),
 ('1', 'Countersunk screw M3x8', 'Canopy.'),
 ('2', 'Button-head screw M3x6', 'Nose.'),
 ('6', 'Countersunk plastic screw M2x6', 'Servo covers.')]+bom.SMALL
WIRING = bom.WIRING('two', 'The Slicer Wing')
CHECK = [('Balance', 'Support the wing __CG__ mm behind its leading edge, measured where the wing meets the body. Slide the battery until it sits level, then mark the battery position.'+NOTE650),
 ('Controls', 'Set the flight controller to a flying-wing mixer. Pull back: both elevons go up. Roll right: the right elevon goes up. Start with 5 mm of travel each way for roll and 4 mm for pitch, measured at the inner end. Use half of that for fast passes.'),
 ('Trim', 'Set both elevons 1 mm up for the first flight.'),
 ('No play', 'Hold the servo arm and wiggle the elevon. Any click or slop invites flutter, so fix it before you fly.'),
 ('Fin test', 'Hold the wing tip and push the top of each fin sideways with 1 kg, for example against a kitchen scale. That is about 1.5 times the calculated load at 350 km/h flying 10° sideways. Nothing may crack or move. Repeat it after every hard landing.'),
 ('Motor', 'The prop sits behind the wing, with the lettering facing the nose. Check the spin direction without the prop: the air has to go backwards.'),
 ('Launch', 'Launch at half throttle. The motor torque rolls the plane to the left, and at full throttle and launch speed the elevons can only just hold it. Add power once it is clearly flying. Use the launch mode of your flight controller, with a motor delay of at least half a second. Hold the plane by the body ahead of the wing, never near the prop, and throw it level into the wind.')]+bom.SPEED+[
 ('Landing', 'Glide in with the motor stopped and land on grass. Stall is calculated at __STALL__ km/h, so approach at about 60.')]
