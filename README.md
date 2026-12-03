# POCKET MINER — VRChat アバター装着型 放置採掘工場＆タブレット (v3.2)

腕・腰装着タブレット ＋ アバター連動ミニチュア採掘工場。実行時ロジックはすべて **FX Animator / VRCAvatarParameterDriver / VRC Constraints / VRC Contact Receiver / Modular Avatar** のみで完結し、アバター内 Udon/C# 実行コードはありません（`Assets/PocketMiner/Editor/` 配下は Unity エディタ生成・セットアップ専用）。

## タブレットの使い方（v3.2）

下の5つのタブで画面を切り替え、右側のボタンで操作します。「採掘」では時空結晶と序盤の鉱石を図鑑形式で紹介します。「設備」と「研究」では各ボタンに強化対象を表示します。

## v3.2 現在の主な仕様
- **1,000時間超プレイ対応 `$1 → $99 E98` グーゴル経済** (`GameDesign/v3_balance.json`, `Simulation/sim_1000h.py`)
  - 序盤15分の立ち上がりから数時間で初惑星移転（転生）、数十時間で第3階層「★次元超越」、800〜1,200時間で極限 `E98` 到達を想定したロングカーブ設計。
- **多層転生 ＆ 全7設備シナジー**
  - 採掘機・精錬炉・コンベア・発電機・ドローン3機・倉庫サイロ・研究所。電力不足で停電点滅（0.40倍）、余裕電力 `+6` で過負荷ブースト（1.58倍）。
  - 60秒周期ランダム鉱脈イベント 3 種（豊鉱脈 2倍 / 時空亀裂 4倍 / 太陽嵐 過負荷時 2.5倍）。
  - 99%到達制限付きの納品契約 ＆ 30秒ゴールデンラッシュ（4倍）、フレンド工場タップで60秒 2倍応援 ＋ ラッシュ `+25%` 充填。
  - 3段階転生：`惑星移転（転生）` → `銀河シャード ◆（4種）` → `★次元超越（スターコア 3種）`。
- **枠なし＆縦横比 1:1 高精細数字表示 (PC / Quest)**
  - `digits_strip.png` (`8000×64` RGBA, 1セル `80×64` = `1.250:1`), `factory/label_e.png` (`96×128` RGBA = `0.750:1`), PC `Unlit/Transparent` / Quest `VRChat/Mobile/Particles/Alpha Blended` (`renderQueue = 3010`)。
- **日本語 UI ＆ VRChat 最適化**
  - 2段12スロットライブ HUD 付き 5タブ直接タッチタブレット (`tablet_v5_{PC,Quest}.fbx`)、全14ページ Expressions Menu、頭上自慢ホログラム、14種鉱石＆6実績棚、11テーマ外観 (`factory_v13_PC.fbx`, `factory_v3_Quest.fbx`)。
  - 同期容量 **`125 / 256 bit` 厳守**。Quest 版は **AudioSource `0`**・**`VRChat/Mobile/*` シェーダー 100%**（工場 `57,196` 三角面）。

## よく使う検証・ビルドコマンド
```bash
# 1,000時間経済シミュレータ
python -I Simulation/sim_1000h.py

# 全 Python 回帰テスト（7本）
python -I Tests/test_v3_1000h.py
python -I Tests/check_generator.py
python -I Tests/check_purchase_generator.py
python -I Tests/test_engine.py
python -I Tests/test_phase2.py
python -I Tests/test_endless.py
python -I Tests/test_evolution.py

# テクスチャ／FBX／UnityPackage 再ビルド
python -I Tools/textures/build_v3_ui_and_vfx.py
blender --background --python Tools/blender/build_v3_models.py
python -I Tools/make_unitypackage.py
```

導入方法は [Assets/PocketMiner/README_JP.txt](Assets/PocketMiner/README_JP.txt)、現在状態・既知事項は [PROJECT_STATE.md](PROJECT_STATE.md)、作業ルールは [AGENTS.md](AGENTS.md) を参照してください。
