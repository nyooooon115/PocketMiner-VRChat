import sys, pathlib, random, time
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent/"Simulation"))
from game_engine import Big, Game

def test_boundaries():
    cases=[(0,0),(99,1),(100,100),(9999,1),(10000,999999),(10**12,10**12)]
    for a,b in cases:
        assert Big.from_int(a).add(Big.from_int(b)).to_int()==a+b, (a,b)
        hi,lo=max(a,b),min(a,b)
        r,ok=Big.from_int(hi).sub(Big.from_int(lo)); assert ok and r.to_int()==hi-lo
        r,ok=Big.from_int(lo).sub(Big.from_int(hi))
        assert (ok and lo==hi) or (not ok), "underflow must be blocked"
    print("boundaries OK")

def test_1m():
    rnd=random.Random(42); t=time.time(); n=0
    for _ in range(1_000_000):
        a=rnd.randint(0,10**9); b=rnd.randint(0,10**9)
        assert Big.from_int(a).add(Big.from_int(b)).to_int()==a+b; n+=1
    print(f"1M add tests OK in {time.time()-t:.1f}s")

def test_economy():
    g=Game()
    for _ in range(100): g.tick(10); g.sell_all(); g.buy_miner()
    assert g.money.to_int()>=0 and g.miners>1
    # long idle simulation (simulated time, NOT real offline production - VRChat avatar cannot produce while logged out)
    g2=Game(); g2.tick(3600*24); assert g2.ore.to_int()==86400
    print("economy OK")

if __name__=="__main__":
    test_boundaries(); test_1m(); test_economy(); print("ALL TESTS PASSED")
