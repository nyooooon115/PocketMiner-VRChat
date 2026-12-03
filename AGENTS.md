# AGENTS.md
- APIキーをコミット・ログ出力しない。キーはSecure Vault経由のみ。
- 予算上限 Phase0+1 = 5 USD。Budget/budget.py の check を通らない呼び出しは禁止。自動チャージ禁止。
- モデルIDは /v1/models で実在確認するまで推測で使わない。
- L3検証はLLMを使わずPythonで行う。
- Codex上限中はタスクを TASK_QUEUE.json に積み、無理に呼ばない。

## PocketMiner v3.1 開発・出荷不変ルール（Codex / 開発者共通）
- **同期パラメータ上限 125 / 256 bit 厳守**：`PocketMinerGenerator.ComputeSyncedBits()` を 256 bit 以下（現在 125 bit）に保つこと。新しい内部進行値は原則 `synced: false`（`saved: true, localOnly: true`）で追加し、リモート見た目同期が必要な場合のみ既存 `Fx_Flags` 等のビットを活用すること。
- **AI 管理ファイルを `Assets/` 配下に絶対置かない**：`Assets/PocketMiner/` 以下に `AGENTS.md`・`CLAUDE.md`・`GEMINI.md`・`.agents/` 等を作らない（不要な `.meta` 生成および `.unitypackage` 混入防止）。
- **既存 `.meta` の GUID と重要インポート設定を壊さない**：特に以下に注意する：
  - `Assets/PocketMiner/Materials/digits_strip.png.meta` (`guid: ed4e730559fee654083ec84bf93ec79e`, `maxTextureSize: 8192`, `alphaIsTransparency: 1`, `mipmapEnabled: 0`)
  - `Assets/PocketMiner/Materials/factory/label_e.png.meta` (`guid: 09c1fb91d886d9a42a3bf694db5ace9a`, `nPOTScale: 0`, `alphaIsTransparency: 1`)
  - `Assets/PocketMiner/Materials/pride_banner.png.meta` (`guid: d734cd7ee852da54ab5a6236643f08ed`, `alphaIsTransparency: 1`)
- **数字表示の 1:1 縦横比と枠なし透過規約**：
  - `digits_strip.png` は `8000×64`（1セル `80×64` = `1.250:1`）、`label_e.png` は `96×128`（`0.750:1`）。3D モデル上の 2桁数字クアッドは `W/H = 1.250`、`E` クアッドは `W/H = 0.750` を維持すること。
  - PC 用数字マテリアルは `Unlit/Transparent` (`renderQueue = 3010`)、Quest 用は `VRChat/Mobile/Particles/Alpha Blended` (`renderQueue = 3010`) を使用し、四角枠・暗背景を付けないこと。
- **Quest 互換性とアバター構築規約**：
  - Quest 版モデル・生成クリップ (`PM_FX_Quest.controller`) は `AudioSource = 0` かつ `VRChat/Mobile/*` シェーダー 100% を維持すること。
  - 全 Animator ステートは `writeDefaultValues = false`、空クリップ禁止、`PM_FlagDecode` / `PM_DigitSync` のみ `localOnly = false`、それ以外の全ドライバ（`PM_LocalHudSync` 含む）は `localOnly = true` を厳守すること。
- **バージョン管理とパッケージ検証**：
  - 変更時は `PocketMinerAvatarSetup.ProductVersion`、メニュー表示、`README_JP.txt`、`Tools/make_unitypackage.py` を新しい番号（次は `v3.2` 以上、`v3.1` 以前の上書き再利用厳禁）へ更新すること。
  - 必ず `python -I Tools/make_unitypackage.py` で Gzip `FNAME=0` の `.unitypackage` を生成し、すべての変更後に `python -I Simulation/sim_1000h.py` と `Tests/*.py`（全 7 本）を実行して合格させること。
