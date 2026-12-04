# Vehicle (VEH)
The header's data in `px150xlWindrower.xml` and `px150xlWindrower.i3d`: a 15.2 m windrower header on one physics
component that hitches to the MacDon M1240 windrower, cuts with the game's mower work area and lays one center swath.

## Body
- **VEH-010** The header is a combine header on the map and in the attacher schema (map hotspot `CUTTER`, schema
  overlay `COMBINE_HEADER` at position `0 0`) of the type `px150Windrower`, built from `px150xlWindrower.i3d`.
- **VEH-020** It works at most 10 km/h.
- **VEH-030** It is one physics component of 2,450 kg with its center of mass at `0 0.2 -0.2` and solver iteration
  count 10; in the i3d that component is the compound, dynamic shape `headerHD50F_main_component1`.
- **VEH-040** Its size is 16.1 m wide, 3.25 m long and 2.35 m high, with a length offset of -0.1 m.
- **VEH-050** It is a power consumer that needs at most 45 kW at a PTO speed of 470 rpm.
- **VEH-060** Its collision is 15 shapes under the i3d's `collisions` group: the three body parts and the 12 mounting
  bracket collisions (arms, caps, front and rear cheeks, floors and posts, left and right), all with the component's
  collision filter group `0x10004` and mask `0xfe3ffb83`.

## Hitch
- **VEH-100** It has one input attacher joint of the joint type `cutter` with the subtype `m1240` (the MacDon
  M1240's joint; `showWarning` off), at the node `attacherJointM1240`, with its own top reference and left and right
  bottom arm nodes.
- **VEH-110** Lowered, the joint sits 0.30 m above the ground with a lower rotation offset of 10 degrees; raised,
  2.2 m with an upper rotation offset of 5 degrees; the lowered joint has no rotation limit (`lowerRotLimitScale`
  `0 0 0`). After attaching, the lowered values are fitted once (CLEAR-030).
- **VEH-120** One ground reference node (`cutGroundReference`, threshold 0.6) tells the game when the header touches
  the ground; the mower work area uses it.

## Lights
- **VEH-150** It carries the game's shared John Deere HD50F lights (two left, two right) and two plate number lights,
  a license plate light (real light, high profile) and the static light compound `headerHD50FLights` at intensity
  0.5; every light belongs to light type 0.

## Work areas
- **VEH-200** It has one mower work area (type `mower`, `processMowerArea`) spanned by `workAreaStart`,
  `workAreaWidth` and `workAreaHeight`; it works only lowered and on the ground (ground reference node 1), never
  backwards, with 16 automatic test areas.
- **VEH-210** It lays the cut crop as a windrow (`dropWindrow`) in its second work area, the auxiliary area spanned
  by `swathDropStart`, `swathDropWidth` and `swathDropHeight`: one center swath.
- **VEH-220** The mower uses the game's `COMBINE_MOWER` fruit type converter (what the crops become; CROP-030 and
  YIELD-020 change the header's own copy).
- **VEH-230** The grain extension shows by default and the canola extension for canola.
- **VEH-240** Cutting shows the game's belt motion path effect (texture
  `$data/vehicles/johnDeere/headerHD50F/beltXArray.dds`) and smoke, and plays the game's `cropCutting` sound.

## Reel and knives
- **VEH-300** The reel height is on the axis `AXIS_CUTTER_REEL2` (inverted): the reel arm turns between -30 and 0
  degrees and starts at -25. The reel position is on `AXIS_CUTTER_REEL` (inverted): the reel moves between -0.372 m
  and 0 along its axis and starts at -0.2 m.
- **VEH-310** While turned on, the reel turns at rotation speed 250, and the belts scroll (center belt 1.296, main
  belts 1.080).
- **VEH-320** While turned on, the knife bar runs the looping `knifeAnimation` at speed scale 8, moving the knives
  0.030 m to each side. The four canola knives (the canola extension's side knives) move with it, 0.085 m out and
  back with no jump. The two right ones' return parts list a start of 0.058 m, copied from the base game's HD50F;
  the game skips that value, because the animation is a keyframe animation (`isKeyframe`) and a part's start key is
  only read when the curve doesn't already end at that time (the outward part already put 0.085 m at 0.5).
- **VEH-330** The reel's linkage follows it: the reel arm's two hydraulic cylinders (`reelArmHydraulic01`, `02`)
  follow the arm and extend their pistons, the reel position slide carries `reelArmMovePart01` and `02`, and the six
  tine bars (`spikes01Part` to `spikes06Part`) turn with the reel while their tines (`spikes01` to `spikes06`) stay
  aimed at their reference points.

## Turning on
- **VEH-400** The header is turned on and off by itself with the key `IMPLEMENT_EXTRA` (not with the windrower), the
  help shows "Turn on header" and "Turn off header" (`$l10n_px150_turnOn`, `$l10n_px150_turnOff`), and an AI helper
  turns it on before working (`aiRequiresTurnOn`).

## AI helper
- **VEH-500** An AI helper can work with it: left, right and back area markers, and a collision trigger and agent
  attachment taken from the header's size.

## Wear, dirt and foliage
- **VEH-600** It wears with duration 480 (work x5, field x2) and gets dirty with duration 90 (work x4, field x2); a wash
  takes duration 1.
- **VEH-610** Crops bend under it in the box x -8 to 8 m and z -1.2 to 0.35 m, 0.2 m up.

## Data integrity
- **VEH-700** Every node name the vehicle XML uses (node, linkNode, start, width and height nodes, AI markers, reference
  points and frames, effect nodes) has an i3d mapping.
- **VEH-710** Every i3d mapping points to the node of the same name in `px150xlWindrower.i3d` (109 mappings).
- **VEH-720** In the game the header hitches to the M1240, lowers and raises, cuts, and the reel and knives move with
  their sounds. [manual]
