package justfatlard.xp_crush.gametest;

import justfatlard.pandorical.gametest.Pictures;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerConnection;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * The picture for the readme and the mod page: an anvil dropped on a pile of gear, and the
 * experience spilled out over it.
 *
 * <p>The camera is a spectator, which orbs do not chase, so they stay where they land round the
 * anvil for the shutter.
 */
public final class Showcase implements FabricClientGameTest {
	private static final long SEED = 20261218L;

	@Override
	public void runTest(ClientGameTestContext context) {
		// Only a picture comes of this, so without -Ppictures its world is not built at all.
		if (!Pictures.wanted()) return;
		try (TestSingleplayerContext world = Pictures.world(context, SEED)) {
			TestServerContext server = world.getServer();
			TestServerConnection connection = world.getConnection();
			Pictures.stage(context, server, Pictures.MORNING);
			server.runCommand("gamerule block_drops true");

			BlockPos floor = server.computeOnServer(s -> {
				BlockPos spawn = connection.getServerPlayer().blockPosition();
				return Pictures.dryGround(s.overworld(), spawn.getX(), spawn.getZ(), 24);
			});
			if (floor == null) throw new AssertionError("no dry ground near spawn");
			int x = floor.getX(), y = floor.getY(), z = floor.getZ();
			server.runOnServer(s -> {
				ServerLevel level = s.overworld();
				Pictures.clearAround(level, floor, 10, 16);
				// A stone floor to land on, level, with the anvil's whole fall clear above it.
				for (BlockPos pos : BlockPos.betweenClosed(floor.offset(-5, -1, -5), floor.offset(6, -1, 7))) {
					level.setBlock(pos, Blocks.SMOOTH_STONE.defaultBlockState(), 3);
					for (int up = 1; up <= 15; up++) level.setBlock(pos.above(up), Blocks.AIR.defaultBlockState(), 3);
				}
			});

			Pictures.look(server, new Vec3(x + 3.2, y + 0.4, z + 4.0), new Vec3(x + 0.5, y + 0.6, z + 0.5));
			Pictures.settle(context, connection);

			// A haul rather than a trinket, so what comes out is a spill and not a speck.
			for (String item : new String[] {"diamond_pickaxe", "diamond_chestplate", "golden_apple",
					"diamond_sword", "diamond_axe", "netherite_ingot", "diamond_helmet",
					"enchanted_golden_apple", "diamond_boots", "diamond_leggings"}) {
				server.runCommand("summon minecraft:item %s %d %s {Item:{id:\"minecraft:%s\",count:1}}"
					.formatted(x + 0.5, y, z + 0.5, item));
			}
			context.waitTicks(10);
			// From high enough to pay well: each block of fall past the second adds.
			server.runCommand("setblock %d %d %d minecraft:anvil".formatted(x, y + 12, z));
			// Down in about twenty-six ticks, or later on a server still busy generating the view,
			// and then a moment for the orbs to spill. A falling anvil may land chipped or damaged,
			// the likelier the longer its fall, so any anvil will do.
			AABB around = new AABB(floor).inflate(6);
			server.waitFor(s -> s.overworld().getBlockState(floor).is(BlockTags.ANVIL)
				&& s.overworld().getEntitiesOfClass(FallingBlockEntity.class, around.expandTowards(0, 14, 0)).isEmpty());
			context.waitTicks(15);

			int orbs = server.computeOnServer(s -> s.overworld().getEntitiesOfClass(ExperienceOrb.class, around).size());
			if (orbs == 0) {
				int items = server.computeOnServer(s -> s.overworld().getEntitiesOfClass(ItemEntity.class, around).size());
				throw new AssertionError("the anvil landed and crushed nothing: " + items + " items still lie round it");
			}
			Pictures.shoot(context, connection, "crushed");
		}
	}
}
