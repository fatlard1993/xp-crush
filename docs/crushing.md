# Crushing

Three things crush:

- **A piston.** An item driven into a block by a moving piston block, the way a mob would be squashed. Pistons from [Piston Extension](https://github.com/fatlard1993/piston-extension) set to a longer reach crush too.
- **An anvil.** Or a falling stalactite: anything that lands hard enough to hurt a mob. It has to have fallen more than one block, as it does to hurt.
- **A falling column.** Sand, gravel, concrete powder: a plain falling block landing on an item as part of a column of at least two. One block on its own just pops the item out of the hole it filled, so one block on its own does nothing here either.

The item is destroyed where it lay, breaking with its own particles and sound, and its experience comes out over the top of whatever crushed it.

**Harder pays more.** An anvil dropped from higher, a taller column of sand, a longer line of blocks behind a piston head: each block of fall beyond the second and each extra block in the stack or the chain adds to what the item pays, up to a ceiling of four times. An anvil from ten up pays nearly double; a piston shoving a full line of twelve pays the ceiling. Pistons closing on one item from several sides add their lines together, and two heads meeting from opposite sides count for more again: being caught between two things driving is not the same as being driven into a wall. A ring of four heads with a block each, pressing on both axes, reaches the ceiling.

## What an item is worth

Worked out from the recipe tree rather than written down per item, because the tree already knows. A crafted thing is worth its ingredients plus a little for the crafting, divided by how many the recipe makes. Where several recipes make it, the cheapest one sets the price, since that is the one a player would have used. Smelting, stonecutting, smithing and brewing all count as recipes.

The bottom of the tree is a price list of raw materials in the config: a diamond, an ender pearl, a nether star. Anything raw that is not on the list is worth a lump of cobblestone, which is very little.

On top of the item's own price:

- **Rarity** multiplies it. The item's own rarity, before an enchantment bumps it.
- **Every enchantment level** adds a flat amount, on tools and on books alike.
- **A worn tool** pays for what is left of it. A pickaxe on its last swing was mostly spent already.
- **A shulker box or a bundle** pays for what is inside, crushed along with it.

So a stack of cobblestone pays about three points, a diamond pickaxe about six, and a netherite sword with a full set of enchantments pays like the evening it cost.
