using System;
using UnityEditor;
using UnityEngine;

namespace PocketMiner.Editor
{
    [Serializable]
    public class PocketMinerExpeditions
    {
        public static readonly string[] Stations = { "BoreTower", "WashPlant", "RelayArray" };
        public static readonly string[] Counts = { "ExpDrill", "ExpWorks", "ExpRelay" };
        [Serializable] public class Job { public string title, gear; public int cost, level; }
        [Serializable] public class Leg { public string site, ore; public Job[] jobs; }
        public Leg[] legs;
        public static PocketMinerExpeditions Load()
        {
            var asset = AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/PocketMiner/Editor/expeditions.json");
            var catalog = JsonUtility.FromJson<PocketMinerExpeditions>(asset.text);
            if (catalog.legs.Length != 4 || Array.Exists(catalog.legs, leg => leg.jobs.Length != 3))
                throw new InvalidOperationException("遠征データが不正です。");
            return catalog;
        }
    }
}
