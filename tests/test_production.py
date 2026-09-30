"""Milestones v2, tiers and growth from synthetic ledger events (referee/production.py)."""

import json
import unittest
from pathlib import Path

from referee.production import Ledger, electric_tier, growth, tier_of

ROOT = Path(__file__).resolve().parents[1]
V2 = json.loads((ROOT / "referee" / "milestones_v2.json").read_text(encoding="utf-8"))
SEC = 20  # game ticks per second
MIN = 60 * SEC


def recipe(gt, eut, seconds, machine="gtceu:lv_bender", rid=None, kind="electric", gen=False, outputs=None):
    return {"type": "recipe", "gt": gt, "machine": machine, "recipe": rid or f"gtceu:test/{machine}/{eut}",
            "kind": kind, "gen": gen, "eut": eut, "duration": int(seconds * SEC), "outputs": outputs or {}}


def run_back_to_back(start, eut, seconds, count, **kw):
    """`count` recipes of `seconds` each, one after another from game tick `start`."""
    return [recipe(start + int((i + 1) * seconds * SEC), eut, seconds, **kw) for i in range(count)]


def reached_after(events):
    reached = set()
    Ledger({}, V2).feed(events, reached)
    return reached


class Tiers(unittest.TestCase):
    def test_electric_tier_by_eut(self):
        self.assertEqual(electric_tier(2), "ULV")
        self.assertEqual(electric_tier(8), "ULV")
        self.assertEqual(electric_tier(9), "LV")
        self.assertEqual(electric_tier(32), "LV")
        self.assertEqual(electric_tier(33), "MV")
        self.assertEqual(electric_tier(120), "MV")
        self.assertEqual(electric_tier(129), "HV")
        self.assertEqual(electric_tier(-32), "LV")  # a generator's tier is by what it gives
        self.assertEqual(electric_tier(0), "ULV")

    def test_kinds(self):
        self.assertEqual(tier_of({"type": "recipe", "kind": "steam", "eut": 8}), "steam")
        self.assertEqual(tier_of({"type": "recipe", "kind": "primitive", "eut": 0}), "primitive")
        self.assertEqual(tier_of({"type": "craft"}), "manual")
        self.assertEqual(tier_of({"type": "smelt"}), "manual")


class MilestonesV2(unittest.TestCase):
    def test_token_polarizer_gives_no_mv(self):
        # 16 EU/t on an MV polarizer, 30 recipes of 2 s: one minute of LV work, not MV.
        events = run_back_to_back(0, 16, 2, 30, machine="gtceu:mv_polarizer")
        reached = reached_after(events)
        self.assertNotIn("P5", reached)
        self.assertNotIn("P4", reached)

    def test_blast_furnace_at_120_eut_gives_mv(self):
        events = run_back_to_back(0, 120, 50, 13, machine="gtceu:electric_blast_furnace")
        self.assertTrue({"P4", "P5"} <= reached_after(events))

    def test_ten_minutes_is_the_line(self):
        events = run_back_to_back(0, 120, 50, 12, machine="gtceu:electric_blast_furnace")  # 10 min exactly
        self.assertIn("P5", reached_after(events))
        events = run_back_to_back(0, 120, 50, 11, machine="gtceu:electric_blast_furnace")
        self.assertNotIn("P5", reached_after(events))

    def test_generator_is_not_processing(self):
        events = run_back_to_back(0, -32, 60, 20, machine="gtceu:lv_steam_turbine", gen=True)
        self.assertNotIn("P4", reached_after(events))

    def test_two_machines_side_by_side_add_up(self):
        a = run_back_to_back(0, 24, 10, 36, machine="gtceu:lv_bender")      # 6 min
        b = run_back_to_back(0, 30, 10, 36, machine="gtceu:lv_assembler")   # 6 min, same time
        events = sorted(a + b, key=lambda e: e["gt"])
        self.assertIn("P4", reached_after(events))

    def test_window_slides(self):
        # 6 min of LV work, a gap, 5 more minutes an hour later: never 10 min within 60.
        first = run_back_to_back(0, 24, 10, 36)
        second = run_back_to_back(64 * MIN, 24, 10, 30)
        self.assertNotIn("P4", reached_after(first + second))
        # The same 11 minutes close together do give it.
        third = run_back_to_back(20 * MIN, 24, 10, 30)
        self.assertIn("P4", reached_after(first + third))

    def test_steam_processing(self):
        events = run_back_to_back(0, 4, 10, 60, machine="gtceu:lp_steam_macerator", kind="steam")
        reached = reached_after(events)
        self.assertIn("P2", reached)
        self.assertNotIn("P4", reached)  # steam is not electric processing

    def test_boiler_is_not_steam_processing(self):
        events = run_back_to_back(0, 0, 10, 90, machine="gtceu:lp_steam_solid_boiler", kind="steam", gen=True)
        self.assertNotIn("P2", reached_after(events))

    def test_stone_pickaxe_only_crafted(self):
        self.assertIn("P0", reached_after([{"type": "craft", "gt": 1, "item": "minecraft:stone_pickaxe", "count": 1}]))
        self.assertNotIn("P0", reached_after([{"type": "smelt", "gt": 1, "item": "minecraft:stone_pickaxe",
                                               "count": 1}]))

    def test_bronze_counts_every_way_of_making_it(self):
        events = [{"type": "smelt", "gt": 1, "item": "gtceu:bronze_ingot", "count": 4},
                  {"type": "craft", "gt": 2, "item": "gtceu:bronze_ingot", "count": 1},
                  recipe(3, 16, 5, machine="gtceu:lp_steam_alloy_smelter", kind="steam",
                         outputs={"gtceu:bronze_ingot": 3})]
        self.assertNotIn("P1", reached_after(events))
        events.append(recipe(4, 16, 5, machine="gtceu:lp_steam_alloy_smelter", kind="steam",
                             outputs={"gtceu:bronze_ingot": 1}))
        self.assertIn("P1", reached_after(events))

    def test_reshaping_one_material_is_not_production(self):
        # One ingot into nine nuggets and back, again and again.
        events = [{"type": "craft", "gt": i, "item": "gtceu:bronze_ingot", "count": 1, "remake": True}
                  for i in range(20)]
        self.assertNotIn("P1", reached_after(events))

    def test_steel_from_the_primitive_blast_furnace(self):
        events = [recipe(i * 100, 0, 90, machine="gtceu:primitive_blast_furnace", kind="primitive",
                         rid="gtceu:primitive_blast_furnace/steel", outputs={"gtceu:steel_ingot": 1})
                  for i in range(16)]
        self.assertIn("P3", reached_after(events))


class Records(unittest.TestCase):
    def test_firsts_and_growth(self):
        led = Ledger({}, V2)
        out = led.feed([recipe(10, 24, 5, rid="gtceu:bender/plate", outputs={"gtceu:iron_plate": 1}),
                        recipe(20, 24, 5, rid="gtceu:bender/plate", outputs={"gtceu:iron_plate": 1})], set())
        kinds = [k for k, _, _ in out]
        self.assertEqual(kinds, ["recipe_first", "produced_first"])  # the second run is no first
        self.assertEqual(led.s["frontier"], "LV")

    def test_interval_is_taken_once(self):
        led = Ledger({}, V2)
        led.feed([recipe(10, 24, 5), recipe(20, -32, 5, machine="gtceu:lv_steam_turbine", gen=True),
                  {"type": "craft", "gt": 30, "item": "minecraft:stick", "count": 4}], set())
        iv = led.take_interval()
        self.assertEqual(iv["consumers"]["LV"], {"recipes": 1, "ticks": 100})
        self.assertEqual(iv["generators"]["LV"], {"recipes": 1, "ticks": 100})
        self.assertEqual(iv["manual"], {"craft": 1})
        self.assertIsNone(led.take_interval())

    def test_generator_does_not_move_the_frontier(self):
        led = Ledger({}, V2)
        led.feed([recipe(10, -128, 5, machine="gtceu:mv_gas_turbine", gen=True)], set())
        self.assertEqual(led.s["frontier"], "manual")

    def test_chanced_outputs_are_not_counted(self):
        led = Ledger({}, V2)
        led.feed([dict(recipe(10, 2, 5), outputs={"gtceu:iron_dust": 1}, chanced=["gtceu:gold_dust"])], set())
        self.assertIn("gtceu:iron_dust", led.s["produced"])
        self.assertNotIn("gtceu:gold_dust", led.s["produced"])


class Growth(unittest.TestCase):
    def test_recipe_first_against_the_frontier(self):
        self.assertTrue(growth("recipe_first", "MV", "LV"))    # above
        self.assertTrue(growth("recipe_first", "LV", "LV"))    # at
        self.assertTrue(growth("recipe_first", "ULV", "LV"))   # one below
        self.assertFalse(growth("recipe_first", "steam", "LV"))  # two below
        self.assertFalse(growth("recipe_first", "manual", "MV"))

    def test_generator_by_the_same_rule(self):
        self.assertTrue(growth("recipe_first", electric_tier(-32), "LV"))
        self.assertFalse(growth("recipe_first", electric_tier(-8), "MV"))

    def test_hand_work_counts_only_up_to_steam(self):
        self.assertTrue(growth("produced_first", "manual", "manual", via="craft"))
        self.assertTrue(growth("produced_first", "manual", "steam", via="smelt"))
        self.assertFalse(growth("produced_first", "manual", "ULV", via="craft"))
        self.assertFalse(growth("produced_first", "manual", "LV", via="craft"))

    def test_produced_by_a_recipe(self):
        self.assertTrue(growth("produced_first", "LV", "MV", via="recipe"))
        self.assertFalse(growth("produced_first", "steam", "MV", via="recipe"))

    def test_growth_uses_the_frontier_before_the_event(self):
        led = Ledger({"frontier": "LV"}, V2)
        out = led.feed([recipe(10, 500, 5, machine="gtceu:hv_chemical_reactor")], set())
        first = [g for k, _, g in out if k == "recipe_first"]
        self.assertEqual(first, [True])
        self.assertEqual(led.s["frontier"], "HV")
        # Once the frontier is HV, a new steam recipe is no growth.
        out = led.feed([recipe(20, 4, 5, machine="gtceu:lp_steam_macerator", kind="steam")], set())
        self.assertEqual([g for k, _, g in out if k == "recipe_first"], [False])


if __name__ == "__main__":
    unittest.main()
