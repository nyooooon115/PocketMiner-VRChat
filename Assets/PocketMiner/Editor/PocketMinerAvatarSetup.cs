// PocketMinerAvatarSetup.cs
// POCKET MINER を Modular Avatar で「ぽん付け」できるようにする Unity Editor ツール。
// 使い方: アバターのルートを選択して メニュー PocketMiner/アバターに一括セットアップ を実行。
// Modular Avatar 本体への参照はリフレクション経由なので、MA 未導入でもコンパイルは通り、
// 実行時に MA が無い場合はその旨を表示して止まる。
// Unity コンパイル・実機動作は未検証 (VM には Unity が無いため)。
using System;
using System.Reflection;
using UnityEditor;
using UnityEngine;

namespace PocketMiner.Editor
{
    public static class PocketMinerAvatarSetup
    {
        const string RootName = "PocketMiner";
        const string TabletPath = "Assets/PocketMiner/Models/PC/tablet_v2_PC.fbx";
        const string FactoryPath = "Assets/PocketMiner/Models/PC/factory_v11_PC.fbx";
        const string FxPath = "Assets/PocketMiner/Animators/PocketMiner_FX.controller";
        const string ParamsPath = "Assets/PocketMiner/Animators/PocketMiner_Params.asset";
        const string MenuPath = "Assets/PocketMiner/Animators/PocketMiner_Menu.asset";

        static Type T(string fullName) => Type.GetType(fullName + ", nadena.dev.modular-avatar.core")
                                       ?? Type.GetType(fullName + ", nadena.dev.modular_avatar.core");

        static void SetProp(object obj, string name, object value)
        {
            var t = obj.GetType();
            var f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            if (f != null) { f.SetValue(obj, value); return; }
            var p = t.GetProperty(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            if (p != null && p.CanWrite) p.SetValue(obj, value);
        }

        [MenuItem("PocketMiner/アバターに一括セットアップ")]
        public static void Setup()
        {
            var root = Selection.activeGameObject;
            if (root == null) { EditorUtility.DisplayDialog("PocketMiner", "アバターのルートを選択してください。", "OK"); return; }
            var maBoneProxy = T("nadena.dev.modular_avatar.core.ModularAvatarBoneProxy");
            var maMergeAnimator = T("nadena.dev.modular_avatar.core.ModularAvatarMergeAnimator");
            var maParameters = T("nadena.dev.modular_avatar.core.ModularAvatarParameters");
            var maMenuInstaller = T("nadena.dev.modular_avatar.core.ModularAvatarMenuInstaller");
            if (maBoneProxy == null || maMergeAnimator == null || maParameters == null || maMenuInstaller == null)
            {
                EditorUtility.DisplayDialog("PocketMiner",
                    "Modular Avatar が見つかりません。VCC で Modular Avatar を先に導入してください。", "OK");
                return;
            }
            var old = root.transform.Find(RootName);
            if (old != null) Undo.DestroyObjectImmediate(old.gameObject);

            var pm = new GameObject(RootName);
            Undo.RegisterCreatedObjectUndo(pm, "PocketMiner setup");
            pm.transform.SetParent(root.transform, false);

            // --- Tablet: 3 mounts (left hand / right hand / holster), each with a GripAdjust node ---
            // 持ち方の切り替えは TabletAttach (0=左手 1=右手 2=ホルスター) を FX レイヤーが見て
            // マウントの有効/無効を切り替える。細かい位置合わせは各 GripAdjust の Transform を
            // Scene ビューでドラッグするだけでよい (モデル本体は原点のまま)。
            CreateTabletMount(pm.transform, maBoneProxy, "TabletMount_L", HumanBodyBones.LeftHand,
                new Vector3(0.01f, 0.03f, 0.02f), new Vector3(90f, 0f, 0f));
            CreateTabletMount(pm.transform, maBoneProxy, "TabletMount_R", HumanBodyBones.RightHand,
                new Vector3(-0.01f, 0.03f, 0.02f), new Vector3(90f, 0f, 0f));
            CreateTabletMount(pm.transform, maBoneProxy, "TabletMount_Holster", HumanBodyBones.Hips,
                new Vector3(0.16f, -0.05f, 0.05f), new Vector3(0f, 0f, -15f));
            // --- Factory: 1 instance + 4 anchors, switched by a VRC Parent Constraint ---
            // 配置プリセット (FactoryPlaceA/B の2bitで選択, 同期):
            //   0 = 足元前方 (Hips), 1 = 横に大きく (Hips, 1.8倍), 2 = 頭の横に浮遊 (Head, 0.45倍), 3 = 手のひら (RightHand, 0.3倍)
            // 位置の微調整は各アンカーの PositionAdjust をドラッグするだけ。
            var anchors = new System.Collections.Generic.List<Transform>();
            anchors.Add(CreateFactoryAnchor(pm.transform, maBoneProxy, "FactoryAnchor_Foot", HumanBodyBones.Hips,
                new Vector3(0f, -0.88f, 0.38f), 1.0f));
            anchors.Add(CreateFactoryAnchor(pm.transform, maBoneProxy, "FactoryAnchor_Side", HumanBodyBones.Hips,
                new Vector3(0.55f, -0.88f, 0.15f), 1.8f));
            anchors.Add(CreateFactoryAnchor(pm.transform, maBoneProxy, "FactoryAnchor_Head", HumanBodyBones.Head,
                new Vector3(0.28f, 0.10f, 0.05f), 0.45f));
            anchors.Add(CreateFactoryAnchor(pm.transform, maBoneProxy, "FactoryAnchor_Palm", HumanBodyBones.RightHand,
                new Vector3(0f, 0.04f, 0.03f), 0.30f));
            var factory = InstantiateModel(FactoryPath, "Factory", pm.transform);
            if (factory != null)
            {
                TryAddParentConstraint(factory, anchors);
                TryAddTapSensor(factory);
            }
            // --- FX Animator merge ---
            var fx = AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>(FxPath);
            if (fx != null)
            {
                var merge = pm.AddComponent(maMergeAnimator) as Component;
                SetProp(merge, "animator", fx);
                SetProp(merge, "layerType", 5); // VRChat LayerType FX = 5 相当 (環境差異あり)
                SetProp(merge, "pathMode", 0);
                SetProp(merge, "matchAvatarWriteDefaults", true);
            }
            // --- Expression Parameters (MA Parameters) ---
            var paramAsset = AssetDatabase.LoadAssetAtPath<ScriptableObject>(ParamsPath);
            if (paramAsset != null)
            {
                var mp = pm.AddComponent(maParameters) as Component;
                SetProp(mp, "parameters", new System.Collections.Generic.List<object>());
                Debug.Log("[PocketMiner] MA Parameters を追加しました。パラメータ一覧は phase1_parameters.json を参照し、必要ならインスペクタで同期/保存を設定してください。");
            }
            // --- Expressions Menu installer ---
            var menu = AssetDatabase.LoadAssetAtPath<ScriptableObject>(MenuPath);
            if (menu != null)
            {
                var installer = pm.AddComponent(maMenuInstaller) as Component;
                SetProp(installer, "menuToAppend", menu);
            }
            Selection.activeGameObject = pm;
            Debug.Log("[PocketMiner] セットアップ完了。Modular Avatar がアップロード時に自動でマージします。位置の微調整は Tablet / Factory の Transform で行ってください。");
        }


        static void CreateTabletMount(Transform parent, Type maBoneProxy, string name, HumanBodyBones bone, Vector3 pos, Vector3 rot)
        {
            var mount = new GameObject(name);
            Undo.RegisterCreatedObjectUndo(mount, "PocketMiner tablet mount");
            mount.transform.SetParent(parent, false);
            var proxy = mount.AddComponent(maBoneProxy) as Component;
            SetProp(proxy, "boneReference", bone);
            var grip = new GameObject("GripAdjust");
            grip.transform.SetParent(mount.transform, false);
            grip.transform.localPosition = pos;
            grip.transform.localRotation = Quaternion.Euler(rot);
            InstantiateModel(TabletPath, "Tablet", grip.transform);
        }


        static Transform CreateFactoryAnchor(Transform parent, Type maBoneProxy, string name, HumanBodyBones bone, Vector3 pos, float scale)
        {
            var anchor = new GameObject(name);
            Undo.RegisterCreatedObjectUndo(anchor, "PocketMiner factory anchor");
            anchor.transform.SetParent(parent, false);
            var proxy = anchor.AddComponent(maBoneProxy) as Component;
            SetProp(proxy, "boneReference", bone);
            var adjust = new GameObject("PositionAdjust");
            adjust.transform.SetParent(anchor.transform, false);
            adjust.transform.localPosition = pos;
            adjust.transform.localScale = Vector3.one * scale;
            // UserAdjust: VR内のメニュー調整 (Fx_AdjX/Y/Z) で Animator が動かすノード。
            // Constraint のソースはこのノードにする。
            var user = new GameObject("UserAdjust");
            user.transform.SetParent(adjust.transform, false);
            return user.transform;
        }

        // VRCParentConstraint をリフレクションで追加し、4アンカーをソースに登録する。
        // SDK の型が見つからない場合は手動手順 (AVATAR_SETUP.md) を案内する。
        static void TryAddParentConstraint(GameObject target, System.Collections.Generic.List<Transform> sources)
        {
            Type constraintType = null;
            foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
            {
                constraintType = asm.GetType("VRC.SDK3.Avatars.Components.VRCParentConstraint");
                if (constraintType != null) break;
            }
            if (constraintType == null)
            {
                Debug.LogWarning("[PocketMiner] VRCParentConstraint が見つかりません。Factory に手動で追加し、" +
                                 "ソースに FactoryAnchor_* の PositionAdjust を登録してください (AVATAR_SETUP.md 参照)。");
                return;
            }
            var comp = target.AddComponent(constraintType) as Component;
            var so = new SerializedObject(comp);
            var sourcesProp = so.FindProperty("Sources");
            if (sourcesProp != null)
            {
                sourcesProp.arraySize = sources.Count;
                for (int i = 0; i < sources.Count; i++)
                {
                    var elem = sourcesProp.GetArrayElementAtIndex(i);
                    var tf = elem.FindPropertyRelative("SourceTransform");
                    var wt = elem.FindPropertyRelative("Weight");
                    if (tf != null) tf.objectReferenceValue = sources[i];
                    if (wt != null) wt.floatValue = (i == 0) ? 1f : 0f;
                }
                so.ApplyModifiedProperties();
            }
            Debug.Log("[PocketMiner] Parent Constraint を追加しました。FX側で FactoryPlaceA/B に応じて " +
                      "Sources の Weight を切り替える配線をしてください (AVATAR_SETUP.md 参照)。");
        }

        // フレンドのタップ反応用センサー (GameDesign/TAP_REACTION.md)。
        // Factory の子に TapSensor を作り、VRCContactReceiver をリフレクションで付ける。
        // 検出は持ち主のクライアントだけ (localOnly) で行い、結果は Fx_Flags bit3 で同期する。
        static void TryAddTapSensor(GameObject factory)
        {
            Type receiverType = null;
            foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
            {
                receiverType = asm.GetType("VRC.SDK3.Avatars.Components.VRCContactReceiver");
                if (receiverType != null) break;
            }
            if (receiverType == null)
            {
                Debug.LogWarning("[PocketMiner] VRCContactReceiver が見つかりません。Factory の子に TapSensor を作り、" +
                                 "手動で追加してください (設定値は TAP_REACTION.md 参照)。");
                return;
            }
            var sensor = new GameObject("TapSensor");
            Undo.RegisterCreatedObjectUndo(sensor, "PocketMiner tap sensor");
            sensor.transform.SetParent(factory.transform, false);
            sensor.transform.localPosition = new Vector3(0f, 0.45f, 0.25f);
            var comp = sensor.AddComponent(receiverType) as Component;
            var so = new SerializedObject(comp);
            void Set(string prop, System.Action<SerializedProperty> apply)
            {
                var pr = so.FindProperty(prop);
                if (pr != null) apply(pr);
            }
            Set("parameter", pr => pr.stringValue = "PM_Tap");
            Set("receiverType", pr => pr.intValue = 0); // ReceiverType.Constant
            Set("radius", pr => pr.floatValue = 0.5f);
            Set("allowSelf", pr => pr.boolValue = false);
            Set("allowOthers", pr => pr.boolValue = true);
            Set("localOnly", pr => pr.boolValue = true);
            Set("collisionTags", pr =>
            {
                pr.arraySize = 2;
                pr.GetArrayElementAtIndex(0).stringValue = "Hand";
                pr.GetArrayElementAtIndex(1).stringValue = "Finger";
            });
            so.ApplyModifiedProperties();
            Debug.Log("[PocketMiner] TapSensor (Contact Receiver) を追加しました。FX側で PM_Tap → " +
                      "Fx_Flags bit3 (TapReact) の配線をしてください (TAP_REACTION.md 参照)。");
        }

        static GameObject InstantiateModel(string path, string name, Transform parent)
        {
            var src = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (src == null) { Debug.LogWarning("[PocketMiner] モデルが見つかりません: " + path); return null; }
            var go = PrefabUtility.InstantiatePrefab(src) as GameObject;
            go.name = name;
            go.transform.SetParent(parent, false);
            return go;
        }
    }
}
