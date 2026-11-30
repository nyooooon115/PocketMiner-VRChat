# AGENTS.md
- APIキーをコミット・ログ出力しない。キーはSecure Vault経由のみ。
- 予算上限 Phase0+1 = 5 USD。Budget/budget.py の check を通らない呼び出しは禁止。自動チャージ禁止。
- モデルIDは /v1/models で実在確認するまで推測で使わない。
- L3検証はLLMを使わずPythonで行う。
- Codex上限中はタスクを TASK_QUEUE.json に積み、無理に呼ばない。
