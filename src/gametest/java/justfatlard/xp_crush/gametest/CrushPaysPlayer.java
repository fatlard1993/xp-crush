package justfatlard.xp_crush.gametest;

import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerConnection;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.phys.AABB;

/**
 * A survival player standing beside a crush gets the experience: the orbs come out of whatever did
 * the crushing and fly to them, rather than waiting inside the anvil or the pushed block.
 */
public final class CrushPaysPlayer implements FabricClientGameTest {

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!Smoke.full()) return;
		try (TestSingleplayerContext world = context.worldBuilder().create()) {
			TestServerContext server = world.getServer();
			TestServerConnection connection = world.getConnection();
			connection.waitForChunksRender();
			server.runCommand("difficulty peaceful");
			server.runCommand("gamerule block_drops true");
			// Below zero on both axes, wherever the player spawned: there a block's centre is its
			// coordinate plus a half, and an item put at the coordinate with ".5" written after it
			// lies in the next block over.
			BlockPos origin = server.computeOnServer(s -> connection.getServerPlayer().blockPosition());
			int x = Math.min(origin.getX(), 0) - 24;
			int y = 100;
			int z = Math.min(origin.getZ(), 0) - 24;
			// Carried there as a spectator, so the wait for its chunks is not a fall.
			server.runCommand("gamemode spectator @a");
			server.runCommand("tp @a %d %d %d".formatted(x, y, z));
			connection.waitForChunksRender();
			server.runCommand("gamemode survival @a");

			StringBuilder report = new StringBuilder();
			report.append(anvil(context, server, connection, x, y, z));
			report.append(piston(context, server, connection, x, y, z + 12));
			System.out.println("CRUSH PAYS\n" + report);
			if (report.toString().contains("UNPAID")) throw new AssertionError("a crush beside a player did not pay them:\n" + report);
		}
	}

	/** An anvil dropped six blocks onto a chestplate, four blocks from the player. */
	private static String anvil(ClientGameTestContext context, TestServerContext server, TestServerConnection connection,
			int x, int y, int z) {
		platform(server, x, y, z);
		stand(context, server, x + 4, y, z);
		server.runCommand("summon minecraft:item %s %d %s {Item:{id:\"minecraft:diamond_chestplate\",count:1}}".formatted(x + 0.5, y, z + 0.5));
		context.waitTicks(20);
		server.runCommand("setblock %d %d %d minecraft:anvil".formatted(x, y + 6, z));
		return settle(context, server, connection, "anvil", x, y, z);
	}

	/** A bare piston head driving a chestplate into a wall, four blocks from the player. */
	private static String piston(ClientGameTestContext context, TestServerContext server, TestServerConnection connection,
			int x, int y, int z) {
		platform(server, x, y, z);
		server.runCommand("setblock %d %d %d minecraft:piston[facing=east]".formatted(x, y, z));
		server.runCommand("setblock %d %d %d minecraft:stone".formatted(x + 2, y, z));
		stand(context, server, x + 1, y, z + 4);
		server.runCommand("summon minecraft:item %s %d %s {Item:{id:\"minecraft:diamond_chestplate\",count:1}}".formatted(x + 1.5, y, z + 0.5));
		context.waitTicks(20);
		server.runCommand("setblock %d %d %d minecraft:redstone_block".formatted(x - 1, y, z));
		return settle(context, server, connection, "piston", x + 1, y, z);
	}

	private static void platform(TestServerContext server, int x, int y, int z) {
		server.runCommand("fill %d %d %d %d %d %d minecraft:smooth_stone".formatted(x - 3, y - 1, z - 3, x + 7, y - 1, z + 6));
		server.runCommand("fill %d %d %d %d %d %d minecraft:air".formatted(x - 3, y, z - 3, x + 7, y + 8, z + 6));
	}

	private static void stand(ClientGameTestContext context, TestServerContext server, int x, int y, int z) {
		server.runCommand("tp @a %s %d %s".formatted(x + 0.5, y, z + 0.5));
		server.runCommand("xp set @a 0 levels");
		server.runCommand("xp set @a 0 points");
		context.waitTicks(5);
	}

	/** Five seconds after the crush: the item gone, the player paid, and no orbs left lying about. */
	private static String settle(ClientGameTestContext context, TestServerContext server, TestServerConnection connection,
			String name, int x, int y, int z) {
		context.waitTicks(100);
		AABB around = new AABB(new BlockPos(x, y, z)).inflate(8);
		return server.computeOnServer(s -> {
			var level = s.overworld();
			int items = level.getEntitiesOfClass(ItemEntity.class, around).size();
			var orbs = level.getEntitiesOfClass(ExperienceOrb.class, around);
			int xp = connection.getServerPlayer().totalExperience;
			StringBuilder where = new StringBuilder();
			for (ExperienceOrb orb : orbs) where.append(" ").append(orb.position());
			return "  " + name + ": items left " + items + ", player xp " + xp + ", orbs left " + orbs.size() + where
				+ (items > 0 || xp == 0 || !orbs.isEmpty() ? "  UNPAID" : "") + "\n";
		});
	}
}
