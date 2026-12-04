using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;
using VRC.SDK3.Avatars.Components;
using VRC.SDK3.Avatars.ScriptableObjects;
using VRC.SDK3.Dynamics.Constraint.Components;
using VRC.SDKBase;

namespace PocketMiner.Editor
{
    /// <summary>
    /// PocketMiner v2.0 の ExpressionParameters（同期 125 / 256 bit 厳守）、PC/Quest 用 FX AnimatorController、
    /// および 14 鉱石・7 設備・4 研究・契約・地質調査・フレンド応援・実績展示・音声/VFX・直接タッチ制御一式を生成する。
    /// </summary>
    public static class PocketMinerGenerator
    {
        public const string GenDir = "Assets/PocketMiner/Generated";
        public const string ClipsDir = GenDir + "/Clips";
        public const string ParamsPath = GenDir + "/PM_Params.asset";
        public const string ControllerPath = GenDir + "/PM_FX.controller";
        public const string QuestControllerPath = GenDir + "/PM_FX_Quest.controller";
        public const string ClipPath = GenDir + "/Tick1s.anim";
        public const string StepClipPath = ClipsDir + "/PM_Step1f.anim";
        public const string TimerNodeName = "TimerNode";

        public struct PDef
        {
            public string name;
            public int def;
            public bool saved;
            public bool synced;
            public PDef(string n, int d, bool s, bool y) { name = n; def = d; saved = s; synced = y; }
        }

        public struct BDef
        {
            public string name;
            public bool def;
            public bool saved;
            public bool synced;
            public BDef(string n, bool d, bool s, bool y) { name = n; def = d; saved = s; synced = y; }
        }

        public struct FDef
        {
            public string name;
            public float def;
            public bool saved;
            public bool synced;
            public FDef(string n, float d, bool s, bool y) { name = n; def = d; saved = s; synced = y; }
        }

        // Synced bits: 12*8 + 5*1 + 3*8 = 125 / 256 bits
        public static readonly PDef[] Defs = new PDef[]
        {
            // Core limbs & gameplay (local, not synced)
            new PDef("C0", 0, true, false),
            new PDef("C1", 0, true, false),
            new PDef("C2", 0, true, false),
            new PDef("C3", 0, true, false),
            new PDef("P0", 1, true, false),
            new PDef("P1", 0, true, false),
            new PDef("LvA", 0, true, false),
            new PDef("LvB", 0, true, false),
            new PDef("UI_Buy", 0, false, false),
            new PDef("UI_Sell", 0, false, false),
            new PDef("OreTier", 0, false, false),
            new PDef("PM_PlacePreset", 1, false, false),

            // v3.0 expanded gameplay & UI params (local, not synced)
            new PDef("LvConv", 0, true, false),
            new PDef("LvGen", 0, true, false),
            new PDef("LvDrone", 0, true, false),
            new PDef("LvStore", 0, true, false),
            new PDef("LvLab", 0, true, false),
            new PDef("ResMine", 0, true, false),
            new PDef("ResSmelt", 0, true, false),
            new PDef("ResLogi", 0, true, false),
            new PDef("ResPower", 0, true, false),
            new PDef("ShProd", 0, true, false),
            new PDef("ShSell", 0, true, false),
            new PDef("ShReson", 0, true, false),
            new PDef("ShMastery", 0, true, false),
            new PDef("Shards", 0, true, false),
            new PDef("MScale", 0, true, false),
            new PDef("LScale", 0, true, false),
            new PDef("ProdS", 0, true, false),
            new PDef("ProdR", 0, true, false),
            new PDef("PermProdS", 0, true, false),
            new PDef("PermProdR", 0, true, false),
            new PDef("AscProdS", 0, true, false),
            new PDef("AscProdR", 0, true, false),
            new PDef("Ascension", 0, true, false),
            new PDef("StarCores", 0, true, false),
            new PDef("StarInf", 0, true, false),
            new PDef("StarTime", 0, true, false),
            new PDef("StarVoid", 0, true, false),
            new PDef("PowerLoad", 0, true, false),
            new PDef("PowerCap", 4, true, false),
            new PDef("MaxRes", 2, true, false),
            new PDef("VeinEvent", 0, true, false),
            new PDef("EventTicks", 0, true, false),
            new PDef("ContractProg", 0, true, false),
            new PDef("ContractCount", 0, true, false),
            new PDef("ContractStreak", 0, true, false),
            new PDef("ExpLeg", 0, true, false),
            new PDef("ExpLaps", 0, true, false),
            new PDef("ExpDrill", 0, true, false),
            new PDef("ExpWorks", 0, true, false),
            new PDef("ExpRelay", 0, true, false),
            new PDef("SurveyDone", 0, true, false),
            new PDef("Samples", 0, true, false),
            new PDef("L0", 0, true, false),
            new PDef("L1", 0, true, false),
            new PDef("L2", 0, true, false),
            new PDef("L3", 0, true, false),
            new PDef("UI_Tab", 0, true, false),
            new PDef("UI_Action", 0, false, false),
            new PDef("PM_TabletPlace", 0, false, false),

            // Synced Ints (12 * 8 = 96 bits)
            new PDef("Fx_Tier", 0, true, true),
            new PDef("Fx_Flags", 0, true, true),
            new PDef("Fx_Prestige", 0, true, true),
            new PDef("Fx_Theme", 0, true, true),
            // The position belongs to this instance. Never load a parked/held pose from another world.
            new PDef("TabletAttach", 7, false, true),
            new PDef("Fx_ProgBar", 0, true, true),
            new PDef("Fx_MoneyMant", 0, true, true),
            new PDef("Fx_MoneyExp", 0, true, true),
            new PDef("Fx_LvTotal", 0, true, true),
            new PDef("Fx_LifeMant", 0, true, true),
            new PDef("Fx_LifeExp", 0, true, true),
            new PDef("Fx_Area", 0, true, true),
        };

        // Synced Bools (5 * 1 = 5 bits) + local Bools
        public static readonly BDef[] BoolDefs = new BDef[]
        {
            new BDef("FactoryOpen", false, true, true),
            new BDef("TabletShow", true, true, true),
            new BDef("FactoryPlaceA", false, true, true),
            new BDef("FactoryPlaceB", false, true, true),
            new BDef("Fx_ShowNumbers", true, true, true),
            new BDef("PM_AdjReset", false, false, false),
            new BDef("PM_SoundOn", true, true, false),
            new BDef("UI_TestTap", false, false, false),
        };

        // Synced Floats (3 * 8 = 24 bits)
        public static readonly FDef[] FloatDefs = new FDef[]
        {
            new FDef("Fx_AdjX", 0f, true, true),
            new FDef("Fx_AdjY", 0f, true, true),
            new FDef("Fx_AdjZ", 0f, true, true),
        };

        public static readonly string[] AnimatorOnlyInts =
        {
            "T0", "T1", "T2", "T3", "T_Add", "Op",
            "PM_RankTier", "Dec_Rem", "FlagsWork", "Vis_RankTier",
            "EffS", "EffR", "CostWork", "CostS", "CostR",
            "TmpA", "TmpB", "PowerState", "IncDispMant", "IncDispExp", "VeinTrigger",
            "VRMode", "GestureLeft", "GestureRight"
        };

        public static readonly string[] AnimatorOnlyBools =
        {
            "Busy", "TickReq", "Ok", "PM_Tap", "PM_TapReact", "IsLocal",
            "Brownout", "FriendBoostActive", "FlagsDirty", "PowerDirty",
            "Vis_TapReact", "Vis_FriendBoost",
            "PM_BuyPulse", "PM_CoinPulse", "PM_PrestigePulse",
            "Touch_Tab0", "Touch_Tab1", "Touch_Tab2", "Touch_Tab3", "Touch_Tab4",
            "Touch_Act0", "Touch_Act1", "Touch_Act2", "Touch_Act3",
            "PM_GrabNearL", "PM_GrabNearR"
        };

        public static readonly string[] AnimatorOnlyFloats =
        {
            "PM_DigitMantF", "PM_DigitExpF",
            "PM_IncMantF", "PM_IncExpF",
            "PM_LifeMantF", "PM_LifeExpF",
            "PM_AreaF", "PM_ShardF", "PM_PrestF", "PM_AscF", "PM_ContF", "PM_SamplesF",
            "PM_HumPitch"
        };

        public sealed class HierarchyPaths
        {
            public string timerNode = TimerNodeName;
            public const string TabletRig = "TabletRig";
            public const string TabletModel = TabletRig + "/GripAdjust/Tablet";
            public string factory = "Factory";
            public string droneRoot = "Factory/DronePivot/DroneAnim";
            public string drone2Root = "Factory/Drone2Pivot/Drone2Anim";
            public string drone3Root = "Factory/Drone3Pivot/Drone3Anim";
            public string drillRoot = "Factory/DrillPivot/DrillAnim";
            public string labDishRoot = "Factory/LabDishPivot/LabDishAnim";
            public string portalOuterRoot = "Factory/PortalOuterPivot/PortalOuterAnim";
            public string portalInnerRoot = "Factory/PortalInnerPivot/PortalInnerAnim";
            public string portalCoreRoot = "Factory/PortalCorePivot/PortalCoreAnim";
            public string[] anchorUserAdjusts =
            {
                "FactoryAnchor_Foot/PositionAdjust/UserAdjust",
                "FactoryAnchor_Side/PositionAdjust/UserAdjust",
                "FactoryAnchor_Head/PositionAdjust/UserAdjust",
                "FactoryAnchor_Palm/PositionAdjust/UserAdjust",
            };
            public bool hasScaleConstraint = true;
            public readonly Dictionary<int, List<string>> themePackPaths = new Dictionary<int, List<string>>();
            public readonly Dictionary<int, List<string>> tierPartPaths = new Dictionary<int, List<string>>();
            public readonly List<(string path, int slot, string kind)> themeMatTargets = new List<(string, int, string)>();
            public readonly List<(string path, int slot)> beaconFlashTargets = new List<(string, int)>();
            public readonly List<(string path, int slot)> ceilingLampTargets = new List<(string, int)>();
            public readonly List<(string path, int slot)> oreLightTargets = new List<(string, int)>();
            public readonly List<string> showcaseNumberPaths = new List<string>();
            public readonly List<string> showcaseSegPaths = new List<string>();
            public readonly List<string> showcasePipPaths = new List<string>();
            public readonly List<(string path, Vector3 baseScale)> showcaseGems = new List<(string, Vector3)>();
            public string digitMantPath = "Factory/SC_DigitMant";
            public readonly Dictionary<string, List<(string path, Vector3 position)>> touchLights =
                new Dictionary<string, List<(string, Vector3)>>();
            public string digitMiddlePath = "Factory/SC_DigitE";
            public string digitExpPath = "Factory/SC_DigitExp";

            // Tablet v5 paths across mounts (10 numeric quads + Screen)
            public readonly List<string> tabletScreenPaths = new List<string>();
            public readonly List<string> tabMoneyMantPaths = new List<string>();
            public readonly List<string> tabMoneyExpPaths = new List<string>();
            public readonly List<string> tabIncMantPaths = new List<string>();
            public readonly List<string> tabIncExpPaths = new List<string>();
            public readonly List<string> tabAreaPaths = new List<string>();
            public readonly List<string> tabShardPaths = new List<string>();
            public readonly List<string> tabPrestPaths = new List<string>();
            public readonly List<string> tabAscPaths = new List<string>();
            public readonly List<string> tabContPaths = new List<string>();
            public readonly List<string> tabSamplePaths = new List<string>();

            // Factory v12 / v2_Quest new feature paths
            public readonly List<string> beltScrollPaths = new List<string>();
            public readonly List<string> storagePartPaths = new List<string>();
            public readonly List<string> labPartPaths = new List<string>();
            public readonly List<string> drone2PartPaths = new List<string>();
            public readonly List<string> drone3PartPaths = new List<string>();
            public readonly List<string> portalPartPaths = new List<string>();
            public readonly List<string> oreSpecPaths = new List<string>();
            public readonly List<string> trophyPaths = new List<string>();

            // VFX & Audio
            public string vfxSmokePath = "Factory/VFX/VFX_ChimneySmoke";
            public string vfxSparkPath = "Factory/VFX/VFX_DrillSparks";
            public string vfxStarsPath = "Factory/VFX/VFX_GoldenStars";
            public string vfxHeartsPath = "Factory/VFX/VFX_FriendHearts";
            public string vfxBurstPath = "Factory/VFX/VFX_EventBurst";
            public bool hasAudio = true;
            public string audioHumPath = "Audio/Audio_Hum";
            public string audioBuyPath = "Audio/Audio_Buy";
            public string audioCoinPath = "Audio/Audio_Coin";
            public string audioPrestigePath = "Audio/Audio_Prestige";
        }

        [MenuItem("PocketMiner/Generate Phase1")]
        public static void GeneratePhase1()
        {
            EnsureAllDirs();
            PocketMinerMaterials.EnsureAllMaterials();
            CreateParamsAsset();
            var hp = new HierarchyPaths();
            BuildController(ControllerPath, hp, isQuest: false);
            BuildController(QuestControllerPath, hp, isQuest: true);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log($"[PocketMiner] {PocketMinerAvatarSetup.ProductVersion} Animator アセットを生成しました: {ControllerPath}");
        }

        public static void GenerateForHierarchy(GameObject pmRoot, bool isQuest, out VRCExpressionParameters paramsAsset, out AnimatorController controller)
        {
            EnsureAllDirs();
            PocketMinerMaterials.EnsureAllMaterials();
            paramsAsset = CreateParamsAsset();
            HierarchyPaths hp = CollectHierarchyPaths(pmRoot);
            string ctrlPath = isQuest ? QuestControllerPath : ControllerPath;
            controller = BuildController(ctrlPath, hp, isQuest);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
        }

        public static AnimationClip EnsureNonEmptyStepClip()
        {
            EnsureAllDirs();
            string stepPath = $"{ClipsDir}/PM_PC_Step1f.anim";
            var existing = AssetDatabase.LoadAssetAtPath<AnimationClip>(stepPath);
            if (existing != null && AnimationUtility.GetCurveBindings(existing).Length > 0)
                return existing;
            return MakeConstFloatClip(stepPath, TimerNodeName, typeof(GameObject), "m_IsActive", 1f, 0.0166667f);
        }

        public static int ComputeSyncedBits()
        {
            int bits = 0;
            foreach (var d in Defs) if (d.synced) bits += 8;
            foreach (var d in BoolDefs) if (d.synced) bits += 1;
            foreach (var d in FloatDefs) if (d.synced) bits += 8;
            return bits;
        }

        private static void EnsureAllDirs()
        {
            EnsureFolder("Assets/PocketMiner");
            EnsureFolder(GenDir);
            EnsureFolder(ClipsDir);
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

        private static VRCExpressionParameters CreateParamsAsset()
        {
            var asset = AssetDatabase.LoadAssetAtPath<VRCExpressionParameters>(ParamsPath);
            bool isNew = asset == null;
            if (isNew)
                asset = ScriptableObject.CreateInstance<VRCExpressionParameters>();

            var list = new List<VRCExpressionParameters.Parameter>();
            foreach (var d in Defs)
            {
                list.Add(new VRCExpressionParameters.Parameter
                {
                    name = d.name,
                    valueType = VRCExpressionParameters.ValueType.Int,
                    defaultValue = d.def,
                    saved = d.saved,
                    networkSynced = d.synced
                });
            }
            foreach (var d in BoolDefs)
            {
                list.Add(new VRCExpressionParameters.Parameter
                {
                    name = d.name,
                    valueType = VRCExpressionParameters.ValueType.Bool,
                    defaultValue = d.def ? 1f : 0f,
                    saved = d.saved,
                    networkSynced = d.synced
                });
            }
            foreach (var d in FloatDefs)
            {
                list.Add(new VRCExpressionParameters.Parameter
                {
                    name = d.name,
                    valueType = VRCExpressionParameters.ValueType.Float,
                    defaultValue = d.def,
                    saved = d.saved,
                    networkSynced = d.synced
                });
            }
            asset.parameters = list.ToArray();
            if (isNew) AssetDatabase.CreateAsset(asset, ParamsPath);
            EditorUtility.SetDirty(asset);
            return asset;
        }

        private static HierarchyPaths CollectHierarchyPaths(GameObject pmRoot)
        {
            var hp = new HierarchyPaths();
            if (pmRoot == null) return hp;

            string Rel(Transform t) => t != null ? AnimationUtility.CalculateTransformPath(t, pmRoot.transform) : "";

            var timer = pmRoot.transform.Find(TimerNodeName);
            if (timer != null) hp.timerNode = Rel(timer);

            var tab = pmRoot.transform.Find(HierarchyPaths.TabletModel);
            if (tab != null)
            {
                var sc = tab.Find("Screen");
                if (sc != null) hp.tabletScreenPaths.Add(Rel(sc));
                void AddSlotPath(string childName, List<string> targetList)
                {
                    var ch = tab.Find(childName);
                    if (ch != null) targetList.Add(Rel(ch));
                }
                var zones = tab.Find("TouchZones");
                var light = zones != null ? zones.Find("TouchLight") : null;
                if (light != null)
                {
                    foreach (var receiver in zones.GetComponentsInChildren<VRC.SDK3.Dynamics.Contact.Components.VRCContactReceiver>(true))
                    {
                        if (!hp.touchLights.TryGetValue(receiver.parameter, out var positions))
                            hp.touchLights[receiver.parameter] = positions = new List<(string, Vector3)>();
                        Vector3 edge = new Vector3(0, -receiver.size.y * 0.38f, 0);
                        positions.Add((Rel(light), receiver.transform.localPosition + receiver.transform.localRotation * edge));
                    }
                }
                AddSlotPath("Tab_MoneyMant", hp.tabMoneyMantPaths);
                AddSlotPath("Tab_MoneyE", hp.tabMoneyExpPaths);
                AddSlotPath("Tab_MoneyExp", hp.tabMoneyExpPaths);
                AddSlotPath("Tab_IncMant", hp.tabIncMantPaths);
                AddSlotPath("Tab_IncE", hp.tabIncExpPaths);
                AddSlotPath("Tab_IncExp", hp.tabIncExpPaths);
                AddSlotPath("Tab_AreaNum", hp.tabAreaPaths);
                AddSlotPath("Tab_ShardNum", hp.tabShardPaths);
                AddSlotPath("Tab_PrestNum", hp.tabPrestPaths);
                AddSlotPath("Tab_AscNum", hp.tabAscPaths);
                AddSlotPath("Tab_ContNum", hp.tabContPaths);
                AddSlotPath("Tab_FeverNum", hp.tabSamplePaths);
            }

            string[] anchorNames = { "FactoryAnchor_Foot", "FactoryAnchor_Side", "FactoryAnchor_Head", "FactoryAnchor_Palm" };
            for (int i = 0; i < 4; i++)
            {
                var ua = pmRoot.transform.Find(anchorNames[i] + "/PositionAdjust/UserAdjust");
                if (ua != null) hp.anchorUserAdjusts[i] = Rel(ua);
            }

            hp.hasAudio = pmRoot.transform.Find("Audio/Audio_Hum") != null;

            var factoryTr = pmRoot.transform.Find("Factory");
            if (factoryTr == null) return hp;
            hp.factory = Rel(factoryTr);
            hp.hasScaleConstraint = factoryTr.GetComponent<VRCScaleConstraint>() != null;

            string FindPivotOrFallback(string p1, string p2, string defVal)
            {
                var tr = factoryTr.Find(p1) ?? factoryTr.Find(p2);
                return tr != null ? Rel(tr) : defVal;
            }
            hp.droneRoot = FindPivotOrFallback("DronePivot/DroneAnim", "DroneRoot", hp.droneRoot);
            hp.drone2Root = FindPivotOrFallback("Drone2Pivot/Drone2Anim", "Drone2Pivot", hp.drone2Root);
            hp.drone3Root = FindPivotOrFallback("Drone3Pivot/Drone3Anim", "Drone3Pivot", hp.drone3Root);
            hp.drillRoot = FindPivotOrFallback("DrillPivot/DrillAnim", "Drill", hp.drillRoot);
            hp.labDishRoot = FindPivotOrFallback("LabDishPivot/LabDishAnim", "V2_Lab_Dish", hp.labDishRoot);
            hp.portalOuterRoot = FindPivotOrFallback("PortalOuterPivot/PortalOuterAnim", "V2_Portal_RingOuter", hp.portalOuterRoot);
            hp.portalInnerRoot = FindPivotOrFallback("PortalInnerPivot/PortalInnerAnim", "V2_Portal_RingInner", hp.portalInnerRoot);
            hp.portalCoreRoot = FindPivotOrFallback("PortalCorePivot/PortalCoreAnim", "V2_Portal_Core", hp.portalCoreRoot);

            foreach (int th in new[] { 1, 2, 5, 6, 7, 8, 9, 10, 11, 12, 13 }) hp.themePackPaths[th] = new List<string>();
            foreach (int ti in new[] { 1, 2, 3 }) hp.tierPartPaths[ti] = new List<string>();

            var segDict = new SortedDictionary<int, string>();
            var pipDict = new SortedDictionary<int, string>();
            var gemDict = new SortedDictionary<int, (string path, Vector3 baseScale)>();
            var oreDict = new SortedDictionary<int, string>();
            var trophyDict = new SortedDictionary<int, string>();

            foreach (Transform tr in factoryTr.GetComponentsInChildren<Transform>(true))
            {
                if (tr == factoryTr) continue;
                string n = tr.name;
                string rel = Rel(tr);

                int station = Array.IndexOf(PocketMinerExpeditions.Stations, n);
                if (station >= 0) hp.themePackPaths[11 + station].Add(rel);
                if (n.StartsWith("TS1_", StringComparison.Ordinal)) hp.themePackPaths[1].Add(rel);
                else if (n.StartsWith("TS2_", StringComparison.Ordinal)) hp.themePackPaths[2].Add(rel);
                else if (n.StartsWith("TS5_", StringComparison.Ordinal)) hp.themePackPaths[5].Add(rel);
                else if (n.StartsWith("TSF_", StringComparison.Ordinal)) hp.themePackPaths[6].Add(rel);
                else if (n.StartsWith("TS7_", StringComparison.Ordinal)) hp.themePackPaths[7].Add(rel);
                else if (n.StartsWith("TS8_", StringComparison.Ordinal)) hp.themePackPaths[8].Add(rel);
                else if (n.StartsWith("TS9_", StringComparison.Ordinal)) hp.themePackPaths[9].Add(rel);
                else if (n.StartsWith("TS10_", StringComparison.Ordinal)) hp.themePackPaths[10].Add(rel);

                if (n.StartsWith("T1_", StringComparison.Ordinal)) hp.tierPartPaths[1].Add(rel);
                else if (n.StartsWith("T2_", StringComparison.Ordinal)) hp.tierPartPaths[2].Add(rel);
                else if (n.StartsWith("T3_", StringComparison.Ordinal)) hp.tierPartPaths[3].Add(rel);

                if (n.StartsWith("V2_Storage_", StringComparison.Ordinal)) hp.storagePartPaths.Add(rel);
                else if (n.StartsWith("V2_Lab_", StringComparison.Ordinal) || n == "LabDishPivot") hp.labPartPaths.Add(rel);
                else if (n == "Drone2Pivot") hp.drone2PartPaths.Add(rel);
                else if (n == "Drone3Pivot") hp.drone3PartPaths.Add(rel);
                else if (n.StartsWith("V2_Portal_", StringComparison.Ordinal) || n == "PortalOuterPivot" || n == "PortalInnerPivot" || n == "PortalCorePivot")
                {
                    // Avoid double-toggling parent pivots and moved children separately
                    if (!n.StartsWith("V2_Portal_Ring", StringComparison.Ordinal) && n != "V2_Portal_Core")
                        hp.portalPartPaths.Add(rel);
                }
                else if (n.StartsWith("V2_OreSpec_", StringComparison.Ordinal) && int.TryParse(n.Substring(11), out int oi))
                    oreDict[oi] = rel;
                else if (n.StartsWith("V2_Trophy_", StringComparison.Ordinal) && n.Length == 11 && char.IsDigit(n[10]))
                    trophyDict[n[10] - '0'] = rel;


                if (n == "Cargo_BeltTop") hp.beltScrollPaths.Add(rel);

                if (n == "SC_DigitE") hp.digitMiddlePath = rel;
                if (n == "SC_DigitBoard" || n == "SC_DigitLink-1" || n == "SC_DigitLink1" || n == "SC_DigitE")
                    hp.showcaseNumberPaths.Add(rel);
                else if (n == "SC_DigitMant") { hp.digitMantPath = rel; hp.showcaseNumberPaths.Add(rel); }
                else if (n == "SC_DigitExp") { hp.digitExpPath = rel; hp.showcaseNumberPaths.Add(rel); }
                else if (n.StartsWith("SC_Seg", StringComparison.Ordinal) && int.TryParse(n.Substring(6), out int si))
                {
                    segDict[si] = rel;
                    hp.showcaseNumberPaths.Add(rel);
                }
                else if (n.StartsWith("SC_Pip", StringComparison.Ordinal) && int.TryParse(n.Substring(6), out int pi))
                    pipDict[pi] = rel;
                else if (n.StartsWith("SC_Gem", StringComparison.Ordinal) && n.Length == 7 && char.IsDigit(n[6]))
                    gemDict[n[6] - '0'] = (rel, tr.localScale);

                var mr = tr.GetComponent<MeshRenderer>();
                if (mr != null)
                {
                    var mats = mr.sharedMaterials;
                    for (int s = 0; s < mats.Length; s++)
                    {
                        if (mats[s] == null) continue;
                        string mn = mats[s].name;
                        if (mn == "WarningOrange" || mn == "CargoGold" || mn == "Q_Accent")
                            hp.themeMatTargets.Add((rel, s, "accent"));
                        else if (mn == "ScreenCyan" || mn == "Q_Glow")
                            hp.themeMatTargets.Add((rel, s, "glow"));
                        else if (mn == "FurnaceGlow" || mn == "FURNACE_EMIT" || mn == "BEACON")
                            hp.themeMatTargets.Add((rel, s, "furnace"));
                        else if (mn == "FloorTex")
                            hp.themeMatTargets.Add((rel, s, "floor"));

                        if (n == "MinerBeacon" || n == "T2_Miner_Beacon" || n == "T3_Gen_Beacon" || n == "DroneLight" || n == "WorkLight")
                            hp.beaconFlashTargets.Add((rel, s));
                        if (n.StartsWith("L2_Bulb_", StringComparison.Ordinal) || n == "WorkLight" || n == "MinerBeacon" || n == "T3_Gen_Beacon")
                            hp.ceilingLampTargets.Add((rel, s));
                        if (n == "T2_Belt_Lamp" || n == "T3_Belt_SorterEye")
                            hp.oreLightTargets.Add((rel, s));
                    }
                }
            }

            foreach (var kv in segDict) hp.showcaseSegPaths.Add(kv.Value);
            foreach (var kv in pipDict) hp.showcasePipPaths.Add(kv.Value);
            foreach (var kv in gemDict) hp.showcaseGems.Add(kv.Value);
            foreach (var kv in oreDict) hp.oreSpecPaths.Add(kv.Value);
            foreach (var kv in trophyDict) hp.trophyPaths.Add(kv.Value);
            return hp;
        }

        private static AnimatorController BuildController(string ctrlPath, HierarchyPaths hp, bool isQuest)
        {
            var ctrl = AssetDatabase.LoadAssetAtPath<AnimatorController>(ctrlPath);
            if (ctrl == null)
            {
                ctrl = AnimatorController.CreateAnimatorControllerAtPath(ctrlPath);
            }
            else
            {
                foreach (var obj in AssetDatabase.LoadAllAssetsAtPath(ctrlPath))
                {
                    if (obj != null && obj != ctrl)
                        UnityEngine.Object.DestroyImmediate(obj, allowDestroyingAssets: true);
                }
                ctrl.layers = new AnimatorControllerLayer[0];
                ctrl.parameters = new AnimatorControllerParameter[0];
            }

            foreach (var d in Defs)
                ctrl.AddParameter(new AnimatorControllerParameter { name = d.name, type = AnimatorControllerParameterType.Int, defaultInt = d.def });
            foreach (var d in BoolDefs)
                ctrl.AddParameter(new AnimatorControllerParameter { name = d.name, type = AnimatorControllerParameterType.Bool, defaultBool = d.def });
            foreach (var d in FloatDefs)
                ctrl.AddParameter(new AnimatorControllerParameter { name = d.name, type = AnimatorControllerParameterType.Float, defaultFloat = d.def });
            foreach (string n in AnimatorOnlyInts)
                ctrl.AddParameter(new AnimatorControllerParameter { name = n, type = AnimatorControllerParameterType.Int, defaultInt = 0 });
            foreach (string n in AnimatorOnlyBools)
                ctrl.AddParameter(new AnimatorControllerParameter { name = n, type = AnimatorControllerParameterType.Bool, defaultBool = (n == "IsLocal" || n == "PowerDirty") });
            foreach (string n in AnimatorOnlyFloats)
                ctrl.AddParameter(new AnimatorControllerParameter { name = n, type = AnimatorControllerParameterType.Float, defaultFloat = 0f });

            string pfx = isQuest ? "Q" : "PC";
            AssetDatabase.StartAssetEditing();
            try
            {
                var stepClip = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Step1f.anim", hp.timerNode, typeof(GameObject), "m_IsActive", 1f, 0.0166667f);
                var tick1sClip = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Tick1s.anim", hp.timerNode, typeof(GameObject), "m_IsActive", 1f, 1.0f);
                var wait25Clip = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Wait025.anim", hp.timerNode, typeof(GameObject), "m_IsActive", 1f, 0.25f);
                var wait2sClip = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Wait2s.anim", hp.timerNode, typeof(GameObject), "m_IsActive", 1f, 2.0f);
                var wait60sClip = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Wait60s.anim", hp.timerNode, typeof(GameObject), "m_IsActive", 1f, 60.0f);

                BuildTickLayer(ctrl, tick1sClip, stepClip);
                BuildAluLayer(ctrl, stepClip);
                BuildFlagDecodeLayer(ctrl, stepClip);
                BuildDigitSyncLayer(ctrl, wait25Clip, stepClip);
                BuildLocalHudSyncLayer(ctrl, wait25Clip, stepClip);
                BuildTabletTouchRouterLayer(ctrl, hp, stepClip, pfx);
                BuildTabletLayer(ctrl, pfx);
                BuildTabletGrabLayer(ctrl, stepClip, wait25Clip);
                BuildTabletScreenLayer(ctrl, hp, stepClip, isQuest, pfx);
                BuildTabDigitLayers(ctrl, hp, pfx);
                BuildFactoryVisLayer(ctrl, hp, pfx);
                BuildFactoryPlaceLayers(ctrl, hp, stepClip, pfx);
                BuildFactoryAdjustLayers(ctrl, hp, pfx);
                BuildThemeLayer(ctrl, hp, isQuest, pfx);
                BuildEvolutionLayer(ctrl, hp, pfx);
                BuildV2EquipVisLayers(ctrl, hp, pfx);
                BuildOreCollectionAndLightLayers(ctrl, hp, isQuest, pfx);
                BuildTrophyShelfLayers(ctrl, hp, pfx);
                BuildShowcaseLayers(ctrl, hp, isQuest, pfx);
                BuildLiveFactoryLayer(ctrl, hp, pfx);
                BuildOverlayFxLayers(ctrl, hp, stepClip, wait2sClip, wait60sClip, isQuest, pfx);
                if (!isQuest && hp.hasAudio)
                    BuildAudioControlLayers(ctrl, hp, pfx);

                var layers = ctrl.layers;
                for (int i = 0; i < layers.Length; i++) layers[i].defaultWeight = 1f;
                ctrl.layers = layers;
                EditorUtility.SetDirty(ctrl);
            }
            finally
            {
                AssetDatabase.StopAssetEditing();
            }
            return ctrl;
        }

        // ---- 1. Tick ----
        private static void BuildTickLayer(AnimatorController ctrl, AnimationClip tick1sClip, AnimationClip stepClip)
        {
            var sm = AddLayer(ctrl, "Tick");
            var stWait = AddState(sm, "TickWait", tick1sClip);
            var stPulse = AddState(sm, "TickPulse", stepClip);
            sm.defaultState = stWait;

            var drv = NewDriver(stPulse);
            DrvSet(drv, "TickReq", 1f);
            EditorUtility.SetDirty(drv);

            var tFire = AddExitTransition(stWait, stPulse, 1f);
            tFire.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            AddExitTransition(stPulse, stWait, 1f);
        }

        // ---- 2. ALU v3.0 (Exact Integer Match to v3_balance.json: E98 Googol Sliding Window, 7 Equip Synergies, Power Grid, Vein Events, Contracts/Surveys, 3 Prestige Tiers) ----
        private static void BuildAluLayer(AnimatorController ctrl, AnimationClip stepClip)
        {
            var sm = AddLayer(ctrl, "ALU");
            var hub = AddState(sm, "Hub", stepClip);
            sm.defaultState = hub;

            int[] MANT = { 1, 1, 2, 2, 3, 3, 4, 5, 6, 8, 10, 13, 16, 20, 25, 32, 40, 50, 63, 79 };
            // 17 distinct mantissa values across r=0..19
            var distinctGroups = new List<(int val, int rMin, int rMax)>
            {
                (1, 0, 1), (2, 2, 3), (3, 4, 5),
                (4, 6, 6), (5, 7, 7), (6, 8, 8), (8, 9, 9), (10, 10, 10),
                (13, 11, 11), (16, 12, 12), (20, 13, 13), (25, 14, 14),
                (32, 15, 15), (40, 16, 16), (50, 17, 17), (63, 18, 18), (79, 19, 19)
            };

            void AddRRangeCond(AnimatorStateTransition tr, string param, int rMin, int rMax)
            {
                if (rMin == rMax)
                    tr.AddCondition(AnimatorConditionMode.Equals, rMin, param);
                else
                {
                    if (rMin > 0) tr.AddCondition(AnimatorConditionMode.Greater, rMin - 1, param);
                    if (rMax < 19) tr.AddCondition(AnimatorConditionMode.Less, rMax + 1, param);
                }
            }

            (AnimatorState loop, AnimatorState done) EmitSyncSubLoop(string prefix, bool wireLoopOut = true)
            {
                var stLoop = AddState(sm, $"{prefix}_Loop", stepClip);
                var stS16 = AddState(sm, $"{prefix}_S16", stepClip);
                var stS4 = AddState(sm, $"{prefix}_S4", stepClip);
                var stS1 = AddState(sm, $"{prefix}_S1", stepClip);
                var stDone = AddState(sm, $"{prefix}_Done", stepClip);

                var d16 = NewDriver(stS16); DrvAdd(d16, "TmpA", -16f); DrvAdd(d16, "TmpB", -16f); EditorUtility.SetDirty(d16);
                var d4 = NewDriver(stS4); DrvAdd(d4, "TmpA", -4f); DrvAdd(d4, "TmpB", -4f); EditorUtility.SetDirty(d4);
                var d1 = NewDriver(stS1); DrvAdd(d1, "TmpA", -1f); DrvAdd(d1, "TmpB", -1f); EditorUtility.SetDirty(d1);

                AddExitTransition(stS16, stLoop, 0f);
                AddExitTransition(stS4, stLoop, 0f);
                AddExitTransition(stS1, stLoop, 0f);

                if (wireLoopOut)
                {
                    var t16 = AddCondTransition(stLoop, stS16);
                    t16.AddCondition(AnimatorConditionMode.Greater, 15f, "TmpA");
                    t16.AddCondition(AnimatorConditionMode.Greater, 15f, "TmpB");

                    var t4a = AddCondTransition(stLoop, stS4);
                    t4a.AddCondition(AnimatorConditionMode.Less, 16f, "TmpA");
                    t4a.AddCondition(AnimatorConditionMode.Greater, 3f, "TmpA");
                    t4a.AddCondition(AnimatorConditionMode.Greater, 3f, "TmpB");

                    var t4b = AddCondTransition(stLoop, stS4);
                    t4b.AddCondition(AnimatorConditionMode.Greater, 15f, "TmpA");
                    t4b.AddCondition(AnimatorConditionMode.Less, 16f, "TmpB");
                    t4b.AddCondition(AnimatorConditionMode.Greater, 3f, "TmpB");

                    var t1a = AddCondTransition(stLoop, stS1);
                    t1a.AddCondition(AnimatorConditionMode.Less, 4f, "TmpA");
                    t1a.AddCondition(AnimatorConditionMode.Greater, 0f, "TmpA");
                    t1a.AddCondition(AnimatorConditionMode.Greater, 0f, "TmpB");

                    var t1b = AddCondTransition(stLoop, stS1);
                    t1b.AddCondition(AnimatorConditionMode.Greater, 3f, "TmpA");
                    t1b.AddCondition(AnimatorConditionMode.Less, 4f, "TmpB");
                    t1b.AddCondition(AnimatorConditionMode.Greater, 0f, "TmpB");

                    AddCondTransition(stLoop, stDone).AddCondition(AnimatorConditionMode.Less, 1f, "TmpA");
                    AddCondTransition(stLoop, stDone).AddCondition(AnimatorConditionMode.Less, 1f, "TmpB");
                }
                return (stLoop, stDone);
            }

            (AnimatorState init, AnimatorState done) EmitSyncSub(string prefix, string srcA, string srcB)
            {
                var stInit = AddState(sm, $"{prefix}_Init", stepClip);
                var di = NewDriver(stInit); DrvCopy(di, srcA, "TmpA"); DrvCopy(di, srcB, "TmpB"); EditorUtility.SetDirty(di);
                var (stLoop, stDone) = EmitSyncSubLoop(prefix);
                AddExitTransition(stInit, stLoop, 0f);
                return (stInit, stDone);
            }

            // ---- A. Sliding-Window Carry & LifeCarry ($0 .. $99 E98 Googol) ----
            string[] cs = { "C0", "C1", "C2", "C3" };
            string[] ls = { "L0", "L1", "L2", "L3" };
            for (int i = 0; i < 3; i++)
            {
                var carry = AddState(sm, "Carry" + i, stepClip);
                var d = NewDriver(carry); DrvAdd(d, cs[i], -100f); DrvAdd(d, cs[i + 1], 1f); EditorUtility.SetDirty(d);
                var tc = AddCondTransition(hub, carry); tc.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal"); tc.AddCondition(AnimatorConditionMode.Greater, 99f, cs[i]);
                AddExitTransition(carry, hub, 0f);

                var lc = AddState(sm, "LifeCarry" + i, stepClip);
                var ld = NewDriver(lc); DrvAdd(ld, ls[i], -100f); DrvAdd(ld, ls[i + 1], 1f); EditorUtility.SetDirty(ld);
                var tlc = AddCondTransition(hub, lc); tlc.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal"); tlc.AddCondition(AnimatorConditionMode.Greater, 99f, ls[i]);
                AddExitTransition(lc, hub, 0f);
            }

            // Limb-3 Shift / Clamp at MScale==46 / LScale==46
            var stC3Shift = AddState(sm, "Carry3_Shift", stepClip);
            var dC3S = NewDriver(stC3Shift);
            DrvCopy(dC3S, "C1", "C0"); DrvCopy(dC3S, "C2", "C1"); DrvCopy(dC3S, "C3", "C2");
            DrvAdd(dC3S, "C2", -100f); DrvSet(dC3S, "C3", 1f); DrvAdd(dC3S, "MScale", 1f);
            EditorUtility.SetDirty(dC3S);
            var tC3S = AddCondTransition(hub, stC3Shift);
            tC3S.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tC3S.AddCondition(AnimatorConditionMode.Greater, 99f, "C3");
            tC3S.AddCondition(AnimatorConditionMode.Less, 46f, "MScale");
            AddExitTransition(stC3Shift, hub, 0f);

            var stC3Clamp = AddState(sm, "Carry3_Clamp", stepClip);
            var dC3C = NewDriver(stC3Clamp); DrvSet(dC3C, "C0", 99f); DrvSet(dC3C, "C1", 99f); DrvSet(dC3C, "C2", 99f); DrvSet(dC3C, "C3", 99f); EditorUtility.SetDirty(dC3C);
            var tC3C = AddCondTransition(hub, stC3Clamp);
            tC3C.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tC3C.AddCondition(AnimatorConditionMode.Greater, 99f, "C3");
            tC3C.AddCondition(AnimatorConditionMode.Greater, 45f, "MScale");
            AddExitTransition(stC3Clamp, hub, 0f);

            var stL3Shift = AddState(sm, "LifeCarry3_Shift", stepClip);
            var dL3S = NewDriver(stL3Shift);
            DrvCopy(dL3S, "L1", "L0"); DrvCopy(dL3S, "L2", "L1"); DrvCopy(dL3S, "L3", "L2");
            DrvAdd(dL3S, "L2", -100f); DrvSet(dL3S, "L3", 1f); DrvAdd(dL3S, "LScale", 1f);
            EditorUtility.SetDirty(dL3S);
            var tL3S = AddCondTransition(hub, stL3Shift);
            tL3S.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tL3S.AddCondition(AnimatorConditionMode.Greater, 99f, "L3");
            tL3S.AddCondition(AnimatorConditionMode.Less, 46f, "LScale");
            AddExitTransition(stL3Shift, hub, 0f);

            var stL3Clamp = AddState(sm, "LifeCarry3_Clamp", stepClip);
            var dL3C = NewDriver(stL3Clamp); DrvSet(dL3C, "L0", 99f); DrvSet(dL3C, "L1", 99f); DrvSet(dL3C, "L2", 99f); DrvSet(dL3C, "L3", 99f); EditorUtility.SetDirty(dL3C);
            var tL3C = AddCondTransition(hub, stL3Clamp);
            tL3C.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tL3C.AddCondition(AnimatorConditionMode.Greater, 99f, "L3");
            tL3C.AddCondition(AnimatorConditionMode.Greater, 45f, "LScale");
            AddExitTransition(stL3Clamp, hub, 0f);

            // Clamps on bounded counters
            void EmitCapClamp(string param, int maxV)
            {
                var stC = AddState(sm, $"Cap_{param}", stepClip);
                var d = NewDriver(stC); DrvSet(d, param, maxV); EditorUtility.SetDirty(d);
                var tr = AddCondTransition(hub, stC); tr.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal"); tr.AddCondition(AnimatorConditionMode.Greater, maxV, param);
                AddExitTransition(stC, hub, 0f);
            }
            foreach (var count in PocketMinerExpeditions.Counts) EmitCapClamp(count, 99);
            EmitCapClamp("ExpLaps", 99);
            EmitCapClamp("ContractProg", 99);
            EmitCapClamp("Samples", 99);
            EmitCapClamp("Shards", 99);
            EmitCapClamp("StarCores", 99);
            EmitCapClamp("MaxRes", 20);

            // ---- B. Power Grid Evaluation (PowerDirty) ----
            var (stPowInit, stPowDone) = EmitSyncSub("Pow", "PowerCap", "PowerLoad");
            var tPowReq = AddCondTransition(hub, stPowInit);
            tPowReq.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tPowReq.AddCondition(AnimatorConditionMode.If, 0f, "PowerDirty");

            var stPowBr = AddState(sm, "Pow_Brownout", stepClip);
            var dPB = NewDriver(stPowBr); DrvSet(dPB, "PowerState", 2f); DrvSet(dPB, "Brownout", 1f); DrvSet(dPB, "PM_HumPitch", 0.80f); DrvSet(dPB, "PowerDirty", 0f); EditorUtility.SetDirty(dPB);
            var stPowOv = AddState(sm, "Pow_Overclock", stepClip);
            var dPO = NewDriver(stPowOv); DrvSet(dPO, "PowerState", 1f); DrvSet(dPO, "Brownout", 0f); DrvSet(dPO, "PM_HumPitch", 1.20f); DrvSet(dPO, "PowerDirty", 0f); EditorUtility.SetDirty(dPO);
            var stPowNm = AddState(sm, "Pow_Normal", stepClip);
            var dPN = NewDriver(stPowNm); DrvSet(dPN, "PowerState", 0f); DrvSet(dPN, "Brownout", 0f); DrvSet(dPN, "PM_HumPitch", 1.05f); DrvSet(dPN, "PowerDirty", 0f); EditorUtility.SetDirty(dPN);

            var tpBr = AddCondTransition(stPowDone, stPowBr); tpBr.AddCondition(AnimatorConditionMode.Less, 1f, "TmpA"); tpBr.AddCondition(AnimatorConditionMode.Greater, 0f, "TmpB");
            var tpOv = AddCondTransition(stPowDone, stPowOv); tpOv.AddCondition(AnimatorConditionMode.Less, 1f, "TmpB"); tpOv.AddCondition(AnimatorConditionMode.Greater, 5f, "TmpA");
            var tpNm = AddCondTransition(stPowDone, stPowNm); tpNm.AddCondition(AnimatorConditionMode.Less, 1f, "TmpB"); tpNm.AddCondition(AnimatorConditionMode.Less, 6f, "TmpA");
            AddExitTransition(stPowBr, hub, 0f);
            AddExitTransition(stPowOv, hub, 0f);
            AddExitTransition(stPowNm, hub, 0f);

            // ---- C. Random Vein Event (every 60s) ----
            var stVeinRoll = AddState(sm, "Vein_Roll", stepClip);
            var dVR = NewDriver(stVeinRoll);
            DrvSet(dVR, "EventTicks", 0f);
            dVR.parameters.Add(new VRC_AvatarParameterDriver.Parameter
            {
                type = VRC_AvatarParameterDriver.ChangeType.Random,
                name = "VeinTrigger",
                valueMin = 0f,
                valueMax = 99f
            });
            EditorUtility.SetDirty(dVR);
            var tVR = AddCondTransition(hub, stVeinRoll);
            tVR.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tVR.AddCondition(AnimatorConditionMode.Greater, 59f, "EventTicks");

            var stV0 = AddState(sm, "Vein_Normal", stepClip);
            var dV0 = NewDriver(stV0); DrvSet(dV0, "VeinEvent", 0f); EditorUtility.SetDirty(dV0);
            var stV1 = AddState(sm, "Vein_Rich", stepClip);
            var dV1 = NewDriver(stV1); DrvSet(dV1, "VeinEvent", 1f); DrvSet(dV1, "PM_CoinPulse", 1f); EditorUtility.SetDirty(dV1);
            var stV2 = AddState(sm, "Vein_Rift", stepClip);
            var dV2 = NewDriver(stV2); DrvSet(dV2, "VeinEvent", 2f); DrvAdd(dV2, "Samples", 15f); DrvSet(dV2, "PM_CoinPulse", 1f); EditorUtility.SetDirty(dV2);
            var stV3 = AddState(sm, "Vein_Storm", stepClip);
            var dV3 = NewDriver(stV3); DrvSet(dV3, "VeinEvent", 3f); EditorUtility.SetDirty(dV3);

            AddCondTransition(stVeinRoll, stV0).AddCondition(AnimatorConditionMode.Less, 65f, "VeinTrigger");
            var tv1 = AddCondTransition(stVeinRoll, stV1); tv1.AddCondition(AnimatorConditionMode.Greater, 64f, "VeinTrigger"); tv1.AddCondition(AnimatorConditionMode.Less, 85f, "VeinTrigger");
            var tv2 = AddCondTransition(stVeinRoll, stV2); tv2.AddCondition(AnimatorConditionMode.Greater, 84f, "VeinTrigger"); tv2.AddCondition(AnimatorConditionMode.Less, 95f, "VeinTrigger");
            AddCondTransition(stVeinRoll, stV3).AddCondition(AnimatorConditionMode.Greater, 94f, "VeinTrigger");
            foreach (var vs in new[] { stV0, stV1, stV2, stV3 }) AddExitTransition(vs, hub, 0f);

            // ---- D. Shared SyncDisplay Chain ----
            var stSync = AddState(sm, "SyncDisplay", stepClip);
            var stSyncLife = AddState(sm, "SyncLife", stepClip);
            var stTierAndProg = AddState(sm, "SyncTierAndProg", stepClip);
            var stSetRank = AddState(sm, "SyncRank", stepClip);
            var stPackFlags = AddState(sm, "SyncFlagsPack", stepClip);

            // ---- E. Shared NormProd / NormPermProd Helpers ----
            var stNormPerm = AddState(sm, "NormPermProd_Loop", stepClip);
            var stNormPermStep = AddState(sm, "NormPermProd_Step", stepClip);
            var dNP = NewDriver(stNormPermStep); DrvAdd(dNP, "PermProdR", -20f); DrvAdd(dNP, "PermProdS", 1f); EditorUtility.SetDirty(dNP);
            AddCondTransition(stNormPerm, stNormPermStep).AddCondition(AnimatorConditionMode.Greater, 19f, "PermProdR");
            AddExitTransition(stNormPermStep, stNormPerm, 0f);

            var stNormProd = AddState(sm, "NormProd_Loop", stepClip);
            var stNormProdStep = AddState(sm, "NormProd_Step", stepClip);
            var dNPr = NewDriver(stNormProdStep); DrvAdd(dNPr, "ProdR", -20f); DrvAdd(dNPr, "ProdS", 1f); EditorUtility.SetDirty(dNPr);
            AddCondTransition(stNormProd, stNormProdStep).AddCondition(AnimatorConditionMode.Greater, 19f, "ProdR");
            AddExitTransition(stNormProdStep, stNormProd, 0f);
            AddCondTransition(stNormPerm, stNormProd).AddCondition(AnimatorConditionMode.Less, 20f, "PermProdR");

            var stNormAsc = AddState(sm, "NormAscProd_Loop", stepClip);
            var stNormAscStep = AddState(sm, "NormAscProd_Step", stepClip);
            var dNA = NewDriver(stNormAscStep); DrvAdd(dNA, "AscProdR", -20f); DrvAdd(dNA, "AscProdS", 1f); EditorUtility.SetDirty(dNA);
            AddCondTransition(stNormAsc, stNormAscStep).AddCondition(AnimatorConditionMode.Greater, 19f, "AscProdR");
            AddExitTransition(stNormAscStep, stNormAsc, 0f);

            var stBuyRelease = AddState(sm, "BuyRelease", stepClip);
            AddCondTransition(stNormProd, stBuyRelease).AddCondition(AnimatorConditionMode.Less, 20f, "ProdR");

            // ---- F. Shared Borrow & Log-Cost Subtraction (E00..E98) ----
            var stCheckBorrow = AddState(sm, "CheckBorrow", stepClip);
            var stBorrow0 = AddState(sm, "Borrow0", stepClip);
            var stBorrow1 = AddState(sm, "Borrow1", stepClip);
            var stBorrow2 = AddState(sm, "Borrow2", stepClip);
            var stDiscard = AddState(sm, "Discard", stepClip);
            var stCommitHub = AddState(sm, "BuyCommitDispatch", stepClip);

            void AddBorrow(AnimatorState st, int limb)
            {
                var d = NewDriver(st); DrvAdd(d, "T" + limb, 100f); DrvAdd(d, "T" + (limb + 1), -1f); EditorUtility.SetDirty(d);
                AddExitTransition(st, stCheckBorrow, 0f);
            }
            AddBorrow(stBorrow0, 0); AddBorrow(stBorrow1, 1); AddBorrow(stBorrow2, 2);

            AddCondTransition(stCheckBorrow, stBorrow0).AddCondition(AnimatorConditionMode.Less, 0f, "T0");
            var tB1 = AddCondTransition(stCheckBorrow, stBorrow1); tB1.AddCondition(AnimatorConditionMode.Greater, -1f, "T0"); tB1.AddCondition(AnimatorConditionMode.Less, 0f, "T1");
            var tB2 = AddCondTransition(stCheckBorrow, stBorrow2); tB2.AddCondition(AnimatorConditionMode.Greater, -1f, "T0"); tB2.AddCondition(AnimatorConditionMode.Greater, -1f, "T1"); tB2.AddCondition(AnimatorConditionMode.Less, 0f, "T2");
            var tDisc = AddCondTransition(stCheckBorrow, stDiscard); tDisc.AddCondition(AnimatorConditionMode.Greater, -1f, "T0"); tDisc.AddCondition(AnimatorConditionMode.Greater, -1f, "T1"); tDisc.AddCondition(AnimatorConditionMode.Greater, -1f, "T2"); tDisc.AddCondition(AnimatorConditionMode.Less, 0f, "T3");
            AddExitTransition(stDiscard, stBuyRelease, 0f);

            var tBorrowOk = AddCondTransition(stCheckBorrow, stCommitHub);
            tBorrowOk.AddCondition(AnimatorConditionMode.Greater, -1f, "T0");
            tBorrowOk.AddCondition(AnimatorConditionMode.Greater, -1f, "T1");
            tBorrowOk.AddCondition(AnimatorConditionMode.Greater, -1f, "T2");
            tBorrowOk.AddCondition(AnimatorConditionMode.Greater, -1f, "T3");

            // Cost normalization -> CostS, CostR
            var stNormCost = AddState(sm, "NormCost_Loop", stepClip);
            var stNC800 = AddState(sm, "NormCost_800", stepClip);
            var stNC200 = AddState(sm, "NormCost_200", stepClip);
            var stNC20 = AddState(sm, "NormCost_20", stepClip);
            var dNC8 = NewDriver(stNC800); DrvAdd(dNC8, "CostWork", -800f); DrvAdd(dNC8, "CostS", 40f); EditorUtility.SetDirty(dNC8);
            var dNC200 = NewDriver(stNC200); DrvAdd(dNC200, "CostWork", -200f); DrvAdd(dNC200, "CostS", 10f); EditorUtility.SetDirty(dNC200);
            var dNC20 = NewDriver(stNC20); DrvAdd(dNC20, "CostWork", -20f); DrvAdd(dNC20, "CostS", 1f); EditorUtility.SetDirty(dNC20);
            AddExitTransition(stNC800, stNormCost, 0f); AddExitTransition(stNC200, stNormCost, 0f); AddExitTransition(stNC20, stNormCost, 0f);
            AddCondTransition(stNormCost, stNC800).AddCondition(AnimatorConditionMode.Greater, 799f, "CostWork");
            var tnc2 = AddCondTransition(stNormCost, stNC200); tnc2.AddCondition(AnimatorConditionMode.Less, 800f, "CostWork"); tnc2.AddCondition(AnimatorConditionMode.Greater, 199f, "CostWork");
            var tnc3 = AddCondTransition(stNormCost, stNC20); tnc3.AddCondition(AnimatorConditionMode.Less, 200f, "CostWork"); tnc3.AddCondition(AnimatorConditionMode.Greater, 19f, "CostWork");

            var stNormCostSetR = AddState(sm, "NormCost_SetR", stepClip);
            var dNCSR = NewDriver(stNormCostSetR); DrvCopy(dNCSR, "CostWork", "CostR"); EditorUtility.SetDirty(dNCSR);
            AddCondTransition(stNormCost, stNormCostSetR).AddCondition(AnimatorConditionMode.Less, 20f, "CostWork");

            var (stCostCmpInit, stCostCmpDone) = EmitSyncSub("CostCmp", "CostS", "MScale");
            AddExitTransition(stNormCostSetR, stCostCmpInit, 0f);

            // Too expensive (CostS - MScale >= 4)
            var tCostHigh = AddCondTransition(stCostCmpDone, stBuyRelease);
            tCostHigh.AddCondition(AnimatorConditionMode.Equals, 0f, "TmpB");
            tCostHigh.AddCondition(AnimatorConditionMode.Greater, 3f, "TmpA");

            // Negligibly small (CostS < MScale) -> direct commit
            AddCondTransition(stCostCmpDone, stCommitHub).AddCondition(AnimatorConditionMode.Greater, 0f, "TmpB");

            // Subtract mantissa into T0..T3 (4 limbs * 17 values)
            for (int k = 0; k < 4; k++)
            {
                foreach (var dg in distinctGroups)
                {
                    var stSubM = AddState(sm, $"SubT{k}_{dg.val}", stepClip);
                    var ds = NewDriver(stSubM); DrvAdd(ds, "T" + k, -dg.val); EditorUtility.SetDirty(ds);
                    var ts = AddCondTransition(stCostCmpDone, stSubM);
                    ts.AddCondition(AnimatorConditionMode.Equals, 0f, "TmpB");
                    ts.AddCondition(AnimatorConditionMode.Equals, k, "TmpA");
                    AddRRangeCond(ts, "CostR", dg.rMin, dg.rMax);
                    AddExitTransition(stSubM, stCheckBorrow, 0f);
                }
            }

            // ---- G. All 14 Exponential Purchase Specs (exact GameDesign/v3_balance.json) ----
            var buySpecs = new (int op, bool isBuyParam, int paramVal, string lvParam, int baseU, int strideU, int prodGain, int loadDelta, int capDelta, int maxLv, bool isResearch, bool isPrestige, bool isArea, bool isAscend)[]
            {
                (1,  true,  1,  "LvA",         10,  24,  2, 1, 0, 99, false, false, false, false),
                (2,  true,  2,  "LvB",         14,  25,  1, 1, 0, 99, false, false, false, false),
                (3,  true,  3,  "Fx_Prestige", 58,  22,  4, 0, 0, 60, false, true,  false, false),
                (4,  true,  4,  "LvConv",      16,  25,  1, 0, 0, 99, false, false, false, false),
                (5,  true,  5,  "LvGen",       18,  22,  0, 0, 3, 99, false, false, false, false),
                (6,  true,  6,  "LvDrone",     24,  26,  2, 2, 0, 99, false, false, false, false),
                (7,  true,  7,  "LvStore",     20,  25,  1, 0, 0, 99, false, false, false, false),
                (8,  true,  8,  "LvLab",       28,  28,  1, 2, 0, 99, false, false, false, false),
                (11, false, 1,  "ResMine",     34,  48,  2, 0, 0, 20, true,  false, false, false),
                (12, false, 2,  "ResSmelt",    36,  48,  2, 0, 0, 20, true,  false, false, false),
                (13, false, 3,  "ResLogi",     38,  48,  1, 0, 0, 20, true,  false, false, false),
                (14, false, 4,  "ResPower",    32,  48,  1, 0, 4, 20, true,  false, false, false),
                (18, false, 8,  "Fx_Area",     22,  28,  5, 0, 0, 13, false, false, true,  false),
                (23, false, 13, "Ascension",   180, 42, 10, 0, 0, 20, false, false, false, true),
            };

            // Shared Research Lab-Gate (MaxRes > resLv)
            var (stResGateLoop, stResGateDone) = EmitSyncSubLoop("ResGate");
            var stResCostDispatch = AddState(sm, "ResCostDispatch", stepClip);
            var tRGOk = AddCondTransition(stResGateDone, stResCostDispatch);
            tRGOk.AddCondition(AnimatorConditionMode.Equals, 0f, "TmpB");
            tRGOk.AddCondition(AnimatorConditionMode.Greater, 0f, "TmpA");
            AddCondTransition(stResGateDone, stBuyRelease).AddCondition(AnimatorConditionMode.Less, 1f, "TmpA");

            foreach (var sp in buySpecs)
            {
                var stStart = AddState(sm, $"BuyStart_{sp.op}", stepClip);
                var ds = NewDriver(stStart);
                for (int i = 0; i < 4; i++) DrvCopy(ds, cs[i], "T" + i);
                DrvSet(ds, "Op", sp.op);
                DrvSet(ds, "CostS", 0f);
                DrvSet(ds, "CostR", 0f);
                if (sp.isBuyParam) DrvSet(ds, "UI_Buy", 0f);
                else DrvSet(ds, "UI_Action", 0f);
                EditorUtility.SetDirty(ds);

                var stCalc = AddState(sm, $"CostCalc_{sp.op}", stepClip);
                var dc = NewDriver(stCalc);
                // Exact IEEE-754 power-of-2 convertRange [0..128] -> [baseU .. baseU + 128 * strideU]
                dc.parameters.Add(new VRC_AvatarParameterDriver.Parameter
                {
                    type = VRC_AvatarParameterDriver.ChangeType.Copy,
                    source = sp.lvParam,
                    name = "CostWork",
                    convertRange = true,
                    sourceMin = 0f,
                    sourceMax = 128f,
                    destMin = sp.baseU,
                    destMax = sp.baseU + 128f * sp.strideU
                });
                EditorUtility.SetDirty(dc);

                var tEnter = AddCondTransition(hub, stStart);
                tEnter.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                tEnter.AddCondition(AnimatorConditionMode.Equals, sp.paramVal, sp.isBuyParam ? "UI_Buy" : "UI_Action");
                tEnter.AddCondition(AnimatorConditionMode.Less, sp.maxLv, sp.lvParam);
                if (sp.isAscend) tEnter.AddCondition(AnimatorConditionMode.Greater, 3f, "Fx_Prestige");

                if (sp.isResearch)
                {
                    var stRG = AddState(sm, $"ResGateInit_{sp.op}", stepClip);
                    var drg = NewDriver(stRG); DrvCopy(drg, "MaxRes", "TmpA"); DrvCopy(drg, sp.lvParam, "TmpB"); EditorUtility.SetDirty(drg);
                    AddExitTransition(stStart, stRG, 0f);
                    AddExitTransition(stRG, stResGateLoop, 0f);
                    AddCondTransition(stResCostDispatch, stCalc).AddCondition(AnimatorConditionMode.Equals, sp.op, "Op");
                }
                else
                {
                    AddExitTransition(stStart, stCalc, 0f);
                }
                AddExitTransition(stCalc, stNormCost, 0f);

                // Commit state
                var stCom = AddState(sm, $"Commit_{sp.op}", stepClip);
                var dCom = NewDriver(stCom);
                AddCondTransition(stCommitHub, stCom).AddCondition(AnimatorConditionMode.Equals, sp.op, "Op");

                if (sp.isPrestige)
                {
                    // Award base +2 Shards + Area bonus before resetting Fx_Area, then reset Run & restore PermProd
                    DrvAdd(dCom, "Shards", 2f);
                    DrvAdd(dCom, "PermProdR", sp.prodGain);
                    DrvAdd(dCom, "Fx_Prestige", 1f);
                    DrvAdd(dCom, "Fx_Theme", 1f);
                    DrvSet(dCom, "PM_PrestigePulse", 1f);
                    EditorUtility.SetDirty(dCom);

                    var stPArea = AddState(sm, "Pre_AreaBonus", stepClip);
                    var stPReset = AddState(sm, "Pre_ResetRun", stepClip);
                    var stPThemeWrap = AddState(sm, "Pre_ThemeWrap", stepClip);

                    // Area bonus (+0 / +1 / +2 / +3) into Shards cleanly
                    var stPA4 = AddState(sm, "Pre_Area4", stepClip); var d4 = NewDriver(stPA4); DrvAdd(d4, "Shards", 1f); EditorUtility.SetDirty(d4);
                    var stPA8 = AddState(sm, "Pre_Area8", stepClip); var d8 = NewDriver(stPA8); DrvAdd(d8, "Shards", 2f); EditorUtility.SetDirty(d8);
                    var stPA12 = AddState(sm, "Pre_Area12", stepClip); var d12 = NewDriver(stPA12); DrvAdd(d12, "Shards", 3f); EditorUtility.SetDirty(d12);
                    AddExitTransition(stCom, stPArea, 0f);
                    AddCondTransition(stPArea, stPReset).AddCondition(AnimatorConditionMode.Less, 4f, "Fx_Area");
                    var tpa1 = AddCondTransition(stPArea, stPA4); tpa1.AddCondition(AnimatorConditionMode.Greater, 3f, "Fx_Area"); tpa1.AddCondition(AnimatorConditionMode.Less, 8f, "Fx_Area");
                    var tpa2 = AddCondTransition(stPArea, stPA8); tpa2.AddCondition(AnimatorConditionMode.Greater, 7f, "Fx_Area"); tpa2.AddCondition(AnimatorConditionMode.Less, 12f, "Fx_Area");
                    AddCondTransition(stPArea, stPA12).AddCondition(AnimatorConditionMode.Greater, 11f, "Fx_Area");
                    AddExitTransition(stPA4, stPReset, 0f); AddExitTransition(stPA8, stPReset, 0f); AddExitTransition(stPA12, stPReset, 0f);

                    var dPR = NewDriver(stPReset);
                    for (int i = 0; i < 4; i++) DrvSet(dPR, cs[i], 0f);
                    DrvSet(dPR, "MScale", 0f);
                    foreach (string lp in new[] { "LvA", "LvB", "LvConv", "LvGen", "LvDrone", "LvStore", "LvLab", "ResMine", "ResSmelt", "ResLogi", "ResPower" })
                        DrvSet(dPR, lp, 0f);
                    DrvSet(dPR, "P0", 1f); DrvSet(dPR, "P1", 0f);
                    DrvSet(dPR, "Fx_LvTotal", 0f); DrvSet(dPR, "Fx_Tier", 0f); DrvSet(dPR, "Fx_Area", 0f); DrvSet(dPR, "OreTier", 0f);
                    DrvSet(dPR, "PowerLoad", 0f); DrvSet(dPR, "PowerCap", 4f); DrvSet(dPR, "MaxRes", 2f); DrvSet(dPR, "PowerDirty", 1f);
                    DrvAdd(dPR, "Samples", 20f);
                    EditorUtility.SetDirty(dPR);

                    var stPRestore = AddState(sm, "Pre_RestoreProd", stepClip);
                    var dResP = NewDriver(stPRestore);
                    DrvCopy(dResP, "PermProdS", "ProdS");
                    DrvCopy(dResP, "PermProdR", "ProdR");
                    EditorUtility.SetDirty(dResP);

                    AddCondTransition(stPReset, stPThemeWrap).AddCondition(AnimatorConditionMode.Greater, 10f, "Fx_Theme");
                    AddCondTransition(stPReset, stPRestore).AddCondition(AnimatorConditionMode.Less, 11f, "Fx_Theme");
                    var dTW = NewDriver(stPThemeWrap); DrvSet(dTW, "Fx_Theme", 0f); EditorUtility.SetDirty(dTW);
                    AddExitTransition(stPThemeWrap, stPRestore, 0f);
                    AddExitTransition(stPRestore, stNormPerm, 0f);
                }
                else if (sp.isAscend)
                {
                    // Layer 3 Singularity Ascension
                    DrvAdd(dCom, "StarCores", 2f);
                    DrvAdd(dCom, "AscProdR", sp.prodGain);
                    DrvAdd(dCom, "Ascension", 1f);
                    DrvSet(dCom, "PM_PrestigePulse", 1f);
                    EditorUtility.SetDirty(dCom);

                    var stAPre = AddState(sm, "Asc_PreBonus", stepClip);
                    var stAP4 = AddState(sm, "Asc_Pre4", stepClip); var da4 = NewDriver(stAP4); DrvAdd(da4, "StarCores", 1f); EditorUtility.SetDirty(da4);
                    var stAP8 = AddState(sm, "Asc_Pre8", stepClip); var da8 = NewDriver(stAP8); DrvAdd(da8, "StarCores", 2f); EditorUtility.SetDirty(da8);
                    var stAP12 = AddState(sm, "Asc_Pre12", stepClip); var da12 = NewDriver(stAP12); DrvAdd(da12, "StarCores", 3f); EditorUtility.SetDirty(da12);
                    var stAReset = AddState(sm, "Asc_ResetAll", stepClip);

                    AddExitTransition(stCom, stAPre, 0f);
                    AddCondTransition(stAPre, stAReset).AddCondition(AnimatorConditionMode.Less, 4f, "Fx_Prestige");
                    var tap1 = AddCondTransition(stAPre, stAP4); tap1.AddCondition(AnimatorConditionMode.Greater, 3f, "Fx_Prestige"); tap1.AddCondition(AnimatorConditionMode.Less, 8f, "Fx_Prestige");
                    var tap2 = AddCondTransition(stAPre, stAP8); tap2.AddCondition(AnimatorConditionMode.Greater, 7f, "Fx_Prestige"); tap2.AddCondition(AnimatorConditionMode.Less, 12f, "Fx_Prestige");
                    AddCondTransition(stAPre, stAP12).AddCondition(AnimatorConditionMode.Greater, 11f, "Fx_Prestige");
                    AddExitTransition(stAP4, stAReset, 0f); AddExitTransition(stAP8, stAReset, 0f); AddExitTransition(stAP12, stAReset, 0f);

                    var dAR = NewDriver(stAReset);
                    for (int i = 0; i < 4; i++) DrvSet(dAR, cs[i], 0f);
                    DrvSet(dAR, "MScale", 0f);
                    foreach (string lp in new[] { "LvA", "LvB", "LvConv", "LvGen", "LvDrone", "LvStore", "LvLab", "ResMine", "ResSmelt", "ResLogi", "ResPower", "Fx_Prestige", "Shards", "ShProd", "ShSell", "ShReson", "ShMastery" })
                        DrvSet(dAR, lp, 0f);
                    DrvSet(dAR, "P0", 1f); DrvSet(dAR, "P1", 0f);
                    DrvSet(dAR, "Fx_LvTotal", 0f); DrvSet(dAR, "Fx_Tier", 0f); DrvSet(dAR, "Fx_Area", 0f); DrvSet(dAR, "OreTier", 0f);
                    DrvSet(dAR, "PowerLoad", 0f); DrvSet(dAR, "PowerCap", 4f); DrvSet(dAR, "MaxRes", 2f); DrvSet(dAR, "PowerDirty", 1f);
                    EditorUtility.SetDirty(dAR);

                    var stANormAsc = AddState(sm, "Asc_Norm", stepClip);
                    var dNA1 = NewDriver(stANormAsc); DrvCopy(dNA1, "AscProdS", "PermProdS"); DrvCopy(dNA1, "AscProdR", "PermProdR"); DrvCopy(dNA1, "AscProdS", "ProdS"); DrvCopy(dNA1, "AscProdR", "ProdR"); EditorUtility.SetDirty(dNA1);
                    AddExitTransition(stAReset, stNormAsc, 0f);
                    AddCondTransition(stNormAsc, stANormAsc).AddCondition(AnimatorConditionMode.Less, 20f, "AscProdR");
                    AddExitTransition(stANormAsc, stNormPerm, 0f);
                }
                else
                {
                    for (int i = 0; i < 4; i++) DrvCopy(dCom, "T" + i, cs[i]);
                    DrvAdd(dCom, sp.lvParam, 1f);
                    if (sp.prodGain > 0) DrvAdd(dCom, "ProdR", sp.prodGain);
                    if (sp.loadDelta > 0) { DrvAdd(dCom, "PowerLoad", sp.loadDelta); DrvSet(dCom, "PowerDirty", 1f); }
                    if (sp.capDelta > 0) { DrvAdd(dCom, "PowerCap", sp.capDelta); DrvSet(dCom, "PowerDirty", 1f); }
                    if (sp.isBuyParam)
                    {
                        DrvAdd(dCom, "Fx_LvTotal", 1f);
                        if (sp.op == 1) DrvAdd(dCom, "P0", 2f);
                        if (sp.op == 2) DrvAdd(dCom, "P1", 1f);
                        if (sp.op == 8) DrvAdd(dCom, "MaxRes", 2f);
                    }
                    if (sp.isArea) DrvCopy(dCom, "Fx_Area", "OreTier");
                    DrvSet(dCom, "PM_BuyPulse", 1f);
                    EditorUtility.SetDirty(dCom);
                    AddExitTransition(stCom, stNormProd, 0f);
                }
            }

            // Clear unaffordable / maxed UI_Buy safely
            var stClearBuy = AddState(sm, "ClearStaleBuy", stepClip);
            var dCB = NewDriver(stClearBuy); DrvSet(dCB, "UI_Buy", 0f); EditorUtility.SetDirty(dCB);
            AddExitTransition(stClearBuy, hub, 0f);
            foreach (var sp in buySpecs)
            {
                if (!sp.isBuyParam) continue;
                var tc = AddCondTransition(hub, stClearBuy);
                tc.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                tc.AddCondition(AnimatorConditionMode.Equals, sp.paramVal, "UI_Buy");
                tc.AddCondition(AnimatorConditionMode.Greater, sp.maxLv - 1, sp.lvParam);
            }

            // BuyRelease -> SyncDisplay
            var tBuyRelDone = AddCondTransition(stBuyRelease, stSync);
            tBuyRelDone.AddCondition(AnimatorConditionMode.Equals, 0f, "UI_Buy");
            tBuyRelDone.AddCondition(AnimatorConditionMode.Equals, 0f, "UI_Action");

            // ---- H. Scaling Shard Upgrades (UI_Action 5,6,7,12, cost 2 + 3*lv) & StarCore Upgrades (14,15,16, cost 2 + 2*lv) ----
            var (stShLoop, stShDone) = EmitSyncSubLoop("ShCmp");
            AddCondTransition(stShDone, hub).AddCondition(AnimatorConditionMode.Greater, 0f, "TmpB");

            var shardOps = new (int aid, string prop, int gain)[]
            {
                (5, "ShProd", 2), (6, "ShSell", 1), (7, "ShReson", 0), (12, "ShMastery", 1)
            };
            foreach (var sh in shardOps)
            {
                var stShInit = AddState(sm, $"ShInit_{sh.aid}", stepClip);
                var dsi = NewDriver(stShInit);
                dsi.parameters.Add(new VRC_AvatarParameterDriver.Parameter
                {
                    type = VRC_AvatarParameterDriver.ChangeType.Copy,
                    source = sh.prop, name = "CostWork",
                    convertRange = true, sourceMin = 0f, sourceMax = 32f, destMin = 2f, destMax = 98f
                });
                DrvSet(dsi, "Op", sh.aid); DrvSet(dsi, "UI_Action", 0f); EditorUtility.SetDirty(dsi);

                var stShGo = AddState(sm, $"ShGo_{sh.aid}", stepClip);
                var dsg = NewDriver(stShGo); DrvCopy(dsg, "Shards", "TmpA"); DrvCopy(dsg, "CostWork", "TmpB"); EditorUtility.SetDirty(dsg);
                AddExitTransition(stShInit, stShGo, 0f);
                AddExitTransition(stShGo, stShLoop, 0f);

                var stShCom = AddState(sm, $"ShCommit_{sh.aid}", stepClip);
                var dsc = NewDriver(stShCom);
                DrvCopy(dsc, "TmpA", "Shards");
                DrvAdd(dsc, sh.prop, 1f);
                if (sh.gain > 0) { DrvAdd(dsc, "PermProdR", sh.gain); DrvAdd(dsc, "ProdR", sh.gain); }
                DrvSet(dsc, "PM_BuyPulse", 1f);
                EditorUtility.SetDirty(dsc);

                var ts = AddCondTransition(hub, stShInit);
                ts.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                ts.AddCondition(AnimatorConditionMode.Equals, sh.aid, "UI_Action");
                ts.AddCondition(AnimatorConditionMode.Less, 30f, sh.prop);

                var tsc = AddCondTransition(stShDone, stShCom);
                tsc.AddCondition(AnimatorConditionMode.Equals, 0f, "TmpB");
                tsc.AddCondition(AnimatorConditionMode.Equals, sh.aid, "Op");
                AddExitTransition(stShCom, stNormPerm, 0f);
            }

            var (stScLoop, stScDone) = EmitSyncSubLoop("ScCmp");
            AddCondTransition(stScDone, hub).AddCondition(AnimatorConditionMode.Greater, 0f, "TmpB");

            var starOps = new (int aid, string prop, int gain)[]
            {
                (14, "StarInf", 3), (15, "StarTime", 2), (16, "StarVoid", 2)
            };
            foreach (var sc in starOps)
            {
                var stScInit = AddState(sm, $"ScInit_{sc.aid}", stepClip);
                var dci = NewDriver(stScInit);
                dci.parameters.Add(new VRC_AvatarParameterDriver.Parameter
                {
                    type = VRC_AvatarParameterDriver.ChangeType.Copy,
                    source = sc.prop, name = "CostWork",
                    convertRange = true, sourceMin = 0f, sourceMax = 32f, destMin = 2f, destMax = 66f
                });
                DrvSet(dci, "Op", sc.aid); DrvSet(dci, "UI_Action", 0f); EditorUtility.SetDirty(dci);

                var stScGo = AddState(sm, $"ScGo_{sc.aid}", stepClip);
                var dcg = NewDriver(stScGo); DrvCopy(dcg, "StarCores", "TmpA"); DrvCopy(dcg, "CostWork", "TmpB"); EditorUtility.SetDirty(dcg);
                AddExitTransition(stScInit, stScGo, 0f);
                AddExitTransition(stScGo, stScLoop, 0f);

                var stScCom = AddState(sm, $"ScCommit_{sc.aid}", stepClip);
                var dcc = NewDriver(stScCom);
                DrvCopy(dcc, "TmpA", "StarCores");
                DrvAdd(dcc, sc.prop, 1f);
                DrvAdd(dcc, "AscProdR", sc.gain);
                DrvAdd(dcc, "PermProdR", sc.gain);
                DrvAdd(dcc, "ProdR", sc.gain);
                DrvSet(dcc, "PM_BuyPulse", 1f);
                EditorUtility.SetDirty(dcc);

                var ts = AddCondTransition(hub, stScInit);
                ts.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                ts.AddCondition(AnimatorConditionMode.Equals, sc.aid, "UI_Action");
                ts.AddCondition(AnimatorConditionMode.Less, 25f, sc.prop);

                var tsc = AddCondTransition(stScDone, stScCom);
                tsc.AddCondition(AnimatorConditionMode.Equals, 0f, "TmpB");
                tsc.AddCondition(AnimatorConditionMode.Equals, sc.aid, "Op");
                AddExitTransition(stScCom, stNormAsc, 0f);
            }

            // ---- I. Unified Effective Production + AddWindow (1s Tick, Manual Mine, Gated 99% Contract) ----
            var stModPow = AddState(sm, "ModPow", stepClip);
            var stModFri = AddState(sm, "ModFri", stepClip);
            var stModVein = AddState(sm, "ModVein", stepClip);
            var stNormEff = AddState(sm, "NormEff_Loop", stepClip);
            var stEffBranch = AddState(sm, "EffOpBranch", stepClip);

            // Power modifiers
            var stMP2 = AddState(sm, "ModPow_Br", stepClip); var dmp2 = NewDriver(stMP2); DrvAdd(dmp2, "EffR", -4f); EditorUtility.SetDirty(dmp2);
            var stMP1 = AddState(sm, "ModPow_Ov", stepClip); var dmp1 = NewDriver(stMP1); DrvAdd(dmp1, "EffR", 2f); EditorUtility.SetDirty(dmp1);
            AddCondTransition(stModPow, stMP2).AddCondition(AnimatorConditionMode.Equals, 2f, "PowerState");
            AddCondTransition(stModPow, stMP1).AddCondition(AnimatorConditionMode.Equals, 1f, "PowerState");
            AddCondTransition(stModPow, stModFri).AddCondition(AnimatorConditionMode.Equals, 0f, "PowerState");
            AddExitTransition(stMP2, stModFri, 0f); AddExitTransition(stMP1, stModFri, 0f);

            var stMFrOn = AddState(sm, "ModFri_On", stepClip); var dmfr = NewDriver(stMFrOn); DrvAdd(dmfr, "EffR", 3f); EditorUtility.SetDirty(dmfr);
            AddCondTransition(stModFri, stMFrOn).AddCondition(AnimatorConditionMode.If, 0f, "FriendBoostActive");
            AddCondTransition(stModFri, stModVein).AddCondition(AnimatorConditionMode.IfNot, 0f, "FriendBoostActive");
            AddExitTransition(stMFrOn, stModVein, 0f);

            // Vein Event modifiers
            var stMV1 = AddState(sm, "ModVein_1", stepClip); var dmv1 = NewDriver(stMV1); DrvAdd(dmv1, "EffR", 3f); EditorUtility.SetDirty(dmv1);
            var stMV2 = AddState(sm, "ModVein_2", stepClip); var dmv2 = NewDriver(stMV2); DrvAdd(dmv2, "EffR", 6f); EditorUtility.SetDirty(dmv2);
            var stMV3Ov = AddState(sm, "ModVein_3Ov", stepClip); var dmv3o = NewDriver(stMV3Ov); DrvAdd(dmv3o, "EffR", 4f); EditorUtility.SetDirty(dmv3o);
            var stMV3N = AddState(sm, "ModVein_3Nm", stepClip); var dmv3n = NewDriver(stMV3N); DrvAdd(dmv3n, "EffR", -2f); EditorUtility.SetDirty(dmv3n);
            AddCondTransition(stModVein, stNormEff).AddCondition(AnimatorConditionMode.Equals, 0f, "VeinEvent");
            AddCondTransition(stModVein, stMV1).AddCondition(AnimatorConditionMode.Equals, 1f, "VeinEvent");
            AddCondTransition(stModVein, stMV2).AddCondition(AnimatorConditionMode.Equals, 2f, "VeinEvent");
            var tmv3o = AddCondTransition(stModVein, stMV3Ov); tmv3o.AddCondition(AnimatorConditionMode.Equals, 3f, "VeinEvent"); tmv3o.AddCondition(AnimatorConditionMode.Equals, 1f, "PowerState");
            var tmv3n = AddCondTransition(stModVein, stMV3N); tmv3n.AddCondition(AnimatorConditionMode.Equals, 3f, "VeinEvent"); tmv3n.AddCondition(AnimatorConditionMode.NotEqual, 1f, "PowerState");
            foreach (var vms in new[] { stMV1, stMV2, stMV3Ov, stMV3N }) AddExitTransition(vms, stNormEff, 0f);

            // NormEff_Loop
            var stNEUp = AddState(sm, "NormEff_Up", stepClip); var dneu = NewDriver(stNEUp); DrvAdd(dneu, "EffR", -20f); DrvAdd(dneu, "EffS", 1f); EditorUtility.SetDirty(dneu);
            var stNEDn = AddState(sm, "NormEff_Dn", stepClip); var dned = NewDriver(stNEDn); DrvAdd(dned, "EffR", 20f); DrvAdd(dned, "EffS", -1f); EditorUtility.SetDirty(dned);
            var stNEFlr = AddState(sm, "NormEff_Floor", stepClip); var dnef = NewDriver(stNEFlr); DrvSet(dnef, "EffR", 0f); EditorUtility.SetDirty(dnef);
            var stNECap = AddState(sm, "NormEff_Cap", stepClip); var dnec = NewDriver(stNECap); DrvSet(dnec, "EffS", 49f); DrvSet(dnec, "EffR", 19f); EditorUtility.SetDirty(dnec);

            AddCondTransition(stNormEff, stNEUp).AddCondition(AnimatorConditionMode.Greater, 19f, "EffR");
            var tned = AddCondTransition(stNormEff, stNEDn); tned.AddCondition(AnimatorConditionMode.Less, 0f, "EffR"); tned.AddCondition(AnimatorConditionMode.Greater, 0f, "EffS");
            var tnef = AddCondTransition(stNormEff, stNEFlr); tnef.AddCondition(AnimatorConditionMode.Less, 0f, "EffR"); tnef.AddCondition(AnimatorConditionMode.Less, 1f, "EffS");
            var tnec = AddCondTransition(stNormEff, stNECap); tnec.AddCondition(AnimatorConditionMode.Greater, -1f, "EffR"); tnec.AddCondition(AnimatorConditionMode.Less, 20f, "EffR"); tnec.AddCondition(AnimatorConditionMode.Greater, 49f, "EffS");
            var tnedone = AddCondTransition(stNormEff, stEffBranch); tnedone.AddCondition(AnimatorConditionMode.Greater, -1f, "EffR"); tnedone.AddCondition(AnimatorConditionMode.Less, 20f, "EffR"); tnedone.AddCondition(AnimatorConditionMode.Less, 50f, "EffS");
            foreach (var nes in new[] { stNEUp, stNEDn, stNEFlr, stNECap }) AddExitTransition(nes, stNormEff, 0f);

            // Second NormEff2 loop (after Click +2 or Contract +10/+12 boost, goes straight to AddM)
            var stNormEff2 = AddState(sm, "NormEff2_Loop", stepClip);
            var stNE2Up = AddState(sm, "NormEff2_Up", stepClip); var dne2u = NewDriver(stNE2Up); DrvAdd(dne2u, "EffR", -20f); DrvAdd(dne2u, "EffS", 1f); EditorUtility.SetDirty(dne2u);
            var stNE2Cap = AddState(sm, "NormEff2_Cap", stepClip); var dne2c = NewDriver(stNE2Cap); DrvSet(dne2c, "EffS", 49f); DrvSet(dne2c, "EffR", 19f); EditorUtility.SetDirty(dne2c);
            AddCondTransition(stNormEff2, stNE2Up).AddCondition(AnimatorConditionMode.Greater, 19f, "EffR");
            var tne2c = AddCondTransition(stNormEff2, stNE2Cap); tne2c.AddCondition(AnimatorConditionMode.Less, 20f, "EffR"); tne2c.AddCondition(AnimatorConditionMode.Greater, 49f, "EffS");
            AddExitTransition(stNE2Up, stNormEff2, 0f); AddExitTransition(stNE2Cap, stNormEff2, 0f);

            var (stAddMInit, stAddMDone) = EmitSyncSub("AddM", "EffS", "MScale");
            var (stAddLInit, stAddLDone) = EmitSyncSub("AddL", "EffS", "LScale");

            var tne2done = AddCondTransition(stNormEff2, stAddMInit); tne2done.AddCondition(AnimatorConditionMode.Less, 20f, "EffR"); tne2done.AddCondition(AnimatorConditionMode.Less, 50f, "EffS");

            // Op == 0 (Tick): Update live /sec HUD (IncDispMant, IncDispExp)
            var stSetIncDisp = AddState(sm, "SetIncDispExp", stepClip);
            var dSID = NewDriver(stSetIncDisp);
            dSID.parameters.Add(new VRC_AvatarParameterDriver.Parameter
            {
                type = VRC_AvatarParameterDriver.ChangeType.Copy,
                source = "EffS", name = "IncDispExp",
                convertRange = true, sourceMin = 0f, sourceMax = 64f, destMin = 0f, destMax = 128f
            });
            EditorUtility.SetDirty(dSID);
            AddCondTransition(stEffBranch, stSetIncDisp).AddCondition(AnimatorConditionMode.Equals, 0f, "Op");
            foreach (var dg in distinctGroups)
            {
                var stM = AddState(sm, $"SetIncMant_{dg.val}", stepClip);
                var dm = NewDriver(stM); DrvSet(dm, "IncDispMant", dg.val); EditorUtility.SetDirty(dm);
                var tr = AddCondTransition(stSetIncDisp, stM);
                AddRRangeCond(tr, "EffR", dg.rMin, dg.rMax);
                AddExitTransition(stM, stAddMInit, 0f);
            }

            // Op == 90 (Manual Mine): min $5 (EffR=7 if EffS==0 & EffR<5), else +2
            var stClickAdd = AddState(sm, "ClickAddProd", stepClip);
            var dCA90 = NewDriver(stClickAdd); DrvAdd(dCA90, "EffR", 2f); EditorUtility.SetDirty(dCA90);
            var stClickFloor = AddState(sm, "ClickMin5", stepClip);
            var dCF = NewDriver(stClickFloor); DrvSet(dCF, "EffR", 7f); EditorUtility.SetDirty(dCF);
            var tc90a = AddCondTransition(stEffBranch, stClickFloor); tc90a.AddCondition(AnimatorConditionMode.Equals, 90f, "Op"); tc90a.AddCondition(AnimatorConditionMode.Equals, 0f, "EffS"); tc90a.AddCondition(AnimatorConditionMode.Less, 5f, "EffR");
            var tc90b = AddCondTransition(stEffBranch, stClickAdd); tc90b.AddCondition(AnimatorConditionMode.Equals, 90f, "Op"); tc90b.AddCondition(AnimatorConditionMode.Greater, 0f, "EffS");
            var tc90c = AddCondTransition(stEffBranch, stClickAdd); tc90c.AddCondition(AnimatorConditionMode.Equals, 90f, "Op"); tc90c.AddCondition(AnimatorConditionMode.Equals, 0f, "EffS"); tc90c.AddCondition(AnimatorConditionMode.Greater, 4f, "EffR");
            AddExitTransition(stClickFloor, stNormEff2, 0f); AddExitTransition(stClickAdd, stNormEff2, 0f);

            // Op == 91 (Contract Claim): +10 (+2 Silo >= 2)
            var stContBase = AddState(sm, "ContAdd10", stepClip); var dcb = NewDriver(stContBase); DrvAdd(dcb, "EffR", 10f); EditorUtility.SetDirty(dcb);
            var stContSilo = AddState(sm, "ContAdd12", stepClip); var dcs = NewDriver(stContSilo); DrvAdd(dcs, "EffR", 12f); EditorUtility.SetDirty(dcs);
            var tc91a = AddCondTransition(stEffBranch, stContSilo); tc91a.AddCondition(AnimatorConditionMode.Equals, 91f, "Op"); tc91a.AddCondition(AnimatorConditionMode.Greater, 1f, "LvStore");
            var tc91b = AddCondTransition(stEffBranch, stContBase); tc91b.AddCondition(AnimatorConditionMode.Equals, 91f, "Op"); tc91b.AddCondition(AnimatorConditionMode.Less, 2f, "LvStore");
            AddExitTransition(stContSilo, stNormEff2, 0f); AddExitTransition(stContBase, stNormEff2, 0f);

            // AddM_Done: EffS < MScale -> AddL_Init; 0..3 -> Add C0..C3; >= 4 -> WindowJump
            AddCondTransition(stAddMDone, stAddLInit).AddCondition(AnimatorConditionMode.Greater, 0f, "TmpB");

            var stJumpM = AddState(sm, "MoneyWinJump", stepClip);
            var dJM = NewDriver(stJumpM); DrvCopy(dJM, "EffS", "MScale"); DrvAdd(dJM, "MScale", -3f); DrvSet(dJM, "C0", 0f); DrvSet(dJM, "C1", 0f); DrvSet(dJM, "C2", 0f); DrvSet(dJM, "C3", 0f); EditorUtility.SetDirty(dJM);
            var tjm = AddCondTransition(stAddMDone, stJumpM); tjm.AddCondition(AnimatorConditionMode.Equals, 0f, "TmpB"); tjm.AddCondition(AnimatorConditionMode.Greater, 3f, "TmpA");

            for (int k = 0; k < 4; k++)
            {
                foreach (var dg in distinctGroups)
                {
                    var stAC = AddState(sm, $"AddC{k}_{dg.val}", stepClip);
                    var dac = NewDriver(stAC); DrvAdd(dac, cs[k], dg.val); EditorUtility.SetDirty(dac);
                    var ta = AddCondTransition(stAddMDone, stAC);
                    ta.AddCondition(AnimatorConditionMode.Equals, 0f, "TmpB");
                    ta.AddCondition(AnimatorConditionMode.Equals, k, "TmpA");
                    AddRRangeCond(ta, "EffR", dg.rMin, dg.rMax);
                    if (k == 3)
                    {
                        var tj = AddCondTransition(stJumpM, stAC);
                        AddRRangeCond(tj, "EffR", dg.rMin, dg.rMax);
                    }
                    AddExitTransition(stAC, stAddLInit, 0f);
                }
            }

            // AddL_Done: L0..L3 & LScale mirror
            AddCondTransition(stAddLDone, stSync).AddCondition(AnimatorConditionMode.Greater, 0f, "TmpB");

            var stJumpL = AddState(sm, "LifeWinJump", stepClip);
            var dJL = NewDriver(stJumpL); DrvCopy(dJL, "EffS", "LScale"); DrvAdd(dJL, "LScale", -3f); DrvSet(dJL, "L0", 0f); DrvSet(dJL, "L1", 0f); DrvSet(dJL, "L2", 0f); DrvSet(dJL, "L3", 0f); EditorUtility.SetDirty(dJL);
            var tjl = AddCondTransition(stAddLDone, stJumpL); tjl.AddCondition(AnimatorConditionMode.Equals, 0f, "TmpB"); tjl.AddCondition(AnimatorConditionMode.Greater, 3f, "TmpA");

            for (int k = 0; k < 4; k++)
            {
                foreach (var dg in distinctGroups)
                {
                    var stAL = AddState(sm, $"AddL{k}_{dg.val}", stepClip);
                    var dal = NewDriver(stAL); DrvAdd(dal, ls[k], dg.val); EditorUtility.SetDirty(dal);
                    var ta = AddCondTransition(stAddLDone, stAL);
                    ta.AddCondition(AnimatorConditionMode.Equals, 0f, "TmpB");
                    ta.AddCondition(AnimatorConditionMode.Equals, k, "TmpA");
                    AddRRangeCond(ta, "EffR", dg.rMin, dg.rMax);
                    if (k == 3)
                    {
                        var tj = AddCondTransition(stJumpL, stAL);
                        AddRRangeCond(tj, "EffR", dg.rMin, dg.rMax);
                    }
                    AddExitTransition(stAL, stSync, 0f);
                }
            }

            // Entry states from Hub into ModPow
            var stTickInit = AddState(sm, "TickInit", stepClip);
            var dTI = NewDriver(stTickInit); DrvSet(dTI, "Op", 0f); DrvSet(dTI, "TickReq", 0f); DrvAdd(dTI, "EventTicks", 1f); DrvCopy(dTI, "ProdS", "EffS"); DrvCopy(dTI, "ProdR", "EffR"); EditorUtility.SetDirty(dTI);
            var ttTick = AddCondTransition(hub, stTickInit); ttTick.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal"); ttTick.AddCondition(AnimatorConditionMode.If, 0f, "TickReq");

            var stTConv1 = AddState(sm, "Tick_Conv1", stepClip); var dtc1 = NewDriver(stTConv1); DrvAdd(dtc1, "ContractProg", 1f); EditorUtility.SetDirty(dtc1);
            var stTConv2 = AddState(sm, "Tick_Conv2", stepClip); var dtc2 = NewDriver(stTConv2); DrvAdd(dtc2, "ContractProg", 2f); EditorUtility.SetDirty(dtc2);
            var stTConv3 = AddState(sm, "Tick_Conv3", stepClip); var dtc3 = NewDriver(stTConv3); DrvAdd(dtc3, "ContractProg", 3f); EditorUtility.SetDirty(dtc3);
            var stSampleDispatch = AddState(sm, "Tick_SampleDispatch", stepClip);
            AddCondTransition(stTickInit, stTConv1).AddCondition(AnimatorConditionMode.Less, 3f, "LvConv");
            var ttc2 = AddCondTransition(stTickInit, stTConv2); ttc2.AddCondition(AnimatorConditionMode.Greater, 2f, "LvConv"); ttc2.AddCondition(AnimatorConditionMode.Less, 8f, "LvConv");
            AddCondTransition(stTickInit, stTConv3).AddCondition(AnimatorConditionMode.Greater, 7f, "LvConv");
            AddExitTransition(stTConv1, stSampleDispatch, 0f); AddExitTransition(stTConv2, stSampleDispatch, 0f); AddExitTransition(stTConv3, stSampleDispatch, 0f);

            var stTF1 = AddState(sm, "Tick_Sample1", stepClip); var dtf1 = NewDriver(stTF1); DrvAdd(dtf1, "Samples", 1f); EditorUtility.SetDirty(dtf1);
            var stTF2 = AddState(sm, "Tick_Sample2", stepClip); var dtf2 = NewDriver(stTF2); DrvAdd(dtf2, "Samples", 2f); EditorUtility.SetDirty(dtf2);
            var stTF3 = AddState(sm, "Tick_Sample3", stepClip); var dtf3 = NewDriver(stTF3); DrvAdd(dtf3, "Samples", 3f); EditorUtility.SetDirty(dtf3);
            AddCondTransition(stSampleDispatch, stTF1).AddCondition(AnimatorConditionMode.Less, 2f, "LvDrone");
            var ttf2 = AddCondTransition(stSampleDispatch, stTF2); ttf2.AddCondition(AnimatorConditionMode.Greater, 1f, "LvDrone"); ttf2.AddCondition(AnimatorConditionMode.Less, 6f, "LvDrone");
            AddCondTransition(stSampleDispatch, stTF3).AddCondition(AnimatorConditionMode.Greater, 5f, "LvDrone");
            AddExitTransition(stTF1, stModPow, 0f); AddExitTransition(stTF2, stModPow, 0f); AddExitTransition(stTF3, stModPow, 0f);

            // Manual Mine (UI_Sell == 1)
            var stSellInit = AddState(sm, "SellInit", stepClip);
            var dSI = NewDriver(stSellInit); DrvSet(dSI, "Op", 90f); DrvSet(dSI, "UI_Sell", 0f); DrvAdd(dSI, "Samples", 4f); DrvAdd(dSI, "ContractProg", 2f); DrvCopy(dSI, "ProdS", "EffS"); DrvCopy(dSI, "ProdR", "EffR"); DrvSet(dSI, "PM_CoinPulse", 1f); EditorUtility.SetDirty(dSI);
            var tSellIn = AddCondTransition(hub, stSellInit); tSellIn.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal"); tSellIn.AddCondition(AnimatorConditionMode.Equals, 1f, "UI_Sell");
            AddExitTransition(stSellInit, stModPow, 0f);

            // Contract Claim (UI_Action == 9 && ContractProg >= 99)
            var stClaimInit = AddState(sm, "ContractClaimInit", stepClip);
            var dCI = NewDriver(stClaimInit); DrvSet(dCI, "Op", 91f); DrvSet(dCI, "UI_Action", 0f); DrvSet(dCI, "ContractProg", 0f); DrvAdd(dCI, "ContractCount", 1f); DrvAdd(dCI, "ContractStreak", 1f); DrvCopy(dCI, "ProdS", "EffS"); DrvCopy(dCI, "ProdR", "EffR"); DrvSet(dCI, "PM_CoinPulse", 1f); EditorUtility.SetDirty(dCI);
            var stStreakGate = AddState(sm, "ContractStreakCheck", stepClip);
            var stStreakShard = AddState(sm, "ContractAwardShard", stepClip);
            var dSSh = NewDriver(stStreakShard); DrvSet(dSSh, "ContractStreak", 0f); DrvAdd(dSSh, "Shards", 1f); EditorUtility.SetDirty(dSSh);
            var tClaimIn = AddCondTransition(hub, stClaimInit); tClaimIn.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal"); tClaimIn.AddCondition(AnimatorConditionMode.Equals, 9f, "UI_Action"); tClaimIn.AddCondition(AnimatorConditionMode.Greater, 98f, "ContractProg");
            AddExitTransition(stClaimInit, stStreakGate, 0f);
            AddCondTransition(stStreakGate, stStreakShard).AddCondition(AnimatorConditionMode.Greater, 3f, "ContractStreak");
            AddCondTransition(stStreakGate, stModPow).AddCondition(AnimatorConditionMode.Less, 4f, "ContractStreak");
            AddExitTransition(stStreakShard, stModPow, 0f);

            // Resolve each report in the ALU so ticks and purchases cannot interrupt the debit.
            var survey = PocketMinerSurvey.Load();
            var report = AddState(sm, "SurveyReport", stepClip);
            var startReport = AddCondTransition(hub, report);
            startReport.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            startReport.AddCondition(AnimatorConditionMode.Equals, 17f, "UI_Action");
            var reportDriver = NewDriver(report);
            DrvSet(reportDriver, "UI_Action", 0f);
            EditorUtility.SetDirty(reportDriver);
            for (int area = 0; area < survey.chapters.Length; area++)
            {
                var jobs = survey.chapters[area].jobs;
                for (int i = 0; i < jobs.Length; i++)
                {
                    var job = jobs[i];
                    int index = area * 3 + i;
                    var award = AddState(sm, $"Survey_{index + 1:00}", stepClip);
                    var gate = AddCondTransition(report, award);
                    gate.AddCondition(AnimatorConditionMode.Equals, index, "SurveyDone");
                    gate.AddCondition(AnimatorConditionMode.Greater, area - 1, "Fx_Area");
                    gate.AddCondition(AnimatorConditionMode.Greater, job.cost - 1, "Samples");
                    gate.AddCondition(AnimatorConditionMode.Greater, job.level - 1, job.gear);
                    gate.AddCondition(AnimatorConditionMode.Less, 100 - job.reward, "Shards");
                    var driver = NewDriver(award);
                    DrvAdd(driver, "Samples", -job.cost);
                    DrvAdd(driver, "Shards", job.reward);
                    DrvSet(driver, "SurveyDone", index + 1);
                    DrvSet(driver, "PM_CoinPulse", 1f);
                    EditorUtility.SetDirty(driver);
                    AddExitTransition(award, stSync, 0f);
                }
            }
            // Evaluated last, so unmet requirements simply return without a debit.
            AddExitTransition(report, hub, 1f);

            // Repeatable laboratory recipes unlocked by survey milestones.
            foreach (var recipe in PocketMinerSurvey.Recipes)
            {
                var attempt = AddState(sm, $"Assay_{recipe.action}", stepClip);
                var start = AddCondTransition(hub, attempt);
                start.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                start.AddCondition(AnimatorConditionMode.Equals, recipe.action, "UI_Action");
                var clearAction = NewDriver(attempt);
                DrvSet(clearAction, "UI_Action", 0f);
                EditorUtility.SetDirty(clearAction);
                var produce = AddState(sm, $"AssayCommit_{recipe.action}", stepClip);
                var allowed = AddCondTransition(attempt, produce);
                allowed.AddCondition(AnimatorConditionMode.Greater, recipe.done - 1, "SurveyDone");
                allowed.AddCondition(AnimatorConditionMode.Greater, recipe.cost - 1, "Samples");
                allowed.AddCondition(AnimatorConditionMode.Less, 100 - recipe.amount, recipe.output);
                if (recipe.output == "StarCores")
                    allowed.AddCondition(AnimatorConditionMode.Greater, 0f, "Ascension");
                var exchange = NewDriver(produce);
                DrvAdd(exchange, "Samples", -recipe.cost);
                DrvAdd(exchange, recipe.output, recipe.amount);
                DrvSet(exchange, "PM_CoinPulse", 1f);
                EditorUtility.SetDirty(exchange);
                AddExitTransition(produce, stSync, 0f);
                AddExitTransition(attempt, hub, 1f);
            }

            var expedition = PocketMinerExpeditions.Load();
            for (int route = 0; route < 3; route++)
            {
                var attempt = AddState(sm, $"ExpeditionRequest_{route}", stepClip);
                var request = AddCondTransition(hub, attempt);
                request.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                request.AddCondition(AnimatorConditionMode.Equals, 24 + route, "UI_Action");
                var consume = NewDriver(attempt);
                DrvSet(consume, "UI_Action", 0f);
                EditorUtility.SetDirty(consume);
                for (int leg = 0; leg < expedition.legs.Length; leg++)
                {
                    var job = expedition.legs[leg].jobs[route];
                    for (int tier = 0; tier < 3; tier++)
                    {
                        var finish = AddState(sm, $"Expedition_{leg}_{route}_{tier}", stepClip);
                        var gate = AddCondTransition(attempt, finish);
                        gate.AddCondition(AnimatorConditionMode.Equals, 42f, "SurveyDone");
                        gate.AddCondition(AnimatorConditionMode.Equals, leg, "ExpLeg");
                        gate.AddCondition(AnimatorConditionMode.Greater, job.cost + tier * 10 - 1, "Samples");
                        gate.AddCondition(AnimatorConditionMode.Greater, job.level + tier * 2 - 1, job.gear);
                        if (tier > 0) gate.AddCondition(AnimatorConditionMode.Greater, tier == 1 ? 2 : 11, "ExpLaps");
                        if (tier < 2) gate.AddCondition(AnimatorConditionMode.Less, tier == 0 ? 3 : 12, "ExpLaps");
                        var reward = NewDriver(finish);
                        DrvAdd(reward, "Samples", -(job.cost + tier * 10));
                        DrvAdd(reward, "Shards", 1 + tier + route);
                        DrvAdd(reward, PocketMinerExpeditions.Counts[route], 1f);
                        DrvSet(reward, "Fx_Theme", 11 + route);
                        DrvSet(reward, "ExpLeg", (leg + 1) % 4);
                        if (leg == 3) DrvAdd(reward, "ExpLaps", 1f);
                        DrvSet(reward, "PM_CoinPulse", 1f);
                        EditorUtility.SetDirty(reward);
                        AddExitTransition(finish, stSync, 0f);
                    }
                }
                AddExitTransition(attempt, hub, 1f);
                var equip = AddState(sm, $"EquipStation_{route}", stepClip);
                var choose = AddCondTransition(hub, equip);
                choose.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                choose.AddCondition(AnimatorConditionMode.Equals, 27 + route, "UI_Action");
                choose.AddCondition(AnimatorConditionMode.Greater, 0f, PocketMinerExpeditions.Counts[route]);
                var select = NewDriver(equip);
                DrvSet(select, "Fx_Theme", 11 + route);
                DrvSet(select, "UI_Action", 0f);
                EditorUtility.SetDirty(select);
                AddExitTransition(equip, hub, 0f);
            }

            // Theme Cycle (UI_Action == 11)
            var stThemeCycle = AddState(sm, "CycleTheme", stepClip);
            var stThemeWrap = AddState(sm, "CycleThemeWrap", stepClip);
            var dTC = NewDriver(stThemeCycle); DrvAdd(dTC, "Fx_Theme", 1f); DrvSet(dTC, "UI_Action", 0f); EditorUtility.SetDirty(dTC);
            var dTW2 = NewDriver(stThemeWrap); DrvSet(dTW2, "Fx_Theme", 0f); EditorUtility.SetDirty(dTW2);
            var tTC = AddCondTransition(hub, stThemeCycle); tTC.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal"); tTC.AddCondition(AnimatorConditionMode.Equals, 11f, "UI_Action");
            AddCondTransition(stThemeCycle, stThemeWrap).AddCondition(AnimatorConditionMode.Greater, 10f, "Fx_Theme");
            AddCondTransition(stThemeCycle, stSync).AddCondition(AnimatorConditionMode.Less, 11f, "Fx_Theme");
            AddExitTransition(stThemeWrap, stSync, 0f);

            // Clear gated / stale UI_Action cleanly (100% mutually exclusive with valid action triggers!)
            var stClearAct = AddState(sm, "ClearStaleAction", stepClip);
            var dCA = NewDriver(stClearAct); DrvSet(dCA, "UI_Action", 0f); EditorUtility.SetDirty(dCA);
            AddExitTransition(stClearAct, hub, 0f);

            void AddStaleAct(int aid, Action<AnimatorStateTransition> extra)
            {
                var t = AddCondTransition(hub, stClearAct);
                t.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                t.AddCondition(AnimatorConditionMode.Equals, aid, "UI_Action");
                extra(t);
            }
            foreach (var sp in buySpecs)
                if (!sp.isBuyParam && !sp.isAscend) AddStaleAct(sp.paramVal, t => t.AddCondition(AnimatorConditionMode.Greater, sp.maxLv - 1, sp.lvParam));
            AddStaleAct(13, t => t.AddCondition(AnimatorConditionMode.Greater, 19f, "Ascension"));
            AddStaleAct(13, t => t.AddCondition(AnimatorConditionMode.Less, 4f, "Fx_Prestige"));
            foreach (var sh in shardOps) AddStaleAct(sh.aid, t => t.AddCondition(AnimatorConditionMode.Greater, 29f, sh.prop));
            foreach (var sc in starOps) AddStaleAct(sc.aid, t => t.AddCondition(AnimatorConditionMode.Greater, 24f, sc.prop));
            for (int route = 0; route < 3; route++)
                AddStaleAct(27 + route, t => t.AddCondition(AnimatorConditionMode.Less, 1f, PocketMinerExpeditions.Counts[route]));
            AddStaleAct(9, t => t.AddCondition(AnimatorConditionMode.Less, 99f, "ContractProg"));

            // Fast FlagsDirty sync
            var tFastFlags = AddCondTransition(hub, stSync);
            tFastFlags.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tFastFlags.AddCondition(AnimatorConditionMode.If, 0f, "FlagsDirty");

            // ---- J. SyncDisplay & SyncLife (Exact power-of-2 MScale/LScale convertRange [0..64] -> [0..128]+off) ----
            (AnimatorState st, string limb, int expOffset)[] meList =
            {
                (AddState(sm, "SyncME_3", stepClip), "C3", 6),
                (AddState(sm, "SyncME_2", stepClip), "C2", 4),
                (AddState(sm, "SyncME_1", stepClip), "C1", 2),
                (AddState(sm, "SyncME_0", stepClip), "C0", 0),
            };
            foreach (var me in meList)
            {
                var dm = NewDriver(me.st);
                DrvCopy(dm, me.limb, "Fx_MoneyMant");
                dm.parameters.Add(new VRC_AvatarParameterDriver.Parameter
                {
                    type = VRC_AvatarParameterDriver.ChangeType.Copy,
                    source = "MScale", name = "Fx_MoneyExp",
                    convertRange = true, sourceMin = 0f, sourceMax = 64f,
                    destMin = me.expOffset, destMax = 128f + me.expOffset
                });
                if (me.expOffset >= 4) DrvSet(dm, "Fx_ProgBar", 10f);
                else if (me.expOffset == 2) DrvCopy(dm, "C1", "Fx_ProgBar");
                else DrvSet(dm, "Fx_ProgBar", 0f);
                EditorUtility.SetDirty(dm);
                AddExitTransition(me.st, stSyncLife, 0f);
            }
            AddCondTransition(stSync, meList[0].st).AddCondition(AnimatorConditionMode.Greater, 0f, "C3");
            var tme2 = AddCondTransition(stSync, meList[1].st); tme2.AddCondition(AnimatorConditionMode.Equals, 0f, "C3"); tme2.AddCondition(AnimatorConditionMode.Greater, 0f, "C2");
            var tme1 = AddCondTransition(stSync, meList[2].st); tme1.AddCondition(AnimatorConditionMode.Equals, 0f, "C3"); tme1.AddCondition(AnimatorConditionMode.Equals, 0f, "C2"); tme1.AddCondition(AnimatorConditionMode.Greater, 0f, "C1");
            tme1.AddCondition(AnimatorConditionMode.Greater, 0f, "MScale");
            var tme0 = AddCondTransition(stSync, meList[3].st); tme0.AddCondition(AnimatorConditionMode.Equals, 0f, "C3"); tme0.AddCondition(AnimatorConditionMode.Equals, 0f, "C2"); tme0.AddCondition(AnimatorConditionMode.Equals, 0f, "C1");

            tme0.AddCondition(AnimatorConditionMode.Greater, 0f, "C0");

            // Codes 0..98 retain the v4 exponent semantics. 100..199 carry the last two
            // digits when a balance of 100..9999 can be shown exactly in the same sync budget.
            var small = AddState(sm, "SyncMoneyExact", stepClip);
            var smallDriver = NewDriver(small);
            DrvCopy(smallDriver, "C1", "Fx_MoneyMant");
            smallDriver.parameters.Add(new VRC_AvatarParameterDriver.Parameter
            {
                type = VRC_AvatarParameterDriver.ChangeType.Copy, source = "C0", name = "Fx_MoneyExp",
                convertRange = true, sourceMin = 0f, sourceMax = 128f, destMin = 100f, destMax = 228f
            });
            DrvCopy(smallDriver, "C1", "Fx_ProgBar");
            EditorUtility.SetDirty(smallDriver);
            var exact = AddCondTransition(stSync, small);
            foreach (var key in new[] { "C3", "C2", "MScale" })
                exact.AddCondition(AnimatorConditionMode.Equals, 0f, key);
            exact.AddCondition(AnimatorConditionMode.Greater, 0f, "C1");
            AddExitTransition(small, stSyncLife, 0f);

            var zero = AddState(sm, "SyncMoneyZero", stepClip);
            var clear = NewDriver(zero);
            foreach (var key in new[] { "Fx_MoneyMant", "Fx_MoneyExp", "Fx_ProgBar" })
                DrvSet(clear, key, 0f);
            EditorUtility.SetDirty(clear);
            var empty = AddCondTransition(stSync, zero);
            foreach (var key in new[] { "C3", "C2", "C1", "C0" })
                empty.AddCondition(AnimatorConditionMode.Equals, 0f, key);
            AddExitTransition(zero, stSyncLife, 0f);

            (AnimatorState st, string limb, int expOffset)[] leList =
            {
                (AddState(sm, "SyncLE_3", stepClip), "L3", 6),
                (AddState(sm, "SyncLE_2", stepClip), "L2", 4),
                (AddState(sm, "SyncLE_1", stepClip), "L1", 2),
                (AddState(sm, "SyncLE_0", stepClip), "L0", 0),
            };
            foreach (var le in leList)
            {
                var dl = NewDriver(le.st);
                DrvCopy(dl, le.limb, "Fx_LifeMant");
                dl.parameters.Add(new VRC_AvatarParameterDriver.Parameter
                {
                    type = VRC_AvatarParameterDriver.ChangeType.Copy,
                    source = "LScale", name = "Fx_LifeExp",
                    convertRange = true, sourceMin = 0f, sourceMax = 64f,
                    destMin = le.expOffset, destMax = 128f + le.expOffset
                });
                EditorUtility.SetDirty(dl);
                AddExitTransition(le.st, stTierAndProg, 0f);
            }
            AddCondTransition(stSyncLife, leList[0].st).AddCondition(AnimatorConditionMode.Greater, 0f, "L3");
            var tle2 = AddCondTransition(stSyncLife, leList[1].st); tle2.AddCondition(AnimatorConditionMode.Equals, 0f, "L3"); tle2.AddCondition(AnimatorConditionMode.Greater, 0f, "L2");
            var tle1 = AddCondTransition(stSyncLife, leList[2].st); tle1.AddCondition(AnimatorConditionMode.Equals, 0f, "L3"); tle1.AddCondition(AnimatorConditionMode.Equals, 0f, "L2"); tle1.AddCondition(AnimatorConditionMode.Greater, 0f, "L1");
            var tle0 = AddCondTransition(stSyncLife, leList[3].st); tle0.AddCondition(AnimatorConditionMode.Equals, 0f, "L3"); tle0.AddCondition(AnimatorConditionMode.Equals, 0f, "L2"); tle0.AddCondition(AnimatorConditionMode.Equals, 0f, "L1");

            // Tier (Fx_LvTotal) & ProgBar cap (if MScale > 0, force ProgBar 10)
            var stProgMScaleCheck = AddState(sm, "SyncProgCapM", stepClip);
            var dPM = NewDriver(stProgMScaleCheck); DrvSet(dPM, "Fx_ProgBar", 10f); EditorUtility.SetDirty(dPM);
            AddExitTransition(stProgMScaleCheck, stSetRank, 0f);

            var tierBands = new (int minLv, int maxLv, int tier)[] { (-1, 4, 0), (3, 10, 1), (9, 20, 2), (19, 9999, 3) };
            for (int tb = 0; tb < tierBands.Length; tb++)
            {
                var stT = AddState(sm, $"SyncTier_{tb}", stepClip);
                var dT = NewDriver(stT); DrvSet(dT, "Fx_Tier", tierBands[tb].tier); EditorUtility.SetDirty(dT);
                var tt = AddCondTransition(stTierAndProg, stT);
                if (tierBands[tb].minLv >= 0) tt.AddCondition(AnimatorConditionMode.Greater, tierBands[tb].minLv, "Fx_LvTotal");
                if (tierBands[tb].maxLv < 999) tt.AddCondition(AnimatorConditionMode.Less, tierBands[tb].maxLv, "Fx_LvTotal");

                var tpOk = AddCondTransition(stT, stSetRank); tpOk.AddCondition(AnimatorConditionMode.Equals, 0f, "MScale"); tpOk.AddCondition(AnimatorConditionMode.Less, 11f, "Fx_ProgBar");
                AddCondTransition(stT, stProgMScaleCheck).AddCondition(AnimatorConditionMode.Greater, 0f, "MScale");
                var tpCap = AddCondTransition(stT, stProgMScaleCheck); tpCap.AddCondition(AnimatorConditionMode.Equals, 0f, "MScale"); tpCap.AddCondition(AnimatorConditionMode.Greater, 10f, "Fx_ProgBar");
            }

            // RankTier 0..7 (combined Prestige + Ascension milestone!)
            for (int r = 0; r <= 7; r++)
            {
                var stR = AddState(sm, $"SetRank_{r}", stepClip);
                var dR = NewDriver(stR); DrvSet(dR, "PM_RankTier", r); EditorUtility.SetDirty(dR);
                var tr = AddCondTransition(stSetRank, stR);
                if (r < 7) tr.AddCondition(AnimatorConditionMode.Equals, r, "Fx_Prestige");
                else tr.AddCondition(AnimatorConditionMode.Greater, 6f, "Fx_Prestige");
                AddExitTransition(stR, stPackFlags, 0f);
            }

            // Atomic 7-bit Fx_Flags packer
            var stPInit = AddState(sm, "FlagPackInit", stepClip);
            var dPI = NewDriver(stPInit); DrvCopy(dPI, "PM_RankTier", "FlagsWork"); DrvSet(dPI, "FlagsDirty", 0f); EditorUtility.SetDirty(dPI);
            AddExitTransition(stPackFlags, stPInit, 0f);

            var stPTap = AddState(sm, "FlagPackTap", stepClip);
            var stPFB = AddState(sm, "FlagPackFB", stepClip);
            var stPCommit = AddState(sm, "FlagPackCommit", stepClip);

            var dPT = NewDriver(stPTap); DrvAdd(dPT, "FlagsWork", 8f); EditorUtility.SetDirty(dPT);
            var dPF = NewDriver(stPFB); DrvAdd(dPF, "FlagsWork", 16f); EditorUtility.SetDirty(dPF);
            var dPC = NewDriver(stPCommit); DrvCopy(dPC, "FlagsWork", "Fx_Flags"); EditorUtility.SetDirty(dPC);

            AddCondTransition(stPInit, stPTap).AddCondition(AnimatorConditionMode.If, 0f, "PM_TapReact");
            var sk0 = AddCondTransition(stPInit, stPFB); sk0.AddCondition(AnimatorConditionMode.IfNot, 0f, "PM_TapReact"); sk0.AddCondition(AnimatorConditionMode.If, 0f, "FriendBoostActive");
            var skip = AddCondTransition(stPInit, stPCommit);
            skip.AddCondition(AnimatorConditionMode.IfNot, 0f, "PM_TapReact");
            skip.AddCondition(AnimatorConditionMode.IfNot, 0f, "FriendBoostActive");
            AddCondTransition(stPTap, stPFB).AddCondition(AnimatorConditionMode.If, 0f, "FriendBoostActive");
            AddCondTransition(stPTap, stPCommit).AddCondition(AnimatorConditionMode.IfNot, 0f, "FriendBoostActive");
            AddExitTransition(stPFB, stPCommit, 0f);
            AddExitTransition(stPCommit, hub, 0f);
        }

        // ---- 3. PM_FlagDecode (localOnly=false binary peeling decoder so BOTH local & remote see Rank, Tap, Boost; ignores two legacy bits) ----
        private static void BuildFlagDecodeLayer(AnimatorController ctrl, AnimationClip stepClip)
        {
            var sm = AddLayer(ctrl, "PM_FlagDecode");
            var stStart = AddState(sm, "DecodeStart", stepClip);
            var stC64 = AddState(sm, "DecodeSet64", stepClip);
            var stC32 = AddState(sm, "DecodeSet32", stepClip);
            var stC16 = AddState(sm, "DecodeSet16", stepClip);
            var stC8 = AddState(sm, "DecodeSet8", stepClip);
            var stDone = AddState(sm, "DecodeCommit", stepClip);
            sm.defaultState = stStart;

            var d0 = NewDriver(stStart); d0.localOnly = false;
            DrvCopy(d0, "Fx_Flags", "Dec_Rem");
            DrvSet(d0, "Vis_FriendBoost", 0f); DrvSet(d0, "Vis_TapReact", 0f);
            EditorUtility.SetDirty(d0);

            var d64 = NewDriver(stC64); d64.localOnly = false; DrvAdd(d64, "Dec_Rem", -64f); EditorUtility.SetDirty(d64);
            var d32 = NewDriver(stC32); d32.localOnly = false; DrvAdd(d32, "Dec_Rem", -32f); EditorUtility.SetDirty(d32);
            var d16 = NewDriver(stC16); d16.localOnly = false; DrvAdd(d16, "Dec_Rem", -16f); DrvSet(d16, "Vis_FriendBoost", 1f); EditorUtility.SetDirty(d16);
            var d8 = NewDriver(stC8); d8.localOnly = false; DrvAdd(d8, "Dec_Rem", -8f); DrvSet(d8, "Vis_TapReact", 1f); EditorUtility.SetDirty(d8);
            var df = NewDriver(stDone); df.localOnly = false; DrvCopy(df, "Dec_Rem", "Vis_RankTier"); EditorUtility.SetDirty(df);

            AddCondTransition(stStart, stC64).AddCondition(AnimatorConditionMode.Greater, 63f, "Dec_Rem");
            var s0 = AddCondTransition(stStart, stC32); s0.AddCondition(AnimatorConditionMode.Less, 64f, "Dec_Rem"); s0.AddCondition(AnimatorConditionMode.Greater, 31f, "Dec_Rem");
            var s0b = AddCondTransition(stStart, stC16); s0b.AddCondition(AnimatorConditionMode.Less, 32f, "Dec_Rem"); s0b.AddCondition(AnimatorConditionMode.Greater, 15f, "Dec_Rem");
            var s0c = AddCondTransition(stStart, stC8); s0c.AddCondition(AnimatorConditionMode.Less, 16f, "Dec_Rem"); s0c.AddCondition(AnimatorConditionMode.Greater, 7f, "Dec_Rem");
            AddCondTransition(stStart, stDone).AddCondition(AnimatorConditionMode.Less, 8f, "Dec_Rem");

            AddCondTransition(stC64, stC32).AddCondition(AnimatorConditionMode.Greater, 31f, "Dec_Rem");
            var s1b = AddCondTransition(stC64, stC16); s1b.AddCondition(AnimatorConditionMode.Less, 32f, "Dec_Rem"); s1b.AddCondition(AnimatorConditionMode.Greater, 15f, "Dec_Rem");
            var s1c = AddCondTransition(stC64, stC8); s1c.AddCondition(AnimatorConditionMode.Less, 16f, "Dec_Rem"); s1c.AddCondition(AnimatorConditionMode.Greater, 7f, "Dec_Rem");
            AddCondTransition(stC64, stDone).AddCondition(AnimatorConditionMode.Less, 8f, "Dec_Rem");

            AddCondTransition(stC32, stC16).AddCondition(AnimatorConditionMode.Greater, 15f, "Dec_Rem");
            var s2c = AddCondTransition(stC32, stC8); s2c.AddCondition(AnimatorConditionMode.Less, 16f, "Dec_Rem"); s2c.AddCondition(AnimatorConditionMode.Greater, 7f, "Dec_Rem");
            AddCondTransition(stC32, stDone).AddCondition(AnimatorConditionMode.Less, 8f, "Dec_Rem");

            AddCondTransition(stC16, stC8).AddCondition(AnimatorConditionMode.Greater, 7f, "Dec_Rem");
            AddCondTransition(stC16, stDone).AddCondition(AnimatorConditionMode.Less, 8f, "Dec_Rem");

            AddExitTransition(stC8, stDone, 0f);
            AddExitTransition(stDone, stStart, 0f);
        }

        // ---- 4. PM_DigitSync (localOnly=false for synced digits) & PM_LocalHudSync (localOnly=true) ----
        private static void BuildDigitSyncLayer(AnimatorController ctrl, AnimationClip waitClip, AnimationClip stepClip)
        {
            var sm = AddLayer(ctrl, "PM_DigitSync");
            var stWait = AddState(sm, "DigitSync_Wait", waitClip);
            var stApply = AddState(sm, "DigitSync_Apply", stepClip);
            sm.defaultState = stWait;

            var d = NewDriver(stApply);
            d.localOnly = false;
            void MapRange(string src, string dst, float sMin, float sMax, float maxOffset = 0.99f) => d.parameters.Add(new VRC_AvatarParameterDriver.Parameter
            {
                type = VRC_AvatarParameterDriver.ChangeType.Copy,
                source = src,
                name = dst,
                convertRange = true,
                sourceMin = sMin,
                sourceMax = sMax,
                destMin = 0f,
                destMax = maxOffset
            });
            MapRange("Fx_MoneyMant", "PM_DigitMantF", 0f, 99f);
            MapRange("Fx_MoneyExp", "PM_DigitExpF", 0f, 199f, 0.995f);
            MapRange("Fx_LifeMant", "PM_LifeMantF", 0f, 99f);
            MapRange("Fx_LifeExp", "PM_LifeExpF", 0f, 99f);
            MapRange("Fx_Area", "PM_AreaF", -1f, 98f); // Displays Area 01..14
            MapRange("Fx_Prestige", "PM_PrestF", 0f, 99f);
            EditorUtility.SetDirty(d);

            AddExitTransition(stWait, stApply, 1f);
            AddExitTransition(stApply, stWait, 1f);
        }

        private static void BuildLocalHudSyncLayer(AnimatorController ctrl, AnimationClip waitClip, AnimationClip stepClip)
        {
            var sm = AddLayer(ctrl, "PM_LocalHudSync");
            var stWait = AddState(sm, "LocalHud_Wait", waitClip);
            var stApply = AddState(sm, "LocalHud_Apply", stepClip);
            sm.defaultState = stWait;

            var d = NewDriver(stApply);
            d.localOnly = true;
            void Map99(string src, string dst, float maxOffset = 0.99f) => d.parameters.Add(new VRC_AvatarParameterDriver.Parameter
            {
                type = VRC_AvatarParameterDriver.ChangeType.Copy,
                source = src,
                name = dst,
                convertRange = true,
                sourceMin = 0f,
                sourceMax = 99f,
                destMin = 0f,
                destMax = maxOffset
            });
            Map99("Shards", "PM_ShardF");
            Map99("IncDispMant", "PM_IncMantF");
            Map99("IncDispExp", "PM_IncExpF", 0.495f);

            Map99("ContractProg", "PM_ContF");
            Map99("Samples", "PM_SamplesF");
            EditorUtility.SetDirty(d);

            var tFire = AddExitTransition(stWait, stApply, 1f);
            tFire.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            for (int mode = 0; mode < 2; mode++)
            {
                var hud = AddState(sm, mode == 0 ? "HudSurvey" : "HudExpedition", stepClip);
                var gate = AddCondTransition(stApply, hud);
                gate.AddCondition(mode == 0 ? AnimatorConditionMode.NotEqual : AnimatorConditionMode.Equals, 5, "UI_Tab");
                var hd = NewDriver(hud);
                hd.parameters.Add(new VRC_AvatarParameterDriver.Parameter {
                    type = VRC_AvatarParameterDriver.ChangeType.Copy, source = mode == 0 ? "SurveyDone" : "ExpLaps",
                    name = "PM_AscF", convertRange = true, sourceMin = 0, sourceMax = 99, destMin = 0, destMax = 0.99f
                });
                EditorUtility.SetDirty(hd);
                AddExitTransition(hud, stWait, 0f);
            }
        }

        // ---- 5. PM_TabletTouchRouter ----
        private static void BuildTabletTouchRouterLayer(AnimatorController ctrl, HierarchyPaths hp, AnimationClip stepClip, string pfx)
        {
            var sm = AddLayer(ctrl, "PM_TabletTouchRouter");
            var idleClip = CreateClip($"{ClipsDir}/PM_{pfx}_TouchIdle.anim");
            SetFloat(idleClip, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
            if (hp.touchLights.TryGetValue("Touch_Tab0", out var mounts))
                foreach (var point in mounts) SetFloat(idleClip, point.path, typeof(GameObject), "m_IsActive", 0f);
            var stIdle = AddState(sm, "Touch_Idle", idleClip);
            sm.defaultState = stIdle;
            var feedback = new Dictionary<string, AnimationClip>();
            AnimationClip Feedback(string button)
            {
                if (feedback.TryGetValue(button, out var clip)) return clip;
                if (!hp.touchLights.TryGetValue(button, out var points)) return stepClip;
                clip = CreateClip($"{ClipsDir}/PM_{pfx}_{button}.anim");
                foreach (var point in points)
                {
                    SetFloat(clip, point.path, typeof(GameObject), "m_IsActive", 1f);
                    SetFloat(clip, point.path, typeof(Transform), "m_LocalPosition.x", point.position.x);
                    SetFloat(clip, point.path, typeof(Transform), "m_LocalPosition.y", point.position.y);
                    SetFloat(clip, point.path, typeof(Transform), "m_LocalPosition.z", point.position.z);
                }
                feedback.Add(button, clip);
                return clip;
            }

            void Release(AnimatorState state)
            {
                var release = AddCondTransition(state, stIdle);
                for (int i = 0; i < 5; i++) release.AddCondition(AnimatorConditionMode.IfNot, 0f, $"Touch_Tab{i}");
                for (int i = 0; i < 4; i++) release.AddCondition(AnimatorConditionMode.IfNot, 0f, $"Touch_Act{i}");
                AddCondTransition(state, stIdle).AddCondition(AnimatorConditionMode.IfNot, 0f, "TabletShow");
            }

            for (int t = 0; t < 5; t++)
            {
                var stTab = AddState(sm, $"Touch_Tab_{t}", Feedback($"Touch_Tab{t}"));
                var d = NewDriver(stTab); DrvSet(d, "UI_Tab", t); DrvSet(d, "PM_CoinPulse", 1f); EditorUtility.SetDirty(d);
                var tr = AddCondTransition(stIdle, stTab);
                tr.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                    tr.AddCondition(AnimatorConditionMode.If, 0f, "TabletShow");
                tr.AddCondition(AnimatorConditionMode.If, 0f, $"Touch_Tab{t}");
                Release(stTab);
            }

            // Context-mapped Act0..3 per tab (UI_Tab 0..4)
            var routes = new (int tab, int act, string dstParam, float dstVal, bool toggleBool)[]
            {
                (0, 0, "UI_Sell", 1f, false),
                (0, 1, "UI_Action", 8f, false),
                (0, 2, "UI_Tab", 3f, false),
                (0, 3, "UI_Tab", 5f, false),

                (1, 0, "UI_Buy", 1f, false),
                (1, 1, "UI_Buy", 2f, false),
                (1, 2, "UI_Buy", 4f, false),
                (1, 3, "UI_Buy", 6f, false),

                (2, 0, "UI_Action", 1f, false),
                (2, 1, "UI_Action", 3f, false),
                (2, 2, "UI_Action", 5f, false),
                (2, 3, "UI_Action", 14f, false), // StarCore Inf upgrade

                (3, 0, "UI_Action", 9f, false),
                (3, 1, "UI_Action", 17f, false),
                (3, 2, "UI_Buy", 3f, false),
                (3, 3, "UI_Action", 13f, false), // Singularity Ascension

                (4, 0, "UI_Tab", 3f, false),
                (4, 1, "Fx_ShowNumbers", 1f, true),
                (4, 2, "UI_Action", 11f, false),
                (4, 3, "PM_SoundOn", 1f, true),
                (5, 0, "UI_Action", 24f, false),
                (5, 1, "UI_Action", 25f, false),
                (5, 2, "UI_Action", 26f, false),
                (5, 3, "UI_Tab", 3f, false),
            };

            foreach (var r in routes)
            {
                var stAct = AddState(sm, $"Touch_T{r.tab}_A{r.act}", Feedback($"Touch_Act{r.act}"));
                var d = NewDriver(stAct);
                if (r.toggleBool)
                {
                    var stAlt = AddState(sm, $"Touch_T{r.tab}_A{r.act}_Off", Feedback($"Touch_Act{r.act}"));
                    var dAlt = NewDriver(stAlt);
                    DrvSet(d, r.dstParam, 1f); DrvSet(d, "FlagsDirty", 1f);
                    DrvSet(dAlt, r.dstParam, 0f); DrvSet(dAlt, "FlagsDirty", 1f);
                    EditorUtility.SetDirty(d); EditorUtility.SetDirty(dAlt);

                    var trOn = AddCondTransition(stIdle, stAct);
                    trOn.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                    trOn.AddCondition(AnimatorConditionMode.If, 0f, "TabletShow");
                    trOn.AddCondition(AnimatorConditionMode.Equals, r.tab, "UI_Tab");
                    trOn.AddCondition(AnimatorConditionMode.If, 0f, $"Touch_Act{r.act}");
                    trOn.AddCondition(AnimatorConditionMode.IfNot, 0f, r.dstParam);

                    var trOff = AddCondTransition(stIdle, stAlt);
                    trOff.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                    trOff.AddCondition(AnimatorConditionMode.If, 0f, "TabletShow");
                    trOff.AddCondition(AnimatorConditionMode.Equals, r.tab, "UI_Tab");
                    trOff.AddCondition(AnimatorConditionMode.If, 0f, $"Touch_Act{r.act}");
                    trOff.AddCondition(AnimatorConditionMode.If, 0f, r.dstParam);

                    Release(stAct);
                    Release(stAlt);
                }
                else
                {
                    DrvSet(d, r.dstParam, r.dstVal);
                    EditorUtility.SetDirty(d);
                    var tr = AddCondTransition(stIdle, stAct);
                    tr.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                    tr.AddCondition(AnimatorConditionMode.If, 0f, "TabletShow");
                    tr.AddCondition(AnimatorConditionMode.Equals, r.tab, "UI_Tab");
                    tr.AddCondition(AnimatorConditionMode.If, 0f, $"Touch_Act{r.act}");
                    Release(stAct);
                }
            }
        }

        // Values 0/1/2 retain the previous menu's left/right/holster meanings.
        private const int PlacedTablet = 3, ViewTablet = 4, LeftGrip = 5, RightGrip = 6, PresentTablet = 7;

        private static void BuildTabletLayer(AnimatorController ctrl, string pfx)
        {
            var sm = AddLayer(ctrl, "PM_Tablet");
            AnimationClip Pose(string name, int source, bool visible = true, float duration = 1f / 60f)
            {
                var clip = CreateClip($"{ClipsDir}/PM_{pfx}_Tablet_{name}.anim");
                SetFloat(clip, HierarchyPaths.TabletModel, typeof(GameObject), "m_IsActive", visible ? 1f : 0f, duration);
                SetFloat(clip, HierarchyPaths.TabletRig, typeof(VRCParentConstraint), "FreezeToWorld", source < 0 ? 1f : 0f, duration);
                // Freeze the last evaluated pose without turning off its source on the same frame.
                if (source >= 0)
                    for (int i = 0; i < 4; i++)
                        SetFloat(clip, HierarchyPaths.TabletRig, typeof(VRCParentConstraint),
                            $"Sources.source{i}.Weight", i == source ? 1f : 0f, duration);
                return clip;
            }
            var hidden = AddState(sm, "Tablet_Hidden", Pose("Hidden", 3, false));
            var warm = AddState(sm, "Tablet_Appear", Pose("Appear", 3, duration: 0.25f));
            var left = AddState(sm, "Tablet_Left", Pose("Left", 0));
            var right = AddState(sm, "Tablet_Right", Pose("Right", 1));
            var hip = AddState(sm, "Tablet_Holster", Pose("Holster", 2));
            var placed = AddState(sm, "Tablet_Placed", Pose("Placed", -1));
            var view = AddState(sm, "Tablet_View", Pose("View", 3));
            sm.defaultState = hidden;
            var hide = sm.AddAnyStateTransition(hidden);
            ConfigureAnyState(hide);
            hide.AddCondition(AnimatorConditionMode.IfNot, 0, "TabletShow");
            AddCondTransition(hidden, warm).AddCondition(AnimatorConditionMode.If, 0, "TabletShow");
            // A newly shown tablet (also on a late-joining client) must sample a valid head pose before freezing.
            var modes = new[] { left, right, hip, placed, view, left, right, view };
            foreach (var from in new[] { warm, left, right, hip, placed, view })
                for (int mode = 0; mode < modes.Length; mode++)
                {
                    if (from == modes[mode]) continue;
                    var tr = from == warm ? AddExitTransition(from, modes[mode], 1f) : AddCondTransition(from, modes[mode]);
                    tr.AddCondition(AnimatorConditionMode.Equals, mode, "TabletAttach");
                }
        }

        private static void BuildTabletGrabLayer(AnimatorController ctrl, AnimationClip step, AnimationClip settle)
        {
            var sm = AddLayer(ctrl, "PM_TabletGrab");
            AnimatorState SelectMode(string name, int mode, AnimationClip clip)
            {
                var state = AddState(sm, name, clip);
                var driver = NewDriver(state);
                DrvSet(driver, "TabletAttach", mode);
                EditorUtility.SetDirty(driver);
                return state;
            }
            var hidden = AddState(sm, "Grab_Hidden", step);
            var present = SelectMode("Grab_Present", PresentTablet, settle);
            var place = SelectMode("Grab_Place", PlacedTablet, step);
            var idle = AddState(sm, "Grab_Ready", step);
            sm.defaultState = hidden;
            var hide = sm.AddAnyStateTransition(hidden);
            ConfigureAnyState(hide);
            hide.AddCondition(AnimatorConditionMode.IfNot, 0, "TabletShow");
            var show = AddCondTransition(hidden, present);
            show.AddCondition(AnimatorConditionMode.If, 0, "TabletShow");
            show.AddCondition(AnimatorConditionMode.If, 0, "IsLocal");
            AddExitTransition(present, place, 1f);
            AddExitTransition(place, idle, 0f);

            for (int side = 0; side < 2; side++)
            {
                string hand = side == 0 ? "Left" : "Right";
                var hold = SelectMode("Grab_Hold" + hand, side == 0 ? LeftGrip : RightGrip, step);
                var pick = AddCondTransition(idle, hold);
                pick.AddCondition(AnimatorConditionMode.If, 0, "IsLocal");
                pick.AddCondition(AnimatorConditionMode.If, 0, "TabletShow");
                pick.AddCondition(AnimatorConditionMode.Equals, 1, "VRMode");
                pick.AddCondition(AnimatorConditionMode.If, 0, side == 0 ? "PM_GrabNearL" : "PM_GrabNearR");
                pick.AddCondition(AnimatorConditionMode.Equals, 1, "Gesture" + hand);
                AddCondTransition(hold, place).AddCondition(AnimatorConditionMode.NotEqual, 1, "Gesture" + hand);
                AddCondTransition(hold, place).AddCondition(AnimatorConditionMode.NotEqual, 1, "VRMode");
            }
            // Menu buttons are momentary commands. Only the result is synced; releasing a button must not recall the tablet.
            var released = AddState(sm, "Grab_MenuReleased", step);
            string[] menuNames = { "Left", "Right", "Holster", "Place", "View" };
            for (int mode = 0; mode < menuNames.Length; mode++)
            {
                var select = SelectMode("Grab_Menu" + menuNames[mode], mode, step);
                var choose = sm.AddAnyStateTransition(select);
                ConfigureAnyState(choose);
                choose.AddCondition(AnimatorConditionMode.If, 0, "IsLocal");
                choose.AddCondition(AnimatorConditionMode.If, 0, "TabletShow");
                choose.AddCondition(AnimatorConditionMode.Equals, mode + 1, "PM_TabletPlace");
                AddCondTransition(select, released).AddCondition(AnimatorConditionMode.Equals, 0, "PM_TabletPlace");
            }
            // A hand still squeezing the grip after a menu placement must release it or move away before grabbing again.
            for (int mask = 0; mask < 4; mask++)
            {
                var rearm = AddCondTransition(released, idle);
                for (int side = 0; side < 2; side++)
                    if ((mask & (1 << side)) == 0)
                        rearm.AddCondition(AnimatorConditionMode.IfNot, 0, side == 0 ? "PM_GrabNearL" : "PM_GrabNearR");
                    else
                        rearm.AddCondition(AnimatorConditionMode.NotEqual, 1, side == 0 ? "GestureLeft" : "GestureRight");
            }
        }

        private static void BuildTabletScreenLayer(AnimatorController ctrl, HierarchyPaths hp, AnimationClip stepClip, bool isQuest, string pfx)
        {
            var sm = AddLayer(ctrl, "PM_TabletScreen");
            void Page(int tab, string suffix, string materialName, int chapter = -1, int leg = -1)
            {
                var clip = CreateClip($"{ClipsDir}/PM_{pfx}_TabScreen_{suffix}.anim");
                SetFloat(clip, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                var mat = PocketMinerMaterials.LoadMat(isQuest, (isQuest ? "PM_Q_" : "") + materialName);
                foreach (string path in hp.tabletScreenPaths)
                    if (mat != null) SetMatRef(clip, path, typeof(MeshRenderer), 0, mat);
                var state = AddState(sm, $"TabScreen_{suffix}", clip);
                if (tab == 0) sm.defaultState = state;
                var tr = sm.AddAnyStateTransition(state);
                ConfigureAnyState(tr);
                tr.AddCondition(AnimatorConditionMode.Equals, tab, "UI_Tab");
                if (leg >= 0) tr.AddCondition(AnimatorConditionMode.Equals, leg, "ExpLeg");
                if (chapter < 0) return;
                tr.AddCondition(AnimatorConditionMode.Greater, chapter * 3 - 1, "SurveyDone");
                if (chapter < PocketMinerSurvey.ChapterCount)
                    tr.AddCondition(AnimatorConditionMode.Less, (chapter + 1) * 3, "SurveyDone");
            }
            for (int tab = 0; tab < 5; tab++)
                if (tab != 3) Page(tab, tab.ToString(), $"TabletScreen_{tab}");
            for (int leg = 0; leg < 4; leg++) Page(5, $"Expedition{leg}", $"Expedition{leg}", leg: leg);
            for (int chapter = 0; chapter <= PocketMinerSurvey.ChapterCount; chapter++)
                Page(3, $"Survey{chapter:00}", chapter == 0 ? "TabletScreen_3" : $"Survey{chapter:00}", chapter);
        }

        // Unity writes a whole _MainTex_ST vector into the renderer property block.
        // Supply both UV scales, otherwise animating only z collapses the sampled area to a point.
        private static void SetNumberFrame(AnimationClip clip, string path, float offset)
        {
            bool middle = path.EndsWith("MoneyE") || path.EndsWith("IncE") || path.EndsWith("DigitE");
            bool right = path.EndsWith("MoneyExp") || path.EndsWith("IncExp") || path.EndsWith("DigitExp");
            float width = middle ? 0.005f : right ? 0.5f : 1f;
            // Sample texel centers at both mesh edges so adjacent atlas entries cannot bleed in.
            int pixels = middle ? 24 : right ? 40 : 80;
            int cells = middle || right ? 200 : 100;
            width *= (pixels - 1f) / pixels;
            offset += 0.5f / (pixels * cells);
            SetFloat(clip, path, typeof(MeshRenderer), "material._MainTex_ST.x", width);
            SetFloat(clip, path, typeof(MeshRenderer), "material._MainTex_ST.y", 1f);
            SetFloat(clip, path, typeof(MeshRenderer), "material._MainTex_ST.z", offset);
            SetFloat(clip, path, typeof(MeshRenderer), "material._MainTex_ST.w", 0f);
        }

        private static void BuildTabDigitLayers(AnimatorController ctrl, HierarchyPaths hp, string pfx)
        {
            void BuildMultiDigitLayer(string layerName, string paramName, List<string> paths, string suffix, float maxOffset = 0.99f)
            {
                var c0 = CreateClip($"{ClipsDir}/PM_{pfx}_{suffix}_00.anim");
                var c1 = CreateClip($"{ClipsDir}/PM_{pfx}_{suffix}_99.anim");
                SetFloat(c0, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                SetFloat(c1, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                foreach (string p in paths)
                {
                    SetNumberFrame(c0, p, 0f);
                    SetNumberFrame(c1, p, maxOffset);
                }
                AddBlend1DLayer(ctrl, layerName, paramName, c0, 0f, c1, maxOffset);
            }
            BuildMultiDigitLayer("PM_TabMoneyMant", "PM_DigitMantF", hp.tabMoneyMantPaths, "TabMant");
            BuildMultiDigitLayer("PM_TabMoneyExp", "PM_DigitExpF", hp.tabMoneyExpPaths, "TabExp", 0.995f);
            BuildMultiDigitLayer("PM_TabIncMant", "PM_IncMantF", hp.tabIncMantPaths, "TabIncMant");
            BuildMultiDigitLayer("PM_TabIncExp", "PM_IncExpF", hp.tabIncExpPaths, "TabIncExp");
            BuildMultiDigitLayer("PM_TabAreaNum", "PM_AreaF", hp.tabAreaPaths, "TabArea");
            BuildMultiDigitLayer("PM_TabShardNum", "PM_ShardF", hp.tabShardPaths, "TabShard");
            BuildMultiDigitLayer("PM_TabPrestNum", "PM_PrestF", hp.tabPrestPaths, "TabPrest");
            BuildMultiDigitLayer("PM_TabAscNum", "PM_AscF", hp.tabAscPaths, "TabAsc");
            BuildMultiDigitLayer("PM_TabContNum", "PM_ContF", hp.tabContPaths, "TabCont");
            BuildMultiDigitLayer("PM_TabSamplesNum", "PM_SamplesF", hp.tabSamplePaths, "TabFever");
        }

        // ---- 7. Factory Visibility, Placement, Adjustment ----
        private static void BuildFactoryVisLayer(AnimatorController ctrl, HierarchyPaths hp, string pfx)
        {
            var cOff = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Factory_Off.anim", hp.factory, typeof(GameObject), "m_IsActive", 0f);
            var cOn = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Factory_On.anim", hp.factory, typeof(GameObject), "m_IsActive", 1f);
            BuildBoolPairLayer(ctrl, "PM_FactoryVis", "FactoryOpen", cOff, cOn, defaultOn: false);
        }

        private static void BuildFactoryPlaceLayers(AnimatorController ctrl, HierarchyPaths hp, AnimationClip stepClip, string pfx)
        {
            var smIn = AddLayer(ctrl, "PM_PlaceInput");
            var stIdle = AddState(smIn, "PlaceIn_Idle", stepClip);
            smIn.defaultState = stIdle;

            for (int p = 1; p <= 4; p++)
            {
                int idx = p - 1;
                var stSet = AddState(smIn, $"PlaceIn_Set_{p}", stepClip);
                var d = NewDriver(stSet);
                DrvSet(d, "FactoryPlaceA", (idx & 1) != 0 ? 1f : 0f);
                DrvSet(d, "FactoryPlaceB", (idx & 2) != 0 ? 1f : 0f);
                EditorUtility.SetDirty(d);

                var tEnter = AddCondTransition(stIdle, stSet);
                tEnter.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
                tEnter.AddCondition(AnimatorConditionMode.Equals, p, "PM_PlacePreset");
                AddCondTransition(stSet, stIdle).AddCondition(AnimatorConditionMode.NotEqual, p, "PM_PlacePreset");
            }

            var sm = AddLayer(ctrl, "PM_FactoryPlace");
            var states = new AnimatorState[4];
            for (int i = 0; i < 4; i++)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_Place_{i}.anim");
                for (int s = 0; s < 4; s++)
                {
                    float w = (s == i) ? 1f : 0f;
                    SetFloat(c, hp.factory, typeof(VRCParentConstraint), $"Sources.source{s}.Weight", w);
                    if (hp.hasScaleConstraint)
                        SetFloat(c, hp.factory, typeof(VRCScaleConstraint), $"Sources.source{s}.Weight", w);
                }
                states[i] = AddState(sm, $"Place_{i}", c);
                var tr = sm.AddAnyStateTransition(states[i]);
                ConfigureAnyState(tr);
                tr.AddCondition((i & 1) != 0 ? AnimatorConditionMode.If : AnimatorConditionMode.IfNot, 0f, "FactoryPlaceA");
                tr.AddCondition((i & 2) != 0 ? AnimatorConditionMode.If : AnimatorConditionMode.IfNot, 0f, "FactoryPlaceB");
            }
            sm.defaultState = states[0];
        }

        private static void BuildFactoryAdjustLayers(AnimatorController ctrl, HierarchyPaths hp, string pfx)
        {
            void BuildAxis(string axis, string paramName, float minOff, float maxOff)
            {
                var cMin = CreateClip($"{ClipsDir}/PM_{pfx}_Adj{axis}_Min.anim");
                var cMax = CreateClip($"{ClipsDir}/PM_{pfx}_Adj{axis}_Max.anim");
                string prop = $"m_LocalPosition.{axis.ToLowerInvariant()}";
                foreach (string path in hp.anchorUserAdjusts)
                {
                    SetFloat(cMin, path, typeof(Transform), prop, minOff);
                    SetFloat(cMax, path, typeof(Transform), prop, maxOff);
                }
                AddBlend1DLayer(ctrl, "PM_FactoryAdj" + axis, paramName, cMin, -1f, cMax, 1f);
            }
            BuildAxis("X", "Fx_AdjX", -0.60f, 0.60f);
            BuildAxis("Y", "Fx_AdjY", -0.30f, 0.90f);
            BuildAxis("Z", "Fx_AdjZ", -0.20f, 0.80f);

            var smR = AddLayer(ctrl, "PM_AdjReset");
            var step = AssetDatabase.LoadAssetAtPath<AnimationClip>($"{ClipsDir}/PM_{pfx}_Step1f.anim");
            var stIdle = AddState(smR, "Reset_Idle", step);
            var stDo = AddState(smR, "Reset_Apply", step);
            smR.defaultState = stIdle;
            var d = NewDriver(stDo);
            DrvSet(d, "Fx_AdjX", 0f); DrvSet(d, "Fx_AdjY", 0f); DrvSet(d, "Fx_AdjZ", 0f); DrvSet(d, "PM_AdjReset", 0f);
            EditorUtility.SetDirty(d);
            var tOn = AddCondTransition(stIdle, stDo);
            tOn.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tOn.AddCondition(AnimatorConditionMode.If, 0f, "PM_AdjReset");
            AddCondTransition(stDo, stIdle).AddCondition(AnimatorConditionMode.IfNot, 0f, "PM_AdjReset");
        }

        // ---- 8. 11 Themes (Fx_Theme 0..10) ----
        private static void BuildThemeLayer(AnimatorController ctrl, HierarchyPaths hp, bool isQuest, string pfx)
        {
            var sm = AddLayer(ctrl, "PM_Theme");
            var states = new AnimatorState[14];
            for (int t = 0; t < states.Length; t++)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_Theme_{t}.anim");
                SetFloat(c, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                foreach (var kv in hp.themePackPaths)
                {
                    bool active = (kv.Key == t);
                    foreach (string path in kv.Value)
                        SetFloat(c, path, typeof(GameObject), "m_IsActive", active ? 1f : 0f);
                }

                int palette = t <= 10 ? t : t == 11 ? 5 : t == 12 ? 8 : 6;
                Material matAcc = PocketMinerMaterials.LoadMat(isQuest, isQuest ? $"PM_Q_ThemeAccent_{palette}" : $"ThemeAccent_{palette}");
                Material matGlow = PocketMinerMaterials.LoadMat(isQuest, isQuest ? $"PM_Q_ThemeGlow_{palette}" : $"ThemeGlow_{palette}");
                Material matFurn = isQuest ? matGlow : PocketMinerMaterials.LoadMat(false, $"ThemeFurnace_{palette}");
                Material matFloor = PocketMinerMaterials.LoadMat(isQuest, isQuest ? $"PM_Q_ThemeFloor_{palette}" : $"ThemeFloor_{palette}");

                foreach (var target in hp.themeMatTargets)
                {
                    Material m = null;
                    if (target.kind == "accent") m = matAcc;
                    else if (target.kind == "glow") m = matGlow;
                    else if (target.kind == "furnace") m = matFurn;
                    else if (target.kind == "floor") m = matFloor;
                    if (m != null) SetMatRef(c, target.path, typeof(MeshRenderer), target.slot, m);
                }

                states[t] = AddState(sm, $"Theme_{t}", c);
                var tr = sm.AddAnyStateTransition(states[t]);
                ConfigureAnyState(tr);
                tr.AddCondition(AnimatorConditionMode.Equals, t, "Fx_Theme");
            }
            sm.defaultState = states[0];
        }

        // ---- 9. Evolution & V2 New Equipment Modules ----
        private static void BuildEvolutionLayer(AnimatorController ctrl, HierarchyPaths hp, string pfx)
        {
            var sm = AddLayer(ctrl, "PM_Evolution");
            var states = new AnimatorState[4];
            for (int lv = 0; lv <= 3; lv++)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_Evo_{lv}.anim");
                SetFloat(c, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                foreach (var kv in hp.tierPartPaths)
                {
                    bool on = (kv.Key <= lv);
                    foreach (string path in kv.Value)
                        SetFloat(c, path, typeof(GameObject), "m_IsActive", on ? 1f : 0f);
                }
                states[lv] = AddState(sm, $"Evo_{lv}", c);
                var tr = sm.AddAnyStateTransition(states[lv]);
                ConfigureAnyState(tr);
                if (lv < 3) tr.AddCondition(AnimatorConditionMode.Equals, lv, "Fx_Tier");
                else tr.AddCondition(AnimatorConditionMode.Greater, 2f, "Fx_Tier");
            }
            sm.defaultState = states[0];
        }

        private static void BuildV2EquipVisLayers(AnimatorController ctrl, HierarchyPaths hp, string pfx)
        {
            void MakeThresholdVis(string layerName, string paramName, int threshold, List<string> paths, string clipTag)
            {
                var cOff = CreateClip($"{ClipsDir}/PM_{pfx}_{clipTag}_Off.anim");
                var cOn = CreateClip($"{ClipsDir}/PM_{pfx}_{clipTag}_On.anim");
                SetFloat(cOff, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                SetFloat(cOn, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                foreach (string p in paths)
                {
                    SetFloat(cOff, p, typeof(GameObject), "m_IsActive", 0f);
                    SetFloat(cOn, p, typeof(GameObject), "m_IsActive", 1f);
                }
                var sm = AddLayer(ctrl, layerName);
                var stOff = AddState(sm, "Off", cOff);
                var stOn = AddState(sm, "On", cOn);
                sm.defaultState = stOff;
                AddCondTransition(stOff, stOn).AddCondition(AnimatorConditionMode.Greater, threshold - 1, paramName);
                AddCondTransition(stOn, stOff).AddCondition(AnimatorConditionMode.Less, threshold, paramName);
            }

            // Remote friends see V2 buildings progressively by synced Fx_LvTotal / Fx_Area!
            MakeThresholdVis("PM_V2StorageVis", "Fx_LvTotal", 3, hp.storagePartPaths, "Storage");
            MakeThresholdVis("PM_V2LabVis", "Fx_LvTotal", 6, hp.labPartPaths, "Lab");
            MakeThresholdVis("PM_V2Drone2Vis", "Fx_LvTotal", 8, hp.drone2PartPaths, "Drone2");
            MakeThresholdVis("PM_V2Drone3Vis", "Fx_LvTotal", 14, hp.drone3PartPaths, "Drone3");
            MakeThresholdVis("PM_V2PortalVis", "Fx_Area", 5, hp.portalPartPaths, "Portal");
        }

        // ---- 10. 14-Ore Collection Showcase & Conveyor Ore Light Color ----
        private static void BuildOreCollectionAndLightLayers(AnimatorController ctrl, HierarchyPaths hp, bool isQuest, string pfx)
        {
            var smCol = AddLayer(ctrl, "PM_OreCollection");
            var colStates = new AnimatorState[14];
            for (int a = 0; a < 14; a++)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_OreCol_{a}.anim");
                SetFloat(c, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                for (int i = 0; i < hp.oreSpecPaths.Count; i++)
                    SetFloat(c, hp.oreSpecPaths[i], typeof(GameObject), "m_IsActive", i <= a ? 1f : 0f);
                colStates[a] = AddState(smCol, $"OreCol_{a}", c);
                var tr = smCol.AddAnyStateTransition(colStates[a]);
                ConfigureAnyState(tr);
                if (a < 13) tr.AddCondition(AnimatorConditionMode.Equals, a, "Fx_Area");
                else tr.AddCondition(AnimatorConditionMode.Greater, 12f, "Fx_Area");
            }
            smCol.defaultState = colStates[0];

            var smLight = AddLayer(ctrl, "PM_OreLightColor");
            var lStates = new AnimatorState[14];
            for (int a = 0; a < 14; a++)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_OreLight_{a}.anim");
                SetFloat(c, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                Material om = PocketMinerMaterials.LoadMat(isQuest, isQuest ? $"PM_Q_OreLight_{a}" : $"OreLight_{a}");
                foreach (var target in hp.oreLightTargets)
                    if (om != null) SetMatRef(c, target.path, typeof(MeshRenderer), target.slot, om);
                lStates[a] = AddState(smLight, $"OreLight_{a}", c);
                var tr = smLight.AddAnyStateTransition(lStates[a]);
                ConfigureAnyState(tr);
                if (a < 13) tr.AddCondition(AnimatorConditionMode.Equals, a, "Fx_Area");
                else tr.AddCondition(AnimatorConditionMode.Greater, 12f, "Fx_Area");
            }
            smLight.defaultState = lStates[0];
        }

        // ---- 11. 6 Achievement Trophies ----
        private static void BuildTrophyShelfLayers(AnimatorController ctrl, HierarchyPaths hp, string pfx)
        {
            var sm = AddLayer(ctrl, "PM_TrophyShelf");
            var bands = new (int minLv, int maxLv, int count)[]
            {
                (0, 2, 1),
                (2, 5, 2),
                (5, 9, 3),
                (9, 14, 4),
                (14, 20, 5),
                (20, 9999, 6),
            };
            var states = new AnimatorState[bands.Length];
            for (int b = 0; b < bands.Length; b++)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_Trophy_{b}.anim");
                SetFloat(c, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                for (int i = 0; i < hp.trophyPaths.Count; i++)
                    SetFloat(c, hp.trophyPaths[i], typeof(GameObject), "m_IsActive", i < bands[b].count ? 1f : 0f);
                states[b] = AddState(sm, $"Trophy_{b}", c);
                var tr = sm.AddAnyStateTransition(states[b]);
                ConfigureAnyState(tr);
                if (bands[b].minLv > 0) tr.AddCondition(AnimatorConditionMode.Greater, bands[b].minLv - 1, "Fx_LvTotal");
                if (bands[b].maxLv < 999) tr.AddCondition(AnimatorConditionMode.Less, bands[b].maxLv, "Fx_LvTotal");
            }
            sm.defaultState = states[0];
        }

        // ---- 13. Showcase Panel (ShowNumbers, ProgBar, PrestigePips, RankGem, Factory Digits) ----
        private static void BuildShowcaseLayers(AnimatorController ctrl, HierarchyPaths hp, bool isQuest, string pfx)
        {
            var cOff = CreateClip($"{ClipsDir}/PM_{pfx}_ShowNum_Off.anim");
            var cOn = CreateClip($"{ClipsDir}/PM_{pfx}_ShowNum_On.anim");
            SetFloat(cOff, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
            SetFloat(cOn, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
            foreach (string path in hp.showcaseNumberPaths)
            {
                SetFloat(cOff, path, typeof(GameObject), "m_IsActive", 0f);
                SetFloat(cOn, path, typeof(GameObject), "m_IsActive", 1f);
            }
            BuildBoolPairLayer(ctrl, "PM_ShowNumbers", "Fx_ShowNumbers", cOff, cOn, defaultOn: true);

            // ProgBar 0..10
            var smProg = AddLayer(ctrl, "PM_ProgBar");
            Material segOn = PocketMinerMaterials.LoadMat(isQuest, isQuest ? "PM_Q_ShowSegOn" : "ShowSegOn");
            Material segOff = PocketMinerMaterials.LoadMat(isQuest, isQuest ? "PM_Q_ShowSegOff" : "ShowSegOff");
            var pStates = new AnimatorState[11];
            for (int p = 0; p <= 10; p++)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_ProgBar_{p}.anim");
                SetFloat(c, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                for (int i = 0; i < hp.showcaseSegPaths.Count; i++)
                {
                    Material m = (i < p) ? segOn : segOff;
                    if (m != null) SetMatRef(c, hp.showcaseSegPaths[i], typeof(MeshRenderer), 0, m);
                }
                pStates[p] = AddState(smProg, $"Prog_{p}", c);
                var tr = smProg.AddAnyStateTransition(pStates[p]);
                ConfigureAnyState(tr);
                if (p < 10) tr.AddCondition(AnimatorConditionMode.Equals, p, "Fx_ProgBar");
                else tr.AddCondition(AnimatorConditionMode.Greater, 9f, "Fx_ProgBar");
            }
            smProg.defaultState = pStates[0];

            // Prestige Pips 0..10
            var smPips = AddLayer(ctrl, "PM_PrestigePips");
            Material pipOn = PocketMinerMaterials.LoadMat(isQuest, isQuest ? "PM_Q_ShowPipOn" : "ShowPipOn");
            Material pipOff = PocketMinerMaterials.LoadMat(isQuest, isQuest ? "PM_Q_ShowPipOff" : "ShowPipOff");
            var pipStates = new AnimatorState[11];
            for (int p = 0; p <= 10; p++)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_Pips_{p}.anim");
                SetFloat(c, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                for (int i = 0; i < hp.showcasePipPaths.Count; i++)
                {
                    Material m = (i < p) ? pipOn : pipOff;
                    if (m != null) SetMatRef(c, hp.showcasePipPaths[i], typeof(MeshRenderer), 0, m);
                }
                pipStates[p] = AddState(smPips, $"Pips_{p}", c);
                var tr = smPips.AddAnyStateTransition(pipStates[p]);
                ConfigureAnyState(tr);
                if (p < 10) tr.AddCondition(AnimatorConditionMode.Equals, p, "Fx_Prestige");
                else tr.AddCondition(AnimatorConditionMode.Greater, 9f, "Fx_Prestige");
            }
            smPips.defaultState = pipStates[0];

            // Rank Gem 0..7 using decoded Vis_RankTier
            var smGem = AddLayer(ctrl, "PM_RankGem");
            var gemStates = new AnimatorState[8];
            for (int r = 0; r < 8; r++)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_RankGem_{r}.anim");
                SetFloat(c, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
                for (int g = 0; g < hp.showcaseGems.Count; g++)
                    SetFloat(c, hp.showcaseGems[g].path, typeof(GameObject), "m_IsActive", g == r ? 1f : 0f);
                gemStates[r] = AddState(smGem, $"Gem_{r}", c);
                var tr = smGem.AddAnyStateTransition(gemStates[r]);
                ConfigureAnyState(tr);
                if (r < 7) tr.AddCondition(AnimatorConditionMode.Equals, r, "Vis_RankTier");
                else tr.AddCondition(AnimatorConditionMode.Greater, 6f, "Vis_RankTier");
            }
            smGem.defaultState = gemStates[0];

            // Showcase Mant & Exp BlendTrees
            void BuildScDigit(string lname, string param, string suffix, float maxOffset, params string[] targets)
            {
                var c0 = CreateClip($"{ClipsDir}/PM_{pfx}_Digit_{suffix}_00.anim");
                var c1 = CreateClip($"{ClipsDir}/PM_{pfx}_Digit_{suffix}_99.anim");
                foreach (string target in targets)
                {
                    SetNumberFrame(c0, target, 0f);
                    SetNumberFrame(c1, target, maxOffset);
                }
                AddBlend1DLayer(ctrl, lname, param, c0, 0f, c1, maxOffset);
            }
            BuildScDigit("PM_DigitMant", "PM_DigitMantF", "Mant", 0.99f, hp.digitMantPath);
            BuildScDigit("PM_DigitExp", "PM_DigitExpF", "Exp", 0.995f, hp.digitMiddlePath, hp.digitExpPath);
        }

        // ---- 14. Living Factory Motion Loop (Belt UV, Drill Spin, Drones 2/3 Hover, Lab Dish Sweep, Portal Rings) ----
        private static void BuildLiveFactoryLayer(AnimatorController ctrl, HierarchyPaths hp, string pfx)
        {
            var idleClip = CreateClip($"{ClipsDir}/PM_{pfx}_Live_Idle.anim");
            SetFloat(idleClip, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);

            var runClip = CreateClip($"{ClipsDir}/PM_{pfx}_Live_Run.anim", loop: true);
            SetFloat(runClip, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);

            // Belt continuous UV scroll
            var beltCurve = new AnimationCurve(new Keyframe(0f, 0f), new Keyframe(2f, 2f));
            foreach (string bp in hp.beltScrollPaths)
                AnimationUtility.SetEditorCurve(runClip, EditorCurveBinding.FloatCurve(bp, typeof(MeshRenderer), "material._MainTex_ST.z"), beltCurve);

            // Helper: continuous 360 Y-axis rotation over 2.0s without quaternion hemisphere flip
            void AddSpinY(string targetPath, float turns)
            {
                if (string.IsNullOrEmpty(targetPath)) return;
                var qx = new AnimationCurve(); var qy = new AnimationCurve();
                var qz = new AnimationCurve(); var qw = new AnimationCurve();
                Quaternion prev = Quaternion.identity;
                for (int k = 0; k <= 8; k++)
                {
                    float t = k * 0.25f;
                    Quaternion q = Quaternion.Euler(0f, k * 45f * turns, 0f);
                    if (k > 0 && Quaternion.Dot(prev, q) < 0f)
                        q = new Quaternion(-q.x, -q.y, -q.z, -q.w);
                    prev = q;
                    qx.AddKey(t, q.x); qy.AddKey(t, q.y); qz.AddKey(t, q.z); qw.AddKey(t, q.w);
                }
                AnimationUtility.SetEditorCurve(runClip, EditorCurveBinding.FloatCurve(targetPath, typeof(Transform), "m_LocalRotation.x"), qx);
                AnimationUtility.SetEditorCurve(runClip, EditorCurveBinding.FloatCurve(targetPath, typeof(Transform), "m_LocalRotation.y"), qy);
                AnimationUtility.SetEditorCurve(runClip, EditorCurveBinding.FloatCurve(targetPath, typeof(Transform), "m_LocalRotation.z"), qz);
                AnimationUtility.SetEditorCurve(runClip, EditorCurveBinding.FloatCurve(targetPath, typeof(Transform), "m_LocalRotation.w"), qw);
            }

            void AddBobY(string targetPath, float amp, float phaseShift)
            {
                if (string.IsNullOrEmpty(targetPath)) return;
                var c = new AnimationCurve(
                    new Keyframe(0.0f, Mathf.Sin(phaseShift) * amp),
                    new Keyframe(0.5f, Mathf.Sin(phaseShift + Mathf.PI * 0.5f) * amp),
                    new Keyframe(1.0f, Mathf.Sin(phaseShift + Mathf.PI) * amp),
                    new Keyframe(1.5f, Mathf.Sin(phaseShift + Mathf.PI * 1.5f) * amp),
                    new Keyframe(2.0f, Mathf.Sin(phaseShift) * amp));
                AnimationUtility.SetEditorCurve(runClip, EditorCurveBinding.FloatCurve(targetPath, typeof(Transform), "m_LocalPosition.y"), c);
            }

            AddSpinY(hp.drillRoot, 2f);
            AddBobY(hp.drillRoot, 0.008f, 0f);
            AddBobY(hp.drone2Root, 0.015f, 0f);
            AddBobY(hp.drone3Root, 0.015f, 2.2f);
            AddSpinY(hp.labDishRoot, 1f);
            AddSpinY(hp.portalOuterRoot, 1f);
            AddSpinY(hp.portalInnerRoot, -1f);
            AddBobY(hp.portalCoreRoot, 0.010f, 1.0f);
            runClip.EnsureQuaternionContinuity();
            EditorUtility.SetDirty(runClip);

            var sm = AddLayer(ctrl, "PM_LiveFactory");
            var stIdle = AddState(sm, "Live_Idle", idleClip);
            var stRun = AddState(sm, "Live_Run", runClip);
            sm.defaultState = stIdle;

            var tOn = AddCondTransition(stIdle, stRun);
            tOn.AddCondition(AnimatorConditionMode.If, 0f, "FactoryOpen");
            tOn.AddCondition(AnimatorConditionMode.IfNot, 0f, "Brownout");

            AddCondTransition(stRun, stIdle).AddCondition(AnimatorConditionMode.IfNot, 0f, "FactoryOpen");
            AddCondTransition(stRun, stIdle).AddCondition(AnimatorConditionMode.If, 0f, "Brownout");
        }

        // ---- 15. Overlay FX: Brownout, Friend Boost, Tap Reaction, Smoke/Sparks/Burst VFX ----
        private static void BuildOverlayFxLayers(
            AnimatorController ctrl, HierarchyPaths hp,
            AnimationClip stepClip, AnimationClip wait2sClip, AnimationClip wait60sClip,
            bool isQuest, string pfx)
        {
            // Brownout ceiling flicker
            var brIdle = CreateClip($"{ClipsDir}/PM_{pfx}_Brown_Idle.anim");
            SetFloat(brIdle, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
            var brFlick = CreateClip($"{ClipsDir}/PM_{pfx}_Brown_Flicker.anim", loop: true);
            SetFloat(brFlick, hp.timerNode, typeof(GameObject), "m_IsActive", 1f);
            Material mDim = PocketMinerMaterials.LoadMat(isQuest, isQuest ? "PM_Q_LampDim" : "LampDim");
            Material mAlarm = PocketMinerMaterials.LoadMat(isQuest, isQuest ? "PM_Q_BrownoutRed" : "BrownoutRed");
            if (mDim != null && mAlarm != null)
            {
                foreach (var target in hp.ceilingLampTargets)
                {
                    var keys = new[]
                    {
                        new ObjectReferenceKeyframe { time = 0.00f, value = mAlarm },
                        new ObjectReferenceKeyframe { time = 0.15f, value = mDim },
                        new ObjectReferenceKeyframe { time = 0.30f, value = mAlarm },
                        new ObjectReferenceKeyframe { time = 0.55f, value = mDim },
                        new ObjectReferenceKeyframe { time = 0.80f, value = mDim },
                        new ObjectReferenceKeyframe { time = 1.00f, value = mAlarm },
                    };
                    AnimationUtility.SetObjectReferenceCurve(brFlick, EditorCurveBinding.PPtrCurve(target.path, typeof(MeshRenderer), $"m_Materials.Array.data[{target.slot}]"), keys);
                }
            }
            EditorUtility.SetDirty(brFlick);
            var smBr = AddLayer(ctrl, "PM_BrownoutFX");
            var stBrOff = AddState(smBr, "Brown_Off", brIdle);
            var stBrOn = AddState(smBr, "Brown_On", brFlick);
            smBr.defaultState = stBrOff;
            var tBr1 = AddCondTransition(stBrOff, stBrOn);
            tBr1.AddCondition(AnimatorConditionMode.If, 0f, "FactoryOpen");
            tBr1.AddCondition(AnimatorConditionMode.If, 0f, "Brownout");
            AddCondTransition(stBrOn, stBrOff).AddCondition(AnimatorConditionMode.IfNot, 0f, "FactoryOpen");
            AddCondTransition(stBrOn, stBrOff).AddCondition(AnimatorConditionMode.IfNot, 0f, "Brownout");

            // Tap Ctrl (2s flash + triggers 60s FriendBoost & +25 Samples)
            var smTapC = AddLayer(ctrl, "PM_TapCtrl");
            var stTIdle = AddState(smTapC, "TapCtrl_Idle", stepClip);
            var stTAct = AddState(smTapC, "TapCtrl_Active", wait2sClip);
            var stTCool = AddState(smTapC, "TapCtrl_End", stepClip);
            smTapC.defaultState = stTIdle;

            var dTOn = NewDriver(stTAct);
            DrvSet(dTOn, "PM_TapReact", 1f);
            DrvSet(dTOn, "FriendBoostActive", 1f);
            DrvSet(dTOn, "UI_TestTap", 0f);
            DrvSet(dTOn, "FlagsDirty", 1f);
            DrvAdd(dTOn, "Samples", 25f);
            EditorUtility.SetDirty(dTOn);

            var dTOff = NewDriver(stTCool);
            DrvSet(dTOff, "PM_TapReact", 0f);
            DrvSet(dTOff, "FlagsDirty", 1f);
            EditorUtility.SetDirty(dTOff);

            var tTap = AddCondTransition(stTIdle, stTAct);
            tTap.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tTap.AddCondition(AnimatorConditionMode.If, 0f, "FactoryOpen");
            tTap.AddCondition(AnimatorConditionMode.If, 0f, "PM_Tap");
            tTap.AddCondition(AnimatorConditionMode.IfNot, 0f, "PM_TapReact");

            var tTestTap = AddCondTransition(stTIdle, stTAct);
            tTestTap.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tTestTap.AddCondition(AnimatorConditionMode.If, 0f, "UI_TestTap");
            tTestTap.AddCondition(AnimatorConditionMode.IfNot, 0f, "PM_TapReact");

            AddExitTransition(stTAct, stTCool, 1f);
            AddExitTransition(stTCool, stTIdle, 0f);

            // Friend Boost 60s Timer
            var smFBC = AddLayer(ctrl, "PM_FriendBoostCtrl");
            var stFBIdle = AddState(smFBC, "FB_Idle", stepClip);
            var stFBAct = AddState(smFBC, "FB_Active", wait60sClip);
            var stFBEnd = AddState(smFBC, "FB_End", stepClip);
            smFBC.defaultState = stFBIdle;
            var dFBEnd = NewDriver(stFBEnd); DrvSet(dFBEnd, "FriendBoostActive", 0f); DrvSet(dFBEnd, "FlagsDirty", 1f); EditorUtility.SetDirty(dFBEnd);
            var tFBE = AddCondTransition(stFBIdle, stFBAct);
            tFBE.AddCondition(AnimatorConditionMode.If, 0f, "IsLocal");
            tFBE.AddCondition(AnimatorConditionMode.If, 0f, "FriendBoostActive");
            AddExitTransition(stFBAct, stFBEnd, 1f);
            AddExitTransition(stFBEnd, stFBIdle, 0f);

            // Friend Boost Hearts VFX (all clients via Vis_FriendBoost)
            var cHeartsOff = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Hearts_Off.anim", hp.vfxHeartsPath, typeof(GameObject), "m_IsActive", 0f);
            var cHeartsOn = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Hearts_On.anim", hp.vfxHeartsPath, typeof(GameObject), "m_IsActive", 1f);
            var smHeart = AddLayer(ctrl, "PM_FriendBoostFX");
            var stHOff = AddState(smHeart, "Hearts_Off", cHeartsOff);
            var stHOn = AddState(smHeart, "Hearts_On", cHeartsOn);
            smHeart.defaultState = stHOff;
            var tH1 = AddCondTransition(stHOff, stHOn);
            tH1.AddCondition(AnimatorConditionMode.If, 0f, "FactoryOpen");
            tH1.AddCondition(AnimatorConditionMode.If, 0f, "Vis_FriendBoost");
            AddCondTransition(stHOn, stHOff).AddCondition(AnimatorConditionMode.IfNot, 0f, "FactoryOpen");
            AddCondTransition(stHOn, stHOff).AddCondition(AnimatorConditionMode.IfNot, 0f, "Vis_FriendBoost");

            // TapFX (all clients via Vis_TapReact: Drone jump + 360 spin + Rank Gem pulse + Lamp 2x flash)
            var smTapFx = AddLayer(ctrl, "PM_TapFX");
            var idleFxClip = CreateClip($"{ClipsDir}/PM_{pfx}_TapFX_Idle.anim");
            SetFloat(idleFxClip, hp.droneRoot, typeof(Transform), "m_LocalPosition.y", 0f);
            SetFloat(idleFxClip, hp.droneRoot, typeof(Transform), "m_LocalRotation.x", 0f);
            SetFloat(idleFxClip, hp.droneRoot, typeof(Transform), "m_LocalRotation.y", 0f);
            SetFloat(idleFxClip, hp.droneRoot, typeof(Transform), "m_LocalRotation.z", 0f);
            SetFloat(idleFxClip, hp.droneRoot, typeof(Transform), "m_LocalRotation.w", 1f);
            foreach (var gem in hp.showcaseGems)
            {
                SetFloat(idleFxClip, gem.path, typeof(Transform), "m_LocalScale.x", gem.baseScale.x);
                SetFloat(idleFxClip, gem.path, typeof(Transform), "m_LocalScale.y", gem.baseScale.y);
                SetFloat(idleFxClip, gem.path, typeof(Transform), "m_LocalScale.z", gem.baseScale.z);
            }
            var reactFxClip = CreateClip($"{ClipsDir}/PM_{pfx}_TapFX_React.anim", loop: true);
            var jumpCurve = new AnimationCurve(
                new Keyframe(0.00f, 0.00f), new Keyframe(0.35f, 0.055f), new Keyframe(0.85f, 0.00f),
                new Keyframe(1.25f, 0.030f), new Keyframe(1.75f, 0.00f), new Keyframe(2.00f, 0.00f));
            AnimationUtility.SetEditorCurve(reactFxClip, EditorCurveBinding.FloatCurve(hp.droneRoot, typeof(Transform), "m_LocalPosition.y"), jumpCurve);

            var qx = new AnimationCurve(); var qy = new AnimationCurve(); var qz = new AnimationCurve(); var qw = new AnimationCurve();
            Quaternion prevTapQ = Quaternion.identity;
            for (int k = 0; k <= 8; k++)
            {
                float t = k * 0.25f;
                Quaternion q = Quaternion.Euler(0f, k * 45f, 0f);
                if (k > 0 && Quaternion.Dot(prevTapQ, q) < 0f)
                    q = new Quaternion(-q.x, -q.y, -q.z, -q.w);
                prevTapQ = q;
                qx.AddKey(t, q.x); qy.AddKey(t, q.y); qz.AddKey(t, q.z); qw.AddKey(t, q.w);
            }
            AnimationUtility.SetEditorCurve(reactFxClip, EditorCurveBinding.FloatCurve(hp.droneRoot, typeof(Transform), "m_LocalRotation.x"), qx);
            AnimationUtility.SetEditorCurve(reactFxClip, EditorCurveBinding.FloatCurve(hp.droneRoot, typeof(Transform), "m_LocalRotation.y"), qy);
            AnimationUtility.SetEditorCurve(reactFxClip, EditorCurveBinding.FloatCurve(hp.droneRoot, typeof(Transform), "m_LocalRotation.z"), qz);
            AnimationUtility.SetEditorCurve(reactFxClip, EditorCurveBinding.FloatCurve(hp.droneRoot, typeof(Transform), "m_LocalRotation.w"), qw);
            reactFxClip.EnsureQuaternionContinuity();

            float[] pulseT = { 0.00f, 0.30f, 0.65f, 1.00f, 1.50f, 2.00f };
            float[] pulseM = { 1.00f, 1.48f, 1.05f, 1.38f, 1.00f, 1.00f };
            foreach (var gem in hp.showcaseGems)
            {
                var cx = new AnimationCurve(); var cy = new AnimationCurve(); var cz = new AnimationCurve();
                for (int i = 0; i < pulseT.Length; i++)
                {
                    cx.AddKey(pulseT[i], gem.baseScale.x * pulseM[i]);
                    cy.AddKey(pulseT[i], gem.baseScale.y * pulseM[i]);
                    cz.AddKey(pulseT[i], gem.baseScale.z * pulseM[i]);
                }
                AnimationUtility.SetEditorCurve(reactFxClip, EditorCurveBinding.FloatCurve(gem.path, typeof(Transform), "m_LocalScale.x"), cx);
                AnimationUtility.SetEditorCurve(reactFxClip, EditorCurveBinding.FloatCurve(gem.path, typeof(Transform), "m_LocalScale.y"), cy);
                AnimationUtility.SetEditorCurve(reactFxClip, EditorCurveBinding.FloatCurve(gem.path, typeof(Transform), "m_LocalScale.z"), cz);
            }

            Material flashMat = PocketMinerMaterials.LoadMat(isQuest, isQuest ? "PM_Q_TapGlowFlash" : "TapBeaconFlash");
            Material normalGlow = PocketMinerMaterials.LoadMat(isQuest, isQuest ? "Q_Glow" : "ScreenCyan");
            Material normalFurn = isQuest ? normalGlow : PocketMinerMaterials.LoadMat(false, "FurnaceGlow");
            if (flashMat != null && normalGlow != null && normalFurn != null)
            {
                foreach (var target in hp.beaconFlashTargets)
                {
                    Material norm = target.path.EndsWith("WorkLight", StringComparison.Ordinal) ? normalGlow : normalFurn;
                    var keys = new[]
                    {
                        new ObjectReferenceKeyframe { time = 0.00f, value = flashMat },
                        new ObjectReferenceKeyframe { time = 0.25f, value = norm },
                        new ObjectReferenceKeyframe { time = 0.50f, value = flashMat },
                        new ObjectReferenceKeyframe { time = 0.75f, value = norm },
                        new ObjectReferenceKeyframe { time = 2.00f, value = norm },
                    };
                    AnimationUtility.SetObjectReferenceCurve(reactFxClip, EditorCurveBinding.PPtrCurve(target.path, typeof(MeshRenderer), $"m_Materials.Array.data[{target.slot}]"), keys);
                }
            }
            EditorUtility.SetDirty(reactFxClip);

            var stTapOff = AddState(smTapFx, "TapFX_Idle", idleFxClip);
            var stTapOn = AddState(smTapFx, "TapFX_React", reactFxClip);
            smTapFx.defaultState = stTapOff;
            var tTx1 = AddCondTransition(stTapOff, stTapOn);
            tTx1.AddCondition(AnimatorConditionMode.If, 0f, "FactoryOpen");
            tTx1.AddCondition(AnimatorConditionMode.If, 0f, "Vis_TapReact");
            AddCondTransition(stTapOn, stTapOff).AddCondition(AnimatorConditionMode.IfNot, 0f, "FactoryOpen");
            AddCondTransition(stTapOn, stTapOff).AddCondition(AnimatorConditionMode.IfNot, 0f, "Vis_TapReact");

            // Ambient Chimney Smoke + Drill Sparks
            var cAmbOff = CreateClip($"{ClipsDir}/PM_{pfx}_AmbVFX_Off.anim");
            var cAmbOn = CreateClip($"{ClipsDir}/PM_{pfx}_AmbVFX_On.anim");
            SetFloat(cAmbOff, hp.vfxSmokePath, typeof(GameObject), "m_IsActive", 0f);
            SetFloat(cAmbOff, hp.vfxSparkPath, typeof(GameObject), "m_IsActive", 0f);
            SetFloat(cAmbOn, hp.vfxSmokePath, typeof(GameObject), "m_IsActive", 1f);
            SetFloat(cAmbOn, hp.vfxSparkPath, typeof(GameObject), "m_IsActive", 1f);
            var smAmb = AddLayer(ctrl, "PM_AmbientVFX");
            var stAOff = AddState(smAmb, "Amb_Off", cAmbOff);
            var stAOn = AddState(smAmb, "Amb_On", cAmbOn);
            smAmb.defaultState = stAOff;
            var tAm1 = AddCondTransition(stAOff, stAOn);
            tAm1.AddCondition(AnimatorConditionMode.If, 0f, "FactoryOpen");
            tAm1.AddCondition(AnimatorConditionMode.IfNot, 0f, "Brownout");
            AddCondTransition(stAOn, stAOff).AddCondition(AnimatorConditionMode.IfNot, 0f, "FactoryOpen");
            AddCondTransition(stAOn, stAOff).AddCondition(AnimatorConditionMode.If, 0f, "Brownout");

            // Purchase / Prestige Burst VFX + Pulse Reset
            var cBurstOff = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Burst_Off.anim", hp.vfxBurstPath, typeof(GameObject), "m_IsActive", 0f);
            var cBurstOn = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Burst_On.anim", hp.vfxBurstPath, typeof(GameObject), "m_IsActive", 1f, 0.55f);
            var smBurst = AddLayer(ctrl, "PM_BurstVFX");
            var stBOff = AddState(smBurst, "Burst_Idle", cBurstOff);
            var stBOn = AddState(smBurst, "Burst_Fire", cBurstOn);
            smBurst.defaultState = stBOff;
            var dBClr = NewDriver(stBOn); DrvSet(dBClr, "PM_BuyPulse", 0f); DrvSet(dBClr, "PM_PrestigePulse", 0f); EditorUtility.SetDirty(dBClr);
            AddCondTransition(stBOff, stBOn).AddCondition(AnimatorConditionMode.If, 0f, "PM_BuyPulse");
            AddCondTransition(stBOff, stBOn).AddCondition(AnimatorConditionMode.If, 0f, "PM_PrestigePulse");
            AddExitTransition(stBOn, stBOff, 1f);
        }

        // ---- 16. PCVR-Only Audio Layer (4 GameObjects, max 3 simultaneous active) ----
        private static void BuildAudioControlLayers(AnimatorController ctrl, HierarchyPaths hp, string pfx)
        {
            var cHumOff = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Hum_Off.anim", hp.audioHumPath, typeof(GameObject), "m_IsActive", 0f);
            var cHumOn = MakeConstFloatClip($"{ClipsDir}/PM_{pfx}_Hum_On.anim", hp.audioHumPath, typeof(GameObject), "m_IsActive", 1f);
            var smHum = AddLayer(ctrl, "PM_AudioHum");
            var stHOff = AddState(smHum, "Hum_Off", cHumOff);
            var stHOn = AddState(smHum, "Hum_On", cHumOn);
            smHum.defaultState = stHOff;
            var tHOn = AddCondTransition(stHOff, stHOn);
            tHOn.AddCondition(AnimatorConditionMode.If, 0f, "FactoryOpen");
            tHOn.AddCondition(AnimatorConditionMode.If, 0f, "PM_SoundOn");
            AddCondTransition(stHOn, stHOff).AddCondition(AnimatorConditionMode.IfNot, 0f, "FactoryOpen");
            AddCondTransition(stHOn, stHOff).AddCondition(AnimatorConditionMode.IfNot, 0f, "PM_SoundOn");

            // One-shot SFX gated mutually exclusively to guarantee <= 3 simultaneous AudioSources
            var cSfxIdle = CreateClip($"{ClipsDir}/PM_{pfx}_Sfx_Idle.anim");
            SetFloat(cSfxIdle, hp.audioBuyPath, typeof(GameObject), "m_IsActive", 0f);
            SetFloat(cSfxIdle, hp.audioCoinPath, typeof(GameObject), "m_IsActive", 0f);
            SetFloat(cSfxIdle, hp.audioPrestigePath, typeof(GameObject), "m_IsActive", 0f);

            AnimationClip MakeOneShotClip(string name, string targetPath, float dur)
            {
                var c = CreateClip($"{ClipsDir}/PM_{pfx}_Sfx_{name}.anim");
                SetFloat(c, hp.audioBuyPath, typeof(GameObject), "m_IsActive", targetPath == hp.audioBuyPath ? 1f : 0f, dur);
                SetFloat(c, hp.audioCoinPath, typeof(GameObject), "m_IsActive", targetPath == hp.audioCoinPath ? 1f : 0f, dur);
                SetFloat(c, hp.audioPrestigePath, typeof(GameObject), "m_IsActive", targetPath == hp.audioPrestigePath ? 1f : 0f, dur);
                return c;
            }

            var smSfx = AddLayer(ctrl, "PM_AudioSFX");
            var stSIdle = AddState(smSfx, "Sfx_Idle", cSfxIdle);
            var stSBuy = AddState(smSfx, "Sfx_Buy", MakeOneShotClip("Buy", hp.audioBuyPath, 0.45f));
            var stSCoin = AddState(smSfx, "Sfx_Coin", MakeOneShotClip("Coin", hp.audioCoinPath, 0.35f));
            var stSPres = AddState(smSfx, "Sfx_Prestige", MakeOneShotClip("Prestige", hp.audioPrestigePath, 1.40f));
            smSfx.defaultState = stSIdle;

            var dCoin = NewDriver(stSCoin); DrvSet(dCoin, "PM_CoinPulse", 0f); EditorUtility.SetDirty(dCoin);

            var tBuy = AddCondTransition(stSIdle, stSBuy); tBuy.AddCondition(AnimatorConditionMode.If, 0f, "PM_SoundOn"); tBuy.AddCondition(AnimatorConditionMode.If, 0f, "PM_BuyPulse");
            var tCoin = AddCondTransition(stSIdle, stSCoin); tCoin.AddCondition(AnimatorConditionMode.If, 0f, "PM_SoundOn"); tCoin.AddCondition(AnimatorConditionMode.If, 0f, "PM_CoinPulse");
            var tPres = AddCondTransition(stSIdle, stSPres); tPres.AddCondition(AnimatorConditionMode.If, 0f, "PM_SoundOn"); tPres.AddCondition(AnimatorConditionMode.If, 0f, "PM_PrestigePulse");

            AddExitTransition(stSBuy, stSIdle, 1f);
            AddExitTransition(stSCoin, stSIdle, 1f);
            AddExitTransition(stSPres, stSIdle, 1f);
        }

        // ---- Animator Helpers ----
        private static AnimatorStateMachine AddLayer(AnimatorController ctrl, string name)
        {
            var sm = new AnimatorStateMachine { name = name, hideFlags = HideFlags.HideInHierarchy };
            AssetDatabase.AddObjectToAsset(sm, ctrl);
            ctrl.AddLayer(new AnimatorControllerLayer { name = name, stateMachine = sm, defaultWeight = 1f });
            return sm;
        }

        private static AnimatorState AddState(AnimatorStateMachine sm, string name, Motion motion)
        {
            var st = sm.AddState(name);
            st.motion = motion;
            st.writeDefaultValues = false;
            return st;
        }

        private static void AddBlend1DLayer(AnimatorController ctrl, string layerName, string paramName, AnimationClip cMin, float thMin, AnimationClip cMax, float thMax)
        {
            var sm = AddLayer(ctrl, layerName);
            var tree = new BlendTree
            {
                name = layerName + "_Blend",
                blendType = BlendTreeType.Simple1D,
                blendParameter = paramName,
                useAutomaticThresholds = false
            };
            AssetDatabase.AddObjectToAsset(tree, ctrl);
            tree.AddChild(cMin, thMin);
            tree.AddChild(cMax, thMax);
            sm.defaultState = AddState(sm, layerName + "_State", tree);
        }

        private static void BuildBoolPairLayer(AnimatorController ctrl, string layerName, string paramName, AnimationClip offClip, AnimationClip onClip, bool defaultOn)
        {
            var sm = AddLayer(ctrl, layerName);
            var stOff = AddState(sm, "Off", offClip);
            var stOn = AddState(sm, "On", onClip);
            sm.defaultState = defaultOn ? stOn : stOff;
            AddCondTransition(stOff, stOn).AddCondition(AnimatorConditionMode.If, 0f, paramName);
            AddCondTransition(stOn, stOff).AddCondition(AnimatorConditionMode.IfNot, 0f, paramName);
        }

        private static VRCAvatarParameterDriver NewDriver(AnimatorState state)
        {
            var d = state.AddStateMachineBehaviour<VRCAvatarParameterDriver>();
            d.localOnly = true;
            d.parameters = new List<VRC_AvatarParameterDriver.Parameter>();
            return d;
        }

        private static void DrvSet(VRCAvatarParameterDriver d, string name, float val) =>
            d.parameters.Add(new VRC_AvatarParameterDriver.Parameter { type = VRC_AvatarParameterDriver.ChangeType.Set, name = name, value = val });

        private static void DrvAdd(VRCAvatarParameterDriver d, string name, float val) =>
            d.parameters.Add(new VRC_AvatarParameterDriver.Parameter { type = VRC_AvatarParameterDriver.ChangeType.Add, name = name, value = val });

        private static void DrvCopy(VRCAvatarParameterDriver d, string src, string dst) =>
            d.parameters.Add(new VRC_AvatarParameterDriver.Parameter { type = VRC_AvatarParameterDriver.ChangeType.Copy, source = src, name = dst });

        private static AnimatorStateTransition AddCondTransition(AnimatorState from, AnimatorState to)
        {
            var t = from.AddTransition(to);
            t.hasExitTime = false; t.exitTime = 0f; t.hasFixedDuration = true; t.duration = 0f; t.offset = 0f; t.canTransitionToSelf = false;
            return t;
        }

        private static AnimatorStateTransition AddExitTransition(AnimatorState from, AnimatorState to, float exitTime)
        {
            var t = from.AddTransition(to);
            t.hasExitTime = true; t.exitTime = exitTime; t.hasFixedDuration = true; t.duration = 0f; t.offset = 0f; t.canTransitionToSelf = false;
            return t;
        }

        private static void ConfigureAnyState(AnimatorStateTransition t)
        {
            t.hasExitTime = false; t.exitTime = 0f; t.hasFixedDuration = true; t.duration = 0f; t.offset = 0f; t.canTransitionToSelf = false;
        }

        private static AnimationClip CreateClip(string path, bool loop = false)
        {
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            bool isNew = clip == null;
            if (isNew) clip = new AnimationClip();
            else clip.ClearCurves();

            clip.frameRate = 60f;
            var settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = loop;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            if (isNew) AssetDatabase.CreateAsset(clip, path);
            EditorUtility.SetDirty(clip);
            return clip;
        }

        private static void SetFloat(AnimationClip clip, string path, Type type, string prop, float val, float duration = 0.0166667f)
        {
            if (string.IsNullOrEmpty(path)) return;
            var curve = new AnimationCurve(new Keyframe(0f, val), new Keyframe(duration, val));
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(path, type, prop), curve);
            EditorUtility.SetDirty(clip);
        }

        private static void SetMatRef(AnimationClip clip, string path, Type rendererType, int slot, Material mat)
        {
            if (string.IsNullOrEmpty(path) || mat == null) return;
            var keys = new[]
            {
                new ObjectReferenceKeyframe { time = 0f, value = mat },
                new ObjectReferenceKeyframe { time = 0.0166667f, value = mat },
            };
            AnimationUtility.SetObjectReferenceCurve(clip, EditorCurveBinding.PPtrCurve(path, rendererType, $"m_Materials.Array.data[{slot}]"), keys);
            EditorUtility.SetDirty(clip);
        }

        private static AnimationClip MakeConstFloatClip(string path, string targetPath, Type type, string prop, float val, float duration = 0.0166667f)
        {
            var clip = CreateClip(path);
            SetFloat(clip, targetPath, type, prop, val, duration);
            return clip;
        }
    }
}
