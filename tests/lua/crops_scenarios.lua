-- scripts/PX150GrainHeaderCrops.lua (and with PX150YieldBonus.lua, YIELD-030) against docs/specs/crops.md
Mower, Other = {}, {}
Utils = {appendedFunction = function(a, b) return function(...) a(...); return b(...) end end}
FruitTypeManager = {loadMapData = function(self) end}
FillTypeManager = {loadModFillTypes = function(self) end}
shopOriginal = function(storeItem, realItem, configurations) return storeItem.fillTypes end
FillUnit = {getSpecValueFillTypes = function(storeItem, realItem, configurations) return shopOriginal(storeItem) end}
g_currentModDirectory = "C:/Mods/FS25_PX150XL/"
g_currentModName = "FS25_PX150XL"
loadScript("scripts/PX150YieldBonus.lua")          -- modDesc order
loadScript("scripts/PX150GrainHeaderCrops.lua")
local G, Y = PX150GrainHeaderCrops, PX150YieldBonus

-- covers CROP-001
check(G.prerequisitesPresent({Mower}) == true, "CROP-001 prerequisites met with Mower")
check(G.prerequisitesPresent({Other}) == false and G.prerequisitesPresent({}) == false,
    "CROP-001 prerequisites not met without Mower")
local vt = {}
G.registerEventListeners(vt)
check(joined(vt.events) == "onLoad" and vt.listener == G, "CROP-002 listens only to onLoad")

------------------------------------------------------------------------------------------------ the mock map
-- Fruits: 1 WHEAT, 2 RYE, 3 TRITICALE, 4 SORGHUM, 5 SUNFLOWER (not a grain header crop), 6 SPELT (grain can't lie
-- on the ground), 7 CANOLA, 8 NOFILL (no fill type), 9 BARLEY (converts to BARLEY_CUT but doesn't name it),
-- 10 ALFALFA (COMBINE_MOWER only). Grain fill type of fruit i is 100 + i.
STRAW = 3.68              -- windrow liters per m2 of every crop
local names = {"WHEAT", "RYE", "TRITICALE", "SORGHUM", "SUNFLOWER", "SPELT", "CANOLA", "NOFILL", "BARLEY", "ALFALFA"}
grainL = {0.89, 0.96, 0.95, 0.82, 1.2, 0.8, 0.6, 0.7, 0.88, 0.5}
local fillNames = {[1001]="WHEAT_CUT", [1007]="CANOLA_CUT", [1009]="BARLEY_CUT", [1010]="ALFALFA_WINDROW",
    [1011]="OAT_CUT", [1012]="WHEAT_LONG_SWATH", [2002]="PX150_RYE_SWATH", [2003]="PX150_TRITICALE_SWATH"}
for i, n in ipairs(names) do fillNames[100 + i] = n end

-- opts: layable = set of fill types the map has heaps for; mower = COMBINE_MOWER data; noMeasure = no measuring
-- functions; noPickup = no PW8 converter; linkWheat = WHEAT names a swath (wheatSwath, default WHEAT_CUT).
function makeWorld(opts)
    opts = opts or {}
    descs = {}
    for i, n in ipairs(names) do
        descs[i] = {index=i, name=n, minHarvestingGrowthState=4 + i, maxHarvestingGrowthState=10 + i,
            literPerSqm=grainL[i]}
    end
    if opts.linkWheat ~= false then descs[1].windrowCutFillType = {index=opts.wheatSwath or 1001} end
    descs[1].windrowFillType = {index=200}     -- wheat leaves straw; sorghum doesn't
    descs[7].windrowCutFillType = {index=1007}
    mowerData = opts.mower or {[1]={fillTypeIndex=1001, conversionFactor=1.2}, [7]={fillTypeIndex=1007, conversionFactor=1},
        [9]={fillTypeIndex=1009, conversionFactor=0.9}, [10]={fillTypeIndex=1010, conversionFactor=1}}
    layable = opts.layable or {[1001]=true, [1007]=true, [1009]=true, [1010]=true, [2002]=true, [2003]=true,
        [101]=true, [102]=true, [103]=true, [104]=true, [107]=true}
    -- What the game's (hidden) code gives: every crop is laid at straw volume; a swath linked to its crop converts
    -- back to that crop's grain x1.25 at pickup; any other swath counts liter for liter.
    local swathGrain = {[1001]=grainL[1] / STRAW * 1.25, [1007]=grainL[7] / STRAW * 1.25, [1009]=grainL[9] / STRAW * 1.25}
    g_fruitTypeManager = {
        getConverterDataByName = function(self, name)
            assert(name == "COMBINE_MOWER", name)
            return mowerData
        end,
        getFruitTypeIndicesByCategoryNames = function(self, cat)
            assert(cat == "GRAINHEADER", cat)
            if opts.noCategory then return nil end
            return {1, 2, 3, 4, 6, 7, 8, 9}
        end,
        getFillTypeIndexByFruitTypeIndex = function(self, i) if i ~= 8 then return 100 + i end end,
        getFruitTypeByIndex = function(self, i) return descs[i] end,
        getFruitTypeByName = function(self, n) for i, v in ipairs(names) do if v == n then return descs[i] end end end,
    }
    if not opts.noMeasure then
        g_fruitTypeManager.getFruitTypeAreaLiters = function(self, f, area, windrow)
            if windrow then return area * (opts.laidPerSqm or STRAW) end
            return area * grainL[f]
        end
        g_fruitTypeManager.getCutWindrowHarvestFillLevel = function(self, s, liters)
            return liters * (swathGrain[s] or 1)
        end
    end
    pickup = {[1001]={targetFillTypeIndex=101, conversionFactor=1.25}, [1007]={targetFillTypeIndex=107, conversionFactor=1},
        [1009]={targetFillTypeIndex=109, conversionFactor=1}}
    added = {}
    g_fillTypeManager = {
        converterNameToIndex = {PICKUPHEADER_GRAIN=7},
        getConverterDataByName = function(self, name)
            assert(name == "PICKUPHEADER_GRAIN", name)
            if opts.noPickup then return nil end
            return pickup
        end,
        addFillTypeConversion = function(self, c, s, t, f)
            table.insert(added, {converter=c, from=s, to=t, factor=f})
            pickup[s] = {targetFillTypeIndex=t, conversionFactor=f}
        end,
        getFillTypeIndexByName = function(self, n)
            if opts.noOwnFillTypes and (n == "PX150_RYE_SWATH" or n == "PX150_TRITICALE_SWATH") then return nil end
            for i, v in pairs(fillNames) do if v == n then return i end end
        end,
        getFillTypeNameByIndex = function(self, i) return fillNames[i] end,
    }
    g_densityMapHeightManager = {getDensityMapHeightTypeByFillTypeIndex = function(self, i)
        if layable[i] then return {fillTypeIndex=i} end
    end}
    logInfo, logWarning = {}, {}
    FruitTypeManager.loadMapData(g_fruitTypeManager)     -- the game loads the map: the appended hook runs
end

local function newHeader(withAI)
    local h = {spec_mower={fruitTypeConverters={}}, aiReq={}}
    for k, v in pairs(mowerData) do h.spec_mower.fruitTypeConverters[k] = v end
    if withAI ~= false then
        h.addAIFruitRequirement = function(self, i, minS, maxS) table.insert(self.aiReq, {i, minS, maxS}) end
    end
    return h
end

local function hasLog(list, text)
    for _, l in ipairs(list) do if string.find(l, text, 1, true) then return true end end
    return false
end

------------------------------------------------------------------------------------------------ the extra crops
makeWorld()
local extra = {}
for f, fill in pairs(G.extraFruits) do extra[f] = fill end
check(count(extra) == 4 and extra[2] == 102 and extra[3] == 103 and extra[4] == 104 and extra[6] == 106,
    "CROP-010 the extra crops are the grain header crops with a fill type and no COMBINE_MOWER conversion")
check(extra[1] == nil and extra[7] == nil and extra[9] == nil, "CROP-011 crops the map converts are not extra crops")
check(extra[8] == nil, "CROP-011 a crop without a fill type is skipped")
check(extra[5] == nil and extra[10] == nil, "CROP-010 crops outside the GRAINHEADER category are not extra crops")

makeWorld({mower={}})
check(count(G.extraFruits) == 7 and G.extraFruits[1] == 101 and G.extraFruits[8] == nil,
    "CROP-012 without COMBINE_MOWER data every grain header crop with a fill type is extra")
makeWorld({noCategory=true})
check(count(G.extraFruits) == 0, "CROP-012 without a GRAINHEADER category there are no extra crops")
G.resolveDrops()
check(count(G.drops) == 0, "CROP-012 without extra crops nothing is decided")

------------------------------------------------------------------------------------------------ the normal map
makeWorld()
local h1 = newHeader()
h1.spec_mower.fruitTypeConverters[3] = {fillTypeIndex=999, conversionFactor=7}   -- the header already has triticale
local own3 = h1.spec_mower.fruitTypeConverters[3]
G.onLoad(h1)
local conv = h1.spec_mower.fruitTypeConverters
check(G.drops[2] == 2002 and conv[2].fillTypeIndex == 2002, "CROP-021 rye is laid as PX150_RYE_SWATH")
check(G.drops[3] == 2003, "CROP-021 triticale is laid as PX150_TRITICALE_SWATH")
check(conv[3] == own3 and conv[3].conversionFactor == 7, "CROP-030 a crop the header already converts is left as it is")
check(G.drops[4] == 104 and conv[4].fillTypeIndex == 104, "CROP-024 sorghum is laid as its own grain")
check(G.drops[6] == nil and conv[6] == nil, "CROP-024 spelt, whose grain the map can't lay, is not added")
check(conv[1] == mowerData[1] and conv[7] == mowerData[7], "CROP-011 converted crops keep the map's record")

-- Amounts (CROP-040, CROP-041, CROP-043), worked out by hand from the mock game.
check(approx(conv[4].conversionFactor, grainL[4] / STRAW), "CROP-040 sorghum's factor is grain/windrow liters")
check(hasLog(logInfo, "SORGHUM grain row matched to grain yield"), "CROP-040 the log shows the grain row amounts")
check(approx(conv[2].conversionFactor, 1.2 * grainL[2] / grainL[1]),
    "CROP-041 rye's factor = wheat's laid liters x wheat's factor 1.2 x rye/wheat grain per m2 / rye's laid liters")
check(approx(conv[3] and G.headerFactors[3], 1.2 * grainL[3] / grainL[1]), "CROP-041 triticale's factor likewise")
local ryePickup = pickup[2002]
check(ryePickup ~= nil and ryePickup.targetFillTypeIndex == 102 and approx(ryePickup.conversionFactor,
    grainL[1] / STRAW * 1.25 * 1.25 / 1), "CROP-043 the PW8 factor of the rye swath = wheat swath grain per liter x 1.25 / 1")
-- Grain from one test area: rye must give its own yield in the same proportion as wheat gives wheat.
local area = G.TEST_AREA
local ryeGrain = area * STRAW * conv[2].conversionFactor * 1 * ryePickup.conversionFactor
local wheatGrain = area * STRAW * 1.2 * (grainL[1] / STRAW * 1.25) * 1.25
check(area == 10000 and approx(ryeGrain / wheatGrain, grainL[2] / grainL[1], 1e-9),
    "CROP-041 CROP-043 per 10,000 m2 rye gives wheat's grain scaled by its yield, with the same PW8 bonus")
check(hasLog(logInfo, "RYE amounts matched to WHEAT") and hasLog(logInfo, "PW8 x"),
    "CROP-043 the log shows the amounts before and after and both factors")
check(#logWarning == 0, "CROP-044 no warning when the amounts can be measured")

-- covers CROP-050
local byFrom = {}
for _, a in ipairs(added) do byFrom[a.from] = a end
check(byFrom[104] and byFrom[104].converter == 7 and byFrom[104].to == 104 and byFrom[104].factor == 1,
    "CROP-050 the PW8 picks up the sorghum grain row as sorghum, factor 1")
check(byFrom[2002] and byFrom[2002].to == 102 and byFrom[2003] and byFrom[2003].to == 103,
    "CROP-050 the PW8 picks up the mod's swaths as rye and triticale")
check(#added == 3, "CROP-050 one PW8 conversion per decided crop, none for the others")

-- covers CROP-031
local ai = {}
for _, r in ipairs(h1.aiReq) do ai[r[1]] = r end
check(ai[2] and ai[2][2] == 6 and ai[2][3] == 12 and ai[4] and ai[4][2] == 8 and ai[4][3] == 14,
    "CROP-031 each added crop is an AI fruit requirement from its min to its max harvesting state")
check(ai[3] == nil and ai[1] == nil and #h1.aiReq == 2, "CROP-031 only crops the header adds become AI requirements")

-- covers CROP-020: a second header uses the same decisions, nothing is measured or added again
local drops = G.drops
layable[2002] = nil
logInfo = {}
local h2 = newHeader(false)
G.onLoad(h2)
check(G.drops == drops and h2.spec_mower.fruitTypeConverters[2].fillTypeIndex == 2002 and #added == 3
    and #logInfo == 0, "CROP-020 the decisions are made once per map, at the first header")
check(h2.spec_mower.fruitTypeConverters[4].fillTypeIndex == 104 and h2.spec_mower.fruitTypeConverters[3].fillTypeIndex == 2003,
    "CROP-030 CROP-031 a header without AI fruit requirements still gets the crops")

-- covers CROP-013: loading a map starts over
makeWorld({layable={[1001]=true, [1007]=true, [1009]=true, [101]=true, [102]=true, [103]=true, [104]=true}})
check(G.drops == nil, "CROP-013 a map load drops the previous decisions")
G.onLoad(newHeader())
check(G.drops[2] == 1007, "CROP-013 the new map is decided again (rye now on a map swath)")

------------------------------------------------------------------------------------------------ no heap for the mod's swaths
-- rye (139,129,102): wheat 1872, barley 2740, canola 1644 -> CANOLA_CUT; triticale (168,127,69): wheat 870 -> WHEAT_CUT
makeWorld({layable={[1001]=true, [1007]=true, [1009]=true, [1010]=true, [101]=true, [102]=true, [103]=true, [104]=true}})
local h3 = newHeader()
G.onLoad(h3)
check(G.drops[2] == 1007, "CROP-022 rye goes to the closest map swath in color, CANOLA_CUT")
check(G.drops[3] == 1001, "CROP-022 triticale goes to the closest map swath in color, WHEAT_CUT")
check(hasLog(logInfo, "no free heap slot for RYE swath, laying CANOLA_CUT instead")
    and hasLog(logInfo, "no free heap slot for TRITICALE swath, laying WHEAT_CUT instead"), "CROP-022 the log says so")
check(approx(h3.spec_mower.fruitTypeConverters[2].conversionFactor, 1 * grainL[2] / grainL[7]),
    "CROP-041 rye on canola's swath is matched to canola (factor 1, grain per m2 ratio)")
check(approx(h3.spec_mower.fruitTypeConverters[3].conversionFactor, 1.2 * grainL[3] / grainL[1]),
    "CROP-041 triticale on wheat's swath is matched to wheat")
check(#added == 1 and added[1].from == 104, "CROP-050 a map swath the PW8 picks up keeps the map's conversion")
check(pickup[1007].targetFillTypeIndex == 107 and pickup[1001].targetFillTypeIndex == 101,
    "CROP-050 rye laid as a map swath is picked up as that swath's crop")

-- canola can't be laid: rye falls to wheat; a swath without a known color (ALFALFA_WINDROW) is never chosen
makeWorld({layable={[1001]=true, [1009]=true, [1010]=true, [101]=true, [102]=true, [103]=true, [104]=true}})
G.onLoad(newHeader())
check(G.drops[2] == 1001, "CROP-023 a map swath the map can't lay is never chosen (rye goes to wheat)")
makeWorld({layable={[1010]=true, [101]=true, [102]=true, [103]=true, [104]=true}})
G.onLoad(newHeader())
check(G.drops[2] == 102 and G.drops[3] == 103, "CROP-023 with no colored map swath left, rye and triticale are laid as grain")
check(approx(G.headerFactors[2], grainL[2] / STRAW), "CROP-023 CROP-040 rye as grain is laid at its grain amount")

-- the fill types of the mod are missing entirely (no free fill type): same as no heap
makeWorld({noOwnFillTypes=true})
G.onLoad(newHeader())
check(G.drops[2] == 1007 and G.drops[3] == 1001, "CROP-022 without the mod's swath fill types the map swath is used")

------------------------------------------------------------------------------------------------ the linked crop
-- WHEAT_CUT converted from two crops: WHEAT names it (factor 1.2), crop 4 doesn't (factor 5): WHEAT counts.
for _, order in ipairs({{1, 4}, {4, 1}}) do
    local m = {}
    for _, k in ipairs(order) do
        m[k] = k == 1 and {fillTypeIndex=1001, conversionFactor=1.2} or {fillTypeIndex=1001, conversionFactor=5}
    end
    m[7] = {fillTypeIndex=1007, conversionFactor=1}
    makeWorld({mower=m})
    G.resolveDrops()
    check(approx(G.headerFactors[2], 1.2 * grainL[2] / grainL[1]),
        "CROP-042 the crop that names the swath is the linked crop, whatever the order")
end
-- BARLEY_CUT is converted from BARLEY, which doesn't name it: BARLEY is the linked crop by fallback
makeWorld({layable={[1009]=true, [101]=true, [102]=true, [103]=true, [104]=true}})
G.resolveDrops()
check(G.drops[2] == 1009 and approx(G.headerFactors[2], 0.9 * grainL[2] / grainL[9]),
    "CROP-042 a crop that converts to the swath without naming it is the fallback linked crop")
-- the mod's swath without WHEAT naming WHEAT_CUT: the reference is the fill type WHEAT_CUT by name
makeWorld({linkWheat=false})
G.resolveDrops()
check(approx(G.headerFactors[2], 1.2 * grainL[2] / grainL[1]), "CROP-041 without WHEAT's link the reference is WHEAT_CUT")
-- WHEAT names a swath other than the fill type called WHEAT_CUT (here converted from sorghum, factor 5): WHEAT's own
-- link is the reference, so rye is matched to wheat, not to sorghum
makeWorld({wheatSwath=1012, mower={[1]={fillTypeIndex=1012, conversionFactor=1.2},
    [4]={fillTypeIndex=1001, conversionFactor=5}, [7]={fillTypeIndex=1007, conversionFactor=1}}})
G.resolveDrops()
check(G.drops[2] == 2002 and approx(G.headerFactors[2], 1.2 * grainL[2] / grainL[1]),
    "CROP-041 for the mod's swaths the reference is WHEAT's windrow fill type before the fill type WHEAT_CUT")

------------------------------------------------------------------------------------------------ can't measure
makeWorld({noMeasure=true})
local h4 = newHeader()
G.onLoad(h4)
check(h4.spec_mower.fruitTypeConverters[2].conversionFactor == 1 and pickup[2002].conversionFactor == 1,
    "CROP-044 without the measuring functions rye keeps factor 1 on the header and the PW8")
check(hasLog(logWarning, "could not measure swath amounts for RYE; left unchanged"), "CROP-044 the log warns")
check(h4.spec_mower.fruitTypeConverters[4].conversionFactor == 1, "CROP-040 without measuring, a grain row keeps 1")

makeWorld({mower={[7]={fillTypeIndex=1007, conversionFactor=1}}, linkWheat=false})
G.resolveDrops()
check(G.headerFactors[2] == nil and pickup[2002].conversionFactor == 1 and hasLog(logWarning, "RYE"),
    "CROP-044 no linked crop: factor 1 and a warning")

grainL[2] = 0
makeWorld()
G.resolveDrops()
check(G.headerFactors[2] == nil and hasLog(logWarning, "could not measure swath amounts for RYE"),
    "CROP-044 a zero grain yield: factor 1 and a warning")
grainL[2] = 0.96

makeWorld({laidPerSqm=math.huge})
G.resolveDrops()
check(G.headerFactors[2] == nil and hasLog(logWarning, "RYE"), "CROP-044 an infinite amount: factor 1 and a warning")
check(G.headerFactors[4] == nil, "CROP-040 an infinite windrow amount: the grain row keeps 1")

makeWorld({laidPerSqm=0.5})
G.resolveDrops()
check(G.headerFactors[4] == nil, "CROP-040 when the grain isn't less than the windrow amount the factor stays 1")

------------------------------------------------------------------------------------------------ no PW8 converter
makeWorld({noPickup=true})
G.onLoad(newHeader())
check(#added == 0 and G.drops[2] == 2002, "CROP-051 without a PICKUPHEADER_GRAIN converter nothing is added")

------------------------------------------------------------------------------------------------ yield bonus on top
makeWorld()
local h5 = newHeader()
G.onLoad(h5)
Y.onPostLoad(h5)
local c5 = h5.spec_mower.fruitTypeConverters
check(approx(c5[4].conversionFactor, grainL[4] / STRAW * 1.10),
    "YIELD-030 sorghum (no windrow fill type) gets 10% on top of its grain row factor")
check(approx(c5[1].conversionFactor, 1.2) and approx(mowerData[1].conversionFactor, 1.2), "YIELD-030 wheat keeps its factor")

------------------------------------------------------------------------------------------------ pickup effects
loads = {}
g_motionPathEffectManager = {loadMotionPathEffectsXML = function(self, file, dir, mod)
    table.insert(loads, {file, dir, mod})
end}
local ftm = {getFillTypeIndexByName = function(self, n) if n == "PX150_RYE_SWATH" then return 2002 end end}
FillTypeManager.loadModFillTypes(ftm)
check(#loads == 1 and loads[1][1] == "fillTypes/px150PickupEffects.xml" and loads[1][2] == "C:/Mods/FS25_PX150XL/"
    and loads[1][3] == "FS25_PX150XL", "CROP-060 the pickup effects load from the mod's folder with its name")
FillTypeManager.loadModFillTypes({getFillTypeIndexByName = function() return nil end})
check(#loads == 1, "CROP-060 nothing loads when PX150_RYE_SWATH doesn't exist")
g_motionPathEffectManager = nil
FillTypeManager.loadModFillTypes(ftm)
check(#loads == 1, "CROP-060 nothing loads without a motion path effect manager")

------------------------------------------------------------------------------------------------ shop crop list
makeWorld()
local item = {xmlFilename="c:/mods/fs25_px150xl/PX150XLWINDROWER.xml", fillTypes={101, 109, 102}}
local list = FillUnit.getSpecValueFillTypes(item, nil, nil)
check(joined(list) == "101,109,102,107,110",
    "CROP-070 the game's list, then the COMBINE_MOWER crops' fill types in fruit order, each once (" .. joined(list) .. ")")
local other = {xmlFilename="C:/Mods/FS25_PX150XL/otherHeader.xml", fillTypes={101}}
check(FillUnit.getSpecValueFillTypes(other, nil, nil) == other.fillTypes, "CROP-071 another store item keeps the game's list")
local otherMod = {xmlFilename="C:/Mods/FS25_Other/px150xlWindrower.xml", fillTypes={101}}
check(FillUnit.getSpecValueFillTypes(otherMod, nil, nil) == otherMod.fillTypes,
    "CROP-071 the same file name in another mod keeps the game's list")
local empty = {xmlFilename="C:/Mods/FS25_PX150XL/px150xlWindrower.xml"}
check(joined(FillUnit.getSpecValueFillTypes(empty, nil, nil)) == "101,107,109,110",
    "CROP-070 without a game list the shop shows the COMBINE_MOWER crops")

-- covers CROP-071: a game without FillUnit.getSpecValueFillTypes gets no shop hook (the script loads anyway)
FillUnit = {}
loadScript("scripts/PX150GrainHeaderCrops.lua")
check(FillUnit.getSpecValueFillTypes == nil, "CROP-071 without the game's function the script adds none")
FillUnit = nil
loadScript("scripts/PX150GrainHeaderCrops.lua")
check(FillUnit == nil and PX150GrainHeaderCrops.getShopFillTypes ~= nil, "CROP-071 without FillUnit the script loads and changes nothing")
