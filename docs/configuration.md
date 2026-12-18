# Configuration

`config/xp-crush.properties`, written out in full on first run with the price list in it.

| Key | Default | |
|---|---|---|
| `pistons` | true | Pistons crush |
| `falling_blocks` | true | Anvils and stalactites crush |
| `falling_columns` | true | Columns of plain falling blocks crush |
| `column_min` | 2 | How many falling blocks make a column |
| `xp_per_block_fallen` | 0.1 | Added to the multiplier per block of fall beyond two |
| `xp_per_block_stacked` | 0.25 | Added per extra block in a column or behind a piston head |
| `xp_per_squeeze` | 1.0 | Added per axis pressed from both sides at once |
| `force_cap` | 4.0 | The most the multiplier can reach |
| `hopper_bottles` | true | Hoppers fill empty bottles from orbs |
| `xp_per_bottle` | 7 | Points to fill one bottle, and what one mends at the anvil |
| `anvil_bottles` | true | Anvils repair mending items with bottles |
| `tomes` | true | Lecterns bind experience into tomes |
| `tome_binding_share` | 0.05 | Base share of the bound points spent on the binding, on top |
| `tome_binding_share_per_thousand` | 0.05 | Added to the share per thousand points bound |
| `tome_binding_share_max` | 0.5 | The most the share can reach |
| `tome_minimum_points` | 100 | Below this the book is turned away with a note |
| `xp_per_raw_item` | 0.05 | A raw material not on the price list |
| `xp_per_craft_step` | 0.05 | Added per recipe on the way to an item |
| `xp_per_enchantment_level` | 1.0 | Added per level of every enchantment |
| `rarity_uncommon` / `rarity_rare` / `rarity_epic` | 2 / 4 / 8 | Multipliers by rarity |
| `worth.<item id>` | see file | A raw material's price, in experience points each |
