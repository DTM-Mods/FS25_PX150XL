# Shop configurations (CFG)
The one option the shop offers when buying the header: "Accessories and trim", a color for the two end-cap stickers
and the custom MacDon mounting bracket. It is the game's own design color configuration, so the savegame keeps the
choice and every player in multiplayer sees the same.

## Accessories and trim
- **CFG-010** The shop offers a design color configuration titled "Accessories and trim"
  (`$l10n_px150_accessoriesTrim`) with the game's full default color palette (`useDefaultColors`), every color at a
  price of 250, painted with the `calibratedPaint` material template.
- **CFG-020** Two colors of the mod's own come with it, at 250 each: "MacDon Red" (`$l10n_px150_macDonRed`, the
  game's `MACDON_RED`, the default) and "End cap orange" (`$l10n_px150_endCapOrange`, `0.8 0.16 0.018`), both with
  `calibratedPaint`.
- **CFG-030** The chosen color goes only to the material slot `px150_endCapSticker`, and only as a color
  (`materialTemplateUseColorOnly`): the parts keep their own material.

## Painted parts
- **CFG-100** In `px150xlWindrower.i3d` the parts in that color share the material `PX150XL_endCapSticker_mat`: the
  two end-cap stickers, the square steel crossbar and the mounting bracket's hitch plates, arms, caps, cheeks, floors,
  posts and the welds joining each arm to its post (19 shapes in all).
- **CFG-110** The hitch pin and its head, the two mount bolts and the two keeper clips use the steel material
  `PX150XL_fixed_steel_pins` (color `0.55 0.55 0.56`), and the model lettering on both sides and the rear brand
  lettering use `PX150XL_lettering_white`; no other shape uses the configurable material.
- **CFG-120** Choosing a color in the shop repaints the stickers and the bracket and nothing else (frame, black
  stripes, lettering, reel discs and pins keep their finish), and the choice is still there after saving and
  loading. [manual]
