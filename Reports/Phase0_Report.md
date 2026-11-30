# Phase 0 報告書 (2026-12-01 実測)
## VM実測
- OS: Ubuntu 24.04.5 LTS, kernel 7.0.0-44
- CPU: AMD EPYC 9D25, 表示4 vCPU / 実効上限 1.5コア (ランタイム共有制限)
- RAM: ホスト表示 7.7GiB / 共有上限 6GB (6442450944 bytes)
- GPU: なし (/dev/dri なし, nvidia-smi なし)
- ストレージ: /home/hatch 150GB 永続 (使用1.1GB), / は overlay 7.5GB 揮発, /tmp 512MB
- Python 3.12.3 / Node v24.22.1 / npm 10.9.4 / Git 2.43.0
- Blender: 未導入 (今回のVMでは消失を確認。以前の記録と異なる)
- Unity Editor: なし、利用不可
- Claude Code: ~/.npm-global/bin/claude 2.1.332, ログイン済 (planTier max_20x = 現Ultra相当, subscriptionType max, 有効期限2026-12-28) ※PATHには入っていない
- Codex: 0.164.0-alpha.9
- ネットワーク: api.anthropic.com 到達可 (キーなしで401 = 接続自体はOK), api.github.com 200
- GitHub: nyooooon115 ログイン済, scopes repo/read:org/gist → 非公開リポジトリ作成権限あり
- ANTHROPIC_API_KEY: このVMの環境変数に存在しない
## クレジット判定
公式 (support.claude.com, 2026-10-30更新): Max/Ultra/Teamの月次APIクレジットは Claude API / Managed Agents / Agent SDK / claude -p を「連携したConsole組織のAPIキーで実行する場合」に適用される。プランログインで使う場合は従来通りサブスクリプション枠から消費される。
→ 結論: 制度としては適用可。ただしこのVMでは (1)Console組織連携・claim済みか確認できない (2)APIキーが未設定 のため、「付属クレジットだけで実行できる」ことが現環境では未確認。よってAPI呼び出しは行っていない (消費0 USD)。
## 未検証
- 正確なAPIモデルID ( /v1/models はキー必須のため未取得。推測で使わない )
- Unity Animatorでの演算、VRChat実機、Quest実機
