import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent/"Simulation"))
from game_phase2 import Phase2, CONTENT, simulate
def test_content_counts():
    assert len(CONTENT["ores"])==6 and len(CONTENT["equipment"])==7 and len(CONTENT["research"])==20
    assert len(CONTENT["areas"])==5 and len(CONTENT["achievements"])==30 and len(CONTENT["prestige"])==10
    assert CONTENT["equipment_max_level"]==30
def test_power_gate():
    g=Phase2(); g.levels["miner"]=100  # power use 200 >> generator cap 10
    g.tick(60); assert all(v==0 for v in g.ore.values()), "deficit must halt production"
def test_smelting_conservation():
    g=Phase2(); g.levels["smelter"]=1; g.levels["miner"]=0; g.ore["iron"]=10; g.tick(3)  # miner=0 isolates smelting from mining
    assert g.ingots.get("iron_ingot",0)==3 and g.ore["iron"]==4
def test_prestige():
    g=Phase2(); g.total_earned=9999; assert not g.do_prestige()
    g.total_earned=10000; assert g.do_prestige() and g.prestige_tier==1 and g.money==0
def test_long_sim():
    g=simulate(30); assert g.total_earned>0 and g.money>=0
if __name__=="__main__":
    test_content_counts(); test_power_gate(); test_smelting_conservation(); test_prestige(); test_long_sim()
    print("PHASE2 TESTS PASSED")
