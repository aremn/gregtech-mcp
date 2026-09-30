"""What the Player's base really produced, from the mod's production ledger (GET /referee/ledger). Pure: no I/O.

The mod reports three kinds of events: a GregTech machine finished a recipe (`recipe`), an item was crafted
(`craft`), an item was taken out of a furnace (`smelt`). This module keeps only aggregates, in a dict that lives in
referee_state.json (so it carries over a campaign's sessions), and turns events into protocol records:

- `recipe_first`: a recipe completed for the first time; `produced_first`: an item produced for the first time;
- milestones of ruleset v2 (referee/milestones_v2.json), checked against the ledger;
- growth: whether an event means the base can do something new (the production stall rule, docs/RULES.md).

Tiers. A GregTech recipe's tier is set by its EU/t (voltage x amperage of the original recipe, as the recipe viewer
shows it; overclocking does not change it): the lowest tier T with |EU/t| <= V(T), V = 8 * 4^k (ULV 8, LV 32, MV 128,
HV 512, EV 2048, ...). Recipes of steam machines are tier `steam`, of the primitive blast furnace, the coke oven and
the charcoal pile `primitive`; crafting and smelting `manual`. Order: manual < primitive < steam < ULV < LV < MV < ...
"""

from __future__ import annotations

from typing import Any

TIERS = ["manual", "primitive", "steam", "ULV", "LV", "MV", "HV", "EV", "IV", "LuV", "ZPM", "UV", "UHV"]
ELECTRIC = TIERS[TIERS.index("ULV"):]
BUCKET_TICKS = 1200  # processing time is kept per minute of game time
TICKS_PER_MIN = 1200


def voltage(tier: str) -> int:
    return 8 * 4 ** ELECTRIC.index(tier)


def rank(tier: str) -> int:
    return TIERS.index(tier)


def electric_tier(eut: int | float) -> str:
    e = abs(eut)
    for t in ELECTRIC:
        if e <= voltage(t):
            return t
    return ELECTRIC[-1]


def tier_of(event: dict[str, Any]) -> str:
    if event.get("type") in ("craft", "smelt"):
        return "manual"
    kind = event.get("kind", "electric")
    if kind in ("steam", "primitive"):
        return kind
    return electric_tier(event.get("eut", 0))


def growth(kind: str, tier: str, frontier: str, via: str = "recipe") -> bool:
    """Whether a first (a recipe completed, an item produced) is growth of what the base can do.

    kind "recipe_first": a recipe at most one tier below the frontier (generators by the same rule).
    kind "produced_first": made by a recipe at most one tier below the frontier; made by hand (crafting, smelting)
    only while the frontier is not above steam. Milestones are growth on their own (the Referee counts them).
    """
    if kind == "produced_first" and via in ("craft", "smelt"):
        return rank(frontier) <= rank("steam")
    return rank(tier) >= rank(frontier) - 1


def _blank() -> dict[str, Any]:
    return {"frontier": "manual", "recipes_seen": {}, "produced": {}, "produced_seen": {}, "buckets": {},
            "machines": [], "interval": {}, "gt": 0}


class Ledger:
    """Aggregates of the ledger, kept in `state` (a plain dict, saved by the Referee)."""

    def __init__(self, state: dict[str, Any], milestones: list[dict[str, Any]]):
        for k, v in _blank().items():
            state.setdefault(k, v)
        self.s = state
        self.milestones = milestones
        self.max_window = max((m["check"].get("window_minutes", 0) for m in milestones), default=60) * TICKS_PER_MIN

    # ------------------------------------------------------------ events

    def feed(self, events: list[dict[str, Any]], reached: set[str]) -> list[tuple[str, dict[str, Any], bool]]:
        """Takes events in order; returns protocol records (type, data, growth). `reached`: v2 milestones already
        awarded (updated in place); a new one comes back as ("milestone_v2", {id, name, game_time}, True)."""
        out: list[tuple[str, dict[str, Any], bool]] = []
        for e in events:
            kind = e.get("type")
            if kind == "recipe":
                out += self._recipe(e)
            elif kind in ("craft", "smelt"):
                out += self._manual(e)
            else:
                continue
            self.s["gt"] = max(self.s["gt"], int(e.get("gt", 0)))
            out += self.check(reached, self.s["gt"])
        return out

    def _recipe(self, e: dict[str, Any]) -> list[tuple[str, dict[str, Any], bool]]:
        out = []
        tier = tier_of(e)
        gen = bool(e.get("gen"))
        frontier = self.s["frontier"]
        machine = e.get("machine", "?")
        rid = e.get("recipe") or f"{e.get('rtype')}?"
        if rid not in self.s["recipes_seen"]:
            self.s["recipes_seen"][rid] = tier
            out.append(("recipe_first", {"recipe": rid, "machine": machine, "eut": e.get("eut"),
                                         "tier": tier, "gen": gen, "game_time": e.get("gt")},
                        growth("recipe_first", tier, frontier)))
        for item, n in (e.get("outputs") or {}).items():
            out += self._produced(item, int(n), "recipe", tier, frontier, e.get("gt"))
        ticks = int(e.get("duration", 0))
        iv = self.s["interval"]
        side = iv.setdefault("generators" if gen else "consumers", {}).setdefault(tier, [0, 0])
        side[0] += 1
        side[1] += ticks
        m = iv.setdefault("machines", {}).setdefault(machine, [0, 0])
        m[0] += 1
        m[1] += ticks
        if machine not in self.s["machines"]:
            self.s["machines"].append(machine)
        if not gen:
            b = self.s["buckets"].setdefault(str(int(e.get("gt", 0)) // BUCKET_TICKS), {})
            b[tier] = b.get(tier, 0) + ticks
            self._prune(int(e.get("gt", 0)))
            if rank(tier) > rank(frontier):
                self.s["frontier"] = tier
        return out

    def _manual(self, e: dict[str, Any]) -> list[tuple[str, dict[str, Any], bool]]:
        via = e["type"]
        iv = self.s["interval"].setdefault("manual", {})
        iv[via] = iv.get(via, 0) + 1
        if e.get("remake"):
            return []  # reshaping one material (nuggets into an ingot) produces nothing new
        return self._produced(e.get("item", "?"), int(e.get("count", 0)), via, "manual", self.s["frontier"], e.get("gt"))

    def _produced(self, item: str, n: int, via: str, tier: str, frontier: str, gt) -> list:
        if n <= 0:
            return []
        counts = self.s["produced"].setdefault(item, {})
        counts[via] = counts.get(via, 0) + n
        if item in self.s["produced_seen"]:
            return []
        self.s["produced_seen"][item] = via
        return [("produced_first", {"item": item, "via": via, "tier": tier, "game_time": gt},
                 growth("produced_first", tier, frontier, via))]

    def _prune(self, gt: int):
        oldest = (gt - self.max_window) // BUCKET_TICKS - 1
        for k in [k for k in self.s["buckets"] if int(k) < oldest]:
            del self.s["buckets"][k]

    # ------------------------------------------------------------ milestones v2

    def processing_ticks(self, gt: int, window_min: float, tiers: list[str] | None = None,
                         min_tier: str | None = None) -> int:
        """Game ticks of finished consumer recipes of the given tiers within the last `window_min` of game time."""
        first = -(-(gt - int(window_min * TICKS_PER_MIN)) // BUCKET_TICKS)  # buckets that start inside the window
        total = 0
        for k, by_tier in self.s["buckets"].items():
            if int(k) < first or int(k) > gt // BUCKET_TICKS:
                continue
            for t, ticks in by_tier.items():
                if (tiers and t in tiers) or (min_tier and t in ELECTRIC and rank(t) >= rank(min_tier)):
                    total += ticks
        return total

    def met(self, m: dict[str, Any], gt: int) -> bool:
        c = m["check"]
        if c["type"] == "produced":
            counts = self.s["produced"].get(c["item"], {})
            via = c.get("via")
            return sum(n for v, n in counts.items() if via is None or v in via) >= c.get("min", 1)
        if c["type"] == "processing":
            need = c["minutes"] * TICKS_PER_MIN
            return self.processing_ticks(gt, c["window_minutes"], c.get("tiers"), c.get("min_tier")) >= need
        raise ValueError(f"unknown v2 check type {c['type']}")

    def check(self, reached: set[str], gt: int) -> list[tuple[str, dict[str, Any], bool]]:
        out = []
        for m in self.milestones:
            if m["id"] not in reached and self.met(m, gt):
                reached.add(m["id"])
                out.append(("milestone_v2", {"id": m["id"], "name": m["name"], "game_time": gt}, True))
        return out

    # ------------------------------------------------------------ heartbeat

    def take_interval(self) -> dict[str, Any] | None:
        """What was produced since the last call (for the `production` protocol record), or None if nothing."""
        iv = self.s["interval"]
        self.s["interval"] = {}
        if not iv:
            return None
        return {"consumers": {t: {"recipes": r, "ticks": k} for t, (r, k) in iv.get("consumers", {}).items()},
                "generators": {t: {"recipes": r, "ticks": k} for t, (r, k) in iv.get("generators", {}).items()},
                "manual": iv.get("manual", {}), "machines": iv.get("machines", {})}
