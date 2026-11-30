# POCKET MINER 設計 (Phase1最小構成)
- ループ: 自動採掘(1 ore/s x miners) → 売却(1:1) → 設備購入(miner, 初期50, x1.5+1)
- 数値: 100進数リム方式。各リム0-99 = VRChat int 1個(0-255)に収まる。8リムで最大 100^8=10^16。
  比較方式: 10進文字列方式はパラメータ数が多く、float方式は精度不足(2^24)のため不採用。100進が状態数/パラメータ数のバランス最良と判断（要Animator実機検証）。
- パラメータ予算: 同期は256bit上限。ゲーム進行は全て unsynced/local + saved。同期するのは工場外観の段階表示のみ（Int 8bit x2程度を想定）。
- Saved: 公式仕様でパラメータはローカル保存・avatar ID単位。デフォルトで saved 有効、個別に無効化可。
- できないこと（正直に記録）: ログアウト中の生産はアバター単体では不可。次回起動時に「経過時間で補填」もVRChat内に信頼できる時計がないため Phase1では実装しない。
- PC/Quest: パラメータは名前でなく「リスト位置+型」で同期されるため、PC/Questで同一 Expression Parameters 資産を使うこと。

## L1レビューで判明したAnimator制約 (2026-12-01, Sonnet 5.5レビュー + 要実機検証)
- ParameterDriverのAddは定数のみ。パラメータ同士の加算はできない (Copyのみがパラメータ間)。
- 定数加算+carry: 約9 statesで可能。購入は「TempへCopy→定数減算→借り正規化→最上位が負なら破棄、でなければ確定」の投機実行にする。
- 変数加算 (生産量など) は2進分解が必要で約7 states/limb。Phase1は扱うlimbを絞る。
- 演算は単一ALUレイヤーに直列化 (Busy/Op)。Temp系はExpression Parametersに載せない。
- Phase1は4 limb (最大10^8) から始める。全文: Reports/agent_outputs/L1_animator_review.md
