package io.github.aremn.arena;

import com.gregtechceu.gtceu.api.machine.trait.RecipeLogic;

/** The mixin's way into the (package-private) ledger. A failure here is logged and never stops the server tick. */
public final class LedgerHook {
    private LedgerHook() {
    }

    public static void recipeFinished(RecipeLogic logic) {
        try {
            GtLedger.finished(logic);
        } catch (Throwable t) {
            ArenaMod.LOG.warn("ledger: finished recipe not recorded", t);
        }
    }
}
