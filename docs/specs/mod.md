# Mod package (MOD)
What modDesc.xml tells the game about the mod and what the built zip contains. The mod adds one machine, the
PX150 XL windrower header for the MacDon M1240 (built from the base-game John Deere HD50F header), two swath fill
types and four small specializations.

## modDesc
- **MOD-010** The mod list shows the title "PX150 XL Windrower Pro Edition" (German "PX150 XL Schwadschneidwerk Pro
  Edition") and the author "DTM Mods, PropaineX".
- **MOD-020** modDesc.xml has descVersion 116 (the current game version; GIANTS TestRunner 0.9.24 accepts only 116).
- **MOD-030** The mod declares multiplayer support (`<multiplayer supported="true">`), so it runs on a dedicated
  server.
- **MOD-040** The mod icon is `icon_px150xl.dds`: 512x512, DXT1, without mipmaps.
- **MOD-050** The mod needs the MacDon Pack DLC: its only dependency is `pdlc_macDonPack`.
- **MOD-060** The mod adds exactly one store item, `px150xlWindrower.xml`.
- **MOD-070** The mod registers four specializations, in this order: `yieldBonus` (class `PX150YieldBonus`),
  `grainHeaderCrops` (`PX150GrainHeaderCrops`), `loweredClearance` (`PX150LoweredClearance`) and `shopDisplay`
  (`PX150ShopDisplay`), each from the script of the same class name in `scripts/`.
- **MOD-080** It registers the vehicle type `px150Windrower`: the game's `mower` type (class Vehicle from
  `$dataS/scripts/vehicles/Vehicle.lua`) plus `grainHeaderCrops`, `yieldBonus`, `loweredClearance` and
  `shopDisplay`, in that order. The vehicle XML uses that type.
- **MOD-090** modDesc loads the mod's fill types from `fillTypes/px150Swaths.xml` and their heap types from
  `fillTypes/px150SwathHeights.xml` (see SWATH-010 and SWATH-050).
- **MOD-100** modDesc defines eight texts: `px150_ryeSwath` "Rye swath" (German "Roggenschwad"),
  `px150_triticaleSwath` "Triticale swath" ("Triticaleschwad"), `px150_functionWindrower` "Header for windrower to
  mow the crops and thresh them later with the combine harvester.", `px150_turnOn` "Turn on header", `px150_turnOff`
  "Turn off header", `px150_accessoriesTrim` "Accessories and trim" ("Zubehoer und Zierleisten"), `px150_macDonRed`
  "MacDon Red" ("MacDon Rot") and `px150_endCapOrange` "End cap orange" ("Endkappen-Orange"). The function text and
  the turn on and off texts are English only.
- **MOD-110** Every `$l10n_px150_` text the vehicle XML and the fill type XML use is defined in modDesc, and every
  text modDesc defines is used by one of them.
- **MOD-120** The mod adds no keys, actions or console commands: modDesc has no input bindings or actions, and no
  script registers an action event or a console command.

## Description
- **MOD-200** The English and the German description start with GIANTS' vehicle template, in this order: category,
  price, required power, working width, working speed.
- **MOD-210** The template's figures match the vehicle data: English "Special Headers", "$144,500", "61 hp (45 kW)",
  "15.2 m", "10 kph"; German "Sonderschneidwerke", "144.500 €", "61 PS (45 kW)", "15,2 m", "10 km/h". The power is
  the power consumer's 45 kW (61 hp at 1.36 hp per kW).
- **MOD-220** The English description says the header is a 15.2 m windrower header for the MacDon M1240, that it
  cuts every crop the map lists for grain headers, that rye and triticale get their own swaths, that the swaths are
  picked up with the MacDon PW8, and that it requires the MacDon Pack (DLC).
- **MOD-230** Both descriptions end with the changelog, newest version first; the first entry is the current
  version in modDesc.xml, and PATCH_NOTES.md starts with the same version.
- **MOD-231** The German changelog has an entry for every version the English one has, and each German entry is
  written in German (none is a copy of the English text).
- **MOD-240** No modder name (PropaineX, Fennell) appears in the title, the descriptions, the l10n texts or the
  texts of the vehicle XML; the author field is the only place.

## Docs
- **MOD-300** These figures in README.md match the mod: 15.2 m working width (STORE-040), 2.45 t (VEH-030), 25% more
  yield on alfalfa, clover and field grass (YIELD-010), lowered at 0.30 m (VEH-110), the color option at $250 with
  MacDon Red as the default (CFG-010, CFG-020).
- **MOD-301** README.md gives crops whose combine leaves no straw 10% more yield (YIELD-011), in the feature list
  and in the developer notes; it never promises them 25%.
- **MOD-302** README.md describes the ground fit the way it runs (CLEAR-030): once per attachment, the first time
  the windrower is at 1 km/h or less from 0.75 s after attaching; it doesn't say the header has to be attached
  standing still.
- **MOD-303** The version README.md's developer notes call current is the version in modDesc.xml.
- **MOD-310** The PATCH_NOTES.md entry for 2.9.1.0, the last change to the yield bonus, matches it: 10% on crops
  whose combine leaves no straw, 25% on alfalfa, clover and field grass (YIELD-010, YIELD-011).
- **MOD-320** modhub/README.md (the ModHub upload form) gives the version in modDesc.xml, and its notes before
  uploading match the mod: the store brand is MacDon (STORE-010), the build already leaves out the base-game HD50F
  copies (MOD-410), and the open points are the PropaineX lettering on the model, the missing French texts and the
  English-only function and turn on and off texts (MOD-100).

## The zip
- **MOD-400** The build's zip is `FS25_PX150XL.zip`, the repository's name (build.yml sets no other `zip-name`), the
  name README.md tells players to download.
- **MOD-410** The zip leaves out the working copy of the base-game John Deere HD50F header (`headerHD50F.xml`,
  `headerHD50F.i3d` and its `.shapes`, the `headerHD50F*.dds` textures, `store_headerHD50F.dds`, `beltXArray.dds`
  and `textures/johnDeere/`) and the old brand image `brand_propainex.dds`. The i3d and the vehicle XML load the John
  Deere textures from the game (`$data/vehicles/johnDeere/`), never from the mod.
- **MOD-420** Every file modDesc.xml, the vehicle XML, the i3d and the fill type XML files name without `$` exists in
  the mod and is shipped: the i3d and its `.shapes`, the shop image, the icon, the four scripts, the three fill type
  XML files and the four swath textures.
