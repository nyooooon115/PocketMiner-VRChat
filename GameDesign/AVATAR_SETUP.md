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

## タブレットの持ち方・取り出し位置 (2026-12-01 追加)
- 取り付け先は3プリセット: 左手 / 右手 / ホルスター (腰)。ゲーム中は Expressions Menu の「持ち方」から TabletAttach で切り替えられる (同期されるので他の人にもその持ち方で見える)。
- 細かい位置合わせ: 各マウントの中の **GripAdjust** という空オブジェクトの Transform を Scene ビューでドラッグするだけ。モデル本体には触らないので、握り位置・角度・手からの距離を自由に変えられる。
- 「取り出す位置」= マウントの位置そのもの。TabletShow を ON にすると、選択中のマウント位置にタブレットが現れる。
- 既定値は目安。アバターの手の大きさに合わせて GripAdjust で調整すること。
- FX 側の配線: TabletAttach の値で TabletMount_L/R/Holster の SetActive を切り替えるレイヤーが必要 (生成ツールへの追加は Unity 作業時に実施)。

## 工場の出す位置 (2026-12-01 追加)
- 配置は4プリセットをメニューで切り替える (FactoryPlaceA/B の2bit、同期されるので他の人にも同じ位置に見える):
  0=足元前方 (標準サイズ) / 1=横に大きく (1.8倍) / 2=頭の横に浮遊 (0.45倍) / 3=手のひら (0.3倍)
- 実装は「工場1個 + アンカー4個 + VRC Parent Constraint」。工場のコピーを増やさないのでポリゴン数は増えない。FX側で FactoryPlaceA/B に応じて Constraint のソース Weight (0/1) を切り替える配線が必要。
- 位置の微調整は各 FactoryAnchor_* の **PositionAdjust** をドラッグするだけ (位置・回転・大きさ)。
- プリセットを増やす場合: アンカーを複製して Constraint のソースに追加し、選択bitを増やす (Int化すると+6bit)。
- 「歩いて行ってその場に置きっぱなし」にする方式は、VRC Constraint の世界固定系ギミックで実現できる可能性があるが、Unity実機での検証が必要なため未実装。現状はプリセット切替が確実な方式。

## Quest版工場 (2026-12-01 作り直し)
- `Models/Quest/factory_Quest.fbx` が現行仕様 (v11相当: 進化・テーマ・コンソール・ショーケース込み) の Quest 版。
- 実測: 55,474 tris (全テーマパック込み) / マテリアル18種 (パレット統合済み)。タブレット Quest 版と合わせても 70k 以内。
- 簡略化の内容: 微細部品59個を削除、大きいメッシュ31個をポリゴン削減、マテリアルを色パレット化 (テーマ切替は Q_Accent / Q_Glow の色変更で表現する想定)。
- Unity では各マテリアルを VRChat/Mobile 系シェーダーで作ること。さらに軽くしたい場合は、使わないテーマパック (TS*_) を削除すれば約7k tris 削減できる。

## フレンドのタップ反応センサー (2026-12-02 追加)
- セットアップツールが Factory の子に `TapSensor` (VRC Contact Receiver) を自動で付ける。設定値と仕組みは `GameDesign/TAP_REACTION.md` を参照。
- 自動追加に失敗した場合は、Factory の子に空オブジェクト `TapSensor` を作り、VRC Contact Receiver を手動で追加する: Parameter=`PM_Tap`、Type=Constant、Radius=0.5、Allow Self=OFF、Allow Others=ON、Local Only=ON、Collision Tags=`Hand` と `Finger`、位置は工場ローカル (0, 0.45, 0.25) を目安に調整する。
- FX 側の配線 (PM_Tap → Fx_Flags bit3 のタイマー処理と反応アニメ) は Unity 側作業として残る。
