"""PocketMiner v3.0 - Exact Integer ALU & 1,000+ Hour Progression Simulator.

Models the exact arithmetic constraints of the VRChat FX Animator ALU:
- Sliding-window 4-limb currency: (C0..C3 in 0..99, MScale in 0..46) covering $0 .. $99 E98.
- Identical lifetime tracker: (L0..L3, LScale).
- Log-scale production & costs: (S, R) with R in 0..19 (20 subs = x100 = +1 Scale, 10 subs = x10).
- Power grid, Lab-gated Research, 14 Areas, Random Vein Events, 99%-gated Contracts & Surveys,
  Friend Cheer, Planetary Prestige -> Galactic Shards -> Singularity Ascension -> StarCores.

Run:
  python -I Simulation/sim_1000h.py
"""
from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass, field, asdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BALANCE_OUT = REPO_ROOT / "GameDesign" / "v3_balance.json"

CHAPTERS = json.loads((REPO_ROOT / "Assets/PocketMiner/Editor/survey_catalog.json").read_text("utf8"))["chapters"]
MANT = [1, 1, 2, 2, 3, 3, 4, 5, 6, 8, 10, 13, 16, 20, 25, 32, 40, 50, 63, 79]
MAX_MSCALE = 46  # $99 E98

EQUIP_SPECS = {
    # Balanced R_run ~ 0.50: strong 15m early hook -> smooth wall requiring Prestiges & Ascensions
    "LvA":     {"op": 1, "base_u": 10, "stride_u": 24, "prod_gain": 2, "load": 1, "cap": 0, "max_lv": 99},
    "LvB":     {"op": 2, "base_u": 14, "stride_u": 25, "prod_gain": 1, "load": 1, "cap": 0, "max_lv": 99},
    "LvConv":  {"op": 4, "base_u": 16, "stride_u": 25, "prod_gain": 1, "load": 0, "cap": 0, "max_lv": 99},
    "LvGen":   {"op": 5, "base_u": 18, "stride_u": 22, "prod_gain": 0, "load": 0, "cap": 3, "max_lv": 99},
    "LvDrone": {"op": 6, "base_u": 24, "stride_u": 26, "prod_gain": 2, "load": 2, "cap": 0, "max_lv": 99},
    "LvStore": {"op": 7, "base_u": 20, "stride_u": 25, "prod_gain": 1, "load": 0, "cap": 0, "max_lv": 99},
    "LvLab":   {"op": 8, "base_u": 28, "stride_u": 28, "prod_gain": 1, "load": 2, "cap": 0, "max_lv": 99},
}

RESEARCH_SPECS = {
    "ResMine":  {"op": 11, "base_u": 34, "stride_u": 48, "prod_gain": 2, "cap": 0, "max_lv": 20},
    "ResSmelt": {"op": 12, "base_u": 36, "stride_u": 48, "prod_gain": 2, "cap": 0, "max_lv": 20},
    "ResLogi":  {"op": 13, "base_u": 38, "stride_u": 48, "prod_gain": 1, "cap": 0, "max_lv": 20},
    "ResPower": {"op": 14, "base_u": 32, "stride_u": 48, "prod_gain": 1, "cap": 4, "max_lv": 20},
}

AREA_BASE_U = 22         # $160 Area 1
AREA_STRIDE_U = 28       # x631 per area -> Area 13 at u=386 (E38.6)
AREA_PROD_GAIN = 5       # +5 subs (x3.16) per area
MAX_AREA = 13            # 0..13 = 14 ores

PRESTIGE_BASE_U = 58     # ~$630k first prestige threshold
PRESTIGE_STRIDE_U = 22   # x158 per prestige
PRESTIGE_PERM_GAIN = 4   # +4 subs (x2.51) per prestige
MAX_PRESTIGE = 60

ASCEND_MIN_PRESTIGE = 4
ASCEND_BASE_U = 180      # $1 E18 first singularity ascension
ASCEND_STRIDE_U = 42     # x10^{4.2} per ascension -> Asc 19 at u=978 (E97.8)
ASCEND_PERM_GAIN = 10    # +10 subs (x10) per ascension
MAX_ASCENSION = 20

SHARD_UP_GAIN = {"ShProd": 2, "ShSell": 1, "ShReson": 0, "ShMastery": 1}
SHARD_UP_MAX = 30

STARCORE_UP_GAIN = {"StarInf": 3, "StarTime": 2, "StarVoid": 2}
STARCORE_UP_MAX = 25


def norm_sr(s: int, r: int) -> tuple[int, int]:
    while r >= 20:
        r -= 20
        s += 1
    while r < 0:
        if s > 0:
            r += 20
            s -= 1
        else:
            r = 0
            break
    if s > 49:
        s = 49
        r = 19
    return s, r


def u_to_sr(u: int) -> tuple[int, int]:
    if u <= 0:
        return 0, 0
    return u // 20, u % 20


def sr_to_u(s: int, r: int) -> int:
    return s * 20 + r


@dataclass
class PocketMinerV3ALU:
    # Sliding-window money
    C0: int = 0
    C1: int = 0
    C2: int = 0
    C3: int = 0
    MScale: int = 0

    # Sliding-window lifetime earnings
    L0: int = 0
    L1: int = 0
    L2: int = 0
    L3: int = 0
    LScale: int = 0

    # Production log-scale layers
    AscProdS: int = 0
    AscProdR: int = 0
    PermProdS: int = 0
    PermProdR: int = 0
    ProdS: int = 0
    ProdR: int = 0  # starts at 0 = $1/s minimum drip

    # Equipment levels
    LvA: int = 0
    LvB: int = 0
    LvConv: int = 0
    LvGen: int = 0
    LvDrone: int = 0
    LvStore: int = 0
    LvLab: int = 0

    # Research levels
    ResMine: int = 0
    ResSmelt: int = 0
    ResLogi: int = 0
    ResPower: int = 0

    # Progress & currencies
    Fx_Area: int = 0
    Fx_Prestige: int = 0
    Shards: int = 0
    ShProd: int = 0
    ShSell: int = 0
    ShReson: int = 0
    ShMastery: int = 0

    Ascension: int = 0
    StarCores: int = 0
    StarInf: int = 0
    StarTime: int = 0
    StarVoid: int = 0

    # Dynamic gameplay states
    ContractProg: int = 0
    ContractCount: int = 0
    Samples: int = 0
    SurveyDone: int = 0
    FriendRem: int = 0
    VeinEvent: int = 0  # 0=Normal(65%), 1=Rich(20%), 2=Rift(10%), 3=Storm(5%)
    EventTicks: int = 0

    rng: random.Random = field(default_factory=lambda: random.Random(42))

    # --- Helpers mirroring exact Animator arithmetic ---
    def money_as_log10(self) -> float:
        val = ((self.C3 * 1_000_000) + (self.C2 * 10_000) + (self.C1 * 100) + self.C0)
        if val <= 0:
            return 0.0
        return math.log10(val) + 2.0 * self.MScale

    def life_as_log10(self) -> float:
        val = ((self.L3 * 1_000_000) + (self.L2 * 10_000) + (self.L1 * 100) + self.L0)
        if val <= 0:
            return 0.0
        return math.log10(val) + 2.0 * self.LScale

    def power_load(self) -> int:
        return self.LvA + self.LvB + self.LvDrone * 2 + self.LvLab * 2

    def power_cap(self) -> int:
        return 4 + self.LvGen * 3 + self.ResPower * 4

    def power_state(self) -> int:
        load = self.power_load()
        cap = self.power_cap()
        if load > cap:
            return 2  # Brownout
        if cap >= load + 6:
            return 1  # Overclock
        return 0  # Normal

    def max_research(self) -> int:
        return min(20, 2 + self.LvLab * 2)

    def effective_prod(self) -> tuple[int, int]:
        s, r = self.ProdS, self.ProdR
        ps = self.power_state()
        if ps == 2:
            r -= 4
        elif ps == 1:
            r += 2
        if self.FriendRem > 0:
            r += 3
        if self.VeinEvent == 1:
            r += 3
        elif self.VeinEvent == 2:
            r += 6
        elif self.VeinEvent == 3:
            r += 4 if ps == 1 else -2
        return norm_sr(s, r)

    def _carry_money(self) -> None:
        limbs = [self.C0, self.C1, self.C2, self.C3]
        for i in range(3):
            while limbs[i] > 99:
                limbs[i] -= 100
                limbs[i + 1] += 1
        while limbs[3] > 99:
            if self.MScale < MAX_MSCALE:
                limbs = [limbs[1], limbs[2], limbs[3] - 100, 1]
                self.MScale += 1
            else:
                limbs = [99, 99, 99, 99]
                break
        self.C0, self.C1, self.C2, self.C3 = limbs

    def _carry_life(self) -> None:
        limbs = [self.L0, self.L1, self.L2, self.L3]
        for i in range(3):
            while limbs[i] > 99:
                limbs[i] -= 100
                limbs[i + 1] += 1
        while limbs[3] > 99:
            if self.LScale < MAX_MSCALE:
                limbs = [limbs[1], limbs[2], limbs[3] - 100, 1]
                self.LScale += 1
            else:
                limbs = [99, 99, 99, 99]
                break
        self.L0, self.L1, self.L2, self.L3 = limbs

    def add_sr(self, s: int, r: int) -> None:
        s, r = norm_sr(s, r)
        mant = MANT[r]
        # Money window
        km = s - self.MScale
        if km >= 4:
            new_ms = min(MAX_MSCALE, s - 3)
            self.MScale = new_ms
            if s - new_ms == 3:
                self.C0, self.C1, self.C2, self.C3 = 0, 0, 0, mant
            else:
                self.C0, self.C1, self.C2, self.C3 = 0, 0, 0, 99
        elif km == 3:
            self.C3 += mant
        elif km == 2:
            self.C2 += mant
        elif km == 1:
            self.C1 += mant
        elif km == 0:
            self.C0 += mant
        self._carry_money()

        # Lifetime window
        kl = s - self.LScale
        if kl >= 4:
            new_ls = min(MAX_MSCALE, s - 3)
            self.LScale = new_ls
            if s - new_ls == 3:
                self.L0, self.L1, self.L2, self.L3 = 0, 0, 0, mant
            else:
                self.L0, self.L1, self.L2, self.L3 = 0, 0, 0, 99
        elif kl == 3:
            self.L3 += mant
        elif kl == 2:
            self.L2 += mant
        elif kl == 1:
            self.L1 += mant
        elif kl == 0:
            self.L0 += mant
        self._carry_life()

    def can_afford_and_sub(self, cost_u: int, dry_run: bool = False) -> bool:
        cs, cr = u_to_sr(cost_u)
        mant = MANT[cr]
        k = cs - self.MScale
        if k > 3:
            return False
        if k < 0:
            return True
        t = [self.C0, self.C1, self.C2, self.C3]
        t[k] -= mant
        for i in range(3):
            while t[i] < 0:
                t[i] += 100
                t[i + 1] -= 1
        if t[3] < 0:
            return False
        if not dry_run:
            self.C0, self.C1, self.C2, self.C3 = t
        return True

    def item_cost_u(self, name: str) -> int:
        if name in EQUIP_SPECS:
            sp = EQUIP_SPECS[name]
            lv = getattr(self, name)
            return sp["base_u"] + lv * sp["stride_u"]
        if name in RESEARCH_SPECS:
            sp = RESEARCH_SPECS[name]
            lv = getattr(self, name)
            return sp["base_u"] + lv * sp["stride_u"]
        if name == "Area":
            return AREA_BASE_U + self.Fx_Area * AREA_STRIDE_U
        if name == "Prestige":
            return PRESTIGE_BASE_U + self.Fx_Prestige * PRESTIGE_STRIDE_U
        if name == "Ascend":
            return ASCEND_BASE_U + self.Ascension * ASCEND_STRIDE_U
        raise KeyError(name)

    def _add_prod(self, delta_r: int) -> None:
        self.ProdS, self.ProdR = norm_sr(self.ProdS, self.ProdR + delta_r)

    def _add_perm_prod(self, delta_r: int) -> None:
        self.PermProdS, self.PermProdR = norm_sr(self.PermProdS, self.PermProdR + delta_r)
        self._add_prod(delta_r)

    def _add_asc_prod(self, delta_r: int) -> None:
        self.AscProdS, self.AscProdR = norm_sr(self.AscProdS, self.AscProdR + delta_r)
        self._add_perm_prod(delta_r)

    # --- Player Actions (strictly gated) ---
    def buy_equip(self, name: str) -> bool:
        sp = EQUIP_SPECS[name]
        lv = getattr(self, name)
        if lv >= sp["max_lv"]:
            return False
        cu = self.item_cost_u(name)
        if not self.can_afford_and_sub(cu):
            return False
        setattr(self, name, lv + 1)
        self._add_prod(sp["prod_gain"])
        return True

    def buy_research(self, name: str) -> bool:
        sp = RESEARCH_SPECS[name]
        lv = getattr(self, name)
        if lv >= sp["max_lv"] or lv >= self.max_research():
            return False
        cu = self.item_cost_u(name)
        if not self.can_afford_and_sub(cu):
            return False
        setattr(self, name, lv + 1)
        self._add_prod(sp["prod_gain"])
        return True

    def buy_area(self) -> bool:
        if self.Fx_Area >= MAX_AREA:
            return False
        cu = self.item_cost_u("Area")
        if not self.can_afford_and_sub(cu):
            return False
        self.Fx_Area += 1
        self._add_prod(AREA_PROD_GAIN)
        return True

    def manual_mine(self) -> None:
        es, er = self.effective_prod()
        if sr_to_u(es, er) < 7:
            self.add_sr(0, 7)  # minimum $5 manual click at Lv0
        else:
            self.add_sr(es, er + 2)
        self.Samples = min(99, self.Samples + 4)
        self.ContractProg = min(99, self.ContractProg + 2)

    def claim_contract(self) -> bool:
        if self.ContractProg < 99:
            return False
        es, er = self.effective_prod()
        bonus = 10 + (2 if self.LvStore >= 2 else 0) + (self.ShSell // 8)
        self.add_sr(es, er + bonus)
        self.ContractCount += 1
        self.ContractProg = 0
        if self.ContractCount % 4 == 0:
            shard_gain = 1 + (self.ShReson // 10)
            self.Shards = min(99, self.Shards + shard_gain)
        return True

    def report_survey(self) -> bool:
        area, index = divmod(self.SurveyDone, 3)
        if area >= len(CHAPTERS) or self.Fx_Area < area:
            return False
        job = CHAPTERS[area]["jobs"][index]
        if self.Samples < job["cost"] or getattr(self, job["gear"]) < job["level"]:
            return False
        if self.Shards + job["reward"] > 99:
            return False
        self.Samples -= job["cost"]
        self.Shards += job["reward"]
        self.SurveyDone += 1
        return True

    def friend_tap(self) -> None:
        self.FriendRem = 60
        self.Samples = min(99, self.Samples + 25)

    def buy_shard_upgrade(self, name: str) -> bool:
        if name not in SHARD_UP_GAIN:
            return False
        lv = getattr(self, name)
        if lv >= SHARD_UP_MAX:
            return False
        cost = 2 + lv * 3
        if self.Shards < cost:
            return False
        self.Shards -= cost
        setattr(self, name, lv + 1)
        self._add_perm_prod(SHARD_UP_GAIN[name])
        return True

    def prestige(self) -> bool:
        if self.Fx_Prestige >= MAX_PRESTIGE:
            return False
        cu = self.item_cost_u("Prestige")
        if not self.can_afford_and_sub(cu):
            return False
        shard_gain = 2 + (self.Fx_Area // 4) + (self.ShReson // 2) + self.StarVoid
        self.Shards = min(99, self.Shards + shard_gain)
        self.Fx_Prestige += 1
        self.PermProdS, self.PermProdR = norm_sr(self.PermProdS, self.PermProdR + PRESTIGE_PERM_GAIN)

        # Reset run state
        self.C0 = self.C1 = self.C2 = self.C3 = self.MScale = 0
        self.LvA = self.LvB = self.LvConv = self.LvGen = self.LvDrone = self.LvStore = self.LvLab = 0
        self.ResMine = self.ResSmelt = self.ResLogi = self.ResPower = 0
        self.Fx_Area = 0
        self.ProdS, self.ProdR = self.PermProdS, self.PermProdR
        return True

    def ascend(self) -> bool:
        if self.Ascension >= MAX_ASCENSION or self.Fx_Prestige < ASCEND_MIN_PRESTIGE:
            return False
        cu = self.item_cost_u("Ascend")
        if not self.can_afford_and_sub(cu):
            return False
        core_gain = 2 + (self.Fx_Prestige // 4)
        self.StarCores = min(99, self.StarCores + core_gain)
        self.Ascension += 1
        self.AscProdS, self.AscProdR = norm_sr(self.AscProdS, self.AscProdR + ASCEND_PERM_GAIN)

        # Reset Layer 1 & Layer 2; retain StarCores + AscProd
        self.C0 = self.C1 = self.C2 = self.C3 = self.MScale = 0
        self.LvA = self.LvB = self.LvConv = self.LvGen = self.LvDrone = self.LvStore = self.LvLab = 0
        self.ResMine = self.ResSmelt = self.ResLogi = self.ResPower = 0
        self.Fx_Area = 0
        self.Fx_Prestige = 0
        self.Shards = 0
        self.ShProd = self.ShSell = self.ShReson = self.ShMastery = 0
        self.PermProdS, self.PermProdR = self.AscProdS, self.AscProdR
        self.ProdS, self.ProdR = self.AscProdS, self.AscProdR
        return True

    def buy_star_upgrade(self, name: str) -> bool:
        if name not in STARCORE_UP_GAIN:
            return False
        lv = getattr(self, name)
        if lv >= STARCORE_UP_MAX:
            return False
        cost = 2 + lv * 2
        if self.StarCores < cost:
            return False
        self.StarCores -= cost
        setattr(self, name, lv + 1)
        self._add_asc_prod(STARCORE_UP_GAIN[name])
        return True

    def step_seconds(self, seconds: int = 1) -> None:
        """Exact tick step; supports batching large idle intervals without altering RNG event schedule."""
        rem = seconds
        while rem > 0:
            if rem >= 60 and self.EventTicks == 0 and self.FriendRem == 0:
                chunk = min(60, rem)
                self._apply_idle_chunk(chunk)
                rem -= chunk
            else:
                self._step_one_second()
                rem -= 1

    def _roll_vein_event(self) -> None:
        roll = self.rng.random()
        if roll < 0.65:
            self.VeinEvent = 0
        elif roll < 0.85:
            self.VeinEvent = 1
        elif roll < 0.95:
            self.VeinEvent = 2
            self.Samples = min(99, self.Samples + 15)
        else:
            self.VeinEvent = 3

    def _apply_idle_chunk(self, chunk: int) -> None:
        es, er = self.effective_prod()
        # Sum `chunk` uniform ticks -> factor = chunk in log units: 10*log10(chunk)
        extra_u = round(10.0 * math.log10(chunk))
        self.add_sr(es, er + extra_u)

        conv_step = 1 + (1 if self.LvConv >= 3 else 0) + (1 if self.LvConv >= 8 else 0)
        sample_step = 1 + (1 if self.LvDrone >= 2 else 0) + (1 if self.LvDrone >= 6 else 0)
        self.ContractProg = min(99, self.ContractProg + conv_step * chunk)
        self.Samples = min(99, self.Samples + sample_step * chunk)
        self.EventTicks += chunk
        while self.EventTicks >= 60:
            self.EventTicks -= 60
            self._roll_vein_event()

    def _step_one_second(self) -> None:
        es, er = self.effective_prod()
        self.add_sr(es, er)

        conv_step = 1 + (1 if self.LvConv >= 3 else 0) + (1 if self.LvConv >= 8 else 0)
        sample_step = 1 + (1 if self.LvDrone >= 2 else 0) + (1 if self.LvDrone >= 6 else 0)
        self.ContractProg = min(99, self.ContractProg + conv_step)
        self.Samples = min(99, self.Samples + sample_step)

        if self.FriendRem > 0:
            self.FriendRem -= 1

        self.EventTicks += 1
        if self.EventTicks >= 60:
            self.EventTicks = 0
            self._roll_vein_event()


def smart_ai_decisions(sim: PocketMinerV3ALU, active_play: bool) -> None:
    """Simulated player priority policy: keep power healthy, buy best ROI, claim contracts/surveys/prestiges."""
    # StarCore upgrades first
    for su in ("StarInf", "StarVoid", "StarTime"):
        while sim.buy_star_upgrade(su):
            pass

    # Shard upgrades
    for shu in ("ShProd", "ShMastery", "ShSell", "ShReson"):
        while sim.buy_shard_upgrade(shu):
            pass

    if active_play:
        sim.report_survey()
    if active_play and sim.ContractProg >= 99:
        sim.claim_contract()

    # Check Singularity Ascension
    if sim.ascend():
        for su in ("StarInf", "StarVoid", "StarTime"):
            while sim.buy_star_upgrade(su):
                pass
        return

    # Check Planetary Prestige once either Area >= 3 or Prestige threshold comfortably beaten & helpful
    if sim.Fx_Prestige < ASCEND_MIN_PRESTIGE or sr_to_u(*sim.effective_prod()) < sim.item_cost_u("Ascend") - 35:
        if sim.prestige():
            return

    # Keep Power Grid out of Brownout before buying load-heavy items
    for _ in range(12):
        bought = False
        if sim.power_load() >= sim.power_cap():
            if sim.buy_equip("LvGen") or sim.buy_research("ResPower"):
                bought = True
                continue

        # Pick lowest cost_u weighted by gain (ROI heuristic)
        candidates: list[tuple[int, str, str]] = []
        if sim.Fx_Area < MAX_AREA:
            candidates.append((sim.item_cost_u("Area") - 16, "area", "Area"))
        for eq, sp in EQUIP_SPECS.items():
            if getattr(sim, eq) < sp["max_lv"]:
                bias = 4 if eq in ("LvA", "LvB", "LvDrone") else (2 if eq == "LvGen" and sim.power_state() != 1 else 0)
                candidates.append((sim.item_cost_u(eq) - bias, "equip", eq))
        for rs, sp in RESEARCH_SPECS.items():
            lv = getattr(sim, rs)
            if lv < sp["max_lv"] and lv < sim.max_research():
                candidates.append((sim.item_cost_u(rs) - 3, "research", rs))

        candidates.sort(key=lambda x: x[0])
        for _, kind, name in candidates:
            if kind == "area" and sim.buy_area():
                bought = True
                break
            if kind == "equip" and sim.buy_equip(name):
                bought = True
                break
            if kind == "research" and sim.buy_research(name):
                bought = True
                break
        if not bought:
            break


def run_1200h_simulation() -> list[dict]:
    sim = PocketMinerV3ALU()
    # Active intro for first 15m (clicking once every ~15s), then semi-idle check-ins every 3-5 min
    checkpoints_sec = {
        900: "15m",
        3600: "1h",
        18000: "5h",
        86400: "24h",
        360000: "100h",
        1080000: "300h",
        2160000: "600h",
        3600000: "1000h",
        4320000: "1200h",
    }
    results = []
    t = 0
    # First 900s active play
    while t < 900:
        sim.step_seconds(10)
        t += 10
        sim.manual_mine()
        smart_ai_decisions(sim, active_play=True)
        if t == 450:
            sim.friend_tap()

    results.append(_snapshot(sim, "15m", t))

    # Hours 0.25 -> 1200: check-in every 300s (5m) early, then 900s (15m) later, with occasional friend tap every ~4h
    while t < 4_320_000:
        step = 180 if t < 86400 else 600
        # Stop exactly on checkpoints
        next_cp = min([cp for cp in checkpoints_sec if cp > t] or [4_320_000])
        dt = min(step, next_cp - t)
        sim.step_seconds(dt)
        t += dt
        if t % 14400 < step:
            sim.friend_tap()
        smart_ai_decisions(sim, active_play=True)
        if t in checkpoints_sec:
            results.append(_snapshot(sim, checkpoints_sec[t], t))

    return results


def _snapshot(sim: PocketMinerV3ALU, label: str, sec: int) -> dict:
    es, er = sim.effective_prod()
    return {
        "time": label,
        "hours": round(sec / 3600.0, 2),
        "money_log10": round(sim.money_as_log10(), 2),
        "life_log10": round(sim.life_as_log10(), 2),
        "prod_log10": round(sr_to_u(es, er) / 10.0, 2),
        "area": sim.Fx_Area,
        "prestige": sim.Fx_Prestige,
        "ascension": sim.Ascension,
        "shards": sim.Shards,
        "star_cores": sim.StarCores,
        "power_state": sim.power_state(),
        "lvA": sim.LvA,
        "contracts": sim.ContractCount,
    }


def export_balance_json() -> None:
    payload = {
        "version": "v3.0",
        "mantissa_table": MANT,
        "max_mscale": MAX_MSCALE,
        "equip_specs": EQUIP_SPECS,
        "research_specs": RESEARCH_SPECS,
        "area": {"base_u": AREA_BASE_U, "stride_u": AREA_STRIDE_U, "prod_gain": AREA_PROD_GAIN, "max": MAX_AREA},
        "prestige": {"base_u": PRESTIGE_BASE_U, "stride_u": PRESTIGE_STRIDE_U, "perm_gain": PRESTIGE_PERM_GAIN, "max": MAX_PRESTIGE},
        "ascend": {"min_prestige": ASCEND_MIN_PRESTIGE, "base_u": ASCEND_BASE_U, "stride_u": ASCEND_STRIDE_U, "perm_gain": ASCEND_PERM_GAIN, "max": MAX_ASCENSION},
        "shard_upgrades": {"gains": SHARD_UP_GAIN, "max_lv": SHARD_UP_MAX},
        "starcore_upgrades": {"gains": STARCORE_UP_GAIN, "max_lv": STARCORE_UP_MAX},
    }
    BALANCE_OUT.parent.mkdir(parents=True, exist_ok=True)
    BALANCE_OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    rows = run_1200h_simulation()
    print(f"{'Time':>6} | {'Life E':>7} | {'Prod E':>7} | {'Area':>4} | {'Prest':>5} | {'Asc':>3} | {'LvA':>3} | {'Cnt':>4}")
    print("-" * 62)
    for r in rows:
        print(f"{r['time']:>6} | E{r['life_log10']:>5.1f} | E{r['prod_log10']:>5.1f} | {r['area']:>4} | {r['prestige']:>5} | {r['ascension']:>3} | {r['lvA']:>3} | {r['contracts']:>4}")
    export_balance_json()
    print(f"\nExported balance constants to {BALANCE_OUT}")
