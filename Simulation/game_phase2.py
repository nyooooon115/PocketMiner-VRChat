"""Phase 2 simulation (Python reference model; Animator implementation is separate and unverified).
Rules: power deficit stops production. Smelting conserves value accounting (2 ore -> 1 ingot).
Prestige: reset money/equipment, keep permanent multiplier.
"""
import json, pathlib
CONTENT = json.loads((pathlib.Path(__file__).parent.parent/"GameDesign/content.json").read_text(encoding="utf-8"))

class Phase2:
    def __init__(self):
        self.money=0.0; self.ore={o["id"]:0.0 for o in CONTENT["ores"]}
        self.ingots={}; self.levels={e["id"]:0 for e in CONTENT["equipment"]}
        self.levels["generator"]=1; self.levels["miner"]=1
        self.area=0; self.research=set(); self.prestige_tier=0; self.total_earned=0.0; self.lifetime_earned=0.0
    @property
    def prestige_mult(self): return 1.0 if self.prestige_tier==0 else CONTENT["prestige"][self.prestige_tier-1]["bonus_mult"]
    BASE_CAP = 15  # Opus #2: base capacity so early game is not power-starved
    def power(self):
        cap=self.BASE_CAP + sum(e["power"]*self.levels[e["id"]] for e in CONTENT["equipment"] if e["power"]>0)
        use=sum(-e["power"]*self.levels[e["id"]] for e in CONTENT["equipment"] if e["power"]<0)
        return cap, use
    def ore_per_sec(self):
        # tuned v2: miner 1/level with +2%/level compounding, drone 6/level (v1 was runaway: all content in 0.3h)
        def milestone(lv): return 2 ** ((lv>=10) + (lv>=20) + (lv>=30))  # Opus #2: x2 at Lv10/20/30
        base=self.levels["miner"]*1*(1.015**self.levels["miner"])*milestone(self.levels["miner"]) + self.levels["drone"]*6*milestone(self.levels["drone"])
        return base*self.prestige_mult
    def tick(self, seconds):
        cap,use=self.power()
        # Brownout rule (design fix, 2026-12-01): deficit scales efficiency instead of full halt.
        # A full halt soft-locks the game (no income -> cannot buy a generator). Efficiency = cap/use.
        eff = 1.0 if use<=cap or use==0 else max(0.4, cap/use)  # Opus #2: brownout floor 0.4 (anti-softlock)
        seconds = seconds*eff
        tier_ore=CONTENT["ores"][min(self.area+1, len(CONTENT["ores"])-1)]
        # mine current area's top ore + base coal mix (simple model: top ore only)
        self.ore[tier_ore["id"]] += self.ore_per_sec()*seconds
        # smelt iron automatically if smelter owned
        if self.levels["smelter"]>0:
            can=min(self.ore["iron"]//2, self.levels["smelter"]*seconds)
            if can>0:
                self.ore["iron"]-=can*2; self.ingots["iron_ingot"]=self.ingots.get("iron_ingot",0)+can
    def sell_all(self):
        gain=sum(self.ore[o["id"]]*o["sell"] for o in CONTENT["ores"])
        ingot_price={s["output"]:s["output_sell"] for s in CONTENT["smelting"]}
        gain+=sum(q*ingot_price.get(k,0) for k,q in self.ingots.items())
        self.money+=gain; self.total_earned+=gain; self.lifetime_earned+=gain
        for k in self.ore: self.ore[k]=0.0
        self.ingots={}
        return gain
    def cost(self, eq_id):
        e=next(x for x in CONTENT["equipment"] if x["id"]==eq_id)
        return e["base_cost"]*(e["cost_mult"]**self.levels[eq_id])
    def buy(self, eq_id):
        if self.levels[eq_id]>=CONTENT["equipment_max_level"]: return False
        c=self.cost(eq_id)
        if self.money<c: return False
        self.money-=c; self.levels[eq_id]+=1; return True
    def unlock_area(self):
        if self.area>=len(CONTENT["areas"])-1: return False
        c=CONTENT["areas"][self.area+1]["unlock_cost"]
        if self.money<c: return False
        self.money-=c; self.area+=1; return True
    def do_prestige(self):
        if self.prestige_tier>=len(CONTENT["prestige"]): return False
        req=CONTENT["prestige"][self.prestige_tier]["required_money"]
        if self.total_earned<req: return False
        keep_tier=self.prestige_tier+1; keep_life=self.lifetime_earned
        self.__init__(); self.prestige_tier=keep_tier; self.lifetime_earned=keep_life; return True

def simulate(hours=30):
    """Greedy auto-player: tick 60s steps, sell, buy cheapest useful, unlock areas, prestige when eligible."""
    g=Phase2(); steps=int(hours*60)
    for _ in range(steps):
        g.tick(60); g.sell_all()
        # buy loop: prioritize generator if power tight, else cheapest equipment
        for _ in range(20):
            cap,use=g.power()
            cands=sorted(CONTENT["equipment"], key=lambda e: g.cost(e["id"]))
            bought=False
            for e in cands:
                if e["power"]<0 and use+(-e["power"])>cap: continue  # respect capacity (reference strategy)
                if g.buy(e["id"]): bought=True; break
            if not bought: break
        g.unlock_area()
        g.do_prestige()
    return g

if __name__=="__main__":
    g=simulate(30)
    cap,use=g.power()
    print(f"after 30h sim: money={g.money:,.0f} lifetime_earned={g.lifetime_earned:,.0f} area={g.area} prestige={g.prestige_tier} power={use}/{cap}")
    print("levels:", g.levels)
    assert g.money>=0 and all(v>=0 for v in g.ore.values())
    print("no negative balances OK")
