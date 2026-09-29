package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;

/**
 * What the player could know at a glance: own body, inventory, time, what the crosshair is on.
 * Nothing here reaches beyond the player's senses.
 */
final class StateReader {
    private StateReader() {
    }

    static JsonObject read() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        Level level = mc.level;

        JsonObject o = new JsonObject();
        o.addProperty("inWorld", p != null && level != null);
        o.add("screen", screen(mc));
        if (p == null || level == null) {
            return o;
        }

        JsonObject pos = new JsonObject();
        pos.addProperty("x", round(p.getX()));
        pos.addProperty("y", round(p.getY()));
        pos.addProperty("z", round(p.getZ()));
        pos.addProperty("yaw", round(p.getYRot()));
        pos.addProperty("pitch", round(p.getXRot()));
        o.add("pos", pos);
        o.addProperty("dimension", level.dimension().location().toString());
        o.addProperty("biome", level.getBiome(p.blockPosition()).unwrapKey()
                .map(k -> k.location().toString()).orElse("unknown"));

        JsonObject body = new JsonObject();
        body.addProperty("health", round(p.getHealth()));
        body.addProperty("maxHealth", round(p.getMaxHealth()));
        body.addProperty("food", p.getFoodData().getFoodLevel());
        body.addProperty("saturation", round(p.getFoodData().getSaturationLevel()));
        body.addProperty("air", p.getAirSupply());
        body.addProperty("xpLevel", p.experienceLevel);
        body.addProperty("onGround", p.onGround());
        body.addProperty("inWater", p.isInWater());
        o.add("body", body);

        JsonObject time = new JsonObject();
        time.addProperty("gameTime", level.getGameTime());
        time.addProperty("dayTime", level.getDayTime() % 24000);
        time.addProperty("day", level.getDayTime() / 24000);
        time.addProperty("raining", level.isRaining());
        time.addProperty("thundering", level.isThundering());
        o.add("time", time);

        Inventory inv = p.getInventory();
        o.addProperty("selectedSlot", inv.selected);
        // One short line per stack ("7: minecraft:iron_pickaxe (durability 32/250)"): a JSON object per stack made
        // the inventory the bulk of every state reply.
        JsonArray items = new JsonArray();
        for (int slot = 0; slot < inv.getContainerSize(); slot++) {
            ItemStack stack = inv.getItem(slot);
            if (!stack.isEmpty()) {
                items.add(slot + ": " + brief(stack));
            }
        }
        // Slots: 0-8 hotbar, 9-35 main, 36-39 armor (feet..head), 40 offhand.
        o.add("inventory", items);
        o.add("lookingAt", lookingAt(mc));
        return o;
    }

    /** One short line for a stack: "minecraft:cobblestone x64", "gtceu:iron_wrench (durability 120/256)". */
    static String brief(ItemStack stack) {
        StringBuilder b = new StringBuilder(BuiltInRegistries.ITEM.getKey(stack.getItem()).toString());
        if (stack.getCount() > 1) {
            b.append(" x").append(stack.getCount());
        }
        if (stack.isDamageableItem()) {
            b.append(" (durability ").append(stack.getMaxDamage() - stack.getDamageValue()).append('/')
                    .append(stack.getMaxDamage()).append(')');
        }
        if (stack.hasCustomHoverName()) {
            b.append(" \"").append(stack.getHoverName().getString()).append('"');
        }
        return b.toString();
    }

    static JsonObject stack(ItemStack stack) {
        JsonObject item = new JsonObject();
        item.addProperty("id", BuiltInRegistries.ITEM.getKey(stack.getItem()).toString());
        item.addProperty("count", stack.getCount());
        if (stack.isDamageableItem()) {
            item.addProperty("durability", stack.getMaxDamage() - stack.getDamageValue());
            item.addProperty("maxDurability", stack.getMaxDamage());
        }
        if (stack.hasCustomHoverName()) {
            item.addProperty("name", stack.getHoverName().getString());
        }
        return item;
    }

    private static JsonObject screen(Minecraft mc) {
        if (mc.screen == null) {
            return null;
        }
        JsonObject s = new JsonObject();
        s.addProperty("type", mc.screen.getClass().getSimpleName());
        s.addProperty("title", mc.screen.getTitle().getString());
        return s;
    }

    private static JsonObject lookingAt(Minecraft mc) {
        HitResult hit = mc.hitResult;
        if (hit == null || hit.getType() == HitResult.Type.MISS) {
            return null;
        }
        JsonObject o = new JsonObject();
        if (hit instanceof BlockHitResult bhr) {
            BlockPos bp = bhr.getBlockPos();
            o.addProperty("type", "block");
            o.addProperty("id", BuiltInRegistries.BLOCK.getKey(mc.level.getBlockState(bp).getBlock()).toString());
            o.addProperty("x", bp.getX());
            o.addProperty("y", bp.getY());
            o.addProperty("z", bp.getZ());
            o.addProperty("face", bhr.getDirection().getName());
            o.add("harvest", Harvest.describe(mc.level.getBlockState(bp), mc.player));
        } else if (hit instanceof EntityHitResult ehr) {
            o.addProperty("type", "entity");
            o.addProperty("id", BuiltInRegistries.ENTITY_TYPE.getKey(ehr.getEntity().getType()).toString());
            o.addProperty("entityId", ehr.getEntity().getId());
        }
        return o;
    }

    static double round(double v) {
        return Math.round(v * 100) / 100.0;
    }
}
