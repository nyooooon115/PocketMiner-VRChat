# PROJECT_STATE

## 2026年12月4日　Unityの導入ツール更新 v4.4

`OKINTAMA` では導入スクリプトと画面画像が v4.3 になった後も、Unity が読み込む `PocketMiner.Editor.dll` に v4.2 のメニューが残っていました。旧パッケージは新旧ともに収録ファイルの更新日時が1970年1月1日でした。v4.4 は各ファイルにリリース日時を付け、Unity メニュー、開いたままの導入ウィンドウ、生成ログに同じリリース番号を使います。

開発ブランチは `codex/fix-unity-update-v4-4` です。配布物は `Release/PocketMiner_v4.4.unitypackage`（MD5 `46AF7729F7B2AD355CADBF8298713038`）、操作ガイドは `Release/update_v4_4.png` です。更新後は `Tools > PocketMiner > 選択中のアバターに追加 (v4.4)` で確認できます。

編集中の `OKINTAMA` では配布版と一致した28ファイルをバックアップして差し替えました。導入スクリプト7本とアセンブリ定義の内容を配布物と照合し、再コンパイル後の DLL で v4.4 のメニュー登録と導入ツールのタイトルを確認しました。シーン上のアバターへの再セットアップとシーン保存は行っていません。Python の検査9本と1,200時間分のシミュレーションも完了しています。

## 2026年12月3日　タブレットの自由配置 v4.3

開発ブランチは `codex/free-tablet-v4-3` です。取り出すと目の前に置かれ、画面下のグリップをどちらかの手で握って移動し、手を開くと位置と角度を保持します。「タブレット操作 > 配置・持ち替え」にデスクトップの移動・固定と呼び戻しがあります。タブレット1台で画面表示、ボタン、握り判定を共有します。配置モードを同期し、ワールド座標は各クライアントで再現します。キット単体の同期容量は125ビットです。

Unity 2022.3.22f1・VRChat SDK 3.10.5で人型アバターに装着しました。PC用・Quest用で歩行・回転後の位置と角度の保持、持ち直し、再配置、再表示を確認しました。置いた画面では両手の指で各18点、合計36点が反応し、隣のボタンの同時反応は0件でした。両手の握り判定と5種類のメニュー操作を検査し、Windows用のSDKビルドに成功しました。ヘッドセットを使った操作と複数クライアント間の表示は未検証です。

配布物は `Release/PocketMiner_v4.3.unitypackage`、操作ガイドは `Release/tablet_place_v4_3.png` です。パッケージのMD5は `867FB3F36E5694B00CF16EA50D80433C` です。

## 2026年12月3日　アバター装着版 v4.2

開発ブランチは `codex/field-expeditions-v4-2` です。地質調査42件の先に4区間・12作戦の遠征を追加しました。作戦ごとの必要試料、設備レベル、報酬は `Assets/PocketMiner/Editor/expeditions.json` と生成済みコントローラーで照合しています。

- SDKの人型サンプルに取り付け、Windows向けのローカルビルドに成功しました。キット単体の同期パラメーターは125ビットです。
- Unityの再生モードで、指先を左手・右手・腰の合計27ボタンの中央と両側に移動しました。81点とも対象ボタンが反応し、同じ画面の隣接ボタンの反応は0件でした。
- PC用・Quest用の各コントローラーで31通りの操作を検査しました。押したボタンの緑の点灯、押したまま隣に滑らせたときの二重入力防止、指を離したときの消灯を確認しました。
- このPCではVRChat本体が起動し、SteamVRがヘッドセット未検出を記録しました。ヘッドセットを装着した状態での指の感触とQuest単体での動作は未確認です。
- 配布物は `Release/PocketMiner_v4.2.unitypackage` です。パッケージのMD5は `25C9F9E407323E024DEC9124FC5F7E68` です。

## 初期開発時の記録

- 更新: 2026-12-01 07:09 JST時点の作業
- Phase: 0完了, 1はPython検証まで完了 / Unity以降は未着手・未検証
- API消費: 0.000004 USD / 1 call (Haiku ping検証のみ)。APIキー設定済み、/v1/modelsでモデルID実在確認済み (opus-5-5 / sonnet-5-5 / haiku-5-5)。ただし請求が付属クレジットから引かれたかはAPI側で照合できず、ConsoleのUsage/Billing画面での目視確認が残る
- 予算残: 4.999996 USD (Phase0+1 cap)
- テスト: 境界値 OK / 100万回加算 OK (5.8s) / 経済シミュレーション OK
- Blender: 現在のVMでは未導入（VM置換で消失、setup.shは ~/workspace/3d-poc/setup.sh にあり再導入可能）
- Unity: このVMでは利用不可。Unity作業はWindows側が必要
- GitHub: nyooooon115/PocketMiner-VRChat (PRIVATE) 作成・push済み b5a3906
次: 1) ユーザーが claude.ai Settings > Billing でConsole組織を連携 + クレジットclaim確認 2) その後にAgent SDK導入とモデルID実在確認

- Agent SDK: claude-agent-sdk 0.2.189 を AgentSystem/.venv に導入・import確認。ただしSDK実行はClaude CLI経由で、このVMではサブスクリプションログイン認証になるため、APIキー(クレジット対象)での生成はMessages API経由に統一した
- エージェント実行実績: L1 Sonnet レビュー完了 / L2 Haiku パラメータ案完了 / L3検証で同期9bit・全テスト合格
- API累計消費: 0.124884 USD / 残り 4.875116 USD。Sonnetの思考トークンで空振り2回 ($0.0563) を含む。今後mid/topは max_tokens 8000 前提
- Animator生成ツール: Assets/PocketMiner/Editor/PocketMinerGenerator.cs をSonnetで生成 (219行)。L3静的検証合格 (括弧バランス、全パラメータ、必須API)。TickドライバのlocalOnlyをL1指導に合わせて修正済み。Unityコンパイル・実機動作は未検証 (Windows Unity 2022.3 + SDK3が必要)
- API累計: $0.172326 / 残り $4.827674
- Blender: aptがシステム側aptロックで使えず、公式ミラーから Blender 4.0.2 を ~/opt/blender-4.0.2 に導入 (ホーム永続なのでVM置換でも残る)
- 腕装着端末モデル v1: PC版 2,152 tris / 3マテリアル, Quest版 536 tris / 1マテリアル (Tools/blender/build_terminal.py で再生成可能)。レンダリング確認済み。Unity取り込み・Quest実機は未検証
- 購入生成ツール追加済み (PocketMinerPurchaseGenerator.cs, 静的検証合格, Unity未検証)
- API累計: $0.227306 / 残り $4.772694
- 設計変更: 端末はタブレット型に変更 (ユーザー決定 2026-12-01)。タブレット v1: PC 2,432 tris/3mat, Quest 608 tris/1mat、レンダリング確認済み
- ミニチュア工場 v1: PC 2,988 tris/3mat, Quest 964 tris/1mat。合計 (タブレット+工場): PC 5,420 tris (目標15,000以下 OK), Quest 1,572 tris (目標2,000以下 OK)。レンダリング確認済み
- Phase2 Pythonシミュレーション: コンテンツデータ完成 (鉱石6/設備7x30/研究20/エリア5/実績30/移転10)、精錬・電力ゲート・移転のテスト合格。
- 経済バランスは未調整: 30時間貪欲シミュレーションで総獲得 約96,840。研究 (最大50万) や最終エリア (25万) に届かず、目標の20-30時間クリアには価格/生産の再調整が必要と判明 (既知の問題として記録)。
- 数字表示設計: 100進リム=10進2桁をそのまま表示する方式を GameDesign/DIGIT_DISPLAY.md に記録 (Unity未検証)。
- 経済調整1回目: 売却価格x3、採掘の複利成長を導入。基準シミュレーション (発電優先の自動プレイ) で30時間の生涯獲得 約9,466万、エリア5到達・移転4回。能動プレイではコンテンツ消化可能な水準になったが、20-30時間クリアの精密調整は未完 (プレイ戦略で大きく変動するため)。
- 数字ストリップテクスチャ生成: digits_strip.png (9600x96, 00-99) と半分サイズ版を Materials/ に配置。
- メニュー生成ツール追加 (PocketMinerMenuGenerator.cs)。対応する UI_Sell / FactoryOpen / TabletShow をパラメータ設計に追加し同期は合計18bit。うちBool 2件は生成ツールのパラメータ埋め込み (Int専用構造) への反映がTODOとして残る。
- Boolパラメータ生成対応完了 (FactoryOpen/TabletShow を生成ツールに埋め込み、厳格チェック合格)。
- 経済調整v3: 基準シミュレーションでエリア5到達7.5h (自動プレイ)。詳細は Reports/Balance_Report.md。ブラウンアウト方式を採用しソフトロックを解消。
- 無限コンテンツ実装 (Python参照モデル): 深層エリア/シャード/反復研究/契約/実績系列。200時間シミュレーションでエリア16・移転20回・契約150件まで進行し続け、所持金は上限の90%でクランプされ溢れないことを検証。極端な桁では float64 精度のため数値は目安 (設計の性質検証が目的)。
- 工場v2詳細版を制作 (PC 20,924tris / Quest 9,776tris、テクスチャ5種、レンダリング確認済み)。Questポリ予算はユーザー指示で70kに引き上げ済み。
- 工場進化システム: 設備Lv10/20/30で段階1-3に進化。Fx_Tier(8bit)に4設備x2bitを詰める設計 (Python検証済み)。進化パーツ39個を追加した factory_v3_PC (全段階ONで25,096tris) と段階0/MAXの比較画像を作成。Animatorでの表示切替は未検証。
- 品質パス ($1予算, 実消費$0.385): Opusレビューで工場ディテールパス仕様 (小物15種) を取得し、Sonnetが実装スクリプトを生成、Blenderで実行・検証。Q_小物95個追加、factory_v4_PC は 27,096 tris (v3比+2,000)。Opus出力は上限で途中終了し改善2-5は未取得、Sonnet初回も途中終了し再試行で成功。
- Opus改善2-5を適用 (消費$0.077): バランスv4、研究/実績の再構成、UI v2 (tablet_ui_main.png差し替え)、演出設計 PRESENTATION.md + OreTierパラメータ追加。全テスト合格。


## v3.1 現在状態（2026-12-03, Codex 引き継ぎ用）
- **最新配布パッケージ**: `Release/PocketMiner_v3.1.unitypackage`
  - 規模: `16 folders + 786 files = 802 items` / `5,915,526 bytes (5.64 MiB)` / `FNAME=0` / `0` 重複 GUID
  - SHA-256: `b3e0293f9c5cd268bf0645dd8594f5183d40dee748761c11f8bbfebae19e370f`
- **プレビュー画像 (`Release/preview_v3_1_*.png`, Linear DX11 レンダー検証済み)**:
  - `preview_v3_1_pc_hud_closeup.png`, `preview_v3_1_pc_tablet_hero.png`, `preview_v3_1_pc_factory.png`, `preview_v3_1_pc_tablet_tabs.png`, `preview_v3_1_pc_themes.png`, `preview_v3_1_quest_factory.png`
- **現行出荷モデル 4 本**:
  - PC: `Assets/PocketMiner/Models/PC/factory_v13_PC.fbx` (`64,972` tris), `Assets/PocketMiner/Models/PC/tablet_v5_PC.fbx` (`8,082` tris)
  - Quest: `Assets/PocketMiner/Models/Quest/factory_v3_Quest.fbx` (`57,196` tris <= 64,000), `Assets/PocketMiner/Models/Quest/tablet_v5_Quest.fbx` (`4,006` tris)
- **v2.0 → v3.0 → v3.1 で実装・修正済みの主な内容**:
  1. **数字枠撤去＋縦横比 1:1 高精細補正**: `digits_strip.png` (`8000×64` RGBA, 1セル `80×64`, `maxTextureSize: 8192`)・`factory/label_e.png` (`96×128` RGBA, `nPOTScale: 0`)、PC `Unlit/Transparent` / Quest `VRChat/Mobile/Particles/Alpha Blended` (`renderQueue: 3010`)、全 3D クアッド `1.250:1` / `0.750:1` 化。
  2. **1,000時間超放置ゲームバランス**: `$1 → $99 E98` (`MScale=0..46`)、全7設備シナジー、実電力負荷・停電 (`Brownout`)・余裕 `+6` 過負荷 (1.58倍)、60秒鉱脈イベント 3種、99%制限納品契約、30秒 4倍ゴールデンラッシュ、60秒 2倍フレンド応援 (`+25%` 充填)、3段階転生（惑星移転 → 銀河シャード◆ → ★次元超越/スターコア）。
  3. **UI・メニュー・Animator 検証済み仕様**: 5タブ日本語UI＋2段12スロットライブ HUD、全 14 ページ `VRCExpressionsMenu`、PC `PM_FX.controller` (58層) / Quest `PM_FX_Quest.controller` (56層)、`125 / 256 bit` 維持。
- **検証済みステータス（すべて PASS）**:
  - Roslyn C# 構文検査 (`5` ファイル・エラー `0`)
  - `Simulation/sim_1000h.py` ＋ `Tests/*.py` 全 7 本 (`exit 0`)
  - Unity 2022.3.22f1 Linear DX11 バッチ検証 ＋ NDMF (`ManualProcessAvatar`) ＋ クリーン環境 2 パス `.unitypackage` インポート検証 (`allPassed: true`, `failureCount: 0`, `importedMenus: 14`, `125 bit`, Quest `AudioSource=0` / `VRChat/Mobile/*` 100%)
- **Quest 実機ステータス ＆ 今後の拡張候補**:
  - Quest 単体でもそのままフルプレイ可能（モバイルシェーダー 100%・音源 0）。ただし工場＋タブレット3箇所で合計約 `69,214` 三角面・コンタクト `28` 個あるためパフォーマンスランクは **`Very Poor`**（自視点・相手が「アバターを表示」すれば可視）。
  - **今後の任意改善案**: 他ユーザーからも初期状態で常時表示される **`Poor` ランク以下版（合計 20,000 三角面以下・コンタクト 16 個以下・圧縮サイズ大幅削減）** の超軽量 Quest プリセット追加。
