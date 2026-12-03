using System;
using UnityEditor;
using UnityEngine;

namespace PocketMiner.Editor
{
    [Serializable]
    public class PocketMinerSurvey
    {
        public const int ChapterCount = 14;
        [Serializable] public class Job { public string title, gear; public int level, cost, reward; }
        [Serializable] public class Chapter { public string site, ore; public Job[] jobs; }
        public Chapter[] chapters;
        public static readonly (int action, int done, int cost, string output, int amount, string label)[] Recipes =
        {
            (18, 6, 20, "ContractProg", 30, "選鉱・試料20 → 契約+30%"),
            (19, 18, 48, "Shards", 1, "結晶精製・試料48 → ◆1"),
            (20, 36, 96, "StarCores", 1, "星核合成・試料96 → ★1")
        };

        public static PocketMinerSurvey Load()
        {
            var text = AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/PocketMiner/Editor/survey_catalog.json");
            var catalog = text == null ? null : JsonUtility.FromJson<PocketMinerSurvey>(text.text);
            if (catalog?.chapters?.Length != ChapterCount || Array.Exists(catalog.chapters, c => c?.jobs?.Length != 3))
                throw new InvalidOperationException("地質調査データを読み込めません。");
            return catalog;
        }
    }
}
