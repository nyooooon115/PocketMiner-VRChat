"""Budget control: hard stop, no auto-charge, ledger. Phase0+1 cap = 5 USD."""
import json, pathlib, datetime
LEDGER = pathlib.Path(__file__).parent/"ledger.json"
CAP_USD = 5.0  # Phase 0+1, user-approved ceiling; Phase2+ requires new approval
PRICES = {"top": (4.0,20.0), "mid": (2.0,10.0), "light": (0.10,0.50), "python": (0,0)}

def load():
    if LEDGER.exists():
        return json.loads(LEDGER.read_text())
    return {"cap_usd": CAP_USD, "spent_usd": 0.0, "entries": [], "api_calls": 0}

def estimate(tier, in_tok, out_tok):
    i,o = PRICES[tier]; return in_tok/1e6*i + out_tok/1e6*o

def check_before_call(tier, est_in, est_out):
    led = load(); est = estimate(tier, est_in, est_out)
    if led["spent_usd"] + est > led["cap_usd"]:
        raise RuntimeError(f"BUDGET_STOP: spent {led['spent_usd']:.4f} + est {est:.4f} > cap {led['cap_usd']}")
    return est

def record(tier, in_tok, out_tok, task):
    led = load(); cost = estimate(tier, in_tok, out_tok)
    led["spent_usd"] += cost; led["api_calls"] += 1
    led["entries"].append({"ts": datetime.datetime.utcnow().isoformat()+"Z","tier":tier,"in":in_tok,"out":out_tok,"usd":cost,"task":task})
    LEDGER.write_text(json.dumps(led, indent=2)); return cost
