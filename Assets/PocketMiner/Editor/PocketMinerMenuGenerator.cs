using System;
using UnityEditor;
using UnityEngine;
using VRC.SDK3.Avatars.ScriptableObjects;

namespace PocketMiner.Editor
{
    /// <summary>
    /// PocketMiner v2.0 の日本語 Expressions Menu（全ページ 8 項目以内、GUID 維持更新）を生成する。
    /// </summary>
    public static class PocketMinerMenuGenerator
    {
        public const string RootFolder = "Assets/PocketMiner";
        public const string GeneratedFolder = "Assets/PocketMiner/Generated";
        public const string MenusFolder = GeneratedFolder + "/Menus";
        public const string MenuAssetPath = GeneratedFolder + "/PM_Menu.asset";

        [MenuItem("PocketMiner/Generate Menu")]
        public static VRCExpressionsMenu GenerateMenu()
        {
            EnsureFolder(RootFolder);
            EnsureFolder(GeneratedFolder);
            EnsureFolder(MenusFolder);

            var top = CreateMenuAsset(MenuAssetPath);
            var mEquip = CreateMenuAsset(MenusFolder + "/PM_Menu_Equip.asset");
            var mProgress = CreateMenuAsset(MenusFolder + "/PM_Menu_Progress.asset");
            var mResearch = CreateMenuAsset(MenusFolder + "/PM_Menu_Research.asset");
            var mShard = CreateMenuAsset(MenusFolder + "/PM_Menu_Shard.asset");
            var mAscend = CreateMenuAsset(MenusFolder + "/PM_Menu_Ascend.asset");
            var mExp = CreateMenuAsset(MenusFolder + "/PM_Menu_Expedition.asset");
            var mTablet = CreateMenuAsset(MenusFolder + "/PM_Menu_Tablet.asset");
            var mTabletPlace = CreateMenuAsset(MenusFolder + "/PM_Menu_TabletPlace.asset");
            var mTabSelect = CreateMenuAsset(MenusFolder + "/PM_Menu_TabSelect.asset");
            var mPlaceRoot = CreateMenuAsset(MenusFolder + "/PM_Menu_PlaceRoot.asset");
            var mAdjust = CreateMenuAsset(MenusFolder + "/PM_Menu_Adjust.asset");
            var mThemeRoot = CreateMenuAsset(MenusFolder + "/PM_Menu_ThemeRoot.asset");
            var mTheme1 = CreateMenuAsset(MenusFolder + "/PM_Menu_ThemeClassic.asset");
            var mTheme2 = CreateMenuAsset(MenusFolder + "/PM_Menu_ThemeNew.asset");
            var mSocial = CreateMenuAsset(MenusFolder + "/PM_Menu_Social.asset");

            // 1. 採掘・設備操作 (8 items <= 8)
            AddButton(mEquip, "手動採掘 (連動+$)", "UI_Sell", 1f);
            AddButton(mEquip, "採掘機 (主力+2)", "UI_Buy", 1f);
            AddButton(mEquip, "精錬炉 (+1 / 電力1)", "UI_Buy", 2f);
            AddButton(mEquip, "コンベア (契約加速)", "UI_Buy", 4f);
            AddButton(mEquip, "発電機 (電力+3)", "UI_Buy", 5f);
            AddButton(mEquip, "ドローン (試料採集)", "UI_Buy", 6f);
            AddButton(mEquip, "倉庫サイロ (契約報酬)", "UI_Buy", 7f);
            AddButton(mEquip, "研究所 (研究上限+2)", "UI_Buy", 8f);

            // 2a. 研究ツリー (4 items <= 8, 研究所Lv連動・最大20段)
            AddButton(mResearch, "採掘研究 (+2段)", "UI_Action", 1f);
            AddButton(mResearch, "精錬研究 (+2段)", "UI_Action", 2f);
            AddButton(mResearch, "物流研究 (+1段)", "UI_Action", 3f);
            AddButton(mResearch, "電力研究 (容量+4)", "UI_Action", 4f);

            foreach (var recipe in PocketMinerSurvey.Recipes)
                AddButton(mResearch, recipe.label, "UI_Action", recipe.action);

            // 2b. 銀河シャード恒久強化 (4 items <= 8)
            AddButton(mShard, "生産コア (◆)", "UI_Action", 5f);
            AddButton(mShard, "売却・契約コア (◆)", "UI_Action", 6f);
            AddButton(mShard, "シャード共鳴 (◆)", "UI_Action", 7f);
            AddButton(mShard, "設備効率化 (◆)", "UI_Action", 12f);

            // 2c. 次元超越・スターコア (4 items <= 8)
            AddButton(mAscend, "★ 次元超越を実行", "UI_Action", 13f);
            AddButton(mAscend, "★ 無限生産コア", "UI_Action", 14f);
            AddButton(mAscend, "★ 時空加速コア", "UI_Action", 15f);
            AddButton(mAscend, "★ 虚空共鳴コア", "UI_Action", 16f);

            // 2. 研究・契約・転生 (7 items <= 8)
            AddSubMenu(mProgress, "研究・試料加工", mResearch);
            AddSubMenu(mProgress, "銀河シャード強化 (4種)", mShard);
            AddSubMenu(mProgress, "★ 次元超越・コア", mAscend);
            AddButton(mProgress, "次エリアへ進出", "UI_Action", 8f);
            AddButton(mProgress, "納品契約完了 (99%時)", "UI_Action", 9f);
            AddToggle(mProgress, "地質調査手帳を開く", "UI_Tab", 3f);
            AddButton(mProgress, "次の調査を報告", "UI_Action", 17f);
            AddButton(mProgress, "惑星移転 / 転生", "UI_Buy", 3f);

            AddToggle(mExp, "作戦表を表示", "UI_Tab", 5f);
            string[] routes = { "掘削", "精製", "観測" };
            for (int route = 0; route < 3; route++)
            {
                AddButton(mExp, routes[route] + "の依頼を実行", "UI_Action", 24 + route);
                AddButton(mExp, routes[route] + "の基地を装備", "UI_Action", 27 + route);
            }

            // 4b. タブレット画面タブ切替 (5 items <= 8)
            AddToggle(mTabSelect, "1. 採掘タブ", "UI_Tab", 0f);
            AddToggle(mTabSelect, "2. 設備タブ", "UI_Tab", 1f);
            AddToggle(mTabSelect, "3. 研究タブ", "UI_Tab", 2f);
            AddToggle(mTabSelect, "4. 地質調査手帳", "UI_Tab", 3f);
            AddToggle(mTabSelect, "5. 実績・鉱石タブ", "UI_Tab", 4f);

            // 4. Tablet placement commands are momentary, so repeating a choice preserves its mode.
            AddToggle(mTablet, "タブレットを表示", "TabletShow", 1f);
            AddSubMenu(mTablet, "配置・持ち替え", mTabletPlace);
            AddSubMenu(mTablet, "表示タブを切替 (5画面)", mTabSelect);
            AddSubMenu(mTablet, "遠征基地", mExp);
            AddButton(mTabletPlace, "ここに固定", "PM_TabletPlace", 4f);
            AddButton(mTabletPlace, "目の前で動かす", "PM_TabletPlace", 5f);
            AddButton(mTabletPlace, "左手に持つ", "PM_TabletPlace", 1f);
            AddButton(mTabletPlace, "右手に持つ", "PM_TabletPlace", 2f);
            AddButton(mTabletPlace, "腰ホルスター", "PM_TabletPlace", 3f);

            // 5b. 位置を微調整 (3 items <= 8)
            mAdjust.controls.Add(new VRCExpressionsMenu.Control
            {
                name = "前後・左右に移動",
                type = VRCExpressionsMenu.Control.ControlType.TwoAxisPuppet,
                subParameters = new[]
                {
                    new VRCExpressionsMenu.Control.Parameter { name = "Fx_AdjX" },
                    new VRCExpressionsMenu.Control.Parameter { name = "Fx_AdjZ" }
                }
            });
            mAdjust.controls.Add(new VRCExpressionsMenu.Control
            {
                name = "高さを調整 (上下)",
                type = VRCExpressionsMenu.Control.ControlType.TwoAxisPuppet,
                subParameters = new[]
                {
                    new VRCExpressionsMenu.Control.Parameter { name = "" },
                    new VRCExpressionsMenu.Control.Parameter { name = "Fx_AdjY" }
                }
            });
            AddButton(mAdjust, "位置調整をリセット", "PM_AdjReset", 1f);

            // 5. 工場の配置・調整 (5 items <= 8)
            AddToggle(mPlaceRoot, "足元前方 (標準)", "PM_PlacePreset", 1f);
            AddToggle(mPlaceRoot, "横に大きく (1.8倍)", "PM_PlacePreset", 2f);
            AddToggle(mPlaceRoot, "頭の横に浮遊 (0.45倍)", "PM_PlacePreset", 3f);
            AddToggle(mPlaceRoot, "手のひら (0.3倍)", "PM_PlacePreset", 4f);
            AddSubMenu(mPlaceRoot, "位置を微調整", mAdjust);

            // 6. 工場テーマ 11種 (7 + 4 items <= 8)
            string[] classicLabels =
            {
                "標準 (工業)", "ラスト惑星", "アイス惑星", "トキシック惑星", "ラヴァ惑星", "ゴールド惑星", "未来テーマ"
            };
            for (int i = 0; i < classicLabels.Length; i++)
                AddToggle(mTheme1, classicLabels[i], "Fx_Theme", i);

            string[] newLabels =
            {
                "サイバーネオン", "深海ラボ", "スチームパンク", "宇宙ドック"
            };
            for (int i = 0; i < newLabels.Length; i++)
                AddToggle(mTheme2, newLabels[i], "Fx_Theme", 7 + i);

            AddSubMenu(mThemeRoot, "基本・惑星テーマ (1〜7)", mTheme1);
            AddSubMenu(mThemeRoot, "新テーマ (8〜11)", mTheme2);
            AddButton(mThemeRoot, "次のテーマへ切替", "UI_Action", 11f);

            // 7. フレンド設定 (3 items <= 8)
            AddToggle(mSocial, "フレンド向け数字表示", "Fx_ShowNumbers", 1f);
            AddButton(mSocial, "フレンド応援・タップテスト", "UI_TestTap", 1f);

            // Top menu (8 items <= 8)
            AddSubMenu(top, "採掘・設備操作", mEquip);
            AddSubMenu(top, "研究・契約・転生", mProgress);
            AddToggle(top, "工場を表示", "FactoryOpen", 1f);
            AddSubMenu(top, "タブレット操作", mTablet);
            AddSubMenu(top, "工場の配置・調整", mPlaceRoot);
            AddSubMenu(top, "工場テーマ (11種)", mThemeRoot);
            AddSubMenu(top, "フレンド設定", mSocial);
            AddToggle(top, "効果音 ON/OFF", "PM_SoundOn", 1f);

            var allMenus = new[]
            {
                top, mEquip, mProgress, mResearch, mShard, mAscend,
                mTablet, mTabletPlace, mTabSelect, mPlaceRoot, mAdjust, mExp,
                mThemeRoot, mTheme1, mTheme2, mSocial
            };
            foreach (var m in allMenus)
            {
                if (m.controls.Count > 8)
                    throw new InvalidOperationException($"メニュー '{m.name}' の項目数が上限 8 を超えています ({m.controls.Count})。");
                EditorUtility.SetDirty(m);
            }

            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log($"[PocketMiner] {PocketMinerAvatarSetup.ProductVersion} 日本語 Expressions Menu ({allMenus.Length}ページ) を生成しました: {MenuAssetPath}");
            return top;
        }

        private static VRCExpressionsMenu CreateMenuAsset(string path)
        {
            var menu = AssetDatabase.LoadAssetAtPath<VRCExpressionsMenu>(path);
            if (menu == null)
            {
                menu = ScriptableObject.CreateInstance<VRCExpressionsMenu>();
                AssetDatabase.CreateAsset(menu, path);
            }
            else
            {
                menu.controls.Clear();
                EditorUtility.SetDirty(menu);
            }
            return menu;
        }

        private static void AddToggle(VRCExpressionsMenu menu, string label, string param, float val)
        {
            menu.controls.Add(new VRCExpressionsMenu.Control
            {
                name = label,
                type = VRCExpressionsMenu.Control.ControlType.Toggle,
                parameter = new VRCExpressionsMenu.Control.Parameter { name = param },
                value = val
            });
        }

        private static void AddButton(VRCExpressionsMenu menu, string label, string param, float val)
        {
            menu.controls.Add(new VRCExpressionsMenu.Control
            {
                name = label,
                type = VRCExpressionsMenu.Control.ControlType.Button,
                parameter = new VRCExpressionsMenu.Control.Parameter { name = param },
                value = val
            });
        }

        private static void AddSubMenu(VRCExpressionsMenu parent, string label, VRCExpressionsMenu child)
        {
            parent.controls.Add(new VRCExpressionsMenu.Control
            {
                name = label,
                type = VRCExpressionsMenu.Control.ControlType.SubMenu,
                subMenu = child
            });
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
    }
}
