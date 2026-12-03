# POCKET MINER — VRChat アバター装着型 放置採掘工場＆タブレット (v4.0)

地質調査手帳の遊び方（v4.0）

1. 採掘タブの「地質調査手帳」で、次の依頼を確認します。デスクトップでは Expressions Menu の「研究・契約・転生」から手帳を開いて報告できます。
2. 自動採集で試料を蓄えます。手動採掘で4個追加され、ドローンをLv2・Lv6に育てると自動採集量が増えます。試料の上限は99個です。
3. 鉱区・設備レベル・必要試料数を満たして「調査を報告」を押します。最初の「露頭の採炭」は設備不要で試料6個。報告すると1シャードを獲得します。報酬が99個を超える場合は先にシャードを使ってください。
4. 1鉱区につき3件、合計42件です。上部の「報告済」は完了件数です。3件ごとに手帳が次の鉱区に切り替わります。進捗は保存され、惑星移転や次元超越の後も続きから遊べます。
5. 報告6件で選鉱（試料20個 → 契約進捗30ポイント）、18件で結晶精製（48個 → シャード1個）、36件と次元超越1回で星核合成（96個 → スターコア1個）が開きます。「研究・契約・転生 > 研究・試料加工」で繰り返し使えます。加工後の所持数や契約進捗が99を超える場合は材料を消費しません。

腕・腰装着タブレット ＋ アバター連動ミニチュア採掘工場。実行時ロジックはすべて **FX Animator / VRCAvatarParameterDriver / VRC Constraints / VRC Contact Receiver / Modular Avatar** のみで完結し、アバター内 Udon/C# 実行コードはありません（`Assets/PocketMiner/Editor/` 配下は Unity エディタ生成・セットアップ専用）。

## タブレットの使い方（v4.0）

下の5つのタブで画面を切り替え、右側のボタンで操作します。「採掘」では時空結晶と序盤の鉱石を図鑑形式で紹介します。「設備」と「研究」では各ボタンに強化対象を表示します。

## v4.0 現在の主な仕様
- **1,000時間超プレイ対応 `$1 → $99 E98` グーゴル経済** (`GameDesign/v3_balance.json`, `Simulation/sim_1000h.py`)
  - 序盤15分の立ち上がりから数時間で初惑星移転（転生）、数十時間で第3階層「★次元超越」、800〜1,200時間で極限 `E98` 到達を想定したロングカーブ設計。
- **多層転生 ＆ 全7設備シナジー**
  - 採掘機・精錬炉・コンベア・発電機・ドローン3機・倉庫サイロ・研究所。電力不足で停電点滅（0.40倍）、余裕電力 `+6` で過負荷ブースト（1.58倍）。
  - 60秒周期ランダム鉱脈イベント 3 種（豊鉱脈 2倍 / 時空亀裂 4倍 / 太陽嵐 過負荷時 2.5倍）。
  - 契約99%で納品。フレンドが工場に触れると60秒間収益が2倍になり、試料が25個加わります。
  - 3段階転生：`惑星移転（転生）` → `銀河シャード ◆（4種）` → `★次元超越（スターコア 3種）`。
- **枠なし＆縦横比 1:1 高精細数字表示 (PC / Quest)**
  - `digits_strip.png` (`8000×64` RGBA, 1セル `80×64` = `1.250:1`), `factory/label_e.png` (`96×128` RGBA = `0.750:1`), PC `Unlit/Transparent` / Quest `VRChat/Mobile/Particles/Alpha Blended` (`renderQueue = 3010`)。
- **日本語 UI ＆ VRChat 最適化**
  - 2段12スロットライブ HUD 付き 5タブ直接タッチタブレット (`tablet_v5_{PC,Quest}.fbx`)、全14ページ Expressions Menu、地質調査手帳、14種鉱石＆6実績棚、11テーマ外観 (`factory_v13_PC.fbx`, `factory_v3_Quest.fbx`)。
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
