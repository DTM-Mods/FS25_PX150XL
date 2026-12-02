-- scripts/PX150YieldBonus.lua against docs/specs/yield.md
Mower, Other = {}, {}
loadScript("scripts/PX150YieldBonus.lua")
local Y = PX150YieldBonus

-- covers YIELD-001
check(Y.prerequisitesPresent({Mower}) == true, "YIELD-001 prerequisites met with Mower")
check(Y.prerequisitesPresent({Other}) == false and Y.prerequisitesPresent({}) == false,
    "YIELD-001 prerequisites not met without Mower")
local vt = {}
Y.registerEventListeners(vt)
check(joined(vt.events) == "onPostLoad" and vt.listener == Y, "YIELD-002 listens only to onPostLoad")

-- Fruits: index -> name and whether the crop file has a windrow (straw) fill type.
local fruits = {
    [1] = {name="WHEAT", windrowFillType={index=1001}},
    [2] = {name="ALFALFA"},                               -- no windrow fill type
    [3] = {name="CLOVER", windrowFillType={index=1003}},
    [4] = {name="FIELDGRASS", windrowFillType={index=1004}},
    [5] = {name="SOYBEAN"},                               -- combine leaves no straw
    [6] = {name="BARLEY", windrowFillType={index=1006}},
}
g_fruitTypeManager = {getFruitTypeByIndex = function(self, i) return fruits[i] end}

check(Y.getFactor(fruits[3]) == 1.25 and Y.getFactor(fruits[4]) == 1.25, "YIELD-010 clover and field grass: 1.25")
check(Y.getFactor(fruits[2]) == 1.25, "YIELD-012 alfalfa without a windrow fill type gets 1.25, not 1.10")
check(Y.getFactor(fruits[5]) == 1.10, "YIELD-011 a crop without a windrow fill type gets 1.10")
check(Y.getFactor(fruits[1]) == nil and Y.getFactor(fruits[6]) == nil, "YIELD-013 crops that leave straw: no bonus")

local shared = {
    [1] = {fillTypeIndex=1001, conversionFactor=1.0, extra="w"},
    [2] = {fillTypeIndex=1002, conversionFactor=0.75, extra="a"},
    [3] = {fillTypeIndex=1003, conversionFactor=1.0, extra="c"},
    [4] = {fillTypeIndex=1004, conversionFactor=2.0, extra="f"},
    [5] = {fillTypeIndex=105, conversionFactor=0.5, extra="s"},
    [6] = {fillTypeIndex=1006, conversionFactor=3.0, extra="b"},
    [500] = {fillTypeIndex=500, conversionFactor=1.0},   -- a crop the game doesn't know
}
local function newHeader()
    local c = {}
    for k, v in pairs(shared) do c[k] = v end
    return {spec_mower={fruitTypeConverters=c}}
end
local first, second = newHeader(), newHeader()
vt.listener.onPostLoad(first)
vt.listener.onPostLoad(second)
local bonus = {[2]=1.25, [3]=1.25, [4]=1.25, [5]=1.10}
for input, original in pairs(shared) do
    for _, h in ipairs({first, second}) do
        local rec = h.spec_mower.fruitTypeConverters[input]
        if bonus[input] then
            -- covers YIELD-010, YIELD-011, YIELD-012
            check(rec ~= original and approx(rec.conversionFactor, original.conversionFactor * bonus[input]),
                "YIELD-010 YIELD-011 YIELD-012 crop " .. input .. " gets x" .. bonus[input] .. " on its own copy")
            check(rec.fillTypeIndex == original.fillTypeIndex and rec.extra == original.extra,
                "YIELD-020 the copy keeps every field of the record (crop " .. input .. ")")
        else
            check(rec == original, "YIELD-013 crop " .. input .. " keeps the map's record")
        end
    end
end
check(first.spec_mower.fruitTypeConverters[2] ~= second.spec_mower.fruitTypeConverters[2],
    "YIELD-020 each header has its own copy")
check(shared[2].conversionFactor == 0.75 and shared[5].conversionFactor == 0.5 and shared[4].conversionFactor == 2.0,
    "YIELD-020 the map's shared records are never changed")
check(approx(second.spec_mower.fruitTypeConverters[2].conversionFactor, 0.75 * 1.25),
    "YIELD-021 a second header gets the bonus once, not on top of the first")
check(count(first.spec_mower.fruitTypeConverters) == count(shared), "YIELD-013 no record is dropped or added")
