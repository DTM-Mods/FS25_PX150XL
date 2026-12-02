-- scripts/PX150ShopDisplay.lua against docs/specs/store.md (showroom display)
RigidBodyType = {NONE="none", STATIC="static", DYNAMIC="dynamic", KINEMATIC="kinematic"}
bodies, sets = {}, {}
function getRigidBodyType(node) return bodies[node] end
function setRigidBodyType(node, t) table.insert(sets, node); bodies[node] = t end
loadScript("scripts/PX150ShopDisplay.lua")
local S = PX150ShopDisplay

check(S.prerequisitesPresent({}) == true and S.prerequisitesPresent({{}, {}}) == true,
    "STORE-100 shopDisplay fits every vehicle type")
local vt = {}
S.registerEventListeners(vt)
check(joined(vt.events) == "onPostLoad" and vt.listener == S, "STORE-100 listens only to onPostLoad")

local function vehicle(inShowroom)
    bodies = {[1]=RigidBodyType.DYNAMIC, [2]=RigidBodyType.STATIC, [3]=RigidBodyType.DYNAMIC, [4]=RigidBodyType.NONE}
    sets = {}
    return {components={{node=1}, {node=2}, {node=3}, {node=4}},
        getIsInShowroom=function() return inShowroom end}
end

local v = vehicle(true)
S.onPostLoad(v, nil)
check(bodies[1] == RigidBodyType.KINEMATIC and bodies[3] == RigidBodyType.KINEMATIC,
    "STORE-110 in the showroom every dynamic component becomes kinematic")
check(bodies[2] == RigidBodyType.STATIC and bodies[4] == RigidBodyType.NONE and joined(sets) == "1,3",
    "STORE-110 components of any other rigid body type stay as they are")

v = vehicle(false)
S.onPostLoad(v, {})
check(#sets == 0 and bodies[1] == RigidBodyType.DYNAMIC and bodies[3] == RigidBodyType.DYNAMIC,
    "STORE-120 outside the showroom every component stays as loaded (dynamic)")
