using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEngine;
using VRC.Dynamics;
using VRC.SDK3.Avatars.Components;
using VRC.SDK3.Dynamics.Constraint.Components;
using VRC.SDK3.Dynamics.Contact.Components;

namespace PocketMiner.Editor
{
    /// <summary>
    /// PocketMiner v2.0 を Modular Avatar でアバターへ導入・更新するための Unity Editor ツール。
    /// PCVR / Quest 自動切替、7設備ピボット・VFX・PC専用AudioSource・9ゾーン指タッチ判定を一括構成する。
    /// </summary>
    public class PocketMinerAvatarSetup : EditorWindow
    {
        public const string ProductVersion = "v4.2";
        private const string RootName = "PocketMiner";
        private const string PcTabletPath = "Assets/PocketMiner/Models/PC/tablet_v5_PC.fbx";
        private const string PcFactoryPath = "Assets/PocketMiner/Models/PC/factory_v13_PC.fbx";
        private const string QuestTabletPath = "Assets/PocketMiner/Models/Quest/tablet_v5_Quest.fbx";
        private const string QuestFactoryPath = "Assets/PocketMiner/Models/Quest/factory_v3_Quest.fbx";
        private const string AudioDir = "Assets/PocketMiner/Audio";

        private GameObject targetAvatar;
        private int platformMode = 0; // 0 = 自動, 1 = PCVR 固定, 2 = Quest 固定
        private string lastReport = "";
        private MessageType lastReportType = MessageType.Info;

        private static readonly string[] PlatformChoices =
        {
            "現在の Build Target に合わせる (自動)",
            "PCVR (Windows) 用モデル・音声・VFX",
            "Quest (Android) 用軽量モデル (音声なし)"
        };

        [MenuItem("Tools/PocketMiner/選択中のアバターに追加 (v4.2)", false, 100)]
        public static void OpenWindow()
        {
            var win = GetWindow<PocketMinerAvatarSetup>("PocketMiner 導入ツール " + ProductVersion);
            win.minSize = new Vector2(460, 440);
            win.DetectSelection();
            win.Show();
        }

        [MenuItem("PocketMiner/アバターに一括セットアップ", false, 10)]
        public static void Setup()
        {
            var root = Selection.activeGameObject;
            if (root == null)
            {
                EditorUtility.DisplayDialog("PocketMiner", "Hierarchy 上でアバターのルートを選択してから実行してください。", "OK");
                return;
            }
            InstallToAvatar(root, IsQuestBuildTarget(), interactive: true);
        }

        private void OnSelectionChange()
        {
            DetectSelection();
            Repaint();
        }

        private void DetectSelection()
        {
            if (Selection.activeGameObject == null) return;
            var desc = Selection.activeGameObject.GetComponentInParent<VRCAvatarDescriptor>();
            targetAvatar = desc != null ? desc.gameObject : Selection.activeGameObject;
        }

        private void OnGUI()
        {
            EditorGUILayout.Space(8);
            EditorGUILayout.LabelField("POCKET MINER — アバター導入セットアップ (" + ProductVersion + ")", EditorStyles.boldLabel);
            bool effectiveQuest = platformMode == 0 ? IsQuestBuildTarget() : (platformMode == 2);
            EditorGUILayout.LabelField("適用ターゲット: " + (effectiveQuest ? "Quest / Android 版 (軽量・Audio 0)" : "PCVR (Windows) 版 (フル演出・効果音付)"), EditorStyles.miniLabel);
            EditorGUILayout.Space(6);

            targetAvatar = (GameObject)EditorGUILayout.ObjectField("対象アバター", targetAvatar, typeof(GameObject), true);
            platformMode = EditorGUILayout.Popup("ビルド環境", platformMode, PlatformChoices);

            EditorGUILayout.Space(4);
            EditorGUILayout.HelpBox(
                "v4.2 主なコンテンツ:\n" +
                "・資金と収入を万・億・兆などの単位で表示\n" +
                "・$1→100桁の資金 1000時間バランス＆3階層転生 (惑星→◆シャード→★次元超越)\n" +
                "・電力グリッド(停電/過負荷1.58倍)・60秒鉱脈イベント・納品契約・14鉱区42件の地質調査\n" +
                "・4区間12作戦の遠征・3種類の基地設備\n" +
                "・人差し指でタップするとボタンの端が緑に点灯",
                MessageType.None);

            EditorGUILayout.Space(8);
            if (GUILayout.Button("1. 依存関係・パラメータ容量の事前検査", GUILayout.Height(26)))
                RunPreflight(effectiveQuest);

            EditorGUILayout.Space(4);
            GUI.enabled = targetAvatar != null;
            if (GUILayout.Button("2. 選択中のアバターに追加 / 更新する", GUILayout.Height(36)))
            {
                if (InstallToAvatar(targetAvatar, effectiveQuest, interactive: false))
                {
                    RunPreflight(effectiveQuest);
                    lastReport = "v4.2 のセットアップが完了しました。ビルド時に Modular Avatar がアバターに組み込みます。\n" + lastReport;
                    lastReportType = MessageType.Info;
                }
            }

            EditorGUILayout.Space(4);
            if (GUILayout.Button("アバターから取り外す", GUILayout.Height(24)))
            {
                UninstallFromAvatar(targetAvatar);
                lastReport = "PocketMiner をアバターから取り外しました。";
                lastReportType = MessageType.Info;
            }
            GUI.enabled = true;

            if (!string.IsNullOrEmpty(lastReport))
            {
                EditorGUILayout.Space(8);
                EditorGUILayout.HelpBox(lastReport, lastReportType);
            }
        }

        private void RunPreflight(bool isQuest)
        {
            var issues = new List<string>();
            if (targetAvatar == null)
            {
                issues.Add("対象アバターが選択されていません。");
            }
            else
            {
                var anim = targetAvatar.GetComponent<Animator>();
                if (anim == null || !anim.isHuman)
                    issues.Add("対象アバターに Humanoid Animator が見つかりません。");
                var desc = targetAvatar.GetComponent<VRCAvatarDescriptor>();
                if (desc != null && desc.expressionParameters != null)
                {
                    int curBits = desc.expressionParameters.CalcTotalCost();
                    int pmBits = PocketMinerGenerator.ComputeSyncedBits();
                    bool hasFury = AppDomain.CurrentDomain.GetAssemblies()
                        .Any(a => a.GetName().Name.IndexOf("VRCFury", StringComparison.OrdinalIgnoreCase) >= 0);
                    if (curBits + pmBits > 256 && !hasFury)
                        issues.Add($"同期パラメータ合計 ({curBits} + {pmBits} = {curBits + pmBits} bit) が VRChat 上限 256 bit を超えます。");
                }
            }
            if (!HasModularAvatar())
                issues.Add("Modular Avatar が見つかりません。VCC で導入してください。");

            if (issues.Count > 0)
            {
                lastReport = "確認事項:\n- " + string.Join("\n- ", issues);
                lastReportType = MessageType.Warning;
            }
            else
            {
                lastReport = $"事前検査 OK！ ({(isQuest ? "Quest" : "PCVR")} モード / 同期消費: {PocketMinerGenerator.ComputeSyncedBits()} / 256 bit)";
                lastReportType = MessageType.Info;
            }
        }

        public static bool IsQuestBuildTarget()
        {
            var t = EditorUserBuildSettings.activeBuildTarget;
            return t == BuildTarget.Android || t == BuildTarget.iOS;
        }

        private static bool HasModularAvatar()
        {
            return FindType("nadena.dev.modular_avatar.core.ModularAvatarBoneProxy") != null
                && FindType("nadena.dev.modular_avatar.core.ModularAvatarMergeAnimator") != null
                && FindType("nadena.dev.modular_avatar.core.ModularAvatarParameters") != null
                && FindType("nadena.dev.modular_avatar.core.ModularAvatarMenuInstaller") != null;
        }

        private static Type FindType(string fullName)
        {
            foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
            {
                var t = asm.GetType(fullName, throwOnError: false);
                if (t != null) return t;
            }
            return null;
        }

        private static void SetMember(object obj, string name, object value)
        {
            if (obj == null) return;
            var t = obj.GetType();
            var f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            if (f != null) { f.SetValue(obj, ConvertForMember(f.FieldType, value)); return; }
            var p = t.GetProperty(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            if (p != null && p.CanWrite) p.SetValue(obj, ConvertForMember(p.PropertyType, value));
        }

        private static object ConvertForMember(Type memberType, object value)
        {
            if (value == null) return null;
            if (memberType.IsInstanceOfType(value)) return value;
            if (memberType.IsEnum)
                return value is string s ? Enum.Parse(memberType, s) : Enum.ToObject(memberType, Convert.ToInt32(value));
            return value;
        }

        public static void UninstallFromAvatar(GameObject root)
        {
            if (root == null) return;
            var old = root.transform.Find(RootName);
            if (old != null) Undo.DestroyObjectImmediate(old.gameObject);
        }

        public static bool InstallToAvatar(GameObject root, bool isQuest, bool interactive = false)
        {
            if (root == null) return false;

            var maBoneProxy = FindType("nadena.dev.modular_avatar.core.ModularAvatarBoneProxy");
            var maMergeAnimator = FindType("nadena.dev.modular_avatar.core.ModularAvatarMergeAnimator");
            var maParameters = FindType("nadena.dev.modular_avatar.core.ModularAvatarParameters");
            var maMenuInstaller = FindType("nadena.dev.modular_avatar.core.ModularAvatarMenuInstaller");
            if (maBoneProxy == null || maMergeAnimator == null || maParameters == null || maMenuInstaller == null)
            {
                string msg = "Modular Avatar が見つかりません。VCC で Modular Avatar を先に導入してください。";
                if (interactive) EditorUtility.DisplayDialog("PocketMiner", msg, "OK");
                else Debug.LogError("[PocketMiner] " + msg);
                return false;
            }

            UninstallFromAvatar(root);
            PocketMinerMaterials.EnsureAllMaterials();

            var pm = new GameObject(RootName);
            Undo.RegisterCreatedObjectUndo(pm, "PocketMiner v2 setup");
            pm.transform.SetParent(root.transform, false);

            var timerNode = new GameObject(PocketMinerGenerator.TimerNodeName);
            timerNode.transform.SetParent(pm.transform, false);

            string tabletPath = isQuest ? QuestTabletPath : PcTabletPath;
            string factoryPath = isQuest ? QuestFactoryPath : PcFactoryPath;

            bool leftTip = AddIndexTip(root, pm.transform, maBoneProxy, true);
            bool rightTip = AddIndexTip(root, pm.transform, maBoneProxy, false);

            // --- Tablet: 3 mounts with 9-zone precision touch receivers ---
            var mountL = CreateTabletMount(pm.transform, maBoneProxy, "TabletMount_L", HumanBodyBones.LeftHand,
                new Vector3(0.01f, 0.03f, 0.02f), new Vector3(90f, 0f, 0f), tabletPath, leftTip, rightTip);
            var mountR = CreateTabletMount(pm.transform, maBoneProxy, "TabletMount_R", HumanBodyBones.RightHand,
                new Vector3(-0.01f, 0.03f, 0.02f), new Vector3(90f, 0f, 0f), tabletPath, leftTip, rightTip);
            var mountH = CreateTabletMount(pm.transform, maBoneProxy, "TabletMount_Holster", HumanBodyBones.Hips,
                new Vector3(0.16f, -0.05f, 0.05f), new Vector3(0f, 0f, -15f), tabletPath, leftTip, rightTip);

            mountL.SetActive(true);
            mountR.SetActive(false);
            mountH.SetActive(false);

            // --- Factory: 1 instance + 4 anchors + Parent/Scale Constraints + TapSensor + VFX ---
            var anchors = new List<Transform>
            {
                CreateFactoryAnchor(pm.transform, maBoneProxy, "FactoryAnchor_Foot", HumanBodyBones.Hips, new Vector3(0f, -0.88f, 0.38f), 1.0f),
                CreateFactoryAnchor(pm.transform, maBoneProxy, "FactoryAnchor_Side", HumanBodyBones.Hips, new Vector3(0.55f, -0.88f, 0.15f), 1.8f),
                CreateFactoryAnchor(pm.transform, maBoneProxy, "FactoryAnchor_Head", HumanBodyBones.Head, new Vector3(0.28f, 0.10f, 0.05f), 0.45f),
                CreateFactoryAnchor(pm.transform, maBoneProxy, "FactoryAnchor_Palm", HumanBodyBones.RightHand, new Vector3(0f, 0.04f, 0.03f), 0.30f),
            };

            var factory = InstantiateModel(factoryPath, "Factory", pm.transform);
            if (factory != null)
            {
                foreach (string station in PocketMinerExpeditions.Stations)
                {
                    var wing = InstantiateModel("Assets/PocketMiner/Models/" + station + ".obj", station, factory.transform);
                    if (wing == null) throw new InvalidOperationException("遠征基地モデルを読み込めません: " + station);
                    wing.transform.localPosition = new Vector3(0.04f, 0f, -0.39f);
                    wing.SetActive(false);
                }
                OrganizeAnimatedPivots(factory);
                AddFactoryConstraints(factory, anchors);
                AddTapSensor(factory);
                AddFactoryVfx(factory, isQuest);
                InitializeFactoryPartDefaults(factory);
            }

            if (!isQuest)
                AddAudioNodes(pm.transform);

            PocketMinerMaterials.ApplyMaterials(pm, isQuest);

            var topMenu = PocketMinerMenuGenerator.GenerateMenu();
            PocketMinerGenerator.GenerateForHierarchy(pm, isQuest, out _, out var fxController);

            if (factory != null) factory.SetActive(false);

            var merge = pm.AddComponent(maMergeAnimator);
            SetMember(merge, "animator", fxController);
            SetMember(merge, "layerType", VRCAvatarDescriptor.AnimLayerType.FX);
            SetMember(merge, "pathMode", 0);
            SetMember(merge, "mergeAnimatorMode", 0);
            SetMember(merge, "matchAvatarWriteDefaults", true);
            SetMember(merge, "deleteAttachedAnimator", true);
            EditorUtility.SetDirty(merge);

            var mp = pm.AddComponent(maParameters);
            PopulateMaParameters(mp);
            EditorUtility.SetDirty(mp);

            var installer = pm.AddComponent(maMenuInstaller);
            SetMember(installer, "menuToAppend", topMenu);
            EditorUtility.SetDirty(installer);

            Selection.activeGameObject = pm;
            Debug.Log($"[PocketMiner] v4.2 {(isQuest ? "Quest" : "PCVR")} セットアップ完了 (同期ビット: {PocketMinerGenerator.ComputeSyncedBits()}/256)。");
            return true;
        }

        private static GameObject CreateTabletMount(
            Transform parent, Type maBoneProxy, string name, HumanBodyBones bone,
            Vector3 pos, Vector3 rot, string tabletPath, bool leftTip, bool rightTip)
        {
            var mount = new GameObject(name);
            Undo.RegisterCreatedObjectUndo(mount, "PocketMiner tablet mount");
            mount.transform.SetParent(parent, false);
            var proxy = mount.AddComponent(maBoneProxy);
            SetMember(proxy, "boneReference", bone);
            SetMember(proxy, "attachmentMode", 1);

            var grip = new GameObject("GripAdjust");
            grip.transform.SetParent(mount.transform, false);
            grip.transform.localPosition = pos;
            grip.transform.localRotation = Quaternion.Euler(rot);

            var tablet = InstantiateModel(tabletPath, "Tablet", grip.transform);
            if (tablet != null)
                AddTabletTouchZones(tablet, bone, leftTip, rightTip);
            return mount;
        }

        private static bool AddIndexTip(GameObject avatar, Transform pm, Type proxyType, bool left)
        {
            var animator = avatar.GetComponent<Animator>();
            if (animator == null || !animator.isHuman) return false;
            var bone = left ? HumanBodyBones.LeftIndexDistal : HumanBodyBones.RightIndexDistal;
            var tip = animator.GetBoneTransform(bone);
            if (tip == null) return false;
            var middle = animator.GetBoneTransform(left ? HumanBodyBones.LeftIndexIntermediate : HumanBodyBones.RightIndexIntermediate);
            Vector3 extension = middle == null ? Vector3.zero : (tip.position - middle.position) * 0.7f;
            // Many rigs include a non-humanoid end bone exactly at the fingertip.
            if (tip.childCount == 1)
            {
                Vector3 toEnd = tip.GetChild(0).position - tip.position;
                if (toEnd.magnitude > 0.001f && toEnd.magnitude < 2f * Mathf.Max(0.008f, extension.magnitude))
                    extension = toEnd;
            }
            string tag = left ? "PocketMinerIndexL" : "PocketMinerIndexR";
            var anchor = new GameObject(tag);
            anchor.transform.SetParent(pm, false);
            var proxy = anchor.AddComponent(proxyType);
            SetMember(proxy, "boneReference", bone);
            SetMember(proxy, "attachmentMode", 1);
            var sender = anchor.AddComponent<VRCContactSender>();
            sender.localOnly = true;
            sender.position = tip.InverseTransformVector(extension);
            sender.radius = 0.0035f / Mathf.Max(0.0001f, Mathf.Abs(tip.lossyScale.x));
            sender.collisionTags = new List<string> { tag };
            EditorUtility.SetDirty(sender);
            return true;
        }

        private static void AddTabletTouchZones(GameObject tablet, HumanBodyBones mountBone, bool leftTip, bool rightTip)
        {
            // Derive the touch plane from the actual imported display meshes. FBX empty
            // markers can be stripped or have a different pivot under model import.
            Transform face = tablet.transform;
            Vector3 Center(string name)
            {
                var cell = face.Find(name);
                if (cell == null || !cell.TryGetComponent<MeshFilter>(out var mesh))
                    throw new InvalidOperationException("タブレットの基準面が見つかりません: " + name);
                return face.InverseTransformPoint(cell.TransformPoint(mesh.sharedMesh.bounds.center));
            }
            Vector3 money = Center("Tab_MoneyMant");
            Vector3 right = (Center("Tab_IncMant") - money) / 232f;
            Vector3 down = (Center("Tab_ShardNum") - money + right * 121.5f) / 44f;
            Vector3 normal = Vector3.Cross(right, down).normalized;
            var zones = new GameObject("TouchZones").transform;
            zones.SetParent(face, false);
            var tags = new List<string>();
            if (mountBone != HumanBodyBones.LeftHand) tags.Add(leftTip ? "PocketMinerIndexL" : "FingerIndexL");
            if (mountBone != HumanBodyBones.RightHand) tags.Add(rightTip ? "PocketMinerIndexR" : "FingerIndexR");
            var light = GameObject.CreatePrimitive(PrimitiveType.Cube);
            light.name = "TouchLight";
            DestroyImmediate(light.GetComponent<Collider>());
            light.transform.SetParent(zones, false);
            light.transform.localRotation = Quaternion.LookRotation(normal, down);
            light.transform.localScale = new Vector3(42 * right.magnitude, 6 * down.magnitude, 0.0006f);
            light.SetActive(false);

            void Zone(string name, float x, float y, float width, float height)
            {
                var z = new GameObject(name).transform;
                z.SetParent(zones, false);
                z.localPosition = money + right * (x - 294.5f) + down * (y - 34f) + normal * 0.003f;
                z.localRotation = Quaternion.LookRotation(normal, down);
                var receiver = z.gameObject.AddComponent<VRCContactReceiver>();
                receiver.shapeType = ContactBase.ShapeType.Box;
                receiver.size = new Vector3(width * right.magnitude, height * down.magnitude, 0.012f);
                receiver.parameter = name;
                receiver.receiverType = ContactReceiver.ReceiverType.Constant;
                receiver.allowSelf = true;
                receiver.allowOthers = false;
                receiver.localOnly = true;
                receiver.collisionTags = new List<string>(tags);
                EditorUtility.SetDirty(receiver);
            }
            for (int i = 0; i < 5; i++) Zone($"Touch_Tab{i}", 133 + i * 252, 751, 224, 66);
            for (int i = 0; i < 4; i++) Zone($"Touch_Act{i}", 1067, 186 + i * 140, 344, 106);
        }

        private static Transform CreateFactoryAnchor(
            Transform parent, Type maBoneProxy, string name, HumanBodyBones bone,
            Vector3 pos, float scale)
        {
            var anchor = new GameObject(name);
            Undo.RegisterCreatedObjectUndo(anchor, "PocketMiner factory anchor");
            anchor.transform.SetParent(parent, false);
            var proxy = anchor.AddComponent(maBoneProxy);
            SetMember(proxy, "boneReference", bone);
            SetMember(proxy, "attachmentMode", 1);

            var adjust = new GameObject("PositionAdjust");
            adjust.transform.SetParent(anchor.transform, false);
            adjust.transform.localPosition = pos;
            adjust.transform.localScale = Vector3.one * scale;

            var user = new GameObject("UserAdjust");
            user.transform.SetParent(adjust.transform, false);
            return user.transform;
        }

        private static void WrapPartsWithPivot(GameObject factory, string pivotName, string animName, Func<string, bool> matchFn, string centerObjName = null)
        {
            var parts = new List<Transform>();
            Transform centerTr = null;
            foreach (Transform tr in factory.GetComponentsInChildren<Transform>(true))
            {
                if (tr == factory.transform) continue;
                if (matchFn(tr.name))
                {
                    parts.Add(tr);
                    if (centerObjName != null && tr.name == centerObjName)
                        centerTr = tr;
                }
            }
            if (parts.Count == 0) return;

            var pivot = new GameObject(pivotName);
            pivot.transform.SetParent(factory.transform, false);

            Vector3 pivotWorldPos = factory.transform.position;
            Transform refTr = centerTr ?? parts[0];
            if (refTr.TryGetComponent<Renderer>(out var rnd))
                pivotWorldPos = rnd.bounds.center;
            else
            {
                var rnds = parts.Select(p => p.GetComponent<Renderer>()).Where(r => r != null).ToList();
                if (rnds.Count > 0)
                {
                    Bounds b = rnds[0].bounds;
                    for (int i = 1; i < rnds.Count; i++) b.Encapsulate(rnds[i].bounds);
                    pivotWorldPos = b.center;
                }
                else
                {
                    pivotWorldPos = refTr.position;
                }
            }

            pivot.transform.position = pivotWorldPos;
            pivot.transform.rotation = factory.transform.rotation;

            var anim = new GameObject(animName);
            anim.transform.SetParent(pivot.transform, false);
            anim.transform.localPosition = Vector3.zero;
            anim.transform.localRotation = Quaternion.identity;
            anim.transform.localScale = Vector3.one;

            foreach (var p in parts)
                p.SetParent(anim.transform, true);
        }

        private static void OrganizeAnimatedPivots(GameObject factory)
        {
            WrapPartsWithPivot(factory, "DronePivot", "DroneAnim", n => n.StartsWith("Drone", StringComparison.Ordinal), "DroneBody");
            WrapPartsWithPivot(factory, "Drone2Pivot", "Drone2Anim", n => n.StartsWith("V2_Drone2_", StringComparison.Ordinal), "V2_Drone2_Body");
            WrapPartsWithPivot(factory, "Drone3Pivot", "Drone3Anim", n => n.StartsWith("V2_Drone3_", StringComparison.Ordinal), "V2_Drone3_Body");
            WrapPartsWithPivot(factory, "DrillPivot", "DrillAnim", n => n == "Drill" || n.StartsWith("PQ_Drill_Flute", StringComparison.Ordinal), "Drill");
            WrapPartsWithPivot(factory, "LabDishPivot", "LabDishAnim", n => n == "V2_Lab_Dish");
            WrapPartsWithPivot(factory, "PortalOuterPivot", "PortalOuterAnim", n => n == "V2_Portal_RingOuter");
            WrapPartsWithPivot(factory, "PortalInnerPivot", "PortalInnerAnim", n => n == "V2_Portal_RingInner");
            WrapPartsWithPivot(factory, "PortalCorePivot", "PortalCoreAnim", n => n == "V2_Portal_Core");
            WrapPartsWithPivot(factory, "PrideCrownPivot", "PrideCrownAnim", n => n == "V2_Pride_Crown");
        }

        private static void AddFactoryConstraints(GameObject factory, List<Transform> anchors)
        {
            var pc = factory.AddComponent<VRCParentConstraint>();
            for (int i = 0; i < anchors.Count; i++)
                pc.Sources.Add(new VRCConstraintSource(anchors[i], i == 0 ? 1f : 0f, Vector3.zero, Vector3.zero));
            pc.FreezeToWorld = false;
            pc.RebakeOffsetsWhenUnfrozen = false;
            pc.Locked = true;
            pc.IsActive = true;
            EditorUtility.SetDirty(pc);

            var sc = factory.AddComponent<VRCScaleConstraint>();
            for (int i = 0; i < anchors.Count; i++)
                sc.Sources.Add(new VRCConstraintSource(anchors[i], i == 0 ? 1f : 0f, Vector3.zero, Vector3.zero));
            sc.FreezeToWorld = false;
            sc.RebakeOffsetsWhenUnfrozen = false;
            sc.Locked = true;
            sc.IsActive = true;
            EditorUtility.SetDirty(sc);
        }

        private static void AddTapSensor(GameObject factory)
        {
            var sensor = new GameObject("TapSensor");
            Undo.RegisterCreatedObjectUndo(sensor, "PocketMiner tap sensor");
            sensor.transform.SetParent(factory.transform, false);
            sensor.transform.localPosition = new Vector3(0f, 0.14f, 0f);

            var rec = sensor.AddComponent<VRCContactReceiver>();
            rec.shapeType = ContactBase.ShapeType.Sphere;
            rec.radius = 0.36f;
            rec.position = Vector3.zero;
            rec.parameter = "PM_Tap";
            rec.receiverType = ContactReceiver.ReceiverType.Constant;
            rec.allowSelf = false;
            rec.allowOthers = true;
            rec.localOnly = true;
            rec.collisionTags = new List<string> { "Hand", "Finger" };
            EditorUtility.SetDirty(rec);
        }

        private static void AddFactoryVfx(GameObject factory, bool isQuest)
        {
            var vfxRoot = new GameObject("VFX");
            vfxRoot.transform.SetParent(factory.transform, false);

            Vector3 WorldBoundsCenterOrDefault(string objName, Vector3 offset, Vector3 fallbackLocal)
            {
                var tr = factory.transform.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == objName);
                if (tr != null && tr.TryGetComponent<Renderer>(out var rnd))
                    return factory.transform.InverseTransformPoint(rnd.bounds.center + offset);
                return fallbackLocal;
            }

            void MakePs(string name, Vector3 localPos, string pcMat, string qMat, Color startCol, float rate, float speed, float size, float life, int maxP, float shapeRad, bool burstOnce = false)
            {
                var go = new GameObject(name);
                go.transform.SetParent(vfxRoot.transform, false);
                go.transform.localPosition = localPos;
                var ps = go.AddComponent<ParticleSystem>();
                var main = ps.main;
                main.duration = burstOnce ? 0.6f : 2.0f;
                main.loop = !burstOnce;
                main.playOnAwake = true;
                main.startLifetime = life;
                main.startSpeed = speed;
                main.startSize = size;
                main.startColor = startCol;
                main.maxParticles = maxP;
                main.simulationSpace = ParticleSystemSimulationSpace.Local;

                var em = ps.emission;
                em.enabled = true;
                if (burstOnce)
                {
                    em.rateOverTime = 0f;
                    em.SetBursts(new[] { new ParticleSystem.Burst(0f, (short)maxP) });
                }
                else
                {
                    em.rateOverTime = rate;
                }

                var sh = ps.shape;
                sh.enabled = true;
                sh.shapeType = ParticleSystemShapeType.Sphere;
                sh.radius = shapeRad;

                var psr = go.GetComponent<ParticleSystemRenderer>();
                psr.sharedMaterial = PocketMinerMaterials.LoadMat(isQuest, isQuest ? qMat : pcMat);
                go.SetActive(false);
            }

            Vector3 smokePos = WorldBoundsCenterOrDefault("ChimneyCap", new Vector3(0f, 0.015f, 0f), new Vector3(-0.24f, 0.26f, -0.14f));
            Vector3 sparkPos = WorldBoundsCenterOrDefault("Drill", Vector3.zero, new Vector3(0.19f, 0.02f, -0.12f));
            Vector3 centerPos = WorldBoundsCenterOrDefault("Floor", new Vector3(0f, 0.16f, 0f), new Vector3(0f, 0.16f, 0f));

            MakePs("VFX_ChimneySmoke", smokePos, "VFX_Smoke", "PM_Q_VFX_Smoke", new Color(0.85f, 0.88f, 0.92f, 0.45f), isQuest ? 3f : 5f, 0.045f, 0.032f, 1.8f, isQuest ? 6 : 12, 0.012f);
            MakePs("VFX_DrillSparks", sparkPos, "VFX_Spark", "PM_Q_VFX_Spark", new Color(1.0f, 0.72f, 0.20f, 0.95f), isQuest ? 4f : 8f, 0.07f, 0.014f, 0.5f, isQuest ? 6 : 14, 0.015f);
            MakePs("VFX_FriendHearts", centerPos + Vector3.up * 0.05f, "VFX_Heart", "PM_Q_VFX_Heart", new Color(1.0f, 0.48f, 0.80f, 0.95f), isQuest ? 4f : 8f, 0.075f, 0.034f, 1.3f, isQuest ? 6 : 16, 0.22f);
            MakePs("VFX_EventBurst", centerPos, "VFX_Spark", "PM_Q_VFX_Spark", new Color(0.35f, 0.95f, 1.0f, 0.98f), 0f, 0.14f, 0.024f, 0.55f, isQuest ? 8 : 18, 0.06f, burstOnce: true);
        }

        private static void AddAudioNodes(Transform pmRoot)
        {
            var audioRoot = new GameObject("Audio");
            audioRoot.transform.SetParent(pmRoot, false);

            void MakeSrc(string nodeName, string wavName, bool loop, float vol, float maxDist)
            {
                var go = new GameObject(nodeName);
                go.transform.SetParent(audioRoot.transform, false);
                var src = go.AddComponent<AudioSource>();
                src.clip = AssetDatabase.LoadAssetAtPath<AudioClip>($"{AudioDir}/{wavName}");
                src.loop = loop;
                src.playOnAwake = true;
                src.spatialBlend = 1.0f;
                src.minDistance = 0.2f;
                src.maxDistance = maxDist;
                src.rolloffMode = AudioRolloffMode.Logarithmic;
                src.volume = vol;
                go.SetActive(false);
            }

            MakeSrc("Audio_Hum", "pm_sfx_hum_loop.wav", loop: true, vol: 0.08f, maxDist: 3.5f);
            MakeSrc("Audio_Buy", "pm_sfx_buy.wav", loop: false, vol: 0.28f, maxDist: 4.5f);
            MakeSrc("Audio_Coin", "pm_sfx_coin.wav", loop: false, vol: 0.25f, maxDist: 4.5f);
            MakeSrc("Audio_Prestige", "pm_sfx_prestige.wav", loop: false, vol: 0.34f, maxDist: 6.0f);
        }

        private static void InitializeFactoryPartDefaults(GameObject factory)
        {
            foreach (Transform tr in factory.GetComponentsInChildren<Transform>(true))
            {
                string n = tr.name;
                if (n.StartsWith("TS1_", StringComparison.Ordinal) ||
                    n.StartsWith("TS2_", StringComparison.Ordinal) ||
                    n.StartsWith("TS5_", StringComparison.Ordinal) ||
                    n.StartsWith("TSF_", StringComparison.Ordinal) ||
                    n.StartsWith("TS7_", StringComparison.Ordinal) ||
                    n.StartsWith("TS8_", StringComparison.Ordinal) ||
                    n.StartsWith("TS9_", StringComparison.Ordinal) ||
                    n.StartsWith("TS10_", StringComparison.Ordinal) ||
                    n.StartsWith("T1_", StringComparison.Ordinal) ||
                    n.StartsWith("T2_", StringComparison.Ordinal) ||
                    n.StartsWith("T3_", StringComparison.Ordinal) ||
                    n.StartsWith("V2_Storage_", StringComparison.Ordinal) ||
                    (n.StartsWith("V2_Lab_", StringComparison.Ordinal) && n != "V2_Lab_Dish") ||
                    n == "LabDishPivot" || n == "Drone2Pivot" || n == "Drone3Pivot" ||
                    (n.StartsWith("V2_Portal_", StringComparison.Ordinal) &&
                     n != "V2_Portal_RingOuter" && n != "V2_Portal_RingInner" && n != "V2_Portal_Core") ||
                    n == "PortalOuterPivot" || n == "PortalInnerPivot" || n == "PortalCorePivot" ||
                    (n.StartsWith("V2_Pride_", StringComparison.Ordinal) && n != "V2_Pride_Crown") ||
                    n == "PrideCrownPivot")
                {
                    tr.gameObject.SetActive(false);
                }
                else if (n.StartsWith("V2_OreSpec_", StringComparison.Ordinal))
                {
                    tr.gameObject.SetActive(n == "V2_OreSpec_0");
                }
                else if (n.StartsWith("V2_Trophy_", StringComparison.Ordinal) && n.Length == 11 && char.IsDigit(n[10]))
                {
                    tr.gameObject.SetActive(n == "V2_Trophy_0");
                }
                else if (n.StartsWith("SC_Gem", StringComparison.Ordinal) && n.Length == 7 && char.IsDigit(n[6]))
                {
                    tr.gameObject.SetActive(n == "SC_Gem0");
                }
            }
        }

        private static void PopulateMaParameters(Component mp)
        {
            var paramsField = mp.GetType().GetField("parameters", BindingFlags.Public | BindingFlags.Instance);
            if (paramsField == null) return;
            var list = paramsField.GetValue(mp) as IList;
            if (list == null) return;
            list.Clear();

            Type cfgType = paramsField.FieldType.IsGenericType
                ? paramsField.FieldType.GetGenericArguments()[0]
                : FindType("nadena.dev.modular_avatar.core.ParameterConfig");
            if (cfgType == null) return;

            void AddEntry(string name, int syncTypeInt, float defVal, bool saved, bool localOnly)
            {
                object cfg = Activator.CreateInstance(cfgType);
                SetMember(cfg, "nameOrPrefix", name);
                SetMember(cfg, "syncType", syncTypeInt);
                SetMember(cfg, "localOnly", localOnly);
                SetMember(cfg, "defaultValue", defVal);
                SetMember(cfg, "saved", saved);
                SetMember(cfg, "hasExplicitDefaultValue", true);
                list.Add(cfg);
            }

            foreach (var d in PocketMinerGenerator.Defs)
                AddEntry(d.name, 1, d.def, d.saved, !d.synced);
            foreach (var d in PocketMinerGenerator.BoolDefs)
                AddEntry(d.name, 3, d.def ? 1f : 0f, d.saved, !d.synced);
            foreach (var d in PocketMinerGenerator.FloatDefs)
                AddEntry(d.name, 2, d.def, d.saved, !d.synced);
        }

        private static GameObject InstantiateModel(string path, string name, Transform parent)
        {
            var src = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (src == null)
            {
                Debug.LogWarning("[PocketMiner] モデルが見つかりません: " + path);
                return null;
            }
            var go = PrefabUtility.InstantiatePrefab(src, parent) as GameObject;
            if (go == null) go = Instantiate(src, parent);
            if (PrefabUtility.IsPartOfPrefabInstance(go))
                PrefabUtility.UnpackPrefabInstance(go, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            go.name = name;
            go.transform.localPosition = Vector3.zero;
            go.transform.localRotation = Quaternion.identity;
            go.transform.localScale = Vector3.one;
            return go;
        }
    }
}
