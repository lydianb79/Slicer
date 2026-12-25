# Slicer Puller Plane

A 540 mm printed FPV plane for 6S with one motor in the front, made for the Bambu Lab A1. Same electronics as the [Slicer Wing](../wing/README.md), plus one more servo for the elevator.

**Open [docs/index.html](docs/index.html) in a browser** for the rotatable model, the exploded view, the animated build and the full manual. It works offline.

| | |
|---|---|
| Calculated top speed, APC 5x7.5E | 310 to 330 km/h |
| Calculated with the calmer 5.25x6.25E | 300 km/h |
| Ready to fly with 850 mAh, 582 g with 650 | 607 g |
| Calculated stall speed | 47 km/h |
| Calculated wing flutter speed | 690 to 840 km/h |
| Wing span, 6.8 dm² wing area | 540 mm |
| Stability margin, 10 % with 650 mAh | 11 % |
| Battery current at top speed | 64 A |

These are calculated values. The Slicer Puller Plane has not been printed or flown yet. Work up to full throttle in steps.

## Safety

The 5x7.5E spins at about 34,000 rpm at top speed. APC limits thin-electric props of this size to 30,000 rpm and its Speed 400 class to 38,000. A burst prop throws its blades sideways. Go to full throttle only in the air, with nobody level with the prop disc. On the bench, take the prop off. Do your first flights with the 5.25x6.25E. It is calculated at 300 km/h, turns within APC's Speed 400 limit and pulls about 52 A.

## Print

One project per material, named after the material. All settings are inside. The `stl` folder holds the same parts for other slicers.

| Project | Plate | Parts | Time | Weight |
|---|---|---|---|---|
| [Slicer Puller Plane - PLA Aero (LW-PLA)](print/Slicer%20Puller%20Plane%20-%20PLA%20Aero%20%28LW-PLA%29.3mf) | 1 | Right wing | 6 h 14 min | 60 g |
| [Slicer Puller Plane - PLA Aero (LW-PLA)](print/Slicer%20Puller%20Plane%20-%20PLA%20Aero%20%28LW-PLA%29.3mf) | 2 | Left wing | 6 h 14 min | 60 g |
| [Slicer Puller Plane - PLA Aero (LW-PLA)](print/Slicer%20Puller%20Plane%20-%20PLA%20Aero%20%28LW-PLA%29.3mf) | 3 | Tail | 4 h 23 min | 41 g |
| [Slicer Puller Plane - PLA Aero (LW-PLA)](print/Slicer%20Puller%20Plane%20-%20PLA%20Aero%20%28LW-PLA%29.3mf) | 4 | 2 ailerons, elevator | 2 h 05 min | 22 g |
| [Slicer Puller Plane - PLA Basic](print/Slicer%20Puller%20Plane%20-%20PLA%20Basic.3mf) | 1 | Body, canopy, elevator rod gauge | 2 h 58 min | 51 g |
| [Slicer Puller Plane - PLA Basic](print/Slicer%20Puller%20Plane%20-%20PLA%20Basic.3mf) | 2 | Chassis, wing joiner, 2 aileron horns, elevator horn, 2 servo covers | 2 h 44 min | 65 g |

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
| 3 | Servo KST X08 Plus | The slot is cut for the X08 Plus and the X08 V6.0: case 23.5 x 8 x 16.8 mm, 29.5 mm over the mounting ears. The Plus has more reserve at 6 V (3.85 instead of 2.2 kg cm). Not the X08H, its ears sit differently. |
| 3 | Servo arm for KST, 15 teeth | Hole about 10.5 mm from the centre, for 1.5 mm wire. |
| 1 | Receiver | Small serial type, for example ELRS nano. |
| 1+ | Battery 6S, 650 to 860 mAh, 100 C or more | At most 66 x 46 x 31 mm, plug and cable not counted. Tattu R-Line V5 850 (60 x 30 x 45 mm, 145 g) fits and can slide 7 mm for balance. A 66 mm pack can only slide 2 mm. |
| 1 | Carbon tube 8 x 6 mm, 300 mm long | Pultruded or wrapped. One piece. |
| 1 | Carbon tube 5 x 3 mm, 290 mm long | One piece. |
| 1 | Carbon tube 3 mm, 137 mm long | Bore 1.5 to 2 mm, so that the 1.5 mm wire fits inside. Elevator rod. |
| 2 | Spring steel wire 1.0 mm, 192 mm long | Aileron hinges. |
| 1 | Spring steel wire 1.0 mm, 219 mm long | Elevator hinge. |
| 2 | Steel wire 1.5 mm, about 90 mm long | Aileron rods, 65 mm between the bends. |
| 2 | Steel wire 1.5 mm, about 50 mm long | Ends of the elevator rod. |
| 7 | Threaded insert M3 x 4 mm | For a 4.0 mm hole. |
| 4 | Socket screw M3x10 | Motor. |
| 4 | Button-head screw M3x6 | Tail. |
| 2 | Countersunk screw M3x6 | Wings. |
| 1 | Countersunk screw M3x16 | Canopy. |
| 8 | Countersunk plastic screw M2x6 | 6 for the servo covers, 2 for the elevator servo. |
|  | Small stuff | XT60 plug, 14 AWG wire, thin CA glue, hot glue, foam tape, hook-and-loop strip. |

## Build

**1. Bolt the motor to the chassis**

You need: chassis, motor, 4 screws M3x10, 5 threaded inserts M3

- Press the inserts in with a soldering iron at about 200 °C: one into the round post behind the nose, two into each side at the rear end.
- Put the motor on the front face and fit the screws from the inside.
- The screws reach 4 mm into the motor. Check that they do not touch the windings.

**2. Fit the ESC and the video unit**

You need: ESC, capacitor, O4 Lite, thin foam tape, solder

- Lead the three motor wires through the gap under the motor and solder them to the ESC. Add the capacitor at the power pads.
- Test the spin direction now, without a prop.
- Tape the ESC to the floor. Press the video unit into the two rails above it until it clicks.
- Plug the camera cable into the video unit and leave the camera hanging.

**3. Glue the elevator rod in its gauge**

You need: printed gauge, carbon tube 3 mm, 137 mm long, 2 wires 1.5 mm, about 50 mm long

- Bend one end of each wire square and glue the straight ends 15 mm deep into the tube.
- Before the glue sets, lay the rod into the gauge: one bend goes down into the round hole, the other stands up in the slot.
- Pull both ends outwards against the stops and let it set. The floor is cut away under both tube ends, so the glue does not catch.
- The rod now measures 169 mm from hole to hole. The two round holes in the gauge are 65 mm apart, use them to bend the aileron rods.

**4. Elevator servo and flight controller**

You need: servo with arm, 2 screws M2x6, elevator rod, Wing Mini, receiver

- Centre the servo electrically and fit the arm so it points straight down. Hook the rod in.
- Lower the servo into its wall and fasten both ears.
- Stick the Wing Mini to the floor in front of the servo with soft foam tape, arrow towards the motor. Connect everything as in the wiring plan.

**5. Slide the chassis into the body**

You need: body, loaded chassis

- Push the chassis in from behind, motor first. The camera travels along on top.
- It stops by itself when the tapered nose grips it and the motor sticks out at the front.
- In flight the motor pulls it tighter into this seat.

**6. Lock it with the carbon tubes**

You need: tube 8x6x300, tube 5x3x290, wing joiner with 2 inserts M3

- Press an insert into each end of the joiner, flush with the bottom.
- Slide both tubes and the joiner through body and chassis. Centre them.
- The motor is now locked to the carbon.

**7. Set in the camera**

You need: O4 Lite camera

- Lower the camera into the open cockpit and push it forward until the lens sits in the front opening.
- Fold the spare cable behind it. The canopy holds the camera from behind later.

**8. Fit the servos into the wings**

You need: 2 wings, 2 servos with arms, 2 covers, 6 screws M2x6

- Centre the servo electrically and fit the arm so it points straight up.
- Thread the cable through the tunnel to the wing root.
- Push the servo in from below. Its two mounting ears slide into the side pockets and hold it. Add a little hot glue so it cannot rattle.
- Screw the cover on flush with 3 screws.

**9. Hang the ailerons**

You need: 2 ailerons, 2 horns, 2 spring steel wires 1.0 mm, 192 mm long

- Glue the horn into the aileron slot from above. Push until its foot sits flat: that sets the height and keeps it upright.
- Push the aileron forward onto the four hinge tabs.
- Slide the wire in from the wing root until it sits flush. The body keeps it from coming out later.
- The aileron has to drop under its own weight.

**10. Slide the wings on**

You need: 2 countersunk screws M3x6

- Feed the servo cable through the body first.
- Slide each wing over the tubes until it sits tight against the body.
- Fasten one screw per wing from below. Hand tight is enough.

**11. Connect the aileron rods**

You need: 2 steel rods 1.5 mm, 65 mm from hole to hole

- Bend the ends to the two round holes in the gauge, so they fit without any play.
- With the servo centred, the aileron lines up with the wing.

**12. Slide the tail on**

You need: tail, 4 button-head screws M3x6

- Lead the elevator rod through the tail and out of the slot in its belly.
- Push the tail forward until its collar sits in the body and the gap closes.
- Fasten two screws per side. They go through the tail into the chassis.

**13. Hang the elevator**

You need: elevator, elevator horn, spring steel wire 1.0 mm, 219 mm long

- Glue the horn into the elevator slot from below. Push until its foot sits flat.
- Hook the rod into the horn, then push the elevator forward onto the six hinge tabs.
- Slide the wire in from the side. Close both holes with a drop of thick CA on the elevator, not on the tabs.
- With the servo centred, the elevator sits 1 mm above neutral.

**14. Battery and canopy**

You need: 6S battery, hook-and-loop strip, 1 countersunk screw M3x16

- Fix the battery with hook-and-loop strip on the chassis.
- Slide the rear edge of the canopy under the front edge of the tail, lower the front and fasten the screw.
- Balance the plane before you screw it shut.

**15. Prop on last**

You need: APC prop, ring for 5 mm shaft, lock nut M5

- Fit the prop only when everything else is set up and tested.
- The lettering faces forward, away from the motor.
- From now on, treat the plane as live whenever a battery is connected.

## Wiring

- Connect the ESC signal to output S1 and the three servos to outputs from S3 upwards. S2 shares its timer with S1, so a servo does not work there next to a digital ESC signal ([output groups in the ArduPilot documentation](https://ardupilot.org/plane/docs/common-speedybeef405wing.html)).
- Set the servo voltage jumper of the Wing Mini to 6 V. The standard is 5 V, which costs the servos torque. The jumper can raise the video output to 6 V as well, so check it before you connect the O4.
- Check the video power voltage of the Wing Mini against the range printed in your O4 Lite manual before you connect it.
- Many 850 mAh packs come with an XT30 plug. The Puller pulls about 64 A, so change the pack to XT60.
- Keep receiver and GPS away from the carbon tubes. Under the canopy, behind the battery, works.

## Set up and fly

1. **Balance.** Support the wing 73 to 77 mm behind its leading edge, measured where the wing meets the body. Slide the battery until it sits level, then mark the battery position.
2. **Controls.** Set the flight controller to a normal plane with two ailerons and an elevator. Pull back: the elevator goes up. Roll right: the right aileron goes up and the left one down. Start with 5 mm of travel each way for the ailerons, measured at the inner end, and 4 mm for the elevator. Use half of that for fast passes.
3. **Trim.** Set the elevator 1 mm up and the ailerons level for the first flight.
4. **No play.** Hold the servo arms and wiggle the ailerons and the elevator. Any click or slop invites flutter, so fix it before you fly.
5. **Tail test.** Hold the body and push the top of the fin sideways with 1 kg, for example against a kitchen scale. Do the same upwards at each tip of the tail. That is about 1.5 times the calculated fin load and twice the tail load at 350 km/h with the air coming in 10° off. Nothing may crack or move. Repeat it after every hard landing.
6. **Motor.** The prop sits in front with the lettering facing forward. Check the spin direction without the prop: the air has to go backwards over the plane.
7. **Launch.** Launch at half throttle. The motor torque rolls the plane to the left, and at full throttle and launch speed the ailerons cannot hold it. Go above 60 % only when the plane is clearly faster, from about 80 km/h. Use the launch mode of your flight controller, with a motor delay of at least half a second. Hold the body from below, behind the wing, with the prop pointing away from you and everyone else, and throw it level into the wind.
8. **Video.** The camera looks through the prop disc. At low throttle you may see the blades in the picture. That is normal for a plane with the motor in front.
9. **Speed steps.** Fly 50, 70 and 85 % throttle in level passes first. Land after each and check hinges, linkages and wing skin. If you hear buzzing, close the throttle and pull up gently.
10. **Full throttle.** Keep bursts under 10 seconds and let the motor cool in between. With the 5x7.5E the calculated current is 64 A, while motors of this size are listed with a peak of about 45 A. It can burn out. The battery allows about 30 seconds of full throttle in total.
11. **Landing.** Glide in with the motor stopped and land on grass. Stall is calculated at 47 km/h, so approach at about 60. The prop is the first thing to touch the ground and will often break, so bring spares. Check the motor shaft after every landing.

## Change the design

All sizes are in [params.py](params.py). `tools/rebuild.sh puller` builds the parts, checks collisions, writes the print projects, slices them and updates this page and the manual. It needs Blender and Bambu Studio on macOS.

## Onshape

[slicer_puller.fs](onshape/slicer_puller.fs) is an editable Onshape version of the whole Slicer Puller Plane: all printed parts plus simplified stand-ins for the bought parts, built by one FeatureScript feature called "Slicer Puller Plane". To use it, create a Feature Studio in an Onshape document, paste the file in, commit it, and add the feature to a Part Studio. You can change the wing tip distance (240 to 300 mm; the ailerons and their hinges follow), tube diameters, tube clearance, motor bolt circle and hinge wire diameter, switch part groups on or off, and drag the exploded view from 0 to 1.
The finished model is in this Onshape workspace: https://cad.onshape.com/documents/bca3ce3d92f1354bc95c5db1/w/ef78ac075b6a58b059a68449/e/73ae1b2403437016e661b84d (opens only for accounts that have access to that document). The balance, speed and flutter figures and the Bambu projects belong to the default sizes only.
make_onshape.py writes slicer_puller.fs again from puller/params.py and onshape_template.fs. Functions that both planes share come from wing/onshape/onshape_template.fs.
Not in the Onshape version yet: the feet on the aileron horns and the gauge for the elevator rod. For printing, use the Bambu projects or the STL files.
