# Crops the header cuts (CROP)
The specialization `grainHeaderCrops` in `scripts/PX150GrainHeaderCrops.lua`. The game's mower cuts only the crops of
its `COMBINE_MOWER` converter (on most maps wheat, barley, oat, canola, soybean and the like, laid as their swath).
This script lets the header cut every crop the loaded map lists for grain headers: rye and triticale are laid as
the mod's own swaths (SWATH), every other extra crop as a row of its own grain, and the MacDon PW8 pickup header
learns to pick them up. Nothing is named per map: the list comes from the map every time.

## Specialization
- **CROP-001** The specialization needs the game's Mower specialization: its prerequisites are met only when Mower
  is there.
- **CROP-002** It listens only to `onLoad`, which runs before the yield bonus's `onPostLoad`, so the crops it adds get
  the yield bonus too (YIELD-030).

## The map's extra crops
- **CROP-010** After the map's fruit types load (appended to `FruitTypeManager.loadMapData`), the script collects the
  map's extra crops: every crop of the `GRAINHEADER` category that has a fill type and no `COMBINE_MOWER` conversion.
- **CROP-011** A grain header crop the map already converts (`COMBINE_MOWER`) is not an extra crop: the header lays it
  as the map's swath, as the game does. A crop without a fill type is skipped.
- **CROP-012** Without a `COMBINE_MOWER` converter every grain header crop with a fill type is an extra crop; without
  a `GRAINHEADER` category there are none.
- **CROP-013** Each map load starts over: the previous map's extra crops and decisions are dropped and decided again.

## What each crop is laid as
- **CROP-020** What each extra crop is laid as is decided once per map, when the first header loads; every later
  header uses the same decisions.
- **CROP-021** Rye (`RYE`) is laid as `PX150_RYE_SWATH` and triticale (`TRITICALE`) as `PX150_TRITICALE_SWATH`
  when the map can lay that fill type as a heap (it has a heap type for it).
- **CROP-022** When the map has no heap for the mod's swath, rye and triticale are laid as the map swath closest in
  color to their grain (rye 139, 129, 102; triticale 168, 127, 69): the closest, by squared RGB distance, of the
  map's `COMBINE_MOWER` swaths with a known color (wheat 143, 113, 62; barley 145, 109, 54; oat 131, 104, 53;
  canola 141, 107, 68; soybean 119, 96, 43) that the map can lay. The log says "no free heap slot for <crop>
  swath, laying <swath> instead".
- **CROP-023** A map swath without a known color, or one the map can't lay, is never chosen; when none is left, rye
  and triticale are laid as their own grain like the other crops.
- **CROP-024** Every other extra crop is laid as a row of its own grain fill type, when the map can lay that grain as a
  heap. An extra crop whose grain the map can't lay is not added: the header doesn't cut it.

## The header's converter
- **CROP-030** At load every header adds each decided extra crop to its own converter: the crop becomes the decided
  fill type with the amount factor of CROP-040 or CROP-041 (1 when none was measured). A crop the header's
  converter already has is left as it is.
- **CROP-031** Each crop it adds is also an AI fruit requirement, from the crop's minimum to its maximum harvesting
  growth state, so an AI helper cuts it; a vehicle without AI fruit requirements just gets the converter entry.

## Amounts
- **CROP-040** A crop laid as its own grain is laid at its grain amount, not its straw amount: its factor is the
  crop's grain liters divided by its windrow liters on a 10,000 m2 test area (the game's
  `getFruitTypeAreaLiters`), when both are positive and the grain is less; otherwise its factor stays 1. The log
  shows the amounts and the factor.
- **CROP-041** A crop laid as a swath is laid at the same volume per grain liter as the crop the game links to that
  swath: its factor is the linked crop's laid liters times the linked crop's own converter factor, times the crop's
  grain yield per m2 over the linked crop's, divided by the crop's own laid liters. For the mod's swaths the linked
  crop is the one linked to wheat's swath (`WHEAT`'s windrow fill type, or `WHEAT_CUT`).
- **CROP-042** The linked crop is the `COMBINE_MOWER` crop that converts to the swath and names it as its windrow fill
  type; when none names it, any crop that converts to it.
- **CROP-043** For the mod's swaths the PW8 factor makes a liter of the swath give as much grain as a liter of the
  linked crop's swath, with the same PW8 bonus: the linked swath's grain per liter, times its PW8 factor (1 when it has
  none), over the mod's swath's own grain per liter (the game's `getCutWindrowHarvestFillLevel`). The log shows the
  amounts before and after and both factors.
- **CROP-044** When the amounts can't be measured (the game lacks the measuring functions, no linked crop, a zero,
  negative or infinite amount), the crop keeps factor 1 on the header and on the PW8, and the log warns "could not
  measure swath amounts for <crop>; left unchanged".

## PW8 pickup
- **CROP-050** For every decided crop whose laid fill type the PW8 (`PICKUPHEADER_GRAIN` converter) doesn't pick up
  yet, the script adds a conversion from that fill type to the crop's grain: factor 1 for a grain row, the factor of
  CROP-043 for the mod's swaths. A fill type the PW8 already picks up (a map swath) keeps the map's conversion, so
  rye laid as wheat swath is picked up as wheat.
- **CROP-051** Without a `PICKUPHEADER_GRAIN` converter nothing is added.
- **CROP-060** After the mods' fill types load (appended to `FillTypeManager.loadModFillTypes`), when
  `PX150_RYE_SWATH` exists and the game has a motion path effect manager, the script loads
  `fillTypes/px150PickupEffects.xml` from the mod's folder (with the mod's name), so the PW8 shows straw going in on
  the mod's swaths (SWATH-060).

## Shop crop list
- **CROP-070** For this mod's `px150xlWindrower.xml` (path compared without case), the shop's crop list is the game's
  list (the `grainHeader` category) followed by the fill type of every `COMBINE_MOWER` crop (for example alfalfa and
  clover on maps that convert them), in fruit type order, each fill type once.
- **CROP-071** Every other store item keeps the game's list unchanged; when the game has no
  `FillUnit.getSpecValueFillTypes`, the script changes nothing in the shop.

## In the game
- **CROP-080** On a map with rye and triticale (for example NF Marsch) the header cuts them and lays their swaths, and
  the PW8 picks them up with straw going in. [manual]
