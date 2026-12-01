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
        const string FactoryPath = "Assets/PocketMiner/Models/PC/factory_v10_PC.fbx";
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
            // --- Factory: hips via Bone Proxy (足元前方に展開する浮遊ジオラマ) ---
            var factory = InstantiateModel(FactoryPath, "Factory", pm.transform);
            if (factory != null)
            {
                factory.transform.localPosition = new Vector3(0f, -0.88f, 0.38f);
                var proxy = factory.AddComponent(maBoneProxy) as Component;
                SetProp(proxy, "boneReference", HumanBodyBones.Hips);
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
