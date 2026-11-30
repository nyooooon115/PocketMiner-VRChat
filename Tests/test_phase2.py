import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent/"Simulation"))
from game_phase2 import Phase2, CONTENT, simulate
def test_content_counts():
    assert len(CONTENT["ores"])==6 and len(CONTENT["equipment"])==7 and len(CONTENT["research"])==20
    assert len(CONTENT["areas"])==5 and len(CONTENT["achievements"])==30 and len(CONTENT["prestige"])==10
    assert CONTENT["equipment_max_level"]==30
def test_power_gate():
    # brownout: deficit reduces efficiency to cap/use, never a full halt (soft-lock prevention)
    g=Phase2(); g.levels["miner"]=10  # use 20, cap 10 -> eff 0.5
    full=Phase2(); full.levels["miner"]=10; full.levels["generator"]=2  # cap 20, no deficit
    g.tick(60); full.tick(60)
    assert 0 < g.ore["iron"] < full.ore["iron"]
    assert abs(g.ore["iron"] - full.ore["iron"]*0.5) < 1.0
def test_smelting_conservation():
    g=Phase2(); g.levels["smelter"]=1; g.levels["miner"]=0; g.ore["iron"]=10; g.tick(3)  # miner=0 isolates smelting from mining
    assert g.ingots.get("iron_ingot",0)==3 and g.ore["iron"]==4
def test_prestige():
    req=CONTENT["prestige"][0]["required_money"]
    g=Phase2(); g.total_earned=req-1; assert not g.do_prestige()
    g.total_earned=req; assert g.do_prestige() and g.prestige_tier==1 and g.money==0
def test_long_sim():
    g=simulate(30); assert g.total_earned>0 and g.money>=0
if __name__=="__main__":
    test_content_counts(); test_power_gate(); test_smelting_conservation(); test_prestige(); test_long_sim()
    print("PHASE2 TESTS PASSED")
