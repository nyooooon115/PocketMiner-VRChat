# PROJECT_STATE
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
