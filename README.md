# Slicer

A 540 mm printed FPV wing for 6S, made for the Bambu Lab A1. Two one-piece carbon tubes run through the wings, the body and the power core that carries the motor.

**Open [docs/index.html](docs/index.html) in a browser** for the rotatable model, the exploded view, the animated build and the full manual. It works offline.

| | |
|---|---|
| calculated top speed, APC 5x7.5E | 330 to 350 km/h |
| calculated with the calmer 5.25x6.25E | 310 km/h |
| ready to fly with 850 mAh, 535 g with 650 | 560 g |
| calculated stall speed | 44 km/h |
| calculated wing flutter speed | 410 to 510 km/h |
| wing span, 7.3 dm² wing area | 540 mm |
| stability margin, 8 % with 650 mAh | 10 % |
| battery current at top speed | 62 A |

These are calculated values. Slicer has not been printed or flown yet. Work up to full throttle in steps.

## Safety

The 5x7.5E prop spins at about 35,000 rpm, above the 30,000 rpm that APC allows for thin-electric props of this size. It can burst and throw its blades sideways. Go to full throttle only in the air, with nobody level with the prop disc, and take the prop off for bench work. Start with the 5.25x6.25E. At full throttle the 5x7.5E also pulls about 62 A, more than the 45 A peak that motors of this size are listed with. Keep bursts under 10 seconds.

## Print

| Project | Plate | Parts | Filament | Time | Weight |
|---|---|---|---|---|---|
| [Slicer_1_LW-PLA_wings_tail.3mf](print/Slicer_1_LW-PLA_wings_tail.3mf) | 1 | Right wing | PLA Aero | 6 h 56 min | 66 g |
| [Slicer_1_LW-PLA_wings_tail.3mf](print/Slicer_1_LW-PLA_wings_tail.3mf) | 2 | Left wing | PLA Aero | 6 h 55 min | 66 g |
| [Slicer_1_LW-PLA_wings_tail.3mf](print/Slicer_1_LW-PLA_wings_tail.3mf) | 3 | 2 elevons, 2 fins | PLA Aero | 3 h 42 min | 37 g |
| [Slicer_2_PLA_body_core.3mf](print/Slicer_2_PLA_body_core.3mf) | 1 | Body, canopy, nose | PLA Basic | 3 h 42 min | 61 g |
| [Slicer_2_PLA_body_core.3mf](print/Slicer_2_PLA_body_core.3mf) | 2 | Power core, joiner, camera clip, 2 horns, 2 servo covers | PLA Basic | 1 h 24 min | 29 g |

All settings are in the projects. The `stl` folder holds the same parts for other slicers.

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
| 2 | Servo KST X08 V6 or same size | 23.5 x 8 x 16.8 mm, metal gears, no play. Do not save money here. |
| 1 | Receiver | Small serial type, for example ELRS nano. |
| 1+ | Battery 6S, 650 to 860 mAh, 100 C or more | At most 66 x 46 x 31 mm, plug and cable not counted. Tattu R-Line V5 850 (60 x 30 x 45 mm, 145 g) fits and can slide 6 mm for balance. A 66 mm pack can only slide 2 mm. |
| 1 | Carbon tube 8 x 6 mm, 330 mm long | Pultruded or wrapped. One piece. |
| 1 | Carbon tube 5 x 3 mm, 290 mm long | One piece. |
| 4 | Carbon rod 3 mm, 17 mm long | Pins for the fins. |
| 2 | Spring steel wire 1.0 mm, 227 mm long | Elevon hinges. |
| 2 | Steel wire 1.5 mm, about 90 mm long | Pushrods, 69 mm between the bends. |
| 5 | Threaded insert M3 x 4 mm | For a 4.0 mm hole. |
| 4 | Socket screw M3x10 | Motor. |
| 2 | Countersunk screw M3x6 | Wings. |
| 1 | Countersunk screw M3x8 | Canopy. |
| 2 | Button-head screw M3x6 | Nose. |
| 4 | Countersunk plastic screw M2x6 | Servo covers. |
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

You need: 2 wings, 2 servos, 2 covers, 4 screws M2x6

- Centre the servo electrically and fit the arm so it points straight up.
- Thread the cable through the tunnel to the wing root.
- Fix the servo with a little hot glue. Screw the cover on flush.

**6. Glue on the fins**

You need: 2 fins, 4 carbon pins 3x17, thin CA glue

- Glue two pins into the wing tip.
- Push the fin on and glue it. The fin points up and stands square to the wing.

**7. Hang the elevons**

You need: 2 elevons, 2 horns, 2 spring steel wires 1.0 mm, 227 mm long

- Glue the horn into the elevon slot from below.
- Push the elevon forward onto the four hinge tabs.
- Slide the wire in through the hole in the fin. Bend the last 6 mm over and tape it down.
- The elevon has to drop under its own weight.

**8. Slide the wings on**

You need: 2 countersunk screws M3x6

- Feed the servo cable through the body first.
- Slide each wing over the tubes until it sits tight against the body.
- Fasten one screw per wing from below. Hand tight is enough.

**9. Connect the pushrods**

You need: 2 steel rods 1.5 mm, 69 mm from hole to hole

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

Balance the wing 62 to 67 mm behind its leading edge, measured where the wing meets the body. A 650 mAh pack has to sit right at the front, against the nose. Wiring, control setup and first flights are in the manual.

## Change the design

All sizes are in [cad/params.py](cad/params.py). `scripts/rebuild.sh` builds the parts, checks collisions, writes the print projects, slices them and updates this page and the manual. It needs Blender and Bambu Studio on macOS.

## Onshape

[slicer.fs](cad/onshape/slicer.fs) is an editable Onshape version of the whole plane: all printed parts plus simplified stand-ins for the bought parts, built by one FeatureScript feature called "Slicer FPV wing". To use it, create a Feature Studio in an Onshape document, paste the file in, commit it, and add the feature to a Part Studio. You can change the wing tip distance, tube diameters, tube clearance, motor bolt circle and hinge wire diameter, switch part groups on or off, and drag the exploded view from 0 to 1.
The finished model is in this Onshape workspace: https://cad.onshape.com/documents/bca3ce3d92f1354bc95c5db1/w/cba72988e8bed86aad13bf88/e/73ae1b2403437016e661b84d (opens only for accounts that have access to that document). The balance, speed and flutter figures and the Bambu projects belong to the default sizes only.
