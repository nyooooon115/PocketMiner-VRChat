using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace PocketMiner.Editor
{
    /// <summary>
    /// PocketMiner v2.0 のテクスチャインポート最適化および PC / Quest 全マテリアル一式の生成・適用を行う。
    /// Quest 版は VRChat/Mobile/* シェーダー（Standard Lite / Toon Lit / Particles/*）のみを使用する。
    /// </summary>
    public static class PocketMinerMaterials
    {
        public const string RootDir = "Assets/PocketMiner";
        public const string MaterialsDir = RootDir + "/Materials";
        public const string IconsDir = RootDir + "/Icons";
        public const string GeneratedDir = RootDir + "/Generated";
        public const string PcMaterialsDir = GeneratedDir + "/Materials/PC";
        public const string QuestMaterialsDir = GeneratedDir + "/Materials/Quest";

        public static readonly string[] OreKeys =
        {
            "coal", "iron", "copper", "silver", "gold", "crystal",
            "platinum", "mithril", "adamant", "orihalcum", "starcore",
            "darkmatter", "antimatter", "spacetime"
        };

        public static readonly string[] ThemeNames =
        {
            "0: 標準 (工業ガンメタル)",
            "1: ラスト惑星 (錆赤・アンバー)",
            "2: アイス惑星 (氷青・シアン)",
            "3: トキシック惑星 (毒緑・ライム)",
            "4: ラヴァ惑星 (溶岩深紅)",
            "5: ゴールド惑星 (黄金)",
            "6: 未来テーマ (流線ホワイト)",
            "7: サイバーネオン (紫桃・電光)",
            "8: 深海ラボ (深蒼・生体発光)",
            "9: スチームパンク (真鍮・蒸気)",
            "10: 宇宙ドック (太陽電池・白金)"
        };

        private static readonly Color[] ThemeAccentColors =
        {
            new Color(0.85f, 0.22f, 0.02f, 1f),
            new Color(0.58f, 0.14f, 0.06f, 1f),
            new Color(0.32f, 0.68f, 0.88f, 1f),
            new Color(0.16f, 0.72f, 0.12f, 1f),
            new Color(0.78f, 0.06f, 0.03f, 1f),
            new Color(0.92f, 0.66f, 0.16f, 1f),
            new Color(0.10f, 0.75f, 0.95f, 1f),
            new Color(0.92f, 0.10f, 0.62f, 1f),
            new Color(0.05f, 0.44f, 0.78f, 1f),
            new Color(0.72f, 0.48f, 0.14f, 1f),
            new Color(0.12f, 0.36f, 0.88f, 1f),
        };

        private static readonly Color[] ThemeGlowColors =
        {
            new Color(0.00f, 0.90f, 1.00f, 1f),
            new Color(1.00f, 0.62f, 0.10f, 1f),
            new Color(0.55f, 0.88f, 1.00f, 1f),
            new Color(0.52f, 1.00f, 0.16f, 1f),
            new Color(1.00f, 0.28f, 0.04f, 1f),
            new Color(1.00f, 0.82f, 0.26f, 1f),
            new Color(0.12f, 0.95f, 1.00f, 1f),
            new Color(1.00f, 0.18f, 0.78f, 1f),
            new Color(0.08f, 1.00f, 0.72f, 1f),
            new Color(1.00f, 0.74f, 0.24f, 1f),
            new Color(0.32f, 0.92f, 1.00f, 1f),
        };

        private static readonly Color[] ThemeFurnaceColors =
        {
            new Color(1.00f, 0.30f, 0.02f, 1f),
            new Color(1.00f, 0.45f, 0.05f, 1f),
            new Color(0.45f, 0.82f, 1.00f, 1f),
            new Color(0.45f, 0.95f, 0.12f, 1f),
            new Color(1.00f, 0.20f, 0.02f, 1f),
            new Color(1.00f, 0.58f, 0.12f, 1f),
            new Color(0.10f, 0.85f, 1.00f, 1f),
            new Color(0.95f, 0.12f, 0.68f, 1f),
            new Color(0.05f, 0.90f, 0.68f, 1f),
            new Color(1.00f, 0.46f, 0.08f, 1f),
            new Color(0.24f, 0.78f, 1.00f, 1f),
        };

        private static readonly Color[] ThemeFloorTints =
        {
            new Color(0.88f, 0.90f, 0.92f, 1f),
            new Color(0.92f, 0.72f, 0.62f, 1f),
            new Color(0.78f, 0.90f, 1.00f, 1f),
            new Color(0.74f, 0.98f, 0.68f, 1f),
            new Color(1.00f, 0.66f, 0.56f, 1f),
            new Color(1.00f, 0.92f, 0.74f, 1f),
            new Color(0.86f, 0.95f, 1.00f, 1f),
            new Color(0.68f, 0.56f, 0.86f, 1f),
            new Color(0.56f, 0.78f, 0.90f, 1f),
            new Color(0.88f, 0.78f, 0.60f, 1f),
            new Color(0.92f, 0.95f, 1.00f, 1f),
        };

        private static readonly Color[] RankGemColors =
        {
            new Color(0.55f, 0.34f, 0.15f, 1f),
            new Color(0.80f, 0.82f, 0.86f, 1f),
            new Color(0.98f, 0.78f, 0.18f, 1f),
            new Color(0.52f, 0.88f, 0.98f, 1f),
            new Color(0.30f, 0.68f, 1.00f, 1f),
            new Color(0.72f, 0.38f, 1.00f, 1f),
            new Color(1.00f, 0.42f, 0.18f, 1f),
            new Color(1.00f, 0.92f, 0.42f, 1f),
        };

        private static readonly Color[] OreLightColors =
        {
            new Color(0.52f, 0.54f, 0.58f),
            new Color(0.82f, 0.52f, 0.36f),
            new Color(0.94f, 0.48f, 0.18f),
            new Color(0.82f, 0.90f, 0.98f),
            new Color(1.00f, 0.78f, 0.20f),
            new Color(0.08f, 0.92f, 1.00f),
            new Color(0.90f, 0.96f, 1.00f),
            new Color(0.18f, 0.96f, 0.78f),
            new Color(0.28f, 0.48f, 1.00f),
            new Color(0.22f, 0.96f, 0.42f),
            new Color(0.78f, 0.32f, 1.00f),
            new Color(0.45f, 0.18f, 0.72f),
            new Color(0.96f, 0.98f, 1.00f),
            new Color(1.00f, 0.24f, 0.82f),
        };

        private static readonly Color[] TrophyColors =
        {
            new Color(0.68f, 0.44f, 0.22f),
            new Color(0.84f, 0.88f, 0.94f),
            new Color(0.98f, 0.74f, 0.18f),
            new Color(0.35f, 0.90f, 1.00f),
            new Color(0.22f, 0.96f, 0.52f),
            new Color(0.76f, 0.36f, 1.00f),
        };

        public static void ConfigureTextureImporters()
        {
            foreach (string strip in new[] { "digits_strip", "amount_digits", "amount_middle", "amount_right" })
                SetDigitStripRule(MaterialsDir + "/" + strip + ".png");

            string[] factoryTextures =
            {
                MaterialsDir + "/tablet_ui_main.png",
                MaterialsDir + "/tablet_tab0_mine.png",
                MaterialsDir + "/tablet_tab1_equip.png",
                MaterialsDir + "/tablet_tab2_research.png",
                MaterialsDir + "/tablet_tab3_contract.png",
                MaterialsDir + "/tablet_tab4_achieve.png",
                MaterialsDir + "/factory/floor.png",
                MaterialsDir + "/factory/hazard.png",
                MaterialsDir + "/factory/panel.png",
                MaterialsDir + "/factory/sign_danger.png",
                MaterialsDir + "/factory/crate.png",
                MaterialsDir + "/factory/belt.png",
                MaterialsDir + "/factory/nameplate.png",
            };
            foreach (string path in factoryTextures)
                SetStandardTextureRule(path, 2048);

            for (int i = 1; i <= PocketMinerSurvey.ChapterCount; i++)
                SetStandardTextureRule(MaterialsDir + $"/survey_{i:00}.png", 2048);

            SetStandardTextureRule(MaterialsDir + "/station_palette.png", 128, clamp: true);
            for (int i = 0; i < 4; i++) SetStandardTextureRule(MaterialsDir + $"/expedition_{i}.png", 2048);
            SetStandardTextureRule(MaterialsDir + "/factory/label_e.png", 512, alphaTrans: true, clamp: true, noNpot: true);
            SetStandardTextureRule(MaterialsDir + "/pride_banner.png", 1024, alphaTrans: true, clamp: true);
            foreach (string vfxName in new[] { "vfx_smoke.png", "vfx_spark.png", "vfx_star.png", "vfx_heart.png" })
                SetStandardTextureRule($"{MaterialsDir}/{vfxName}", 512, alphaTrans: true, clamp: true);

            string oresTexDir = MaterialsDir + "/ores";
            if (Directory.Exists(oresTexDir))
            {
                foreach (string full in Directory.GetFiles(oresTexDir, "*.png"))
                {
                    string assetPath = full.Replace('\\', '/');
                    if (assetPath.EndsWith("ore_lineup.png", StringComparison.OrdinalIgnoreCase)) continue;
                    SetStandardTextureRule(assetPath, 2048);
                }
            }

            if (Directory.Exists(IconsDir))
            {
                foreach (string full in Directory.GetFiles(IconsDir, "*.png"))
                {
                    string assetPath = full.Replace('\\', '/');
                    if (assetPath.EndsWith("ore_icon_sheet.png", StringComparison.OrdinalIgnoreCase)) continue;
                    SetStandardTextureRule(assetPath, 512, alphaTrans: true, clamp: true);
                }
            }
        }

        private static void SetDigitStripRule(string path)
        {
            var imp = AssetImporter.GetAtPath(path) as TextureImporter;
            if (imp == null) return;
            bool changed = false;
            if (!imp.sRGBTexture) { imp.sRGBTexture = true; changed = true; }
            if (!imp.alphaIsTransparency) { imp.alphaIsTransparency = true; changed = true; }
            if (imp.mipmapEnabled) { imp.mipmapEnabled = false; changed = true; }
            if (imp.streamingMipmaps) { imp.streamingMipmaps = false; changed = true; }
            if (imp.wrapModeU != TextureWrapMode.Repeat) { imp.wrapModeU = TextureWrapMode.Repeat; changed = true; }
            if (imp.wrapModeV != TextureWrapMode.Clamp) { imp.wrapModeV = TextureWrapMode.Clamp; changed = true; }
            if (imp.filterMode != FilterMode.Bilinear) { imp.filterMode = FilterMode.Bilinear; changed = true; }
            if (imp.npotScale != TextureImporterNPOTScale.None) { imp.npotScale = TextureImporterNPOTScale.None; changed = true; }
            if (imp.maxTextureSize != 8192) { imp.maxTextureSize = 8192; changed = true; }
            if (imp.textureCompression != TextureImporterCompression.Uncompressed)
            {
                imp.textureCompression = TextureImporterCompression.Uncompressed;
                changed = true;
            }
            if (changed) imp.SaveAndReimport();
        }

        private static void SetStandardTextureRule(string path, int maxSize, bool alphaTrans = false, bool clamp = false, bool noNpot = false)
        {
            var imp = AssetImporter.GetAtPath(path) as TextureImporter;
            if (imp == null) return;
            bool changed = false;
            if (!imp.sRGBTexture) { imp.sRGBTexture = true; changed = true; }
            if (!imp.mipmapEnabled) { imp.mipmapEnabled = true; changed = true; }
            if (!imp.streamingMipmaps) { imp.streamingMipmaps = true; changed = true; }
            if (alphaTrans && !imp.alphaIsTransparency) { imp.alphaIsTransparency = true; changed = true; }
            if (clamp && imp.wrapMode != TextureWrapMode.Clamp) { imp.wrapMode = TextureWrapMode.Clamp; changed = true; }
            if (noNpot && imp.npotScale != TextureImporterNPOTScale.None) { imp.npotScale = TextureImporterNPOTScale.None; changed = true; }
            if (imp.maxTextureSize != maxSize) { imp.maxTextureSize = maxSize; changed = true; }
            if (imp.textureCompression == TextureImporterCompression.Uncompressed)
            {
                imp.textureCompression = TextureImporterCompression.Compressed;
                changed = true;
            }
            if (changed) imp.SaveAndReimport();
        }

        public static void EnsureAllMaterials()
        {
            Directory.CreateDirectory(PcMaterialsDir);
            Directory.CreateDirectory(QuestMaterialsDir);
            ConfigureTextureImporters();

            EnsurePcMaterials();
            EnsureQuestMaterials();
            AssetDatabase.SaveAssets();
        }

        private static Texture2D LoadTex(string relPath)
        {
            return AssetDatabase.LoadAssetAtPath<Texture2D>(MaterialsDir + "/" + relPath);
        }

        private static Shader FindPcShader() => Shader.Find("Standard") ?? Shader.Find("Diffuse");
        private static Shader FindPcUnlitTransparent() => Shader.Find("Unlit/Transparent") ?? FindPcShader();
        private static Shader FindPcParticleShader() => Shader.Find("Particles/Standard Unlit") ?? Shader.Find("Legacy Shaders/Particles/Additive") ?? FindPcShader();

        private static Shader FindQuestLitShader() => Shader.Find("VRChat/Mobile/Standard Lite") ?? Shader.Find("Mobile/Diffuse") ?? Shader.Find("Standard");
        private static Shader FindQuestToonShader() => Shader.Find("VRChat/Mobile/Toon Lit") ?? Shader.Find("Mobile/Diffuse") ?? Shader.Find("Unlit/Texture");
        private static Shader FindQuestParticleAlphaShader() => Shader.Find("VRChat/Mobile/Particles/Alpha Blended") ?? FindQuestToonShader();
        private static Shader FindQuestParticleAddShader() => Shader.Find("VRChat/Mobile/Particles/Additive") ?? FindQuestParticleAlphaShader();

        // Three adjacent mesh faces share a single visual readout. The middle face has full UVs;
        // the two outer faces cover one hundredth of the original digit texture.
        private static void MakeCurrencyMaterials(bool quest, Shader shader)
        {
            string dir = quest ? QuestMaterialsDir : PcMaterialsDir;
            foreach (var part in new[] {
                ("AmountDigits", "amount_digits.png", 1f),
                ("AmountMiddle", "amount_middle.png", 1f / 200f),
                ("AmountRight", "amount_right.png", 0.5f)
            })
            {
                var mat = CreateOrUpdateMat($"{dir}/{part.Item1}.mat", shader);
                mat.mainTexture = LoadTex(part.Item2);
                mat.mainTextureScale = new Vector2(part.Item3, 1f);
                mat.mainTextureOffset = Vector2.zero;
                if (mat.HasProperty("_Color")) mat.color = Color.white;
                mat.renderQueue = 3010;
                EditorUtility.SetDirty(mat);
            }
        }

        private static Material CreateOrUpdateMat(string assetPath, Shader shader)
        {
            var mat = AssetDatabase.LoadAssetAtPath<Material>(assetPath);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, assetPath);
            }
            else if (mat.shader != shader && shader != null)
            {
                mat.shader = shader;
            }
            return mat;
        }

        private static void ConfigStandard(Material mat, Color col, float metallic, float glossiness, Texture2D tex = null, Color? emission = null, float emissionMult = 1f, Vector2? tiling = null)
        {
            mat.SetColor("_Color", col);
            mat.SetFloat("_Metallic", metallic);
            mat.SetFloat("_Glossiness", glossiness);
            mat.SetTexture("_MainTex", tex);
            mat.mainTextureScale = tiling ?? Vector2.one;
            mat.mainTextureOffset = Vector2.zero;
            if (emission.HasValue)
            {
                mat.EnableKeyword("_EMISSION");
                mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
                mat.SetColor("_EmissionColor", emission.Value * emissionMult);
                mat.SetTexture("_EmissionMap", tex);
            }
            else
            {
                mat.DisableKeyword("_EMISSION");
                mat.SetColor("_EmissionColor", Color.black);
                mat.SetTexture("_EmissionMap", null);
            }
            EditorUtility.SetDirty(mat);
        }

        private static void ConfigPcParticle(Material mat, Texture2D tex, Color tint, bool additive)
        {
            mat.SetTexture("_MainTex", tex);
            if (mat.HasProperty("_Color")) mat.SetColor("_Color", tint);
            if (mat.HasProperty("_Mode"))
            {
                mat.SetFloat("_Mode", additive ? 4f : 2f); // 4=Additive, 2=Fade
                mat.SetInt("_SrcBlend", (int)BlendMode.SrcAlpha);
                mat.SetInt("_DstBlend", (int)(additive ? BlendMode.One : BlendMode.OneMinusSrcAlpha));
                mat.SetInt("_ZWrite", 0);
                mat.renderQueue = 3000;
            }
            EditorUtility.SetDirty(mat);
        }

        private static void ConfigQuestStdLite(Material mat, Color col, float metallic, float glossiness, Texture2D tex = null, Color? emission = null, float emissionMult = 1f, Vector2? tiling = null)
        {
            mat.SetColor("_Color", col);
            if (mat.HasProperty("_Metallic")) mat.SetFloat("_Metallic", metallic);
            if (mat.HasProperty("_Glossiness")) mat.SetFloat("_Glossiness", glossiness);
            mat.SetTexture("_MainTex", tex);
            mat.mainTextureScale = tiling ?? Vector2.one;
            mat.mainTextureOffset = Vector2.zero;
            if (emission.HasValue)
            {
                mat.EnableKeyword("_EMISSION");
                mat.SetColor("_EmissionColor", emission.Value * emissionMult);
                if (mat.HasProperty("_EmissionMap")) mat.SetTexture("_EmissionMap", tex);
            }
            else
            {
                mat.DisableKeyword("_EMISSION");
                if (mat.HasProperty("_EmissionColor")) mat.SetColor("_EmissionColor", Color.black);
            }
            EditorUtility.SetDirty(mat);
        }

        private static void ConfigQuestToon(Material mat, Texture2D tex, Vector2? tiling = null)
        {
            mat.SetTexture("_MainTex", tex);
            mat.mainTextureScale = tiling ?? Vector2.one;
            mat.mainTextureOffset = Vector2.zero;
            EditorUtility.SetDirty(mat);
        }

        private static void EnsurePcMaterials()
        {
            Shader sh = FindPcShader();
            Shader shPart = FindPcParticleShader();
            Shader shUnlitT = FindPcUnlitTransparent();

            var tFloor = LoadTex("factory/floor.png");
            var tHazard = LoadTex("factory/hazard.png");
            var tPanel = LoadTex("factory/panel.png");
            var tSign = LoadTex("factory/sign_danger.png");
            var tCrate = LoadTex("factory/crate.png");
            var tBelt = LoadTex("factory/belt.png");
            var tNameplate = LoadTex("factory/nameplate.png");
            var tLabelE = LoadTex("factory/label_e.png");
            var tDigits = LoadTex("digits_strip.png");
            var tPride = LoadTex("pride_banner.png");

            void Pc(string name, Color col, float met, float gloss, Texture2D tex = null, Color? emit = null, float em = 1f, Vector2? tile = null)
            {
                var m = CreateOrUpdateMat($"{PcMaterialsDir}/{name}.mat", sh);
                ConfigStandard(m, col, met, gloss, tex, emit, em, tile);
            }

            // Core factory finishes
            Pc("Gunmetal", new Color(0.14f, 0.15f, 0.17f), 0.80f, 0.56f);
            Pc("DarkMetal", new Color(0.06f, 0.065f, 0.075f), 0.72f, 0.48f);
            Pc("SILVER", new Color(0.76f, 0.78f, 0.82f), 0.90f, 0.72f);
            Pc("Copper", new Color(0.68f, 0.34f, 0.14f), 0.92f, 0.68f);
            Pc("Brass", new Color(0.66f, 0.50f, 0.18f), 0.92f, 0.66f);
            Pc("GOLD", new Color(0.92f, 0.68f, 0.16f), 0.95f, 0.74f);
            Pc("WarningOrange", ThemeAccentColors[0], 0.25f, 0.52f);
            Pc("RubberBelt", new Color(0.05f, 0.05f, 0.055f), 0.0f, 0.12f);
            Pc("RUBBER", new Color(0.05f, 0.05f, 0.055f), 0.0f, 0.12f);
            Pc("RED", new Color(0.75f, 0.08f, 0.05f), 0.25f, 0.50f);
            Pc("ValveRed", new Color(0.70f, 0.07f, 0.04f), 0.30f, 0.50f);
            Pc("ValveRed.001", new Color(0.70f, 0.07f, 0.04f), 0.30f, 0.50f);
            Pc("PartPlate", new Color(0.76f, 0.73f, 0.64f), 0.35f, 0.45f);

            // Emissives & ores
            Pc("ScreenCyan", new Color(0.02f, 0.14f, 0.18f), 0.10f, 0.75f, null, ThemeGlowColors[0], 1.35f);
            Pc("CYAN_EMIT", new Color(0.02f, 0.14f, 0.18f), 0.10f, 0.75f, null, ThemeGlowColors[0], 1.35f);
            Pc("FurnaceGlow", new Color(0.25f, 0.04f, 0.01f), 0.0f, 0.35f, null, ThemeFurnaceColors[0], 1.60f);
            Pc("FURNACE_EMIT", new Color(0.25f, 0.04f, 0.01f), 0.0f, 0.35f, null, ThemeFurnaceColors[0], 1.60f);
            Pc("BEACON", new Color(0.25f, 0.06f, 0.01f), 0.0f, 0.40f, null, ThemeFurnaceColors[0], 1.50f);
            Pc("CrystalOre", new Color(0.08f, 0.45f, 0.52f), 0.15f, 0.80f, null, new Color(0.0f, 0.65f, 0.75f), 1.0f);
            Pc("RockOre", new Color(0.24f, 0.20f, 0.16f), 0.05f, 0.14f);

            // Textures
            Pc("FloorTex", ThemeFloorTints[0], 0.45f, 0.44f, tFloor);
            Pc("HazardTex", Color.white, 0.15f, 0.42f, tHazard);
            Pc("PanelTex", Color.white, 0.35f, 0.52f, tPanel);
            Pc("PanelTexFront", Color.white, 0.25f, 0.55f, tPanel, Color.white, 0.18f);
            Pc("SignTex", Color.white, 0.15f, 0.38f, tSign);
            Pc("CrateTex", Color.white, 0.20f, 0.30f, tCrate);
            Pc("BeltTopTex", Color.white, 0.05f, 0.20f, tBelt, null, 1f, new Vector2(6f, 1f));
            Pc("Nameplate", Color.white, 0.15f, 0.55f, tNameplate, Color.white, 0.65f);

            // Conveyor cargo + all 14 ore specimen & ore light colors
            Pc("CargoGold", new Color(0.90f, 0.65f, 0.14f), 0.92f, 0.72f);
            Pc("CargoSilver", new Color(0.82f, 0.84f, 0.88f), 0.92f, 0.74f);
            Pc("CargoCrystal", new Color(0.08f, 0.76f, 0.88f), 0.12f, 0.82f, null, new Color(0.0f, 0.7f, 0.85f), 1.1f);
            Pc("CargoGravel", new Color(0.18f, 0.16f, 0.14f), 0.0f, 0.10f);
            for (int i = 0; i < OreKeys.Length; i++)
            {
                var tRock = LoadTex($"ores/rock_{OreKeys[i]}.png");
                Pc("CargoRock_" + OreKeys[i], Color.white, 0.25f, 0.42f, tRock);
                Pc($"OreSpec_{i}", Color.white, 0.32f, 0.58f, tRock, OreLightColors[i], 0.35f);
                Pc($"OreLight_{i}", OreLightColors[i] * 0.28f, 0.10f, 0.75f, null, OreLightColors[i], 0.8f + 0.14f * i);
            }

            // 6 achievement trophies
            for (int ti = 0; ti < TrophyColors.Length; ti++)
                Pc($"TrophyMat_{ti}", TrophyColors[ti], 0.88f, 0.72f, null, TrophyColors[ti], 0.48f);

            // Lamps & console
            Pc("LampShade", new Color(0.12f, 0.12f, 0.14f), 0.82f, 0.62f);
            Pc("LampGlassWarm", new Color(1.0f, 0.82f, 0.42f), 0.0f, 0.80f, null, new Color(1.0f, 0.68f, 0.22f), 1.25f);
            Pc("LampDim", new Color(0.14f, 0.10f, 0.06f), 0.10f, 0.30f, null, new Color(0.28f, 0.14f, 0.03f), 0.25f);
            Pc("BrownoutRed", new Color(0.35f, 0.02f, 0.01f), 0.0f, 0.50f, null, new Color(1.0f, 0.08f, 0.03f), 2.10f);
            Pc("FeverGoldGlow", new Color(0.35f, 0.24f, 0.03f), 0.15f, 0.82f, null, new Color(1.0f, 0.82f, 0.20f), 2.00f);

            Pc("ConsoleDeck", new Color(0.16f, 0.17f, 0.19f), 0.70f, 0.56f);
            Pc("BtnBlack", new Color(0.08f, 0.08f, 0.09f), 0.30f, 0.60f);
            Pc("BtnRed", new Color(0.80f, 0.10f, 0.06f), 0.20f, 0.65f);
            Pc("BtnGreen", new Color(0.10f, 0.72f, 0.28f), 0.15f, 0.65f, null, new Color(0.05f, 0.55f, 0.18f), 0.7f);
            Pc("BtnYellow", new Color(0.92f, 0.72f, 0.12f), 0.20f, 0.65f);
            Pc("BtnCyan", new Color(0.05f, 0.65f, 0.82f), 0.15f, 0.65f, null, new Color(0.0f, 0.75f, 0.95f), 0.9f);

            // Theme packs (v1 + 4 new themes)
            Pc("ShapeRustRock", new Color(0.36f, 0.16f, 0.10f), 0.05f, 0.12f);
            Pc("ShapeIce", new Color(0.62f, 0.84f, 0.95f), 0.08f, 0.85f, null, new Color(0.25f, 0.55f, 0.78f), 0.95f);
            Pc("ShapeIceDark", new Color(0.35f, 0.58f, 0.75f), 0.12f, 0.65f);
            Pc("ShapeGold", new Color(0.92f, 0.68f, 0.18f), 0.94f, 0.75f);
            Pc("ShapeDome", new Color(0.10f, 0.10f, 0.12f), 0.85f, 0.65f);
            Pc("FutureWhite", new Color(0.90f, 0.92f, 0.96f), 0.18f, 0.82f);
            Pc("FutureChrome", new Color(0.80f, 0.83f, 0.88f), 0.98f, 0.90f);
            Pc("FutureGlass", new Color(0.06f, 0.12f, 0.18f), 0.20f, 0.92f, null, new Color(0.0f, 0.20f, 0.30f), 0.5f);
            Pc("ThemeCyberPink", new Color(0.24f, 0.03f, 0.16f), 0.15f, 0.80f, null, new Color(1.0f, 0.14f, 0.72f), 1.65f);
            Pc("ThemeCyberCyan", new Color(0.02f, 0.20f, 0.22f), 0.15f, 0.80f, null, new Color(0.05f, 0.96f, 1.00f), 1.65f);
            Pc("ThemeDeepBlue", new Color(0.05f, 0.22f, 0.38f), 0.55f, 0.68f);
            Pc("ThemeBioTeal", new Color(0.02f, 0.26f, 0.22f), 0.10f, 0.78f, null, new Color(0.08f, 1.00f, 0.72f), 1.45f);
            Pc("ThemeSteamBrass", new Color(0.74f, 0.54f, 0.18f), 0.92f, 0.70f);
            Pc("ThemeSpaceSolar", new Color(0.06f, 0.16f, 0.45f), 0.78f, 0.88f, null, new Color(0.08f, 0.30f, 0.75f), 0.65f);

            // Showcase & Live Digit Strips
            Pc("ShowBoard", new Color(0.04f, 0.08f, 0.12f), 0.35f, 0.70f, null, new Color(0.0f, 0.08f, 0.12f), 0.5f);
            Pc("ShowSegOn", new Color(0.02f, 0.45f, 0.55f), 0.10f, 0.70f, null, new Color(0.0f, 0.95f, 1.0f), 1.45f);
            Pc("ShowSegOff", new Color(0.05f, 0.10f, 0.12f), 0.20f, 0.50f, null, new Color(0.0f, 0.10f, 0.14f), 0.25f);
            Pc("ShowPipOn", new Color(0.95f, 0.68f, 0.14f), 0.40f, 0.68f, null, new Color(1.0f, 0.70f, 0.14f), 1.15f);
            Pc("ShowPipOff", new Color(0.12f, 0.10f, 0.06f), 0.35f, 0.40f);
            for (int i = 0; i < 8; i++)
            {
                Pc($"ShowGem{i}", RankGemColors[i], 0.25f, 0.85f, null, RankGemColors[i], 1.15f);
                Pc($"PrideCrown_{i}", RankGemColors[i], 0.70f, 0.85f, null, RankGemColors[i], 1.05f);
            }

            foreach (string digitMat in new[]
            {
                "SC_DigitMant_Mat", "SC_DigitExp_Mat",
                "Tab_MoneyMant_Mat", "Tab_MoneyExp_Mat",
                "Tab_IncMant_Mat", "Tab_IncExp_Mat",
                "Tab_Area_Mat", "Tab_Shard_Mat",
                "Tab_Prest_Mat", "Tab_Asc_Mat", "Tab_Cont_Mat", "Tab_Fever_Mat",
                "V2_Pride_LifeMant_Mat", "V2_Pride_LifeExp_Mat", "V2_Pride_Area_Mat"
            })
            {
                var dm = CreateOrUpdateMat($"{PcMaterialsDir}/{digitMat}.mat", shUnlitT);
                dm.SetTexture("_MainTex", tDigits);
                if (dm.HasProperty("_Color")) dm.SetColor("_Color", Color.white);
                dm.mainTextureScale = Vector2.one;
                dm.mainTextureOffset = Vector2.zero;
                dm.renderQueue = 3010;
                EditorUtility.SetDirty(dm);
            }

            MakeCurrencyMaterials(false, shUnlitT);
            var eMat = CreateOrUpdateMat($"{PcMaterialsDir}/ELabelMat.mat", shUnlitT);
            eMat.SetTexture("_MainTex", tLabelE);
            if (eMat.HasProperty("_Color")) eMat.SetColor("_Color", Color.white);
            eMat.mainTextureScale = Vector2.one;
            eMat.mainTextureOffset = Vector2.zero;
            eMat.renderQueue = 3010;
            EditorUtility.SetDirty(eMat);

            var prideMat = CreateOrUpdateMat($"{PcMaterialsDir}/PrideBannerMat.mat", shUnlitT);
            prideMat.SetTexture("_MainTex", tPride);
            prideMat.renderQueue = 3000;
            EditorUtility.SetDirty(prideMat);

            // Tablet hardware + 5 tab screens
            Pc("Body", new Color(0.14f, 0.15f, 0.17f), 0.84f, 0.58f);
            Pc("AccentOrange", ThemeAccentColors[0], 0.28f, 0.55f);
            Pc("GripRubber", new Color(0.06f, 0.06f, 0.065f), 0.0f, 0.15f);
            Pc("GripPad", new Color(0.08f, 0.08f, 0.085f), 0.0f, 0.12f);
            Pc("CameraGlass", new Color(0.03f, 0.06f, 0.10f), 0.25f, 0.92f);
            Pc("LedGreen", new Color(0.05f, 0.35f, 0.10f), 0.0f, 0.55f, null, new Color(0.15f, 1.0f, 0.35f), 1.4f);
            Pc("LedOrange", new Color(0.35f, 0.14f, 0.02f), 0.0f, 0.55f, null, new Color(1.0f, 0.48f, 0.08f), 1.4f);

            string[] tabFiles =
            {
                "tablet_tab0_mine.png",
                "tablet_tab1_equip.png",
                "tablet_tab2_research.png",
                "tablet_tab3_contract.png",
                "tablet_tab4_achieve.png",
            };
            for (int ti = 0; ti < tabFiles.Length; ti++)
                Pc($"TabletScreen_{ti}", Color.white, 0.06f, 0.68f, LoadTex(tabFiles[ti]), Color.white, 0.92f);
            for (int i = 1; i <= PocketMinerSurvey.ChapterCount; i++)
                Pc($"Survey{i:00}", Color.white, 0.06f, 0.68f, LoadTex($"survey_{i:00}.png"), Color.white, 0.92f);
            Pc("FieldStation", Color.white, 0.15f, 0.55f, LoadTex("station_palette.png"));
            for (int i = 0; i < 4; i++)
                Pc($"Expedition{i}", Color.white, 0.06f, 0.68f, LoadTex($"expedition_{i}.png"), Color.white, 0.92f);
            Pc("ScreenUI", Color.white, 0.06f, 0.68f, LoadTex(tabFiles[0]), Color.white, 0.92f);

            // All 11 themes
            for (int t = 0; t < ThemeAccentColors.Length; t++)
            {
                Pc($"ThemeAccent_{t}", ThemeAccentColors[t], 0.32f, 0.56f);
                Pc($"ThemeGlow_{t}", ThemeGlowColors[t] * 0.25f, 0.10f, 0.75f, null, ThemeGlowColors[t], 1.35f);
                Pc($"ThemeFurnace_{t}", ThemeFurnaceColors[t] * 0.28f, 0.0f, 0.35f, null, ThemeFurnaceColors[t], 1.60f);
                Pc($"ThemeFloor_{t}", ThemeFloorTints[t], 0.45f, 0.44f, tFloor);
            }
            Pc("TapGlowFlash", Color.white, 0.10f, 0.80f, null, new Color(1.0f, 0.94f, 0.65f), 2.40f);
            Pc("TapBeaconFlash", Color.white, 0.10f, 0.80f, null, new Color(1.0f, 0.88f, 0.45f), 2.80f);

            // 4 VFX Particle materials
            ConfigPcParticle(CreateOrUpdateMat($"{PcMaterialsDir}/VFX_Smoke.mat", shPart), LoadTex("vfx_smoke.png"), new Color(0.85f, 0.88f, 0.92f, 0.42f), additive: false);
            ConfigPcParticle(CreateOrUpdateMat($"{PcMaterialsDir}/VFX_Spark.mat", shPart), LoadTex("vfx_spark.png"), new Color(1.00f, 0.72f, 0.20f, 0.95f), additive: true);
            ConfigPcParticle(CreateOrUpdateMat($"{PcMaterialsDir}/VFX_Star.mat", shPart), LoadTex("vfx_star.png"), new Color(1.00f, 0.88f, 0.28f, 0.95f), additive: true);
            ConfigPcParticle(CreateOrUpdateMat($"{PcMaterialsDir}/VFX_Heart.mat", shPart), LoadTex("vfx_heart.png"), new Color(1.00f, 0.48f, 0.82f, 0.95f), additive: true);
        }

        private static void EnsureQuestMaterials()
        {
            Shader shLit = FindQuestLitShader();
            Shader shToon = FindQuestToonShader();
            Shader shPartAlpha = FindQuestParticleAlphaShader();
            Shader shPartAdd = FindQuestParticleAddShader();

            var tFloor = LoadTex("factory/floor.png");
            var tHazard = LoadTex("factory/hazard.png");
            var tPanel = LoadTex("factory/panel.png");
            var tBelt = LoadTex("factory/belt.png");
            var tNameplate = LoadTex("factory/nameplate.png");
            var tLabelE = LoadTex("factory/label_e.png");
            var tDigits = LoadTex("digits_strip.png");
            var tPride = LoadTex("pride_banner.png");

            void QLit(string name, Color col, float met, float gloss, Texture2D tex = null, Color? emit = null, float em = 1f, Vector2? tile = null)
            {
                var m = CreateOrUpdateMat($"{QuestMaterialsDir}/{name}.mat", shLit);
                ConfigQuestStdLite(m, col, met, gloss, tex, emit, em, tile);
            }
            void QToon(string name, Texture2D tex, Vector2? tile = null)
            {
                var m = CreateOrUpdateMat($"{QuestMaterialsDir}/{name}.mat", shToon);
                ConfigQuestToon(m, tex, tile);
            }

            // Quest base palette
            QLit("Q_Gunmetal", new Color(0.18f, 0.19f, 0.22f), 0.78f, 0.54f);
            QLit("Q_Dark", new Color(0.07f, 0.07f, 0.08f), 0.62f, 0.45f);
            QLit("Q_Accent", ThemeAccentColors[0], 0.35f, 0.52f);
            QLit("Q_Glow", ThemeGlowColors[0] * 0.30f, 0.10f, 0.75f, null, ThemeGlowColors[0], 1.30f);
            QLit("Q_White", new Color(0.88f, 0.90f, 0.94f), 0.20f, 0.75f);
            QLit("Q_Copper", new Color(0.68f, 0.35f, 0.15f), 0.88f, 0.65f);
            QLit("Q_Gold", new Color(0.92f, 0.68f, 0.18f), 0.92f, 0.72f);
            QLit("Q_Wood", new Color(0.48f, 0.34f, 0.20f), 0.05f, 0.22f);
            QLit("Q_Red", new Color(0.76f, 0.10f, 0.06f), 0.25f, 0.55f);
            QLit("Q_Green", new Color(0.12f, 0.68f, 0.26f), 0.20f, 0.58f, null, new Color(0.08f, 0.55f, 0.18f), 0.7f);
            QLit("Q_Yellow", new Color(0.92f, 0.72f, 0.12f), 0.22f, 0.58f);
            QLit("Q_Ice", new Color(0.62f, 0.84f, 0.95f), 0.08f, 0.82f, null, new Color(0.28f, 0.56f, 0.78f), 0.9f);
            QLit("Q_Rust", new Color(0.36f, 0.16f, 0.10f), 0.05f, 0.15f);
            QToon("Q_Digits", tDigits);
            QLit("FloorTex", ThemeFloorTints[0], 0.42f, 0.42f, tFloor);
            QLit("PanelTex", Color.white, 0.30f, 0.50f, tPanel);
            QLit("PanelTexFront", Color.white, 0.25f, 0.55f, tPanel, Color.white, 0.20f);
            QLit("BeltTopTex", Color.white, 0.05f, 0.20f, tBelt, null, 1f, new Vector2(6f, 1f));

            // Quest Tablet hardware + 5 tab screens + digit materials
            QLit("Body", new Color(0.15f, 0.16f, 0.18f), 0.82f, 0.58f);
            QLit("AccentOrange", ThemeAccentColors[0], 0.28f, 0.55f);
            QLit("GripRubber", new Color(0.06f, 0.06f, 0.065f), 0.0f, 0.15f);
            QLit("GripPad", new Color(0.08f, 0.08f, 0.085f), 0.0f, 0.12f);
            QLit("CameraGlass", new Color(0.04f, 0.08f, 0.12f), 0.25f, 0.90f);
            QLit("Copper", new Color(0.68f, 0.35f, 0.15f), 0.88f, 0.65f);
            QLit("DarkMetal", new Color(0.06f, 0.065f, 0.075f), 0.70f, 0.48f);
            QLit("LedGreen", new Color(0.15f, 0.95f, 0.35f), 0.0f, 0.55f, null, new Color(0.15f, 1.0f, 0.35f), 1.3f);
            QLit("LedOrange", new Color(1.0f, 0.48f, 0.08f), 0.0f, 0.55f, null, new Color(1.0f, 0.48f, 0.08f), 1.3f);

            string[] tabFiles =
            {
                "tablet_tab0_mine.png",
                "tablet_tab1_equip.png",
                "tablet_tab2_research.png",
                "tablet_tab3_contract.png",
                "tablet_tab4_achieve.png",
            };
            for (int ti = 0; ti < tabFiles.Length; ti++)
                QToon($"PM_Q_TabletScreen_{ti}", LoadTex(tabFiles[ti]));
            for (int i = 1; i <= PocketMinerSurvey.ChapterCount; i++)
                QToon($"PM_Q_Survey{i:00}", LoadTex($"survey_{i:00}.png"));
            QToon("FieldStation", LoadTex("station_palette.png"));
            for (int i = 0; i < 4; i++) QToon($"PM_Q_Expedition{i}", LoadTex($"expedition_{i}.png"));
            QToon("ScreenUI", LoadTex(tabFiles[0]));

            foreach (string qd in new[]
            {
                "PM_Q_DigitMant", "PM_Q_DigitExp",
                "PM_Q_Tab_MoneyMant", "PM_Q_Tab_MoneyExp",
                "PM_Q_Tab_IncMant", "PM_Q_Tab_IncExp",
                "PM_Q_Tab_Area", "PM_Q_Tab_Shard",
                "PM_Q_Tab_Prest", "PM_Q_Tab_Asc", "PM_Q_Tab_Cont", "PM_Q_Tab_Fever",
                "PM_Q_Pride_LifeMant", "PM_Q_Pride_LifeExp", "PM_Q_Pride_Area"
            })
            {
                var qdm = CreateOrUpdateMat($"{QuestMaterialsDir}/{qd}.mat", shPartAlpha);
                ConfigQuestToon(qdm, tDigits);
                qdm.renderQueue = 3010;
                EditorUtility.SetDirty(qdm);
            }

            MakeCurrencyMaterials(true, shPartAlpha);
            var qLblE = CreateOrUpdateMat($"{QuestMaterialsDir}/PM_Q_LabelE.mat", shPartAlpha);
            ConfigQuestToon(qLblE, tLabelE);
            qLblE.renderQueue = 3010;
            EditorUtility.SetDirty(qLblE);

            QToon("PM_Q_Nameplate", tNameplate);

            var qPride = CreateOrUpdateMat($"{QuestMaterialsDir}/PM_Q_PrideBanner.mat", shPartAlpha);
            ConfigQuestToon(qPride, tPride);
            qPride.renderQueue = 3000;
            EditorUtility.SetDirty(qPride);

            QLit("PM_Q_Hazard", Color.white, 0.15f, 0.40f, tHazard);
            QLit("PM_Q_ShowSegOn", new Color(0.02f, 0.50f, 0.60f), 0.10f, 0.70f, null, new Color(0.0f, 0.95f, 1.0f), 1.35f);
            QLit("PM_Q_ShowSegOff", new Color(0.05f, 0.10f, 0.12f), 0.20f, 0.45f, null, new Color(0.0f, 0.10f, 0.14f), 0.2f);
            QLit("PM_Q_ShowPipOn", new Color(0.95f, 0.68f, 0.14f), 0.40f, 0.68f, null, new Color(1.0f, 0.70f, 0.14f), 1.15f);
            QLit("PM_Q_ShowPipOff", new Color(0.12f, 0.10f, 0.06f), 0.35f, 0.40f);
            for (int i = 0; i < 8; i++)
            {
                QLit($"PM_Q_ShowGem{i}", RankGemColors[i], 0.25f, 0.85f, null, RankGemColors[i], 1.15f);
                QLit($"PM_Q_PrideCrown_{i}", RankGemColors[i], 0.65f, 0.82f, null, RankGemColors[i], 1.05f);
            }
            for (int t = 0; t < ThemeAccentColors.Length; t++)
            {
                QLit($"PM_Q_ThemeAccent_{t}", ThemeAccentColors[t], 0.35f, 0.52f);
                QLit($"PM_Q_ThemeGlow_{t}", ThemeGlowColors[t] * 0.30f, 0.10f, 0.75f, null, ThemeGlowColors[t], 1.30f);
                QLit($"PM_Q_ThemeFloor_{t}", ThemeFloorTints[t], 0.42f, 0.42f, tFloor);
            }
            for (int i = 0; i < OreKeys.Length; i++)
            {
                QToon($"PM_Q_OreSpec_{i}", LoadTex($"ores/rock_{OreKeys[i]}.png"));
                QLit($"PM_Q_OreLight_{i}", OreLightColors[i] * 0.30f, 0.10f, 0.75f, null, OreLightColors[i], 0.85f + 0.12f * i);
            }
            for (int ti = 0; ti < TrophyColors.Length; ti++)
                QLit($"PM_Q_TrophyMat_{ti}", TrophyColors[ti], 0.85f, 0.70f, null, TrophyColors[ti], 0.45f);

            QLit("PM_Q_FeverGoldGlow", new Color(0.35f, 0.24f, 0.03f), 0.15f, 0.80f, null, new Color(1.0f, 0.82f, 0.20f), 1.90f);
            QLit("PM_Q_LampDim", new Color(0.14f, 0.10f, 0.06f), 0.10f, 0.30f, null, new Color(0.28f, 0.14f, 0.03f), 0.25f);
            QLit("PM_Q_BrownoutRed", new Color(0.35f, 0.02f, 0.01f), 0.0f, 0.50f, null, new Color(1.0f, 0.08f, 0.03f), 2.00f);
            QLit("PM_Q_TapGlowFlash", Color.white, 0.10f, 0.80f, null, new Color(1.0f, 0.94f, 0.65f), 2.30f);

            // Quest Particle shaders (100% VRChat/Mobile/Particles/*)
            ConfigQuestToon(CreateOrUpdateMat($"{QuestMaterialsDir}/PM_Q_VFX_Smoke.mat", shPartAlpha), LoadTex("vfx_smoke.png"));
            ConfigQuestToon(CreateOrUpdateMat($"{QuestMaterialsDir}/PM_Q_VFX_Spark.mat", shPartAdd), LoadTex("vfx_spark.png"));
            ConfigQuestToon(CreateOrUpdateMat($"{QuestMaterialsDir}/PM_Q_VFX_Star.mat", shPartAdd), LoadTex("vfx_star.png"));
            ConfigQuestToon(CreateOrUpdateMat($"{QuestMaterialsDir}/PM_Q_VFX_Heart.mat", shPartAdd), LoadTex("vfx_heart.png"));
        }

        public static Material LoadMat(bool isQuest, string name)
        {
            string dir = isQuest ? QuestMaterialsDir : PcMaterialsDir;
            return AssetDatabase.LoadAssetAtPath<Material>($"{dir}/{name}.mat");
        }

        private static Material ResolveObjectOverride(string objName, bool isQuest)
        {
            if (objName == "TouchLight") return LoadMat(isQuest, "LedGreen");
            if (objName == "SC_DigitMant" || objName == "Tab_MoneyMant" || objName == "Tab_IncMant")
                return LoadMat(isQuest, "AmountDigits");
            if (objName == "SC_DigitE" || objName == "Tab_MoneyE" || objName == "Tab_IncE")
                return LoadMat(isQuest, "AmountMiddle");
            if (objName == "SC_DigitExp" || objName == "Tab_MoneyExp" || objName == "Tab_IncExp")
                return LoadMat(isQuest, "AmountRight");
            if (objName == "V2_Pride_LifeE") return LoadMat(isQuest, isQuest ? "PM_Q_LabelE" : "ELabelMat");
            if (objName == "Tab_AreaNum") return LoadMat(isQuest, isQuest ? "PM_Q_Tab_Area" : "Tab_Area_Mat");
            if (objName == "Tab_ShardNum") return LoadMat(isQuest, isQuest ? "PM_Q_Tab_Shard" : "Tab_Shard_Mat");
            if (objName == "Tab_PrestNum") return LoadMat(isQuest, isQuest ? "PM_Q_Tab_Prest" : "Tab_Prest_Mat");
            if (objName == "Tab_AscNum") return LoadMat(isQuest, isQuest ? "PM_Q_Tab_Asc" : "Tab_Asc_Mat");
            if (objName == "Tab_ContNum") return LoadMat(isQuest, isQuest ? "PM_Q_Tab_Cont" : "Tab_Cont_Mat");
            if (objName == "Tab_FeverNum") return LoadMat(isQuest, isQuest ? "PM_Q_Tab_Fever" : "Tab_Fever_Mat");

            if (objName == "V2_Pride_Banner") return LoadMat(isQuest, isQuest ? "PM_Q_PrideBanner" : "PrideBannerMat");
            if (objName == "V2_Pride_LifeMant") return LoadMat(isQuest, isQuest ? "PM_Q_Pride_LifeMant" : "V2_Pride_LifeMant_Mat");
            if (objName == "V2_Pride_LifeExp") return LoadMat(isQuest, isQuest ? "PM_Q_Pride_LifeExp" : "V2_Pride_LifeExp_Mat");
            if (objName == "V2_Pride_AreaNum") return LoadMat(isQuest, isQuest ? "PM_Q_Pride_Area" : "V2_Pride_Area_Mat");
            if (objName == "V2_Pride_Crown") return LoadMat(isQuest, isQuest ? "PM_Q_PrideCrown_0" : "PrideCrown_0");

            if (objName.StartsWith("V2_OreSpec_", StringComparison.Ordinal) && int.TryParse(objName.Substring(11), out int oi))
                return LoadMat(isQuest, isQuest ? $"PM_Q_OreSpec_{oi}" : $"OreSpec_{oi}");
            if (objName.StartsWith("V2_Trophy_", StringComparison.Ordinal) && objName.Length == 11 && char.IsDigit(objName[10]))
                return LoadMat(isQuest, isQuest ? $"PM_Q_TrophyMat_{objName[10]}" : $"TrophyMat_{objName[10]}");

            if (!isQuest) return null;

            if (objName == "CS_Nameplate") return LoadMat(true, "PM_Q_Nameplate");
            if (objName == "Screen") return LoadMat(true, "PM_Q_TabletScreen_0");
            if (objName.StartsWith("HazardEdge", StringComparison.Ordinal)) return LoadMat(true, "PM_Q_Hazard");
            if (objName.StartsWith("SC_Seg", StringComparison.Ordinal)) return LoadMat(true, "PM_Q_ShowSegOff");
            if (objName.StartsWith("SC_Pip", StringComparison.Ordinal)) return LoadMat(true, "PM_Q_ShowPipOff");
            if (objName.StartsWith("SC_Gem", StringComparison.Ordinal) && objName.Length == 7 && char.IsDigit(objName[6]))
                return LoadMat(true, "PM_Q_ShowGem" + objName[6]);
            return null;
        }

        public static void ApplyMaterials(GameObject root, bool isQuest)
        {
            if (root == null) return;
            EnsureAllMaterials();

            string dir = isQuest ? QuestMaterialsDir : PcMaterialsDir;
            var fallback = LoadMat(isQuest, isQuest ? "Q_Gunmetal" : "Gunmetal");

            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null || r is ParticleSystemRenderer) continue;
                var station = Array.Exists(PocketMinerExpeditions.Stations, n => r.transform.name == n || r.transform.parent?.name == n);
                var objOver = station ? LoadMat(isQuest, "FieldStation") : ResolveObjectOverride(r.gameObject.name, isQuest);
                if (objOver != null)
                {
                    var arr = r.sharedMaterials;
                    for (int i = 0; i < arr.Length; i++) arr[i] = objOver;
                    r.sharedMaterials = arr;
                    EditorUtility.SetDirty(r);
                    continue;
                }

                var mats = r.sharedMaterials;
                bool changed = false;
                for (int i = 0; i < mats.Length; i++)
                {
                    string slotName = mats[i] != null ? mats[i].name.Replace(" (Instance)", "").Trim() : "";
                    if (string.IsNullOrEmpty(slotName)) continue;

                    var target = AssetDatabase.LoadAssetAtPath<Material>($"{dir}/{slotName}.mat");
                    if (target == null && slotName.Contains("."))
                    {
                        string baseSlot = slotName.Substring(0, slotName.IndexOf('.'));
                        target = AssetDatabase.LoadAssetAtPath<Material>($"{dir}/{baseSlot}.mat");
                    }
                    if (target != null && mats[i] != target)
                    {
                        mats[i] = target;
                        changed = true;
                    }
                    else if (target == null && isQuest && fallback != null && (mats[i] == null || mats[i].shader == null || !mats[i].shader.name.StartsWith("VRChat/Mobile/", StringComparison.Ordinal)))
                    {
                        mats[i] = fallback;
                        changed = true;
                    }
                }
                if (changed)
                {
                    r.sharedMaterials = mats;
                    EditorUtility.SetDirty(r);
                }
            }
        }
    }
}
