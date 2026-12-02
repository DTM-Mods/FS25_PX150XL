# Yield bonus (YIELD)
The specialization `yieldBonus` in `scripts/PX150YieldBonus.lua`. It gives this header a fixed yield bonus on some
crops by raising the factor of its own copies of the mower's conversion records; every other implement keeps the
map's factors.

## Specialization
- **YIELD-001** The specialization needs the game's Mower specialization: its prerequisites are met only when Mower is
  there.
- **YIELD-002** It listens only to `onPostLoad`.

## Bonus
- **YIELD-010** Alfalfa, clover and field grass (`ALFALFA`, `CLOVER`, `FIELDGRASS`) get a factor of 1.25: 25% more.
- **YIELD-011** Every other crop whose combine leaves no straw (its fruit type has no windrow fill type, for example
  soybean, canola or sorghum on most maps) gets a factor of 1.10: 10% more.
- **YIELD-012** Alfalfa, clover and field grass get 25% even when they have no windrow fill type (the higher bonus
  wins).
- **YIELD-013** Every other crop (one that leaves straw), and a converter entry whose crop the game doesn't know,
  keeps the map's record and factor unchanged.

## The header's own records
- **YIELD-020** For each crop with a bonus the header gets its own copy of the conversion record, with every field of
  the original and the conversion factor multiplied by the bonus. The map's shared record is never changed, so other
  implements and other headers keep their yield.
- **YIELD-021** The bonus is applied once per header at load: two or more headers each get the bonus once, and the
  bonus never stacks.
- **YIELD-030** Crops the header adds for the map (CROP-030) get the bonus by the same rules, multiplied onto their
  amount factor (CROP-040, CROP-041).

## In the game
- **YIELD-040** Cutting alfalfa, clover or field grass with this header gives 25% more than another windrower header
  on the same field. [manual]
