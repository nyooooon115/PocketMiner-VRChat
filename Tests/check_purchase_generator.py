import pathlib, sys
code = pathlib.Path("Assets/PocketMiner/Editor/PocketMinerPurchaseGenerator.cs").read_text(encoding="utf-8")
errors=[]
for a,b in [("{","}"),("(",")"),("[","]")]:
    if code.count(a)!=code.count(b): errors.append(f"unbalanced {a}{b}")
for kw in ["Add Purchase States","BuyStart","SubCost","Borrow0","Borrow1","Borrow2","Commit","Discard","UI_Buy","LvA","VRCAvatarParameterDriver","Less","Greater","Copy"]:
    if kw not in code: errors.append(f"missing {kw}")
# safety: Discard must have no driver that writes coins; Commit copies T->C (check Copy count >= 8: 4 in BuyStart + 4 in Commit)
# Copies are loop-generated: BuyStart loops CopyParam(C_i->T_i) x4, Commit loops CopyParam(T_i->C_i) x4
if 'CopyParam("C" + i, "T" + i)' not in code: errors.append("missing temp copy loop C->T")
if 'CopyParam("T" + i, "C" + i)' not in code: errors.append("missing commit copy loop T->C")
print("copy loops present:", 'CopyParam("C"' in code, 'CopyParam("T"' in code)
print("errors:", errors if errors else "none")
pathlib.Path("Reports/agent_outputs/L3_purchase_check.md").write_text(f"# L3 purchase generator check\n- Static structure: {'PASS' if not errors else 'FAIL '+str(errors)}\n- Copy ops: {code.count('ChangeType.Copy')} (temp copy + commit copy)\n- Copy field semantics (source vs name) flagged in code comments as must-verify against installed SDK.\n- Unity compile/runtime: NOT verified.\n", encoding="utf-8")
sys.exit(1 if errors else 0)
