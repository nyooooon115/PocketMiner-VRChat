using UnityEngine;
using UnityEditor;
using UnityEditor.Animations;
using System.Collections.Generic;
using VRC.SDK3.Avatars.Components;
using VRC.SDK3.Avatars.ScriptableObjects;
using VRC.SDKBase;

namespace PocketMiner.Editor
{
    public static class PocketMinerGenerator
    {
        private const string GenDir = "Assets/PocketMiner/Generated";
        private const string ParamsPath = GenDir + "/PM_Params.asset";
        private const string ControllerPath = GenDir + "/PM_FX.controller";
        private const string ClipPath = GenDir + "/Tick1s.anim";

        private struct PDef
        {
            public string name;
            public int def;
            public bool saved;
            public bool synced;
            public PDef(string n, int d, bool s, bool y) { name = n; def = d; saved = s; synced = y; }
        }

        private static readonly PDef[] Defs = new PDef[]
        {
            new PDef("C0", 0, true, false),
            new PDef("C1", 0, true, false),
            new PDef("C2", 0, true, false),
            new PDef("C3", 0, true, false),
            new PDef("P0", 1, true, false),
            new PDef("P1", 0, true, false),
            new PDef("LvA", 0, true, false),
            new PDef("LvB", 0, true, false),
            new PDef("Fx_Tier", 0, true, true),
            new PDef("Fx_Flags", 0, true, true),
            new PDef("UI_Buy", 0, false, false),
            new PDef("UI_Sell", 0, false, false),
            new PDef("OreTier", 0, false, false),
            new PDef("Fx_Prestige", 0, true, true),
            new PDef("Fx_Theme", 0, true, true),
            new PDef("TabletAttach", 0, true, true),
            new PDef("Fx_ProgBar", 0, true, true),
            new PDef("Fx_MoneyMant", 0, true, true),
            new PDef("Fx_MoneyExp", 0, true, true),
            new PDef("Fx_LvTotal", 0, true, true),
            new PDef("Fx_LifeMant", 0, true, true),
            new PDef("Fx_LifeExp", 0, true, true),
            new PDef("Fx_Area", 0, true, true),
        };

        private struct BDef
        {
            public string name;
            public bool def;
            public bool saved;
            public bool synced;
            public BDef(string n, bool d, bool s, bool y) { name = n; def = d; saved = s; synced = y; }
        }

        private static readonly BDef[] BoolDefs = new BDef[]
        {
            new BDef("FactoryOpen", false, true, true),
            new BDef("TabletShow", true, true, true),
            new BDef("FactoryPlaceA", false, true, true),
            new BDef("FactoryPlaceB", false, true, true),
            new BDef("Fx_ShowNumbers", true, true, true),
        };

        private struct FDef
        {
            public string name;
            public float def;
            public bool saved;
            public bool synced;
            public FDef(string n, float d, bool s, bool y) { name = n; def = d; saved = s; synced = y; }
        }

        private static readonly FDef[] FloatDefs = new FDef[]
        {
            new FDef("Fx_AdjX", 0f, true, true),
            new FDef("Fx_AdjY", 0f, true, true),
            new FDef("Fx_AdjZ", 0f, true, true),
        };

        [MenuItem("PocketMiner/Generate Phase1")]
        public static void GeneratePhase1()
        {
            EnsureFolder("Assets/PocketMiner");
            EnsureFolder(GenDir);

            // Idempotent: delete existing
            AssetDatabase.DeleteAsset(ParamsPath);
            AssetDatabase.DeleteAsset(ControllerPath);
            AssetDatabase.DeleteAsset(ClipPath);

            CreateParams();
            AnimationClip clip = CreateTickClip();
            AnimatorController controller = CreateController(clip);

            EditorUtility.SetDirty(controller);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();

            Debug.Log("[PocketMiner] Phase1 generated: " + ParamsPath + " (" + (Defs.Length + BoolDefs.Length + FloatDefs.Length) + " params), "
                + ControllerPath + " (" + controller.parameters.Length + " params, "
                + controller.layers.Length + " layers: Tick, ALU, FX), " + ClipPath);
        }

        private static void EnsureFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path)) return;
            int idx = path.LastIndexOf('/');
            string parent = path.Substring(0, idx);
            string leaf = path.Substring(idx + 1);
            if (!AssetDatabase.IsValidFolder(parent)) EnsureFolder(parent);
            AssetDatabase.CreateFolder(parent, leaf);
        }

        private static void CreateParams()
        {
            var asset = ScriptableObject.CreateInstance<VRCExpressionParameters>();
            var list = new List<VRCExpressionParameters.Parameter>();
            foreach (var d in Defs)
            {
                var p = new VRCExpressionParameters.Parameter();
                p.name = d.name;
                p.valueType = VRCExpressionParameters.ValueType.Int;
                p.defaultValue = d.def;
                p.saved = d.saved;
                p.networkSynced = d.synced;
                list.Add(p);
            }
            foreach (var d in BoolDefs)
            {
                var p = new VRCExpressionParameters.Parameter();
                p.name = d.name;
                p.valueType = VRCExpressionParameters.ValueType.Bool;
                p.defaultValue = d.def ? 1f : 0f;
                p.saved = d.saved;
                p.networkSynced = d.synced;
                list.Add(p);
            }
            foreach (var d in FloatDefs)
            {
                var p = new VRCExpressionParameters.Parameter();
                p.name = d.name;
                p.valueType = VRCExpressionParameters.ValueType.Float;
                p.defaultValue = d.def;
                p.saved = d.saved;
                p.networkSynced = d.synced;
                list.Add(p);
            }
            asset.parameters = list.ToArray();
            AssetDatabase.CreateAsset(asset, ParamsPath);
            EditorUtility.SetDirty(asset);
        }

        private static AnimationClip CreateTickClip()
        {
            var clip = new AnimationClip();
            clip.name = "Tick1s";
            clip.frameRate = 60f;
            // Dummy curve on a nonexistent path so the clip has a 1 second length without affecting anything.
            var curve = new AnimationCurve(new Keyframe(0f, 0f), new Keyframe(1f, 0f));
            clip.SetCurve("__PM_TickDummy", typeof(Transform), "localPosition.x", curve);
            var settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = true;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            AssetDatabase.CreateAsset(clip, ClipPath);
            EditorUtility.SetDirty(clip);
            return clip;
        }

        private static AnimatorController CreateController(AnimationClip tickClip)
        {
            var controller = AnimatorController.CreateAnimatorControllerAtPath(ControllerPath);

            // Remove default layer(s)
            while (controller.layers.Length > 0) controller.RemoveLayer(0);

            // Parameters
            foreach (var d in Defs)
            {
                var ap = new AnimatorControllerParameter();
                ap.name = d.name;
                ap.type = AnimatorControllerParameterType.Int;
                ap.defaultInt = d.def;
                controller.AddParameter(ap);
            }
            foreach (var d in BoolDefs)
            {
                var ap = new AnimatorControllerParameter();
                ap.name = d.name;
                ap.type = AnimatorControllerParameterType.Bool;
                ap.defaultBool = d.def;
                controller.AddParameter(ap);
            }
            foreach (var d in FloatDefs)
            {
                var ap = new AnimatorControllerParameter();
                ap.name = d.name;
                ap.type = AnimatorControllerParameterType.Float;
                ap.defaultFloat = d.def;
                controller.AddParameter(ap);
            }
            string[] animInts = { "T0", "T1", "T2", "T3", "T_Add", "Op" };
            foreach (var n in animInts)
                controller.AddParameter(n, AnimatorControllerParameterType.Int);
            string[] animBools = { "Busy", "TickReq", "Ok", "PM_Tap" };
            foreach (var n in animBools)
                controller.AddParameter(n, AnimatorControllerParameterType.Bool);

            // Tick layer
            controller.AddLayer("Tick");
            {
                var sm = controller.layers[0].stateMachine;
                var wait = sm.AddState("TickWait");
                wait.motion = tickClip;
                sm.defaultState = wait;
                var drv = wait.AddStateMachineBehaviour<VRCAvatarParameterDriver>();
                drv.localOnly = true; // L1 guidance: logic drivers are Local Only
                drv.parameters = new List<VRC_AvatarParameterDriver.Parameter>
                {
                    new VRC_AvatarParameterDriver.Parameter
                    {
                        type = VRC_AvatarParameterDriver.ChangeType.Set,
                        name = "TickReq",
                        value = 1f
                    }
                };
            }

            // ALU layer
            controller.AddLayer("ALU");
            {
                var sm = controller.layers[1].stateMachine;
                var hub = sm.AddState("Hub");
                hub.motion = null;
                sm.defaultState = hub;

                string[] cs = { "C0", "C1", "C2", "C3" };
                for (int i = 0; i < 4; i++)
                {
                    var carry = sm.AddState("Carry" + i);
                    carry.motion = null;

                    var drv = carry.AddStateMachineBehaviour<VRCAvatarParameterDriver>();
                    drv.localOnly = true;
                    drv.parameters = new List<VRC_AvatarParameterDriver.Parameter>();
                    drv.parameters.Add(new VRC_AvatarParameterDriver.Parameter
                    {
                        type = VRC_AvatarParameterDriver.ChangeType.Add,
                        name = cs[i],
                        value = -100f
                    });
                    if (i < 3)
                    {
                        drv.parameters.Add(new VRC_AvatarParameterDriver.Parameter
                        {
                            type = VRC_AvatarParameterDriver.ChangeType.Add,
                            name = cs[i + 1],
                            value = 1f
                        });
                    }

                    var toCarry = hub.AddTransition(carry);
                    toCarry.hasExitTime = false;
                    toCarry.hasFixedDuration = true;
                    toCarry.duration = 0f;
                    toCarry.offset = 0f;
                    toCarry.AddCondition(AnimatorConditionMode.Greater, 99f, cs[i]);

                    var back = carry.AddTransition(hub);
                    back.hasExitTime = false;
                    back.hasFixedDuration = true;
                    back.duration = 0f;
                    back.offset = 0f;
                }
            }

            // FX layer
            controller.AddLayer("FX");
            {
                var sm = controller.layers[2].stateMachine;
                var idle = sm.AddState("Idle");
                idle.motion = null;
                sm.defaultState = idle;
            }

            // Set layer weights to 1
            var layers = controller.layers;
            for (int i = 0; i < layers.Length; i++) layers[i].defaultWeight = 1f;
            controller.layers = layers;

            return controller;
        }
    }
}
