"""Level 0 Orchestrator skeleton. NO API calls by default (dry_run=True).
Real Agent SDK calls are blocked until: 1) Console org linked, 2) API key via secure vault (never in repo), 3) model IDs verified via /v1/models, 4) budget.check_before_call passes.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent/"Budget"))
# import budget  # enabled when API use is approved

ROLES = {
 "L0": ["統括・分解・優先順位・予算・競合防止・再開判定"],
 "L1": ["VRChat SDK設計","Animator設計","ゲーム経済","3D設計","Quest最適化","品質管理"],
 "L2": ["Python","Unity Editor C# (生成専用)","Animator生成","Blender Python","ドキュメント"],
 "L3": ["Python決定的検証のみ (LLM不使用)"],
}
def select_tier(task_kind):
    return {"critical_design":"top","implementation":"mid","review":"mid","routine":"light","calc":"python","test":"python"}.get(task_kind,"python")
def plan(task):
    return {"task":task,"tier":select_tier(task.get("kind","calc")),"dry_run":True,"api_call":False,"reason":"クレジット連携・APIキー・モデルID未検証のためAPI呼び出し禁止中"}
if __name__=="__main__":
    print(json.dumps(plan({"kind":"calc","title":"1M arithmetic test"}), ensure_ascii=False, indent=2))
