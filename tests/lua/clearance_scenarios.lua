-- scripts/PX150LoweredClearance.lua against docs/specs/clearance.md
-- Engine stubs: events, streams, scene graph (only what the script calls).
Attachable, Other = {}, {}
Event = {new = function(mt) return setmetatable({}, mt) end}
function Class(c, base) c.__index = c; return c end
eventClasses = {}
function InitEventClass(c, name) eventClasses[name] = c end
loadScript("scripts/PX150LoweredClearance.lua")
local C = PX150LoweredClearance

------------------------------------------------------------------------------------------------ specialization
check(C.prerequisitesPresent({Attachable}) == true, "CLEAR-001 prerequisites met with Attachable")
check(C.prerequisitesPresent({Other}) == false and C.prerequisitesPresent({}) == false,
    "CLEAR-001 prerequisites not met without Attachable")
local vt = {}
C.registerEventListeners(vt)
check(joined(vt.events) == "onLoad,onPreAttach,onPostAttach,onPreDetach,onUpdate,onReadStream,onWriteStream"
    and vt.listener == C, "CLEAR-002 the seven listeners")
check(eventClasses.PX150ClearanceEvent == PX150ClearanceEvent, "CLEAR-060 the event class is registered")

------------------------------------------------------------------------------------------------ the solver
-- A coupled lift/pitch model: the front must stay where it was and the lowest socket must reach 5 cm.
for _, baselinePitch in ipairs({-.08, 0, .08}) do
    local oldA, oldR = .85, math.rad(10)
    local function height(a, r, x, y)
        local theta = baselinePitch + math.rad(5) * (1 - a) + r * a
        return 1.5 - 1.4 * a + x * math.sin(theta) + y * math.cos(theta)
    end
    local reference = height(oldA, oldR, 1.751043, -.304072)
    local function errors(a, r)
        return height(a, r, 1.751043, -.304072) - reference, height(a, r, -.19303, -.04013) - .05
    end
    local a, r = C.solvePose(oldA, oldR, errors)
    local front, rear = errors(a or 0, r or 0)
    check(a ~= nil and a >= 0 and a <= 1 and math.abs(front) < .001 and math.abs(rear) < .001,
        "CLEAR-040 CLEAR-043 the fit keeps the front and reaches 5 cm (pitch " .. baselinePitch .. ")")
end
check(C.solvePose(.5, 0, function() return 1, 1 end) == nil, "CLEAR-043 singular equations give no fit")
check(C.solvePose(.5, 0, function(a, r) return a - 3, r end) == nil, "CLEAR-043 a lift above 1 can't be reached: no fit")
check(C.solvePose(.5, 0, function(a, r) return a + 2, r end) == nil, "CLEAR-043 a lift below 0 can't be reached: no fit")
-- Every evaluated pose stays within the bounds, and the solver never jumps more than one 0.2 step.
local seen, prevA, prevR, maxJump, inBounds = 0, nil, nil, 0, true
local function far(a, r)
    seen = seen + 1
    if a < 0 or a > 1.001 or r < -math.pi / 4 - 1e-9 or r > math.pi / 4 + .0011 then inBounds = false end
    if prevA then maxJump = math.max(maxJump, math.abs(a - prevA), math.abs(r - prevR)) end
    prevA, prevR = a, r
    return a - .95, r - .7
end
local fa, fr = C.solvePose(.05, -.6, far)
check(fa ~= nil and approx(fa, .95, .001) and approx(fr, .7, .001), "CLEAR-043 a far target is reached in steps")
check(inBounds and maxJump <= .2 + .0011, "CLEAR-043 steps of at most 0.2, lift 0..1, angle -45..45 degrees")
check(C.solvePose(.5, 0, function(a, r) return a - .5, r - 1.2 end) == nil, "CLEAR-043 an angle above 45 degrees: no fit")
check(C.solvePose(.2, .1, function(a, r) return a - .2, r - .1 end) == .2, "CLEAR-043 stops at once when already fitted")
-- Starting at full lift, the slope probe steps down: no lift above 1 is ever sampled.
local above = false
local ta = C.solvePose(1, 0, function(a, r) if a > 1 then above = true end; return a - .9, r end)
check(ta ~= nil and approx(ta, .9, .001) and not above, "CLEAR-043 a fit from full lift never samples a lift above 1")
-- Convergence that needs many steps: a cubic converges slowly (2/3 per step). With k = 3e8 the solver needs 18
-- steps, with k = 5e8 it would need 32: the second must give no fit, because the solver stops after 20.
local function cubic(k) return function(a, r) return k * (a - .5) ^ 3, r end end
local iterations
local function counting(k)
    local n = 0
    local f = cubic(k)
    return function(a, r) n = n + 1; iterations = n; return f(a, r) end
end
check(C.solvePose(.1, 0, counting(3e8)) ~= nil, "CLEAR-043 a slowly converging fit (18 steps) is found")
check(C.solvePose(.1, 0, counting(5e8)) == nil, "CLEAR-043 a fit that needs more than 20 steps (32) gives none")

------------------------------------------------------------------------------------------------ the fit geometry
-- Carrier joint chain: root 10 -> rotation node 11 -> joint transform 13. The header's frame is tilted against
-- the joint; heights follow the lift alpha (node 11's x rotation) and the pitch (node 13's z rotation).
local function newScene()
    nodes = {[10]={0,0,0}, [11]={.37,0,0}, [13]={0,0,.123}}
    parents = {[11]=10, [13]=11}
    counter = 100
    created = 0
end
newScene()
function createTransformGroup() counter = counter + 1; created = created + 1; nodes[counter] = {0,0,0}; return counter end
function getRootNode() return 0 end
function link(parent, node) parents[node] = parent end
function getParent(node) return parents[node] or 0 end
function getTranslation() return 0,0,0 end
function setTranslation() end
function getScale() return 1,1,1 end
function setScale() end
function getWorldTranslation() return 0,0,0 end
function setWorldTranslation() end
function getWorldRotation() return 0,0,0 end
function setWorldRotation() end
function delete(root)
    local children = {}
    for node, parent in pairs(parents) do if parent == root then table.insert(children, node) end end
    for _, child in ipairs(children) do delete(child) end
    nodes[root], parents[root] = nil, nil
end
function getRotation(n) return unpack(nodes[n]) end
function setRotation(n, x, y, z) nodes[n] = {x, y, z} end
function rotateAboutLocalAxis(n, a, x, y, z) nodes[n][3] = nodes[n][3] + a end
function localToLocal(component, input, x, y, z)
    local dy, dz = y + .274, z + 1.360056
    local tilt = math.rad(18.72)
    return dy * math.sin(tilt) + dz * math.cos(tilt), dy * math.cos(tilt) - dz * math.sin(tilt), -x
end
function localToWorld(n, x, y, z)
    local a = nodes[getParent(n)][1]
    local t = nodes[n][3]
    return x * math.cos(t) - y * math.sin(t), 1.5 - 1.4 * a + x * math.sin(t) + y * math.cos(t), z
end
g_currentMission = {terrainRootNode=99}
terrainHeight = 0
function getTerrainHeightAtWorldPos() return terrainHeight end

local function newFit(descOverrides, inputOverrides)
    local input = {node=2, heightNodes={}, upperRotationOffset=math.rad(5), lowerRotationOffset=math.rad(10),
        lowerDistanceToGround=.30}
    for k, v in pairs(inputOverrides or {}) do input[k] = v end
    local desc = {allowsLowering=true, lowerDistanceToGround=.1, upperDistanceToGround=1.5,
        rootNode=10, rotationNode=11, jointTransform=13, jointOrigRot={0,0,0},
        upperRotation={0,0,0}, lowerRotation={1,0,0}, upperRotationOffset=0, lowerRotationOffset=0}
    for k, v in pairs(descOverrides or {}) do if v == "nil" then desc[k] = nil else desc[k] = v end end
    local carrier = {spec_attacherJoints={attacherJoints={desc}}}
    local header = {components={{node=1}}, px150Clearance={carrier=carrier, jointIndex=1, baseDistance=.30,
        baseAngle=math.rad(10)}, getActiveInputAttacherJoint=function() return input end}
    return header, desc, input
end
-- The world height of a component point for a given lift and pitch, as the live joint would place it.
local function pointHeight(alpha, angle, x, y, z)
    local lx, ly, lz = localToLocal(1, 2, x, y, z)
    local t = math.rad(5) * (1 - alpha) + angle * alpha
    return 1.5 - 1.4 * alpha + lx * math.sin(t) + ly * math.cos(t) - terrainHeight
end
local function lowestSocket(alpha, angle)
    local low = math.huge
    for _, side in ipairs({-1, 1}) do
        for _, x in ipairs({1.1515, 1.3965}) do
            for _, z in ipairs({-1.53, -1.23}) do low = math.min(low, pointHeight(alpha, angle, side * x, -.374, z)) end
        end
    end
    return low
end
for _, ground in ipairs({0, .2}) do
    newScene()
    terrainHeight = ground
    local header = newFit()
    local distance, angle, front = C.calibrate(header)
    check(distance ~= nil and angle ~= nil and front ~= nil, "CLEAR-040 the fit finds a pose (terrain " .. ground .. ")")
    if distance then
        local alpha = (distance - 1.5) / (.1 - 1.5)
        local baseAlpha = (.30 - 1.5) / (.1 - 1.5)
        local frontBefore = pointHeight(baseAlpha, math.rad(10), 0, 0, .395944)
        check(approx(front, frontBefore, 1e-6),
            "CLEAR-040 CLEAR-044 the reference front is the height at 0.30 m and 10 degrees, posed like the windrower")
        check(approx(pointHeight(alpha, angle, 0, 0, .395944), frontBefore, .002),
            "CLEAR-040 the cutterbar front keeps its height within 2 mm")
        check(approx(lowestSocket(alpha, angle), .05, .002), "CLEAR-040 the lowest rear socket is 5 cm above the terrain")
        check(approx(distance, 1.5 + alpha * (.1 - 1.5), 1e-9) and alpha >= 0 and alpha <= 1,
            "CLEAR-040 the distance is raised + lift x (lowered - raised)")
    end
    check(approx(nodes[11][1], .37, 1e-12) and approx(nodes[13][3], .123, 1e-12),
        "CLEAR-042 the live carrier's joint nodes are not moved")
    local leaked = false
    for node in pairs(nodes) do if node >= 100 then leaked = true end end
    check(created > 0 and not leaked, "CLEAR-042 the temporary copies are made and deleted")
end
terrainHeight = 0

-- covers CLEAR-044: a windrower that lowers with its second rotation node is posed the same way
do
    newScene()
    local d1, r1 = C.calibrate(newFit())
    newScene()
    local d2, r2 = C.calibrate(newFit({rotationNode="nil", rotationNode2=11, upperRotation2={0,0,0},
        lowerRotation2={1,0,0}}))
    check(d1 ~= nil and d2 ~= nil and approx(d1, d2, 1e-9) and approx(r1, r2, 1e-9),
        "CLEAR-044 the second rotation node turns from its raised to its lowered rotation by the lift")
end

local function noFit(descOverrides, inputOverrides, msg)
    newScene()
    local header = newFit(descOverrides, inputOverrides)
    check(C.calibrate(header) == nil, msg)
    local leaked = false
    for node in pairs(nodes) do if node >= 100 then leaked = true end end
    check(not leaked, msg .. " (no temporary nodes left)")
end
noFit({allowsLowering=false}, nil, "CLEAR-041 a joint that doesn't allow lowering: no fit")
noFit({upperDistanceToGround=.1}, nil, "CLEAR-041 equal raised and lowered distances: no fit")
noFit({rotationNode=10}, nil, "CLEAR-041 a rotation node that is the root: no fit")
noFit({rotationNode2=10}, nil, "CLEAR-041 a second rotation node that is the root: no fit")
noFit(nil, {heightNodes={{node=5}}}, "CLEAR-041 a header joint with height nodes: no fit")
noFit({rootNode=77}, nil, "CLEAR-042 a chain that doesn't lead back to the root: no fit")
noFit({rotationNode=55}, nil, "CLEAR-042 a rotation node outside the chain: no fit")
noFit({lowerRotation={-5,0,0}}, nil, "CLEAR-043 a pose the bounds can't reach: no fit")
do
    newScene()
    local header = newFit()
    header.px150Clearance.carrier.spec_attacherJoints.attacherJoints = {}
    check(C.calibrate(header) == nil, "CLEAR-041 no attacher joint: no fit")
    -- a pose the solver returns is checked again: one that misses the targets by more than 2 mm is no fit
    local realSolve = C.solvePose
    C.solvePose = function(alpha, angle, errors) return alpha, angle end
    newScene()
    check(C.calibrate(newFit()) == nil, "CLEAR-040 a pose that misses the 5 cm target by more than 2 mm is no fit")
    C.solvePose = function(alpha, angle, errors)
        local a, r = realSolve(alpha, angle, errors)
        return a, r + .01
    end
    newScene()
    check(C.calibrate(newFit()) == nil, "CLEAR-040 a pose that moves the front by more than 2 mm is no fit")
    C.solvePose = realSolve
    local leaked = false
    for node in pairs(nodes) do if node >= 100 then leaked = true end end
    check(not leaked, "CLEAR-042 the temporary copies are deleted when the pose misses")
end

------------------------------------------------------------------------------------------------ attachment lifecycle
local server = {getIsServer=function() return true end}
local client = {getIsServer=function() return false end}
local buffer, types = {}, {}
local function writer(kind) return function(_, v) table.insert(buffer, v); table.insert(types, kind) end end
local function read() assert(#buffer > 0, "stream underrun"); table.remove(types, 1); return table.remove(buffer, 1) end
streamWriteBool, streamWriteFloat32, streamWriteInt32 = writer("bool"), writer("float32"), writer("int32")
streamReadBool, streamReadFloat32, streamReadInt32 = read, read, read
NetworkUtil = {writeNodeObject=writer("node"), readNodeObject=read}
local function carrier()
    return {spec_attacherJoints={attacherJoints={{name="j1"}, {name="j2"}}},
        getImplementByObject=function(self, h) return h.implement end,
        updateAttacherJointRotation=function(self, desc, h) self.updates = (self.updates or 0) + 1; self.lastDesc = desc
            self.lastObject = h end}
end
local a, b = carrier(), carrier()
local function header()
    local input = {lowerDistanceToGround=.3, lowerRotationOffset=.17}
    local h = {spec_attachable={inputAttacherJoints={input}}, input=input,
        getActiveInputAttacherJoint=function(self) return self.input end,
        getAttacherVehicle=function(self) return self.carrier end}
    C.onLoad(h)
    return h
end
local function attach(h, c, j, input)
    h.carrier = c; h.implement = {jointDescIndex=j}
    C.onPreAttach(h, c, input or 1, j); C.onPostAttach(h, c, input or 1, j)
end
local function detach(h)
    C.onPreDetach(h); h.carrier = nil; h.implement = nil
end
local function event(h, d, r) return PX150ClearanceEvent.new(h, d, r) end

local h = header()
check(h.px150ClearanceReference.distance == .3 and h.px150ClearanceReference.angle == .17
    and h.px150ClearanceGeneration == 0, "CLEAR-010 the reference is the joint's lowered distance and angle, counter 0")
h.input.lowerDistanceToGround, h.input.lowerRotationOffset = .9, .9     -- the reference stays what it was at load
attach(h, a, 1)
local d = h.px150Clearance
check(h.px150ClearanceGeneration == 1 and d.carrier == a and d.inputIndex == 1 and d.jointIndex == 1
    and d.generation == 1 and d.elapsed == 0 and d.baseDistance == .3 and d.baseAngle == .17,
    "CLEAR-020 attaching counts up and records windrower, joints, counter and the reference")
check(d.distance == nil and h.input.lowerDistanceToGround == .9, "CLEAR-021 no fitted pose yet: nothing applied")
detach(h)
check(h.input.lowerDistanceToGround == .3 and h.input.lowerRotationOffset == .17,
    "CLEAR-022 detaching puts the reference back on the joint")
check(h.px150Clearance == nil and h.px150ClearancePending == nil and h.px150ClearanceGeneration == 2,
    "CLEAR-022 detaching drops the record and counts up")
local noJoint = header()
noJoint.getActiveInputAttacherJoint = function() return nil end
C.onPreAttach(noJoint, a, 1, 1)
check(noJoint.px150Clearance == nil and noJoint.px150ClearanceGeneration == 0,
    "CLEAR-020 without an active input joint nothing happens")

------------------------------------------------------------------------------------------------ applying
h = header(); attach(h, a, 1)
C.apply(h, .6, .25)
check(h.input.lowerDistanceToGround == .6 and h.input.lowerRotationOffset == .25 and h.px150Clearance.distance == .6,
    "CLEAR-050 a pose sets the joint's lowered distance and rotation offset")
check(a.updates == 1 and a.lastDesc == a.spec_attacherJoints.attacherJoints[1] and a.lastObject == h
    and a.spec_attacherJoints.attacherJoints[1].jointFrameInvalid == true,
    "CLEAR-050 the windrower updates its joint rotation and the joint frame is rebuilt")
h.carrier = b
C.apply(h, .7, .3)
check(h.input.lowerDistanceToGround == .6, "CLEAR-050 not applied while on another windrower")
h.carrier = a; h.implement = {jointDescIndex=2}
C.apply(h, .7, .3)
check(h.input.lowerDistanceToGround == .6, "CLEAR-050 not applied on another attacher joint")
h.implement = nil
C.apply(h, .7, .3)
check(h.input.lowerDistanceToGround == .6, "CLEAR-050 not applied when the header is no longer an implement")
detach(h)
C.apply(h, .7, .3)
check(h.input.lowerDistanceToGround == .3, "CLEAR-050 not applied after detaching")

------------------------------------------------------------------------------------------------ the server update
local broadcasts = {}
g_server = {broadcastEvent=function(self, e, a1, a2, obj) table.insert(broadcasts, {e, a1, a2, obj}) end}
local fits = 0
local realCalibrate = C.calibrate
C.calibrate = function(self) fits = fits + 1; return .5, .24, .15 end
local speed = 0
a.getLastSpeed = function() return speed end
logInfo, logWarning = {}, {}
local w = header(); attach(w, a, 1)
C.onUpdate(w, 800)
check(fits == 0, "CLEAR-030 a client (not the server) never fits")
w.isServer = true
w.implement.attachingIsInProgress = true
C.onUpdate(w, 800)
check(fits == 0 and w.px150Clearance.elapsed == 0, "CLEAR-030 no fit and no time counted while attaching")
w.implement.attachingIsInProgress = false
C.onUpdate(w, 700)
check(fits == 0, "CLEAR-030 no fit before 750 ms")
speed = 1.5
C.onUpdate(w, 100)
check(fits == 0, "CLEAR-030 no fit while the windrower moves faster than 1")
speed = 1
C.onUpdate(w, 10)
check(fits == 1 and w.px150Clearance.done, "CLEAR-030 the fit runs once 750 ms are up and the speed is 1 or less")
check(w.input.lowerDistanceToGround == .5 and w.input.lowerRotationOffset == .24, "CLEAR-031 the fit is applied on the server")
check(#broadcasts == 1 and getmetatable(broadcasts[1][1]) == PX150ClearanceEvent and broadcasts[1][1].distance == .5
    and broadcasts[1][1].angle == .24 and broadcasts[1][1].carrier == a and broadcasts[1][1].inputIndex == 1
    and broadcasts[1][1].jointIndex == 1 and broadcasts[1][1].generation == w.px150ClearanceGeneration
    and broadcasts[1][2] == nil and broadcasts[1][3] == nil and broadcasts[1][4] == w,
    "CLEAR-031 CLEAR-060 the server broadcasts the fit event with the attachment")
check(#logInfo == 1 and string.find(logInfo[1], "original front 0.150 m retained; rear target 0.050 m; lower 0.5000 m",
    1, true), "CLEAR-031 the log shows the front, the 5 cm target and the new distance")
C.onUpdate(w, 800)
check(fits == 1 and #broadcasts == 1, "CLEAR-030 only once per attachment")
detach(w); attach(w, a, 1)
w.px150Clearance.elapsed = 0
C.onUpdate(w, 800)
check(fits == 2, "CLEAR-030 a new attachment fits again")
w.implement = nil
local before = w.px150Clearance.elapsed
C.onUpdate(w, 800)
check(w.px150Clearance.elapsed == before, "CLEAR-030 waits while the header is not the windrower's implement")

C.calibrate = function() fits = fits + 1; return nil end
local nf = header(); nf.isServer = true; attach(nf, a, 1)
C.onUpdate(nf, 800)
check(logWarning[#logWarning] == "PX150 lowered clearance: no reachable 5 cm solution; original cutting setup retained.",
    "CLEAR-032 no fit: the warning")
check(nf.input.lowerDistanceToGround == .3 and #broadcasts == 2, "CLEAR-032 no fit: the setup stays and nothing is sent")
local n = fits
C.onUpdate(nf, 800)
check(fits == n, "CLEAR-032 no fit: no retry until the next attachment")
-- the fit runs as soon as 750 ms are counted, not only after more
C.calibrate = function(self) fits = fits + 1; return .5, .24, .15 end
local edge = header(); edge.isServer = true; attach(edge, a, 1)
speed = 0
local f0 = fits
C.onUpdate(edge, 749)
check(fits == f0 and not edge.px150Clearance.done, "CLEAR-030 749 ms counted: no fit yet")
C.onUpdate(edge, 1)
check(fits == f0 + 1 and edge.px150Clearance.done, "CLEAR-030 the fit runs once 750 ms are counted")
-- time counted while the windrower moves still counts
local moving = header(); moving.isServer = true; attach(moving, a, 1)
speed = 3
C.onUpdate(moving, 900)
speed = 0
local f1 = fits
C.onUpdate(moving, 1)
check(fits == f1 + 1, "CLEAR-030 time counted while the windrower moves counts toward the 750 ms")
C.calibrate = realCalibrate

------------------------------------------------------------------------------------------------ the fit event
buffer, types = {}, {}
h = header(); attach(h, b, 2, 3)
local packet = event(h, .52, .23)
packet:writeStream(1, client)
check(joined(types) == "node,node,int32,int32,int32,float32,float32"
    and buffer[1] == h and buffer[2] == b and buffer[3] == 3 and buffer[4] == 2
    and buffer[5] == h.px150ClearanceGeneration and buffer[6] == .52 and buffer[7] == .23,
    "CLEAR-060 the event writes header, windrower, input, joint, counter, distance, angle in this order")
local received = PX150ClearanceEvent.emptyNew()
received:readStream(1, server)
check(#buffer == 0 and received.vehicle == h and received.carrier == b and received.inputIndex == 3
    and received.jointIndex == 2 and received.generation == h.px150ClearanceGeneration,
    "CLEAR-060 the event reads back what it wrote")
check(h.input.lowerDistanceToGround == .52 and h.input.lowerRotationOffset == .23, "CLEAR-061 the client applies the event")
detach(h)

h = header(); attach(h, a, 1)
local old = event(h, .6, .25)
old:run(client)
check(h.input.lowerDistanceToGround == .3, "CLEAR-061 an event not from the server is ignored")
old:run(server)
check(h.input.lowerDistanceToGround == .6, "CLEAR-061 the current fit is applied")
detach(h); old:run(server)
check(h.input.lowerDistanceToGround == .3 and h.px150Clearance == nil, "CLEAR-061 a packet after detaching changes nothing")
attach(h, a, 1); old:run(server)
check(h.input.lowerDistanceToGround == .3, "CLEAR-061 an earlier attachment's packet on the same windrower is ignored")
local current = event(h, .55, .24); current:run(server)
check(h.input.lowerDistanceToGround == .55, "CLEAR-061 the current attachment's packet is applied")
detach(h); attach(h, b, 1); current:run(server)
check(h.input.lowerDistanceToGround == .3, "CLEAR-061 another windrower's packet is ignored")
local wrong = event(h, .7, .3); wrong.jointIndex = 2; wrong:run(server)
check(h.input.lowerDistanceToGround == .3, "CLEAR-061 another attacher joint's packet is ignored")
wrong = event(h, .7, .3); wrong.inputIndex = 2; wrong:run(server)
check(h.input.lowerDistanceToGround == .3, "CLEAR-061 another input joint's packet is ignored")
wrong = event(h, .7, .3); wrong.generation = wrong.generation + 1; wrong:run(server)
check(h.input.lowerDistanceToGround == .3, "CLEAR-061 a packet with another counter is ignored")
wrong = event(h, .7, .3); h.px150ClearanceGeneration = h.px150ClearanceGeneration + 5; wrong:run(server)
check(h.input.lowerDistanceToGround == .3, "CLEAR-061 a packet whose counter isn't the header's current one is ignored")
wrong = event(h, .7, .3); wrong.vehicle = nil; wrong:run(server)
check(h.input.lowerDistanceToGround == .3, "CLEAR-061 a packet without a header changes nothing")

------------------------------------------------------------------------------------------------ join streams
buffer, types = {}, {}
local src = header()
for i = 1, 6 do attach(src, a, 1); detach(src) end
attach(src, a, 1); C.apply(src, .48, .22)
C.onWriteStream(src, 1, client)
check(joined(types) == "int32,bool,node,int32,int32,bool,float32,float32" and buffer[1] == src.px150ClearanceGeneration
    and buffer[2] == true and buffer[3] == a and buffer[4] == 1 and buffer[5] == 1 and buffer[6] == true
    and buffer[7] == .48 and buffer[8] == .22,
    "CLEAR-070 the join stream: counter, attached, windrower, input, joint, fitted, distance, angle")
local joinedH = header(); attach(joinedH, a, 1)
C.onReadStream(joinedH, 1, server)
check(#buffer == 0 and joinedH.px150ClearanceGeneration == src.px150ClearanceGeneration
    and joinedH.px150Clearance.generation == src.px150ClearanceGeneration,
    "CLEAR-071 a joining client with the same attachment takes the counter")
check(joinedH.input.lowerDistanceToGround == .48 and joinedH.input.lowerRotationOffset == .22,
    "CLEAR-071 and applies the fitted pose at once")
local live = event(src, .49, .21); live.vehicle = joinedH; live:run(server)
check(joinedH.input.lowerDistanceToGround == .49, "CLEAR-071 later live events match the joined counter")
detach(joinedH); attach(joinedH, a, 1); live:run(server)
check(joinedH.input.lowerDistanceToGround == .3, "CLEAR-061 a fit from before the join isn't replayed after reattaching")
detach(src); attach(src, a, 1)
local nextFit = event(src, .46, .2); nextFit.vehicle = joinedH; nextFit:run(server)
check(joinedH.input.lowerDistanceToGround == .46, "CLEAR-020 both peers count attachments alike after a join")
C.apply(src, .48, .22)

-- the attachment isn't rebuilt yet on the joining client: the stream waits for it
local delayed = header()
C.onWriteStream(src, 1, client); C.onReadStream(delayed, 1, server)
check(delayed.px150Clearance == nil and delayed.input.lowerDistanceToGround == .3 and delayed.px150ClearancePending ~= nil,
    "CLEAR-072 without the attachment the join pose waits")
attach(delayed, a, 1)
check(delayed.px150ClearancePending == nil and delayed.input.lowerDistanceToGround == .48
    and delayed.px150ClearanceGeneration == src.px150ClearanceGeneration,
    "CLEAR-072 CLEAR-021 the matching attachment uses the waiting counter and pose")
detach(delayed); attach(delayed, a, 1)
check(delayed.input.lowerDistanceToGround == .3, "CLEAR-072 the waiting pose is used only once")
local mismatch = header()
C.onWriteStream(src, 1, client); C.onReadStream(mismatch, 1, server)
attach(mismatch, b, 1)
check(mismatch.input.lowerDistanceToGround == .3 and mismatch.px150ClearancePending == nil,
    "CLEAR-072 a different attachment discards the waiting pose")
-- covers CLEAR-072: the same windrower on another attacher joint or input joint is a different attachment
for _, case in ipairs({{2, 1, "attacher joint"}, {1, 2, "input joint"}}) do
    local other = header()
    C.onWriteStream(src, 1, client); C.onReadStream(other, 1, server)
    attach(other, a, case[1], case[2])
    check(#buffer == 0 and other.input.lowerDistanceToGround == .3 and other.px150ClearancePending == nil
        and other.px150Clearance.distance == nil and other.px150ClearanceGeneration == src.px150ClearanceGeneration + 1,
        "CLEAR-072 another " .. case[3] .. " on the same windrower discards the waiting pose and counts up")
end
local stale = header()
C.onWriteStream(src, 1, client); C.onReadStream(stale, 1, server)
detach(stale)
check(stale.px150ClearancePending == nil, "CLEAR-022 detaching drops a waiting join pose")
local liveOnly = header()
local ev = event(src, .4, .1); ev.vehicle = liveOnly; ev:run(server)
check(liveOnly.px150ClearancePending == nil, "CLEAR-072 a live fit event is never kept for later")

-- distinct input and attacher joints keep their places in the join stream
buffer, types = {}, {}
local two = header(); attach(two, b, 2, 3); C.apply(two, .41, .11)
C.onWriteStream(two, 1, client)
check(buffer[3] == b and buffer[4] == 3 and buffer[5] == 2, "CLEAR-070 the input joint comes before the attacher joint")
local twoJoined = header(); attach(twoJoined, b, 2, 3)
C.onReadStream(twoJoined, 1, server)
check(#buffer == 0 and twoJoined.input.lowerDistanceToGround == .41, "CLEAR-071 the same attachment on joints 3 and 2 applies")

-- unfitted and unattached headers
buffer, types = {}, {}
local unfitted = header(); attach(unfitted, a, 1)
C.onWriteStream(unfitted, 1, client)
check(joined(types) == "int32,bool,node,int32,int32,bool", "CLEAR-070 an unfitted header sends no pose")
local fresh = header(); attach(fresh, a, 1)
C.onReadStream(fresh, 1, server)
check(#buffer == 0 and fresh.px150Clearance.distance == nil and fresh.input.lowerDistanceToGround == .3,
    "CLEAR-071 an unfitted join changes no pose")
detach(unfitted)
types = {}
C.onWriteStream(unfitted, 1, client)
check(joined(types) == "int32,bool" and buffer[2] == false, "CLEAR-070 an unattached header sends counter and false")
local unattached = header()
C.onReadStream(unattached, 1, server)
check(#buffer == 0 and unattached.px150Clearance == nil and unattached.px150ClearancePending == nil
    and unattached.px150ClearanceGeneration == unfitted.px150ClearanceGeneration,
    "CLEAR-070 an unattached join takes only the counter")
