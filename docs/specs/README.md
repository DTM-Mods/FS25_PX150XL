# Specs

What this mod must do, as numbered requirements. The offline tests in `tests/` name the IDs they check;
`spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github, `ci/README.md`, section "Specs").
Run everything with `python tests/run_all.py` from the mod's root.

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**YIELD-012**~~ Retired in 3.0.0.0, replaced by YIELD-031.`); its number is never used
again.

| File | Area | IDs |
|------|------|-----|
| [mod.md](mod.md) | The mod package: modDesc.xml (title, author, dependency, texts, scripts, vehicle type, description) and what the zip ships | `MOD-` |
| [store.md](store.md) | The shop entry: name, brand, category, price, specs, images, and the showroom display script `scripts/PX150ShopDisplay.lua` | `STORE-` |
| [configs.md](configs.md) | The shop configuration "Accessories and trim": colors, price, which parts it paints | `CFG-` |
| [vehicle.md](vehicle.md) | The vehicle data in `px150xlWindrower.xml` and `px150xlWindrower.i3d`: body, hitch, work areas, reel, turning on, AI, wear | `VEH-` |
| [crops.md](crops.md) | The script `scripts/PX150GrainHeaderCrops.lua`: which crops the header cuts, what it lays them as, the amounts, the PW8 pickup and the shop's crop list | `CROP-` |
| [swaths.md](swaths.md) | The mod's own rye and triticale swaths: `fillTypes/px150Swaths.xml`, `px150SwathHeights.xml`, `px150PickupEffects.xml` and their textures | `SWATH-` |
| [yield.md](yield.md) | The script `scripts/PX150YieldBonus.lua`: the header's yield bonus | `YIELD-` |
| [clearance.md](clearance.md) | The script `scripts/PX150LoweredClearance.lua`: the lowered stance fit after attaching, and its multiplayer sync | `CLEAR-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, plow; cover crop, not `catch crop`):
the spec check reports British spellings and terms.
