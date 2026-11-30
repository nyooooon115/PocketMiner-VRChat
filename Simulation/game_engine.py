"""POCKET MINER core logic in Python - mirror of what Animator must do.
Representation: little-endian base-100 limbs, each limb 0..99 fits in one VRChat int param (0-255) and in Animator float/int transitions.
Animator plan: each limb = 1 unsynced int param (local only). Synced params only for factory appearance.
"""
BASE=100
class Big:
    def __init__(self, limbs=None): self.limbs=list(limbs or [0]); self._trim()
    def _trim(self):
        while len(self.limbs)>1 and self.limbs[-1]==0: self.limbs.pop()
    @classmethod
    def from_int(cls,n):
        assert n>=0; l=[]
        while n>0: l.append(n%BASE); n//=BASE
        return cls(l or [0])
    def to_int(self):
        v=0
        for x in reversed(self.limbs): v=v*BASE+x
        return v
    def add(self,o):
        r=[]; carry=0
        for i in range(max(len(self.limbs),len(o.limbs))):
            s=carry+(self.limbs[i] if i<len(self.limbs) else 0)+(o.limbs[i] if i<len(o.limbs) else 0)
            r.append(s%BASE); carry=s//BASE
        if carry: r.append(carry)
        return Big(r)
    def sub(self,o):
        """Returns (result, ok). ok=False if insufficient (borrow underflow) -> purchase must be blocked."""
        if self.cmp(o)<0: return Big([0]),False
        r=[]; borrow=0
        for i in range(len(self.limbs)):
            d=self.limbs[i]-borrow-(o.limbs[i] if i<len(o.limbs) else 0)
            if d<0: d+=BASE; borrow=1
            else: borrow=0
            r.append(d)
        return Big(r),True
    def cmp(self,o):
        a,b=self.limbs,o.limbs
        if len(a)!=len(b): return 1 if len(a)>len(b) else -1
        for x,y in zip(reversed(a),reversed(b)):
            if x!=y: return 1 if x>y else -1
        return 0

class Game:
    def __init__(self):
        self.money=Big.from_int(0); self.ore=Big.from_int(0)
        self.miners=1; self.rate_per_sec=1  # ore/sec base
        self.miner_cost=Big.from_int(50)
    def tick(self, seconds):
        self.ore=self.ore.add(Big.from_int(self.rate_per_sec*self.miners*seconds))
    def sell_all(self):
        self.money=self.money.add(self.ore); self.ore=Big.from_int(0)  # 1 ore = 1 money in Phase1
    def buy_miner(self):
        new_money, ok = self.money.sub(self.miner_cost)
        if not ok: return False
        self.money=new_money; self.miners+=1
        # cost x1.5 rounded, kept in Big
        self.miner_cost=Big.from_int(int(self.miner_cost.to_int()*1.5)+1)
        return True
