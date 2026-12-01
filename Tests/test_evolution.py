def tier_of(level):  # 1..30
    return 0 if level < 10 else 1 if level < 20 else 2 if level < 30 else 3
def pack(miner, smelter, conveyor, generator):
    return miner | (smelter << 2) | (conveyor << 4) | (generator << 6)
def unpack(v):
    return (v & 3, (v >> 2) & 3, (v >> 4) & 3, (v >> 6) & 3)
if __name__ == "__main__":
    assert tier_of(1)==0 and tier_of(9)==0 and tier_of(10)==1 and tier_of(20)==2 and tier_of(30)==3
    for a in range(4):
        for b in range(4):
            assert unpack(pack(a,b,3-a,2)) == (a,b,3-a,2)
    assert pack(3,3,3,3) == 255  # fits exactly in 8bit synced int
    print("EVOLUTION TESTS PASSED (Fx_Tier packing fits 8bit, max=255)")
