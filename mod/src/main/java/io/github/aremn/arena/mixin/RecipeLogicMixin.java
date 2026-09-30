package io.github.aremn.arena.mixin;

import com.gregtechceu.gtceu.api.machine.trait.RecipeLogic;
import io.github.aremn.arena.LedgerHook;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * GregTech has no event for a finished recipe; this is the one place every machine goes through (single blocks,
 * steam machines and boilers, generators, the blast furnaces, the primitive blast furnace and the coke oven).
 * At its head the recipe that has just run is still the logic's last recipe. GregTech's names are not obfuscated,
 * hence remap = false (no refmap needed).
 */
@Mixin(value = RecipeLogic.class, remap = false)
public abstract class RecipeLogicMixin {
    @Inject(method = "onRecipeFinish", at = @At("HEAD"), remap = false)
    private void arena$recipeFinished(CallbackInfo ci) {
        LedgerHook.recipeFinished((RecipeLogic) (Object) this);
    }
}
