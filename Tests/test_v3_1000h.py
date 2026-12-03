"""PocketMiner v3.0 - Anti-exploit, Power Grid, Overflow, and 1000h Pacing Tests."""
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "Simulation"))

from sim_1000h import (  # noqa: E402
    CHAPTERS,
    ASCEND_MIN_PRESTIGE,
    EQUIP_SPECS,
    MAX_AREA,
    MAX_ASCENSION,
    MAX_MSCALE,
    MAX_PRESTIGE,
    PocketMinerV3ALU,
    run_1200h_simulation,
    sr_to_u,
)


def assert_invariants(sim: PocketMinerV3ALU) -> None:
    for limb in (sim.C0, sim.C1, sim.C2, sim.C3, sim.L0, sim.L1, sim.L2, sim.L3):
        assert 0 <= limb <= 99, f"Limb out of range 0..99: {limb}"
    assert 0 <= sim.MScale <= MAX_MSCALE, f"MScale out of range: {sim.MScale}"
    assert 0 <= sim.LScale <= MAX_MSCALE, f"LScale out of range: {sim.LScale}"
    assert 0 <= sim.ProdR <= 19 and 0 <= sim.PermProdR <= 19 and 0 <= sim.AscProdR <= 19
    assert 0 <= sim.Fx_Area <= MAX_AREA
    assert 0 <= sim.Fx_Prestige <= MAX_PRESTIGE
    assert 0 <= sim.Ascension <= MAX_ASCENSION
    assert 0 <= sim.ContractProg <= 99 and 0 <= sim.Samples <= 99


def test_anti_exploits() -> None:
    sim = PocketMinerV3ALU()
    # 1. Contract gated at 99%
    sim.ContractProg = 98
    assert not sim.claim_contract(), "Contract should fail at <99%"
    assert sim.ContractProg == 98 and sim.ContractCount == 0 and sim.C0 == 0
    sim.ContractProg = 99
    assert sim.claim_contract(), "Contract should succeed at 99%"
    assert sim.ContractProg == 0 and sim.ContractCount == 1
    assert not sim.claim_contract(), "Contract spam at 0% must fail"

    # Every assignment charges once, rejects unmet requirements, and advances once.
    survey = PocketMinerV3ALU()
    for area, chapter in enumerate(CHAPTERS):
        for job in chapter["jobs"]:
            survey.Samples = job["cost"]
            setattr(survey, job["gear"], job["level"])
            if area:
                survey.Fx_Area = area - 1
                assert not survey.report_survey()
            survey.Fx_Area = area
            if job["level"]:
                setattr(survey, job["gear"], job["level"] - 1)
                assert not survey.report_survey()
                setattr(survey, job["gear"], job["level"])
            survey.Shards = 100 - job["reward"]
            assert not survey.report_survey()
            survey.Shards = 0
            survey.Samples -= 1
            assert not survey.report_survey()
            survey.Samples += 1
            before = survey.SurveyDone
            assert survey.report_survey()
            assert (survey.SurveyDone, survey.Samples, survey.Shards) == (before + 1, 0, job["reward"])
    assert survey.SurveyDone == 42 and not survey.report_survey()

    # 3. Unaffordable purchases rejected cleanly
    s_empty = PocketMinerV3ALU()
    for eq in EQUIP_SPECS:
        assert not s_empty.buy_equip(eq)
    assert not s_empty.buy_area()
    assert not s_empty.prestige()
    assert not s_empty.ascend()
    assert not s_empty.buy_shard_upgrade("ShProd")
    assert not s_empty.buy_star_upgrade("StarInf")

    # 4. Lab gate on Research
    s_lab = PocketMinerV3ALU()
    s_lab.MScale = 20
    s_lab.C3 = 50  # plenty of money
    assert s_lab.max_research() == 2  # LvLab == 0
    assert s_lab.buy_research("ResMine")
    assert s_lab.buy_research("ResMine")
    assert not s_lab.buy_research("ResMine"), "Research Lv 3 must require LvLab >= 1"

    # 5. Ascension Prestige gate
    s_asc = PocketMinerV3ALU()
    s_asc.MScale = 30
    s_asc.C3 = 50
    s_asc.Fx_Prestige = ASCEND_MIN_PRESTIGE - 1
    assert not s_asc.ascend(), "Ascension must require Fx_Prestige >= 4"
    s_asc.Fx_Prestige = ASCEND_MIN_PRESTIGE
    assert s_asc.ascend()
    assert s_asc.Ascension == 1 and s_asc.Fx_Prestige == 0
    assert_invariants(s_asc)
    print("test_anti_exploits PASSED")


def test_power_grid_and_vein_events() -> None:
    sim = PocketMinerV3ALU()
    sim.ProdS, sim.ProdR = 5, 10
    sim.LvGen = 0
    sim.LvA = 6  # Load=6 > Cap=4 -> Brownout
    assert sim.power_state() == 2
    es_br, er_br = sim.effective_prod()
    assert sr_to_u(es_br, er_br) == sr_to_u(5, 10) - 4

    sim.LvGen = 4  # Cap=16 >= Load(6) + 6 -> Overclock!
    assert sim.power_state() == 1
    es_oc, er_oc = sim.effective_prod()
    assert sr_to_u(es_oc, er_oc) == sr_to_u(5, 10) + 2

    # Solar Storm penalized in Normal/Brownout, boosted in Overclock
    sim.VeinEvent = 3
    es_st, er_st = sim.effective_prod()
    assert sr_to_u(es_st, er_st) == sr_to_u(5, 10) + 2 + 4

    sim.LvA = 11  # Cap=16, Load=11 -> Normal (neither Overclock >= Load+6 nor Brownout > Cap)
    assert sim.power_state() == 0
    es_st_n, er_st_n = sim.effective_prod()
    assert sr_to_u(es_st_n, er_st_n) == sr_to_u(5, 10) - 2
    print("test_power_grid_and_vein_events PASSED")


def test_sliding_window_googol_and_pacing() -> None:
    # Verify exact Googol boundary clamping
    sim = PocketMinerV3ALU()
    sim.add_sr(46, 19)
    assert_invariants(sim)
    sim.add_sr(49, 19)  # $79 E98 -> MScale=46, C3=79
    assert sim.MScale == 46 and sim.C3 == 79
    sim.add_sr(49, 19)  # +79 E98 -> overflows C3=158 -> clamped cleanly to $99 E98
    assert_invariants(sim)
    assert sim.MScale == 46 and sim.C3 == 99

    # Verify full 1200h milestone trajectory
    rows = {r["time"]: r for r in run_1200h_simulation()}
    assert 4.0 <= rows["15m"]["life_log10"] <= 11.0, f"15m bad: {rows['15m']}"
    assert rows["5h"]["prestige"] >= 2, f"5h prestige bad: {rows['5h']}"
    assert rows["24h"]["ascension"] >= 1, f"24h asc bad: {rows['24h']}"
    assert rows["100h"]["life_log10"] >= 35.0, f"100h bad: {rows['100h']}"
    assert rows["600h"]["life_log10"] >= 75.0, f"600h bad: {rows['600h']}"
    assert rows["1000h"]["life_log10"] >= 90.0 and rows["1000h"]["area"] == 13 and rows["1000h"]["ascension"] >= 16, f"1000h bad: {rows['1000h']}"
    print("test_sliding_window_googol_and_pacing PASSED")


if __name__ == "__main__":
    test_anti_exploits()
    test_power_grid_and_vein_events()
    test_sliding_window_googol_and_pacing()
    print("ALL V3 1000H TESTS PASSED")
