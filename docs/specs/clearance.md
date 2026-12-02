# Lowered clearance (CLEAR)
The specialization `loweredClearance` in `scripts/PX150LoweredClearance.lua`. The header's lowered joint (0.30 m,
10 degrees, VEH-110) sets the front cutting height. Once after each attachment the server fits the lowered lift and
pitch to the windrower it hangs on, so the cutterbar keeps that front height and the rear bracket sockets sit 5 cm
above the ground, and sends the result to every client.

## Specialization
- **CLEAR-001** The specialization needs the game's Attachable specialization: its prerequisites are met only when
  Attachable is there.
- **CLEAR-002** It listens to `onLoad`, `onPreAttach`, `onPostAttach`, `onPreDetach`, `onUpdate`, `onReadStream` and
  `onWriteStream`.
- **CLEAR-010** At load it remembers the first input attacher joint's lowered distance to the ground and lowered
  rotation offset as the reference (the XML's 0.30 m and 10 degrees), and starts its attachment counter at 0.

## Attaching and detaching
- **CLEAR-020** Each attachment start (`onPreAttach`) counts up the attachment counter and starts a new attachment
  record: the windrower, input joint and attacher joint, the counter value and the reference distance and angle.
  Without an active input joint nothing happens.
- **CLEAR-021** When the attachment completes (`onPostAttach`) and that attachment already has a fitted pose (from a
  join stream, CLEAR-072), the pose is applied.
- **CLEAR-022** Detaching (`onPreDetach`) puts the reference distance and angle back on the joint, drops the
  attachment record and any waiting join pose, and counts the attachment counter up, so packets for the old
  attachment no longer match.

## When the fit runs
- **CLEAR-030** Only the server fits, and only once per attachment. Once the native attach has finished it counts
  the update time, and it fits in the first update in which at least 750 ms are counted and the windrower's speed
  is 1 or less (the time keeps counting while the windrower moves). While
  the attach is still in progress, or the header is not one of the windrower's implements, it waits.
- **CLEAR-031** A successful fit is applied on the server (CLEAR-050), sent to every client (CLEAR-060), and logged
  with the kept front height, the 0.050 m rear target and the new lowered distance and rotation offset.
- **CLEAR-032** When no fit is found the server logs the warning "PX150 lowered clearance: no reachable 5 cm
  solution; original cutting setup retained." and keeps the 0.30 m / 10 degree setup until the next attachment.

## The fit
- **CLEAR-040** The fit finds the lift (between the windrower joint's raised and lowered position) and the lowered
  rotation offset that keep the cutterbar front (component point `0 0 0.395944`) at the height it has with the
  reference distance and angle, and put the lowest of the eight rear socket points (x plus or minus 1.1515 and
  1.3965, y -0.374, z -1.53 and -1.23) 0.05 m above the terrain, both within 2 mm. The new lowered distance is the
  windrower joint's raised distance plus the lift times the way to its lowered distance.
- **CLEAR-041** The fit only works on a windrower joint that allows lowering, has different raised and lowered
  distances and rotation nodes other than its root, and only while the header's joint has no height nodes;
  otherwise there is no fit.
- **CLEAR-042** The fit samples temporary copies of the windrower's joint transform chain and deletes them
  afterwards: the live windrower, its joint and its physics are never moved. A chain that doesn't lead back to the
  joint's root, or rotation nodes outside it, give no fit.
- **CLEAR-043** The solver is a bounded Newton fit: the lift stays from 0 to 1 and the angle from -45 to 45
  degrees, each step at most 0.2, at most 20 steps; it stops at errors under 1 mm and gives no fit when the
  equations are singular, a step can't improve the result, or 20 steps don't reach it. Its slope probe never
  samples a lift above 1: above 0.999 it probes downward.
- **CLEAR-044** The temporary chain is posed the way the windrower lowers: its rotation node and its second rotation
  node, when it has them, turn from their raised to their lowered rotation by the lift, and the joint turns about
  its z axis by the header's pitch (from the header's raised rotation offset to the trial angle, by the lift) less
  the windrower joint's own rotation offset (from raised to lowered, by the lift).

## Applying a pose
- **CLEAR-050** A pose is applied only while the header hangs on the same windrower and attacher joint as the
  attachment it was fitted for: it sets the active input joint's lowered distance and rotation offset, has the
  windrower update its joint rotation and marks the joint frame for rebuilding.

## Multiplayer
- **CLEAR-060** The fit event `PX150ClearanceEvent` carries, in this order: the header, the windrower, the input
  joint index, the attacher joint index, the attachment counter, the lowered distance and the rotation offset; the
  server broadcasts it to every client.
- **CLEAR-061** A client applies the event only when it comes from the server, the header exists, and it matches the
  client's current attachment: same windrower, input joint, attacher joint and attachment counter. Packets for an
  earlier attachment, another windrower or joint, or arriving after detaching, change nothing.
- **CLEAR-070** A player who joins gets the header's attachment counter, whether it is attached, and if so the
  windrower, the input and attacher joints, whether it is fitted and the fitted distance and rotation offset, in
  that order.
- **CLEAR-071** When the joining client already has the same attachment, it takes the counter and applies the fitted
  pose at once.
- **CLEAR-072** When the attachment isn't rebuilt yet on the joining client, the stream waits: the next matching
  attachment start (same windrower, input joint and attacher joint) uses its counter and pose once, and a different
  attachment discards it. Live fit events are never
  kept for later.

## In the game
- **CLEAR-080** On the M1240, lowered, the header cuts at its usual front height while the rear brackets clear the
  ground by about 5 cm. [manual]
