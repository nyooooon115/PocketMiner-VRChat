using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.Animations;
using VRC.SDK3.Avatars.Components;
using VRC.SDKBase;

namespace PocketMiner.Editor
{
    public static class PocketMinerPurchaseGenerator
    {
        private const string ControllerPath = "Assets/PocketMiner/Generated/PM_FX.controller";
        private const string LayerName = "Buy";
        private const int CostA = 50;
        private const int LimbBase = 100;

        [MenuItem("PocketMiner/Add Purchase States")]
        public static void AddPurchaseStates()
        {
            AnimatorController controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(ControllerPath);
            if (controller == null)
            {
                Debug.LogError("[PocketMiner] AnimatorController not found at " + ControllerPath);
                return;
            }

            // Idempotency: remove any existing 'Buy' layers.
            int removed = 0;
            for (int i = controller.layers.Length - 1; i >= 0; i--)
            {
                if (controller.layers[i].name == LayerName)
                {
                    controller.RemoveLayer(i);
                    removed++;
                }
            }

            // Ensure all required Int parameters exist.
            string[] intParams = { "C0", "C1", "C2", "C3", "T0", "T1", "T2", "T3", "UI_Buy", "LvA" };
            foreach (string p in intParams)
            {
                EnsureIntParameter(controller, p);
            }

            // Build layer + state machine.
            AnimatorStateMachine sm = new AnimatorStateMachine
            {
                name = LayerName,
                hideFlags = HideFlags.HideInHierarchy
            };
            AssetDatabase.AddObjectToAsset(sm, controller);

            AnimatorControllerLayer layer = new AnimatorControllerLayer
            {
                name = LayerName,
                stateMachine = sm,
                defaultWeight = 1f
            };
            controller.AddLayer(layer);

            // States.
            AnimatorState idle = AddState(sm, "Idle", new Vector3(250, 0, 0));
            AnimatorState buyStart = AddState(sm, "BuyStart", new Vector3(250, 80, 0));
            AnimatorState subCost = AddState(sm, "SubCost", new Vector3(250, 160, 0));
            AnimatorState borrow0 = AddState(sm, "Borrow0", new Vector3(250, 240, 0));
            AnimatorState borrow1 = AddState(sm, "Borrow1", new Vector3(250, 320, 0));
            AnimatorState borrow2 = AddState(sm, "Borrow2", new Vector3(250, 400, 0));
            AnimatorState commit = AddState(sm, "Commit", new Vector3(520, 240, 0));
            AnimatorState discard = AddState(sm, "Discard", new Vector3(520, 400, 0));
            sm.defaultState = idle;

            // BuyStart: copy C_i -> T_i, clear UI_Buy.
            // NOTE: For ChangeType.Copy, 'name' is the destination parameter and 'source' is the
            // source parameter. This must be verified against the installed VRChat SDK version
            // (field names/semantics could differ between SDK releases).
            VRCAvatarParameterDriver buyDriver = AddDriver(buyStart);
            for (int i = 0; i < 4; i++)
            {
                buyDriver.parameters.Add(CopyParam("C" + i, "T" + i));
            }
            buyDriver.parameters.Add(SetParam("UI_Buy", 0f));

            // SubCost: T0 -= 50.
            VRCAvatarParameterDriver subDriver = AddDriver(subCost);
            subDriver.parameters.Add(AddParam("T0", -CostA));

            // Borrow_i: T_i += 100, T_(i+1) -= 1.
            // A "Borrow3" state is intentionally omitted: there is no limb above C3 to borrow from.
            // Overflow/failure (insufficient coins) is detected by the T3 < 0 check on
            // Borrow2 -> Discard, so no extra guard state is needed.
            AddBorrowDriver(borrow0, 0);
            AddBorrowDriver(borrow1, 1);
            AddBorrowDriver(borrow2, 2);

            // Commit: copy T_i -> C_i, LvA += 1.
            VRCAvatarParameterDriver commitDriver = AddDriver(commit);
            for (int i = 0; i < 4; i++)
            {
                commitDriver.parameters.Add(CopyParam("T" + i, "C" + i));
            }
            commitDriver.parameters.Add(AddParam("LvA", 1f));

            // Discard: intentionally empty (no driver).

            // Transitions.
            AddTransition(idle, buyStart, Cond("UI_Buy", AnimatorConditionMode.Equals, 1));
            AddTransition(buyStart, subCost);

            AddTransition(subCost, borrow0, Cond("T0", AnimatorConditionMode.Less, 0));
            AddTransition(borrow0, borrow1, Cond("T1", AnimatorConditionMode.Less, 0));
            AddTransition(borrow1, borrow2, Cond("T2", AnimatorConditionMode.Less, 0));
            AddTransition(borrow2, discard, Cond("T3", AnimatorConditionMode.Less, 0));

            // Success: all limbs non-negative (multiple conditions are AND-ed).
            AnimatorState[] commitSources = { subCost, borrow0, borrow1, borrow2 };
            foreach (AnimatorState src in commitSources)
            {
                AddTransition(src, commit,
                    Cond("T0", AnimatorConditionMode.Greater, -1),
                    Cond("T1", AnimatorConditionMode.Greater, -1),
                    Cond("T2", AnimatorConditionMode.Greater, -1),
                    Cond("T3", AnimatorConditionMode.Greater, -1));
            }

            AddTransition(commit, idle);
            AddTransition(discard, idle);

            EditorUtility.SetDirty(controller);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();

            Debug.Log("[PocketMiner] Added '" + LayerName + "' layer (weight 1) to " + ControllerPath +
                      ". Removed previous: " + removed +
                      ". States: Idle, BuyStart, SubCost, Borrow0, Borrow1, Borrow2, Commit, Discard. " +
                      "Cost of item A: " + CostA + " coins (base " + LimbBase + " limbs C0..C3).");
        }

        private static void EnsureIntParameter(AnimatorController controller, string name)
        {
            foreach (AnimatorControllerParameter p in controller.parameters)
            {
                if (p.name == name)
                {
                    if (p.type != AnimatorControllerParameterType.Int)
                    {
                        Debug.LogWarning("[PocketMiner] Parameter '" + name + "' exists but is not Int (" + p.type + ").");
                    }
                    return;
                }
            }
            controller.AddParameter(name, AnimatorControllerParameterType.Int);
        }

        private static AnimatorState AddState(AnimatorStateMachine sm, string name, Vector3 pos)
        {
            AnimatorState s = sm.AddState(name, pos);
            s.writeDefaultValues = false;
            return s;
        }

        private static VRCAvatarParameterDriver AddDriver(AnimatorState state)
        {
            VRCAvatarParameterDriver d = state.AddStateMachineBehaviour<VRCAvatarParameterDriver>();
            d.localOnly = true;
            d.parameters = new List<VRC_AvatarParameterDriver.Parameter>();
            return d;
        }

        private static void AddBorrowDriver(AnimatorState state, int limb)
        {
            VRCAvatarParameterDriver d = AddDriver(state);
            d.parameters.Add(AddParam("T" + limb, LimbBase));
            d.parameters.Add(AddParam("T" + (limb + 1), -1f));
        }

        private static VRC_AvatarParameterDriver.Parameter SetParam(string name, float value)
        {
            return new VRC_AvatarParameterDriver.Parameter
            {
                type = VRC_AvatarParameterDriver.ChangeType.Set,
                name = name,
                value = value
            };
        }

        private static VRC_AvatarParameterDriver.Parameter AddParam(string name, float value)
        {
            return new VRC_AvatarParameterDriver.Parameter
            {
                type = VRC_AvatarParameterDriver.ChangeType.Add,
                name = name,
                value = value
            };
        }

        private static VRC_AvatarParameterDriver.Parameter CopyParam(string source, string destination)
        {
            // Verify against installed SDK: 'source' = parameter read from, 'name' = parameter written to.
            return new VRC_AvatarParameterDriver.Parameter
            {
                type = VRC_AvatarParameterDriver.ChangeType.Copy,
                source = source,
                name = destination
            };
        }

        private struct ConditionDef
        {
            public string param;
            public AnimatorConditionMode mode;
            public float threshold;
        }

        private static ConditionDef Cond(string param, AnimatorConditionMode mode, float threshold)
        {
            return new ConditionDef { param = param, mode = mode, threshold = threshold };
        }

        private static void AddTransition(AnimatorState from, AnimatorState to, params ConditionDef[] conditions)
        {
            AnimatorStateTransition t = from.AddTransition(to);
            t.hasExitTime = false;
            t.exitTime = 0f;
            t.hasFixedDuration = true;
            t.duration = 0f;
            t.offset = 0f;
            t.canTransitionToSelf = false;
            foreach (ConditionDef c in conditions)
            {
                t.AddCondition(c.mode, c.threshold, c.param);
            }
        }
    }
}
