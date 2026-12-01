import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent/"Simulation"))
from game_endless import Endless, deep_area_cost, deep_ore_sell, CAP, simulate
def test_scaling_monotonic():
    assert deep_area_cost(7) > deep_area_cost(6) > 0
    assert deep_ore_sell(8) > deep_ore_sell(7) > deep_ore_sell(6)
def test_overflow_conversion():
    g=Endless(); g.earn(CAP*0.95)
    assert g.money <= CAP*0.9 + 1e12 and g.shards > 0, "excess must convert to shards"
def test_contracts():
    g=Endless(); g.tick(3600, base_rate=100.0)
    assert g.contracts_done >= 1
def test_prestige_beyond_10():
    g=Endless(); g.run_earned=10**18; assert g.do_prestige()
    g.run_earned=10**20; assert g.do_prestige()  # tiers continue past 10 via formula
def test_long():
    g=simulate(200); assert g.max_areas>5 and g.prestige>=1  # max_areas: prestige resets make the final snapshot misleading
if __name__=="__main__":
    test_scaling_monotonic(); test_overflow_conversion(); test_contracts(); test_prestige_beyond_10(); test_long()
    print("ENDLESS TESTS PASSED")
