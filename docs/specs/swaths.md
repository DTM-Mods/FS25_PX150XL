# Rye and triticale swaths (SWATH)
The mod's own swath fill types for rye and triticale, their ground heaps and the PW8's pickup effect for them, from
`fillTypes/px150Swaths.xml`, `fillTypes/px150SwathHeights.xml` and `fillTypes/px150PickupEffects.xml`. Everything but
the color is copied from the base game's wheat swath (`WHEAT_CUT`). What the header lays them for is CROP-021.

## Fill types
- **SWATH-010** The mod adds two fill types, `PX150_RYE_SWATH` titled "Rye swath" (`$l10n_px150_ryeSwath`) and
  `PX150_TRITICALE_SWATH` titled "Triticale swath" (`$l10n_px150_triticaleSwath`), both shown in liters
  (`$l10n_unit_literShort`) and not listed on the price table.
- **SWATH-020** Both weigh 0.84 per liter, slide at more than 50 degrees (`maxPhysicalSurfaceAngle`) and are worth
  0.041 per liter, like the wheat swath.
- **SWATH-030** Both use the wheat swath's HUD icon (`hud_fill_wheatCut.png`) and its normal, height and displacement
  maps (displacement height 0.2, firmness 0.3, viscosity 0.5), with their own color textures:
  `textures/ryeSwath_diffuse.dds` and `textures/triticaleSwath_diffuse.dds`, and for the distance
  `textures/ryeSwathDistance_diffuse.dds` and `textures/triticaleSwathDistance_diffuse.dds`.
- **SWATH-040** The color textures are BC7 (DX10 format 98): the near ones 1024x1024 with 9 mipmap levels, the
  distance ones 256x256 with 7, as the game's own swath textures are.

## Heaps
- **SWATH-050** Both swaths can lie on the ground as heaps: maximum surface angle 35 degrees, fill-to-ground scale
  6.0, no smoothing, collision scale 0.35 with offsets 0.10 (base), 0.10 (minimum) and 1.20 (maximum). On a map with
  no free heap slot the game skips them and CROP-022 applies.

## PW8 pickup effect
- **SWATH-060** The pickup effect file adds the base game's pickup intake effect (`PICKUPIN`, from
  `$data/effects/pickup/pickupIN.i3d`, speed scale 1.4, 12 effect meshes) and output effect (`PICKUPOUT`, from
  `pickupOUT.i3d`, speed scale 0.65, one mesh) for exactly the two swaths, with the base straw material for both.

## In the game
- **SWATH-070** The rye swath looks gray-brown like rye grain, the triticale swath golden like triticale grain, near
  and from a distance. [manual]
