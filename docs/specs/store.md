# Shop entry (STORE)
How the header appears in the shop: name, brand, category, price and the specs the shop lists, from the
`<storeData>` of `px150xlWindrower.xml`, and the small specialization `shopDisplay`
(`scripts/PX150ShopDisplay.lua`) that keeps the header still in the showroom.

## Name and category
- **STORE-010** The shop lists the header as "PX150XL Windrower", brand MACDON, in the category Special Headers
  (`specialHeaders`).
- **STORE-020** Its function line is the mod's text `$l10n_px150_functionWindrower` and its type name is the game's
  mower type (`$l10n_typeDesc_mower`).

## Price and specs
- **STORE-030** The price is 144,500 and the lifetime 600 (the value the game's age-based value loss uses).
- **STORE-040** The shop's specs show the working width 15.2 m and the crops of the game's `grainHeader` category
  (extended by CROP-070).

## Images and placement
- **STORE-050** The shop image is `store_px150xl`: the XML names the `.png`, the mod ships the `.dds` the game loads in
  its place, 512x512, DXT5, without mipmaps.
- **STORE-060** The shop shows the header at rotation 0 with the translation offset `0 0.49 0` and the rotation offset
  `-3.658 0 0`, ignoring the last component positions (`shopIgnoreLastComponentPositions`).
- **STORE-070** The shop image and the header in the showroom look right: standing on the floor, the whole header
  in view. [manual]

## Showroom display
- **STORE-100** The specialization `shopDisplay` fits every vehicle type (no prerequisites) and listens only to
  `onPostLoad`.
- **STORE-110** In the shop's showroom, after loading, every component whose rigid body is dynamic becomes kinematic,
  so the header stands still on display instead of falling or sliding; components of any other rigid body type stay
  as they are.
- **STORE-120** A header that is not in the showroom (bought or leased, in the field) keeps every component as
  loaded: it stays fully dynamic.
