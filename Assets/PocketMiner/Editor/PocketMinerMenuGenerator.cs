using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using VRC.SDK3.Avatars.ScriptableObjects;

namespace PocketMiner.Editor
{
    public static class PocketMinerMenuGenerator
    {
        private const string RootFolder = "Assets/PocketMiner";
        private const string GeneratedFolder = "Assets/PocketMiner/Generated";
        private const string MenuAssetPath = "Assets/PocketMiner/Generated/PM_Menu.asset";

        [MenuItem("PocketMiner/Generate Menu")]
        public static void GenerateMenu()
        {
            EnsureFolders();

            // Delete the existing asset first so the result is always fresh.
            if (!string.IsNullOrEmpty(AssetDatabase.AssetPathToGUID(MenuAssetPath)))
            {
                AssetDatabase.DeleteAsset(MenuAssetPath);
            }

            VRCExpressionsMenu menu = ScriptableObject.CreateInstance<VRCExpressionsMenu>();

            List<VRCExpressionsMenu.Control> controls = new List<VRCExpressionsMenu.Control>
            {
                new VRCExpressionsMenu.Control
                {
                    name = "Buy Miner",
                    type = VRCExpressionsMenu.Control.ControlType.Button,
                    parameter = new VRCExpressionsMenu.Control.Parameter { name = "UI_Buy" },
                    value = 1f
                },
                new VRCExpressionsMenu.Control
                {
                    name = "Sell All",
                    type = VRCExpressionsMenu.Control.ControlType.Button,
                    parameter = new VRCExpressionsMenu.Control.Parameter { name = "UI_Sell" },
                    value = 1f
                },
                new VRCExpressionsMenu.Control
                {
                    name = "Factory Open",
                    type = VRCExpressionsMenu.Control.ControlType.Toggle,
                    parameter = new VRCExpressionsMenu.Control.Parameter { name = "FactoryOpen" },
                    value = 1f
                },
                new VRCExpressionsMenu.Control
                {
                    name = "Tablet Show",
                    type = VRCExpressionsMenu.Control.ControlType.Toggle,
                    parameter = new VRCExpressionsMenu.Control.Parameter { name = "TabletShow" },
                    value = 1f
                }
            };

            menu.controls = controls;

            AssetDatabase.CreateAsset(menu, MenuAssetPath);
            EditorUtility.SetDirty(menu);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();

            Debug.Log("[PocketMiner] Generated menu at " + MenuAssetPath + " with " + controls.Count +
                      " controls: Buy Miner (Button, UI_Buy=1), Sell All (Button, UI_Sell=1), " +
                      "Factory Open (Toggle, FactoryOpen), Tablet Show (Toggle, TabletShow). " +
                      "Reminder: add UI_Sell, FactoryOpen, TabletShow (and UI_Buy) to the Expression Parameters asset manually.");
        }

        private static void EnsureFolders()
        {
            if (!AssetDatabase.IsValidFolder(RootFolder))
            {
                AssetDatabase.CreateFolder("Assets", "PocketMiner");
            }

            if (!AssetDatabase.IsValidFolder(GeneratedFolder))
            {
                AssetDatabase.CreateFolder(RootFolder, "Generated");
            }
        }
    }
}
