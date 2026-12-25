# Slicer Wing

A 540 mm printed FPV wing for 6S, made for the Bambu Lab A1. Two one-piece carbon tubes run through the wings, the body and the power core that carries the motor.

**Open [docs/index.html](docs/index.html) in a browser** for the rotatable model, the exploded view, the animated build and the full manual. It works offline.

| | |
|---|---|
| Calculated top speed, APC 5x7.5E | 330 to 350 km/h |
| Calculated with the calmer 5.25x6.25E | 310 km/h |
| Ready to fly with 850 mAh, 540 g with 650 | 565 g |
| Calculated stall speed | 44 km/h |
| Calculated wing flutter speed | 400 to 500 km/h |
| Wing span, 7.3 dm² wing area | 540 mm |
| Stability margin, 8 % with 650 mAh | 10 % |
| Battery current at top speed | 62 A |

These are calculated values. The Slicer Wing has not been printed or flown yet. Work up to full throttle in steps.

## Safety

The 5x7.5E spins at about 35,000 rpm at top speed. APC limits thin-electric props of this size to 30,000 rpm and its Speed 400 class to 38,000. A burst prop throws its blades sideways. Go to full throttle only in the air, with nobody level with the prop disc. On the bench, take the prop off. Do your first flights with the 5.25x6.25E. It is calculated at 310 km/h, turns within APC's Speed 400 limit and pulls about 48 A.

## Print

One project per material, named after the material. All settings are inside. The `stl` folder holds the same parts for other slicers.

| Project | Plate | Parts | Time | Weight |
|---|---|---|---|---|
| [Slicer Wing - PLA Aero (LW-PLA)](print/Slicer%20Wing%20-%20PLA%20Aero%20%28LW-PLA%29.3mf) | 1 | Right wing | 7 h 02 min | 66 g |
| [Slicer Wing - PLA Aero (LW-PLA)](print/Slicer%20Wing%20-%20PLA%20Aero%20%28LW-PLA%29.3mf) | 2 | Left wing | 7 h 02 min | 66 g |
| [Slicer Wing - PLA Aero (LW-PLA)](print/Slicer%20Wing%20-%20PLA%20Aero%20%28LW-PLA%29.3mf) | 3 | 2 elevons, 2 fins | 3 h 59 min | 38 g |
| [Slicer Wing - PLA Basic](print/Slicer%20Wing%20-%20PLA%20Basic.3mf) | 1 | Body, canopy, nose | 3 h 42 min | 61 g |
| [Slicer Wing - PLA Basic](print/Slicer%20Wing%20-%20PLA%20Basic.3mf) | 2 | Power core, wing joiner, camera clip, 2 horns, 2 servo covers | 1 h 32 min | 31 g |

## Parts to buy

| Qty | Part | What to look for |
|---|---|---|
| 1 | Motor 2207, 1950 KV, 6S | 16x16 mm M3 mount, 5 mm shaft, 31 to 35 g. For example T-Motor Velox V2207 V3 1950 KV. The V2 is listed with a 4 mm shaft and does not fit the prop. |
| 2+ | Propeller APC 5.25x6.25E | For setup and first flights. You need the ring for a 5 mm shaft. |
| 2+ | Propeller APC 5x7.5E | The fast one. Buy spares. |
| 1 | ESC, 80 A, 6S, single | At most 50 x 24 x 9 mm. For example Foxeer Reaper 80A (48 x 22 x 5.5 mm). |
| 1 | Capacitor 1000 µF, 35 V | Low ESR. |
| 1 | SpeedyBee F405 Wing Mini | 37 x 26 x 14 mm. |
| 1 | DJI O4 Air Unit (Lite) | 30 x 30 x 6 mm unit, 13.4 x 12.4 x 16.5 mm camera. |
| 2 | Servo KST X08 Plus | The slot is cut for the X08 Plus and the X08 V6.0: case 23.5 x 8 x 16.8 mm, 29.5 mm over the mounting ears. The Plus has more reserve at 6 V (3.85 instead of 2.2 kg cm). Not the X08H, its ears sit differently. |
| 2 | Servo arm for KST, 15 teeth | Hole about 10.5 mm from the centre, for 1.5 mm wire. |
| 1 | Receiver | Small serial type, for example ELRS nano. |
| 1+ | Battery 6S, 650 to 860 mAh, 100 C or more | At most 66 x 46 x 31 mm, plug and cable not counted. Tattu R-Line V5 850 (60 x 30 x 45 mm, 145 g) fits and can slide 6 mm for balance. A 66 mm pack can only slide 2 mm. |
| 1 | Carbon tube 8 x 6 mm, 330 mm long | Pultruded or wrapped. One piece. |
| 1 | Carbon tube 5 x 3 mm, 290 mm long | One piece. |
| 4 | Carbon rod 3 mm, 18 mm long | Pins between fin and wing. |
| 2 | Carbon rod 3 mm, 40 mm long | Upright in the fin root. |
| 2 | Spring steel wire 1.0 mm, 227 mm long | Elevon hinges. |
| 2 | Steel wire 1.5 mm, about 90 mm long | Pushrods, 71 mm between the bends. |
| 5 | Threaded insert M3 x 4 mm | For a 4.0 mm hole. |
| 4 | Socket screw M3x10 | Motor. |
| 2 | Countersunk screw M3x6 | Wings. |
| 1 | Countersunk screw M3x8 | Canopy. |
| 2 | Button-head screw M3x6 | Nose. |
| 6 | Countersunk plastic screw M2x6 | Servo covers. |
|  | Small stuff | XT60 plug, 14 AWG wire, thin CA glue, hot glue, foam tape, hook-and-loop strip. |

## Build

**1. Bolt the motor to the power core**

You need: power core, motor, 4 screws M3x10, 1 threaded insert M3

- Press the insert into the small round boss on the core with a soldering iron at about 200 °C.
- Put the motor on the flat end face and fit the screws from the inside.
- The screws reach 4 mm into the motor. Check that they do not touch the windings.

**2. Solder the ESC to the motor**

You need: ESC, capacitor, solder

- Lead the three motor wires through the gap under the end face.
- Solder them to the ESC and add the capacitor at the power pads.
- Test the spin direction now, without a prop.

**3. Slide the core into the body**

You need: body, core with motor and ESC

- Push the core in from the front, motor first.
- It stops by itself when the tapered tail grips it and the motor sticks out at the back.
- Tape the ESC to the floor with thin foam tape.

**4. Lock it with the carbon tubes**

You need: tube 8x6x330, tube 5x3x290, wing joiner with 2 inserts M3

- Press an insert into each end of the joiner, flush with the bottom.
- Slide both tubes and the joiner through body and core. Centre them.
- The motor is now locked to the carbon.

**5. Fit the servos into the wings**

You need: 2 wings, 2 servos with arms, 2 covers, 6 screws M2x6

- Centre the servo electrically and fit the arm so it points straight up.
- Thread the cable through the tunnel to the wing root.
- Push the servo in from below. Its two mounting ears slide into the side pockets and hold it. Add a little hot glue so it cannot rattle.
- Screw the cover on flush with 3 screws.

**6. Glue on the fins**

You need: 2 fins, 4 carbon pins 3x18, 2 carbon rods 3x40, CA glue

- Try it without glue first. The tongue on the wing tip slides into the pocket of the fin and centres it. It sits right when the gap is closed all round.
- Glue the two pins into the wing tip, down to the bottom of their holes.
- Put glue on the tongue and the whole rim, press the fin on until the gap closes and hold it until it sets.
- Glue the 40 mm rod into the fin from below. It keeps the fin on even if a print layer cracks.

**7. Hang the elevons**

You need: 2 elevons, 2 horns, 2 spring steel wires 1.0 mm, 227 mm long

- Glue the horn into the elevon slot from above. Push until its foot sits flat: that sets the height and keeps it upright.
- Push the elevon forward onto the four hinge tabs.
- Slide the wire in through the hole in the fin. Bend the last 6 mm over and tape it down.
- The elevon has to drop under its own weight.

**8. Slide the wings on**

You need: 2 countersunk screws M3x6

- Feed the servo cable through the body first.
- Slide each wing over the tubes until it sits tight against the body.
- Fasten one screw per wing from below. Hand tight is enough.

**9. Connect the pushrods**

You need: 2 steel rods 1.5 mm, 71 mm from hole to hole

- Bend the ends so they fit without any play.
- With the servo centred, the elevon sits 1 mm above neutral.

**10. Install the flight controller**

You need: Wing Mini, receiver, soft foam tape

- Stick it to the floor in front of the tubes, arrow towards the nose.
- Connect battery lead, ESC, servos and receiver as in the wiring plan.

**11. Load the nose**

You need: nose with 2 inserts M3, O4 Lite, camera clip

- Push the camera in from behind until the lens sits in the front opening.
- Lock it with the clip through the side slot. The cable runs through the notch.
- Slide the video unit into its two rails.

**12. Attach the nose**

You need: 2 button-head screws M3x6

- Lead the video cable back to the flight controller and connect it.
- Push the nose into the body and fasten one screw per side.

**13. Battery and canopy**

You need: 6S battery, hook-and-loop strip, 1 countersunk screw M3x8

- Fix the battery with hook-and-loop strip on the floor.
- Hook the canopy under the front ring, lower it and fasten the screw.
- Balance the plane before you screw it shut.

**14. Prop on last**

You need: APC prop, ring for 5 mm shaft, lock nut M5

- Fit the prop only when everything else is set up and tested.
- The lettering faces the nose.
- From now on, treat the plane as live whenever a battery is connected.

## Wiring

- Connect the ESC signal to output S1 and the two servos to outputs from S3 upwards. S2 shares its timer with S1, so a servo does not work there next to a digital ESC signal ([output groups in the ArduPilot documentation](https://ardupilot.org/plane/docs/common-speedybeef405wing.html)).
- Set the servo voltage jumper of the Wing Mini to 6 V. The standard is 5 V, which costs the servos torque. The jumper can raise the video output to 6 V as well, so check it before you connect the O4.
- Check the video power voltage of the Wing Mini against the range printed in your O4 Lite manual before you connect it.
- Many 850 mAh packs come with an XT30 plug. The Slicer Wing pulls about 62 A, so change the pack to XT60.
- Keep receiver and GPS away from the carbon tubes. Under the canopy, behind the battery, works.

## Set up and fly

1. **Balance.** Support the wing 62 to 67 mm behind its leading edge, measured where the wing meets the body. Slide the battery until it sits level, then mark the battery position. A 650 mAh pack has to sit right at the front, against the nose. If the plane is still tail-heavy, add a few grams in the nose.
2. **Controls.** Set the flight controller to a flying-wing mixer. Pull back: both elevons go up. Roll right: the right elevon goes up. Start with 5 mm of travel each way for roll and 4 mm for pitch, measured at the inner end. Use half of that for fast passes.
3. **Trim.** Set both elevons 1 mm up for the first flight.
4. **No play.** Hold the servo arm and wiggle the elevon. Any click or slop invites flutter, so fix it before you fly.
5. **Fin test.** Hold the wing tip and push the top of each fin sideways with 1 kg, for example against a kitchen scale. That is about 1.5 times the calculated load at 350 km/h flying 10° sideways. Nothing may crack or move. Repeat it after every hard landing.
6. **Motor.** The prop sits behind the wing, with the lettering facing the nose. Check the spin direction without the prop: the air has to go backwards.
7. **Launch.** Launch at half throttle. The motor torque rolls the plane to the left, and at full throttle and launch speed the elevons can only just hold it. Add power once it is clearly flying. Use the launch mode of your flight controller, with a motor delay of at least half a second. Hold the plane by the body ahead of the wing, never near the prop, and throw it level into the wind.
8. **Speed steps.** Fly 50, 70 and 85 % throttle in level passes first. Land after each and check hinges, linkages and wing skin. If you hear buzzing, close the throttle and pull up gently.
9. **Full throttle.** Keep bursts under 10 seconds and let the motor cool in between. With the 5x7.5E the calculated current is 62 A, while motors of this size are listed with a peak of about 45 A. It can burn out. The battery allows about 30 seconds of full throttle in total.
10. **Landing.** Glide in with the motor stopped and land on grass. Stall is calculated at 44 km/h, so approach at about 60.

## Change the design

All sizes are in [params.py](params.py). `tools/rebuild.sh wing` builds the parts, checks collisions, writes the print projects, slices them and updates this page and the manual. It needs Blender and Bambu Studio on macOS.

## Onshape

[slicer.fs](onshape/slicer.fs) is an editable Onshape version of the whole Slicer Wing: all printed parts plus simplified stand-ins for the bought parts, built by one FeatureScript feature called "Slicer Wing". To use it, create a Feature Studio in an Onshape document, paste the file in, commit it, and add the feature to a Part Studio. You can change the wing tip distance, tube diameters, tube clearance, motor bolt circle and hinge wire diameter, switch part groups on or off, and drag the exploded view from 0 to 1.
The finished model is in this Onshape workspace: https://cad.onshape.com/documents/bca3ce3d92f1354bc95c5db1/w/27a6f8a13f5229bb6d4c909d/e/73ae1b2403437016e661b84d (opens only for accounts that have access to that document). The balance, speed and flutter figures and the Bambu projects belong to the default sizes only.
Not in the Onshape version yet: the tongue that centres each fin and the feet on the horns. For printing, use the Bambu projects or the STL files.
