"""Hierarchical agent runner.
Uses Anthropic Messages API through the Secure Vault surrogate (custom.anthropic),
NOT the raw key (never available) and NOT the Claude Code subscription login.
Agent SDK note: claude-agent-sdk 0.2.189 is installed in AgentSystem/.venv and imports OK,
but its runtime drives the Claude CLI, which in this VM would authenticate with the
claude.ai subscription login (subscription pool, currently at its monthly limit per user),
not with the vault-stored API key. So generation calls go via Messages API with the API key,
which is the path the Ultra monthly API credits cover. Same models, budget-checked.
"""
import json, sys, pathlib, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent/"Budget"))
import budget

MODELS = {"top":"claude-opus-5-5","mid":"claude-sonnet-5-5","light":"claude-haiku-5-5"}
MAX_OUT = {"top":8000,"mid":8000,"light":1200}  # mid/top: adaptive thinking eats output tokens first (verified 2026-12-01: 1500/4000 caps produced empty text, 8000 completed)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): raise RuntimeError("redirect refused")

def run(role, tier, system, prompt, task_name, max_out_override=None):
    model = MODELS[tier]; max_out = max_out_override or MAX_OUT[tier]
    est_in = (len(system)+len(prompt))//3 + 200  # rough upper-ish estimate for budget gate
    budget.check_before_call(tier, est_in, max_out)  # raises if over cap
    body = json.dumps({"model":model,"max_tokens":max_out,"system":system,
                       "messages":[{"role":"user","content":prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST",
        headers={"anthropic-version":"2023-06-01","content-type":"application/json"})
    add_surrogate_to_request(req, "custom.anthropic", allowed_hosts=["api.anthropic.com"])
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as r:
        data = read_json_response(r)
    text = "".join(b.get("text","") for b in data.get("content",[]) if b.get("type")=="text")
    print("content block types:", [b.get("type") for b in data.get("content",[])], "stop:", data.get("stop_reason"))
    u = data.get("usage",{})
    cost = budget.record(tier, u.get("input_tokens",0), u.get("output_tokens",0), task_name)
    return {"role":role,"model":model,"input_tokens":u.get("input_tokens"),"output_tokens":u.get("output_tokens"),"cost_usd":cost,"text":text}

if __name__ == "__main__":
    spec = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = run(spec["role"], spec["tier"], spec["system"], spec["prompt"], spec["task_name"], spec.get("max_out"))
    dest = pathlib.Path(spec["output"]); dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(f"# {spec['task_name']}\n- role: {out['role']} / model: {out['model']}\n- tokens: in {out['input_tokens']} / out {out['output_tokens']} / est ${out['cost_usd']:.6f}\n\n{out['text']}\n")
    print(json.dumps({k:out[k] for k in ("role","model","input_tokens","output_tokens","cost_usd")}, indent=2))
