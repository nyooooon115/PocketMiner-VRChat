# アバターへの「ぽん付け」手順 (Modular Avatar)

POCKET MINER は Modular Avatar (MA) でアバターに載せる設計。アバター本体は改変せず、アップロード時に MA が自動でマージするので、外すときもオブジェクトを消すだけ。

## 前提
- VRChat Creator Companion (VCC) のアバタープロジェクト (SDK3)
- Modular Avatar を VCC から導入済み
- 本リポジトリの Assets/PocketMiner をプロジェクトの Assets にコピー済み
- 生成ツールで PocketMiner_FX.controller / PocketMiner_Params.asset / PocketMiner_Menu.asset を生成済み

## 手順 (自動)
1. Hierarchy でアバターのルートを選択
2. メニュー **PocketMiner/アバターに一括セットアップ** を実行 (PocketMinerAvatarSetup.cs)
3. アバター直下に `PocketMiner` ができ、タブレット・工場・FXマージ・パラメータ・メニューが一括で付く
4. そのままアップロード (MA が自動マージ)

## 手順 (手動の場合の構成)
```
AvatarRoot
└─ PocketMiner
   ├─ Tablet   (tablet_v2_PC.fbx) + MA Bone Proxy → LeftHand
   ├─ Factory  (factory_v10_PC.fbx) + MA Bone Proxy → Hips (前方・足元に展開)
   ├─ ModularAvatarMergeAnimator → PocketMiner_FX.controller (FX)
   ├─ ModularAvatarParameters    → phase1_parameters.json の17パラメータ
   └─ ModularAvatarMenuInstaller → PocketMiner_Menu.asset
```

## 調整ポイント
- タブレットの握り位置: Tablet の Position/Rotation を手に合わせて微調整 (既定値は目安)
- 工場の位置: Factory の Position で展開位置を調整。腰追従の浮遊ジオラマ方式で、地面に完全固定する方式ではない (アバター単体の制約)
- 同期パラメータは合計 34/256 bit。アバター側の既存パラメータと合算して上限内か確認すること
- Quest 版: Models/Quest 側のモデルに差し替え、マテリアルは VRChat/Mobile 系で作り直す (DESIGN.md の Quest 方針参照)

## 注意
- Unity コンパイルと実機マージは未検証 (VM に Unity が無いため)。初回は必ずテスト用アバターで確認すること
- MA のバージョンにより Bone Proxy の追従モード等の既定値が異なる場合がある
