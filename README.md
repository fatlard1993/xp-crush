# XP Crush

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/xp-crush"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

An item on the floor is worth what went into it, and vanilla has no way to get any of that back. It burns, it despawns, it falls in lava, and the diamonds it was made of are gone. Here, an item that gets **crushed** turns into experience orbs instead, and the amount is worked out from what it took to make. And a few more ways for experience to move: hoppers fill bottles, anvils mend with them, lecterns bind experience into books.

![An anvil fallen onto a stone floor where a pile of diamond gear lay, with the experience it crushed out of them spilled in green orbs all round it](screenshots/crushed.jpg)

## Good to know

- **Three things crush**: a piston, an anvil or a falling stalactite, and a falling column of sand, gravel or concrete powder.
- **Harder pays more**, up to a ceiling of four times.
- **Only crushing pays.** Items that burn, blow up or land on a cactus are destroyed by vanilla as they always were, and pay nothing.
- **Hoppers fill bottles**: a hopper with an empty glass bottle in it, or in the container it feeds, takes in the experience orbs that land in it.
- **Anvils mend with them**: a damaged item with Mending on the left of an anvil, bottles o' enchanting on the right, and it comes out repaired.
- **Lecterns bind experience into books**: write `/xp 500` on the first line of a book and quill and set it on a lectern.
- **Mobs that die on their own pay a share** of their experience, three quarters by default, with Pandorical on the server.

## Learn more

- [Crushing](docs/crushing.md): what crushes, how harder pays more, and how an item's worth is worked out from its recipes.
- [Bottles, mending, and mobs that die on their own](docs/bottles-mending-and-mobs.md): hoppers filling bottles, mending at the anvil with them, and the share paid for deaths no player had a hand in.
- [Tomes](docs/tomes.md): binding experience into a book at a lectern, what the binding costs, and why it counts points and not levels.
- [Details worth knowing](docs/details.md): fractions, merged orbs, when the recipe tree is read, price list rules, recipe loops, and how binding sets your level.
- [Configuration](docs/configuration.md): every key in `config/xp-crush.properties` and its default.

## For server owners

### Configuration

`config/xp-crush.properties`, written out in full on first run with the price list in it.

### Pandorical

XP Crush goes on the server, with [Fabric API](https://modrinth.com/mod/fabric-api). [Pandorical](https://github.com/fatlard1993/pandorical) is not needed for the crushing, the bottles, the mending and the tomes. Without Pandorical, mobs dying on their own pay nothing, and the server's log says so when it starts. With it on the server, every Java player needs it to join. Everything here happens on the server and shows up on any client as items vanishing and orbs appearing, bottles filling, and a book that glows.

With Pandorical on the server, ops get XP Crush's page in its mods menu: the switches for pistons, anvils and stalactites, falling columns, hopper bottles, anvil mending and tomes, and the column size and the experience a bottle takes. Mobs that die on their own paying a share of their XP is one of Pandorical's rules of the world, so it needs Pandorical on the server: XP Crush asks for it on, and its switch and share are on Pandorical's page. Prices and scaling stay in the file.

### Development

Installing and the map of the source are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
