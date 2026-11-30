# L1 Animator feasibility review v4
- role: L1 VRChat/Animator設計アドバイザー / model: claude-sonnet-5-5
- tokens: in 346 / out 6748 / est $0.068172

# VRChat放置ゲーム設計レビュー

## 1) 加算・減算(繰り上がり/借り)は可能か

**可能です。ただし制約が2つあります。**

- **Animatorの条件は定数との比較のみ**で、param同士の比較はできません。
- **ParameterDriverのAdd/Set/Randomは定数のみ**で、「limbにparamの値を足す」操作はありません。Copyだけがparam間で動きます。

**定数加算+繰り上がり**
- 加算は1ステートに全limb分のAddを並べれば済みます(1 state)。
- 正規化は、ハブ状態から各limbのcarryステートへ分岐させます。条件は `L_i > 99` で、ドライバは `L_i -= 100, L_{i+1} += 1` です。処理後はハブへ戻ります。
- 1 limbあたり1 state、2 transitions(ハブ→carry、carry→ハブ)です。8 limbで約9 states、約16 transitionsになります。
- 途中値が100超でも、unsyncedのintは32bitのはずなので問題ありません(要実機検証)。

**減算+アンダーフロー阻止(param同士の比較ができないため投機実行にします)**
1. 残高をTempへCopyします(1 state)。
2. Tempから定数コストをAddの負値で引きます(1 state)。
3. 借りを正規化します。条件は `T_i < 0` で、`+100` と次limbへ `-1` です(約9 states)。
4. 最上位Tが負なら失敗として破棄し、そうでなければTempを残高へCopyして確定します(約3 states)。

合計で共通部分が約15 statesあり、コスト定数ごとに「引く」ステートが1つ必要です。

**変数加算(生産量×レベルなど)**
- 0〜99の値をlimbへ足すには、**2進分解**を使います。`k=6..0` について `T_Add >= 2^k` なら `limb += 2^k`、`T_Add -= 2^k` とします。
- 1 limbあたり約7 states、約14 transitionsです。
- 8 limb分を全部作ると約56 statesになります。

## 2) 主なリスク

1. **ステート爆発**
   - コスト表(アイテム数×レベル数)と、変数加算の2進分解の2つが原因です。
   - 対策は、コストを「等比」ではなく**少数の定数テーブル+倍々(Tempに自己加算)**に寄せることです。
   - 生産も、Phase1は上位2〜3 limbだけ扱うようにします。
2. **レイヤー競合**
   - 複数レイヤーが同フレームでparamを書くと順序が不定です。
   - **ALUレイヤーを1本**にし、`Busy`フラグと `Op` intで直列化します。
   - tickや入力は「要求フラグを立てるだけ」にします。
3. **float精度**
   - **ゲーム値にfloatは使いません**(24bit仮数で破綻します)。
   - Copyのconvert rangeもintで完結させます。
4. **tick信頼性**
   - 1秒クリップ+ExitTimeはフレームレート依存で、低FPSだと遅れます。
   - 遅れるだけでスキップはしませんが、**オフライン進行は不可能**です。
   - メニューを開いている間やAFK時にAnimatorが走るかは**要実機検証**です。
5. **保存の落とし穴**
   - Savedは退出時に保存されるので、クラッシュで巻き戻る可能性があります。
   - 保存時に負の途中値が残らないよう、Temp系は**Expression Parametersに載せません**。載せなくてもAnimator内ではローカルparamとして動作します。
6. その他、Layer Weight=0だとドライバが動きません。ドライバには**Local Only**を付けます。Write Defaultsの扱いも統一してください。

## 3) Phase1の最小パラメータ(4 limb=10^8)

**Saved・unsynced(Expression Parametersに載せる)**
- `C0..C3`: 所持コイン(各0-99)
- `P0..P1`: tickあたりの生産量
- `LvA`, `LvB`: アップグレードLv(2種)

**Synced(2個)**
- `Fx_Tier` (int)
- `Fx_Flags` (int, ビット使用)

**入力(unsynced、メニューのButton)**
- `UI_Buy` (int, 0=なし、1〜n=アイテム)

**一時(Expression Parametersに載せない)**
- `T0..T3`: 投機計算用
- `T_Add`: 変数加算の被加数
- `Op` (int): ALUの状態
- `Busy`, `TickReq`, `Ok` (bool)

**レイヤー構成**
- Tickレイヤー: 1秒クリップ→`TickReq` セット。
- ALUレイヤー: ハブ+carry/borrow+購入。
- FX表示レイヤー: `Fx_*` を読み取るだけ。

**Phase1の優先順位:** まず定数加算+carryだけで1秒tickが回ることを実機で確認し、その後に購入(投機減算)を足してください。
