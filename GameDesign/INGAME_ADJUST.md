# 工場のVR内ポジション調整 (2026-12-01 設計)

VRChat の中から、メニューのパペットコントロールで工場の位置を動かせるようにする設計。

## 操作 (Expressions Menu)
サブメニュー「工場の位置調整」:
- **4軸パペット (移動)**: 横 = 左右 (Fx_AdjX)、縦 = 前後 (Fx_AdjZ)
- **2軸パペット (高さ)**: 縦 = 高さ (Fx_AdjY)
- リセット用ボタン: 3パラメータを 0 に戻すトグル/ボタン (値リセット)

## パラメータ
- Fx_AdjX / Fx_AdjY / Fx_AdjZ: Float、同期、保存あり (saved なので再ログイン後も位置が残る)
- 同期ビット: 位置調整に 24bit を使う代わりに、生涯獲得とエリアの数字同期 (24bit) を廃止し、合計 100bit を維持した

## 機構 (Animator)
- 各 FactoryAnchor_* の配下: PositionAdjust (Unity側プリセット) → **UserAdjust** (この設計の対象)
- UserAdjust の localPosition を FX レイヤーで駆動する:
  - X/Z: 2D Freeform Cartesian BlendTree (パラメータ Fx_AdjX, Fx_AdjZ)。クリップは中心と四隅・端の位置キーフレーム
  - Y: 1D BlendTree (Fx_AdjY)
- 変換レンジ: X ±0.60m / Z -0.20〜+0.80m / Y -0.30〜+0.90m (アンカー基準の相対移動)
- Constraint のソースは UserAdjust なので、プリセット切替とVR内調整が両立する

## 見え方
- 調整パラメータは同期されるため、フレンドの画面でも工場が調整後の位置に出る
- saved のため、自分の設定はアバターを着直しても保持される

## 未検証
- BlendTree による Transform 駆動と Constraint の併用は Unity 実機での確認が必要
- パペット操作中は値が連続変化し、同期トラフィックが増える。気になる場合は調整モード中のみ同期する設計に変更可能 (その場合はフレンド側は確定まで既定位置)
