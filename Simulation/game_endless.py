"""Endless systems reference simulation (Python; Animator implementation is a separate, unverified step).
Systems: deep areas (formula), galactic shards (prestige + overflow conversion), shard upgrades,
repeatable research, delivery contracts, milestone achievements. Designed so numbers never 'finish':
when money nears the Animator cap (10^16), excess converts to shards instead of overflowing.
"""
import json, math, pathlib, random
BASE = pathlib.Path(__file__).parent.parent
CONTENT = json.loads((BASE/"GameDesign/content.json").read_text(encoding="utf-8"))
ENDLESS = json.loads((BASE/"GameDesign/endless.json").read_text(encoding="utf-8"))
CAP = ENDLESS["galactic_shards"]["overflow_conversion"]["cap"]

def deep_area_cost(n):  # n>=6
    return ENDLESS["deep_areas"]["first_deep_cost"] * (ENDLESS["deep_areas"]["cost_growth"] ** (n-6))
def deep_ore_sell(n):  # top ore sell in deep area n>=6 (area5 crystal = 120 baseline tier)
    return 120 * (ENDLESS["deep_areas"]["ore_sell_growth_per_tier"] ** (n-5))
def area_unlock_cost(area_idx):
    """area_idx = index of area to unlock (1-based count of areas owned starts at 1)."""
    if area_idx < len(CONTENT["areas"]):
        return CONTENT["areas"][area_idx]["unlock_cost"]
    return deep_area_cost(area_idx+1)
def top_ore_sell(area_count):
    if area_count <= len(CONTENT["areas"]):
        ores = [o for o in CONTENT["ores"] if o["unlock_area"] <= area_count-1]
        return max(o["sell"] for o in ores)
    return deep_ore_sell(area_count)

class Endless:
    def __init__(self, seed=42):
        self.rng = random.Random(seed)
        self.money = 0.0; self.lifetime = 0.0; self.run_earned = 0.0
        self.areas = 1; self.prestige = 0; self.shards = 0
        self.shard_levels = {u["id"]: 0 for u in ENDLESS["shard_upgrades"]}
        self.xr_levels = {r["id"]: 0 for r in ENDLESS["repeatable_research"]}
        self.contracts_done = 0; self.contract = None; self.ores_mined = 0.0; self.max_areas = 1
        self._new_contract()
    # multipliers
    def streak_mult(self):
        return 1.0 + 0.05 * min(5, self.contracts_done // 10)  # Opus #4: streak bonus, max +25%
    def prod_mult(self):
        m = 1.0 * self.streak_mult()
        if self.prestige: m *= CONTENT["prestige"][min(self.prestige,10)-1]["bonus_mult"] if self.prestige<=10 else 1+0.5*self.prestige
        m *= 1.15 ** self.shard_levels["prod"]
        m *= 1.10 ** self.xr_levels["XR1"]
        m *= 1.20 ** self.shard_levels["shard"] * 0 + 1  # shard upgrade 'shard' affects shards, not prod
        return m
    def sell_mult(self):
        return (1.15 ** self.shard_levels["sell"]) * (1.10 ** self.xr_levels["XR2"])
    def shard_gain_mult(self):
        return 1.20 ** self.shard_levels["shard"]
    def _new_contract(self):
        qty = ENDLESS["contracts"]["qty_base"] * (ENDLESS["contracts"]["qty_growth"] ** self.contracts_done)
        self.contract = {"qty": qty, "progress": 0.0}
    def earn(self, amount):
        self.money += amount; self.lifetime += amount; self.run_earned += amount
        # overflow conversion: excess above 90% cap -> shards
        limit = CAP * ENDLESS["galactic_shards"]["overflow_conversion"]["convert_at_fraction"]
        if self.money > limit:
            per = ENDLESS["galactic_shards"]["overflow_conversion"]["money_per_shard"]
            gained = int((self.money - limit) // per)
            if gained > 0:
                self.shards += int(gained * self.shard_gain_mult())
                self.money -= gained * per
                if self.money < 0: self.money = 0.0  # float precision guard at extreme scales
                if self.money > limit + per: self.money = limit + per  # clamp: conversion keeps money bounded
    def tick(self, seconds, base_rate=50.0):
        """base_rate = ore/sec at current progression (abstracted from Phase2 equipment model)."""
        mined = base_rate * self.prod_mult() * seconds
        self.ores_mined += mined
        # contracts consume ore first
        if self.contract:
            need = self.contract["qty"] - self.contract["progress"]
            take = min(need, mined); self.contract["progress"] += take; mined -= take
            if self.contract["progress"] >= self.contract["qty"]:
                reward = self.contract["qty"] * top_ore_sell(self.areas) * ENDLESS["contracts"]["reward_money_mult_of_cargo_value"] * self.sell_mult()
                self.earn(reward); self.contracts_done += 1
                self.shards += int(self.rng.randint(1, 3) * self.shard_gain_mult())  # Opus #2/#4: shards 1-3 per contract
                self._new_contract()
        self.earn(mined * top_ore_sell(self.areas) * self.sell_mult())
    def buy_next_area(self):
        cost = area_unlock_cost(self.areas)
        if self.money < cost: return False
        self.money -= cost; self.areas += 1; self.max_areas = max(self.max_areas, self.areas); return True
    def do_prestige(self):
        req_idx = min(self.prestige, len(CONTENT["prestige"])-1)
        req = CONTENT["prestige"][req_idx]["required_money"] * (100 ** max(0, self.prestige-9))  # beyond tier10: x100 per extra tier
        if self.run_earned < req: return False
        reward = int(math.sqrt(max(self.run_earned,0) / 1_000_000) * self.shard_gain_mult())
        self.shards += reward; self.prestige += 1
        self.money = 0.0; self.run_earned = 0.0; self.areas = 1; self._new_contract()
        return True
    def buy_shard_upgrade(self, uid):
        u = next(x for x in ENDLESS["shard_upgrades"] if x["id"]==uid)
        cost = math.ceil(u["base_cost"] * (u["cost_growth"] ** self.shard_levels[uid]))
        if self.shards < cost: return False
        self.shards -= cost; self.shard_levels[uid] += 1; return True
    def buy_repeat_research(self, rid):
        r = next(x for x in ENDLESS["repeatable_research"] if x["id"]==rid)
        cost = r["base_cost"] * (r["cost_growth"] ** self.xr_levels[rid])
        if self.money < cost: return False
        self.money -= cost; self.xr_levels[rid] += 1; return True

def simulate(hours=200):
    g = Endless()
    rate = 50.0
    for minute in range(int(hours*60)):
        g.tick(60, base_rate=rate)
        rate *= 1.004 if rate < 1e4 else 1.001  # abstract equipment growth, decaying (reference-sim abstraction)
        while g.buy_next_area(): pass
        g.do_prestige()
        for uid in ("prod","sell","shard","power","auto","start"):
            g.buy_shard_upgrade(uid)
        g.buy_repeat_research("XR1"); g.buy_repeat_research("XR2")
        assert g.money <= CAP, "money must never exceed Animator cap"
        assert g.money >= 0 and g.shards >= 0
    return g

if __name__ == "__main__":
    g = simulate(200)
    print(f"200h endless sim: areas={g.areas} prestige={g.prestige} shards={g.shards} contracts={g.contracts_done}")
    print(f"money={g.money:,.0f} (cap {CAP:,}) lifetime={g.lifetime:,.0f}")
    print("shard levels:", g.shard_levels, "XR levels:", g.xr_levels)
    print("no overflow / no negatives OK")
