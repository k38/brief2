# アレクサンドロス東征記 開発用ファイル

公開中のゲーム（リポジトリ直下の `index.html`）の元になるファイル一式です。
「ガリア戦記」（k38/brief）のしくみをコピーして作りかえました。ガリア戦記の場面・台本・戦闘データは取りのぞき、しくみ（会話・作業・戦闘・記録・曲）だけを残しています。

## ファイル

| ファイル | 内容 |
|---|---|
| `src.html` | ゲームの全ソース（1ファイル）。陸地データの所だけ `%%LAND%%` になっている |
| `build.py` | `src.html` に `geo/land.txt` を埋めこみ、`index.html`（公開用）と `test.html`（テスト用）を作る |
| `three.local.js` | three.js r149。`test.html` はこれを読む（公開用は CDN） |
| `geo/ext2.js` | 地図の陸地データ（`land.txt`）を作るスクリプト。範囲は経度 18〜78、緯度 22〜46（ギリシア〜インド）。カスピ海は穴（`#` のあと）として書き出す |
| `geo/land.txt` | 今使っている陸地データ（`陸|陸|…#穴|穴`） |
| `tests/` | Playwright のテスト用スクリプト（下記） |

曲はリポジトリ直下の `bgm/` にあります。`ink.mp3`＝物語・地図・作業（「東征記」The Commander's Tent）、`shields.mp3`＝戦闘（「戦闘」Iron Phalanx）。どちらもくり返し再生のため、前後の無音を切ってある。`marble`（政敵）・`victory`・`defeat` はまだガリア戦記の曲を仮に使用。

## ビルドと確認

```
python3 build.py                     # index.html と test.html ができる
node --check /tmp/g.js               # build.py が書き出す JS の文法チェック
python3 -m http.server 8765          # このフォルダで起動
```

公開：`index.html` をリポジトリ直下にコピーして push。

### テスト（Playwright, 390×760, SwiftShader）
- `shots.py 場面,変化,ミリ秒 ...` 場面の写真（`/tmp/a_場面_変化.png`）。例：`map,persia,3000 chaer,charge,3500`
- `story.py 章番号 手数 写真の番号` 章の物語を進める（作業は正解を選び、ゲージは緑で押す）
- `bot1.py 1` 第1章の戦闘を最後まで自動で遊ぶ（1＝退くふりを使う、0＝使わない）
- `bot4.py` 第4章（グラニコス）の戦闘を自動で遊ぶ
- `bot3.py` 第3章（テーベ）の戦闘を自動で遊ぶ。マスの選択は `__gal().onTile(x,y)` を直接よぶ（長槍や旗にクリックがさえぎられないので、こちらのほうが確実）
- `rec.py` 記録（関係図・出来事）の写真
- `sheet.py 出力.png 写真...` 写真を1枚にならべる
- `test.html` には `window.__gal()`（`U,F,S,scr,wp,render,onTile` など）, `__works`, `__show(場面,変化)`, `__fin()`, `__win()`, `__lose()` がある

## しくみ（src.html の中）

- **章** `CH=[{short,sub,name,year,pre,battle,post,did,learn,next}]`。`battle:null` なら戦闘なし（序章）
- **物語の1ページ** `{bg:'場面:変化', tag:[年, 場所], t:'文', sp:'話す人', pp:['人物'], ev:'出来事ID', work:'作業名', hero:'立ち絵', bgm:'senate'(政敵の曲), fb:1(回想)}`
- **場面** `scXxx()` が `{g, cam, cams, pose(v), setVariant(v), update(t), api}` を返す。登録は `getScene` の並び
  - 人の形は `soldier(種類)`。ギリシアまわりの種類は `GK`：`m` 長槍の歩兵, `v` 近衛の歩兵, `mc` 仲間の騎兵, `a` アレクサンドロス（`ah` 兜つき）, `f` フィリッポス, `h` アテネ兵, `t` テーベ兵, `sb` 神聖隊, `ac` 同盟軍, `q` ペルシア兵, `y` 王の近衛（不死隊）, `d` ペルシアの大王
  - **兵士・馬・象は -z が正面、`himation()`（=`toga()`）の人は +z が正面**。向き θ のとき、兵士の正面は (-sinθ, -cosθ)、トガの人は (sinθ, cosθ)
  - 長槍は `pikeSet(兵, 角度)`（0＝まっすぐ上、1.5＝ほぼ水平）。槍はクリックの判定から外している（`userData.noPick`）
  - `phalanx(g,列,行,x0,z0,dx,dz,向き,{kind,pike})`、`rider(種類,馬の色)`、`temple()`、`himation()`、`olive()`、`cypress()`
- **地図** 場面 `map` の変化。`R`（道すじ）、`labels`（`L(文字,経度,緯度,種類,高さ,'変化|変化')`）、`CAM`（`cm(経度,緯度,高さ,手前)`）、`PAN`（2つのカメラ位置のあいだを動く）、`TEXV`（色分け：persia/maced/empire）。`openV`（いまは `aegean`）は、地図をはじめて出すときに雲が開く。`fin` は雲が閉じる
- **戦闘** `BATTLES={id:{name,era,par,map,pre,units,decor,note,goal,...特別ルール}}`。盤面は8×10の文字列（`TER`）。部隊は `mkUnitsCH()` のように作る。`sk`＝兵の種類、`ban`＝旗、`ld:1`＝となりの味方 攻+2・退くと負け
  - 第4章の特別ルール：`guard:'cle'`（その部隊がアレクサンドロスのとなりにいると、アレクサンドロスが受けるダメージが半分。表示は `guardT`）、`eauraT`（敵の将のはげましの名前）。`ld:1` の敵は、となりの味方 攻+2（輪の色は `ridge` ならオレンジ）
  - 第3章の特別ルール：`stakes`（となりの柵 `Y` を「柵を引きぬく」で取りのぞく。ボタン名は `stakeN`）、`capt:'g'`（そのマスに入ると勝ち、`captT` の会話）
  - 第1章の特別ルール：`feint`（`feintBy` の部隊が「退くふりをする」、`feintX` より右の部隊だけ下がり、`chase:1` の敵が追う。つぎのターン、`firm` 以外の盾の壁がくずれ攻+3）、`strip`（2部隊でかこむと列がくずれる）、`ridge`（たおすと敵がにげる部隊）
- **作業** `WORKS.名前=async function(){...}`。`wkSet`, `wkWait`, `wkGauge(日,文,速さ,ボタン,[成功,失敗])`, `wkFx`
- **記録の写真** `snap(場面:変化)` は、変化がなくても毎回 `pose()` を呼んで場面の状態をそろえる（物語で燃えたままの宮殿などが写らないように）。いま映している場面なら、写したあと元の変化にもどす。戦いの出来事は専用の変化を使う（例：`pgate:fight`＝壁の敵と、うしろからせまる味方、`eclipse:red`＝欠けた月）
- **記録** `PEOPLE`（`ch` で登場章、`col` で丸の色、`grp:1` は四角の紋章）, `POR`（顔のSVG）, `NAMES`, `CHART`（章ごとの関係図）, `EVENTS`（章の順にならべる）
- **失敗画面** `FAIL`（兵の心がはなれた／敵が力を取りもどした）、敗北の説明 `LOSEH`、ヒント `LOSETIP`
- **セーブ** localStorage `alex_v1`、デバッグ `alex_debug`（`?debug=1`）

## 第5・6章で足したしくみ（BATTLES の設定）
- `tn:{記号:'名前'}` … その戦いだけ、マスの名前を変える（例：I→町の中、M→堀）。
- `stakes:true, ramOnly:true, wallY:true` … `Y` をひびの入った城壁として描き、`ram:1` の部隊（破城槌）だけがくずせる。くずすと `g`（くずれた城壁）になる。`stakeN`／`stakeP` でボタンと吹き出しの文字。
- `night:true, dawn:true` … 夜の戦い。ターンがすすむと明るくなる。
- `noBag:true, bLose:'…'` … `B` マスの荷物を描かず、敵が入ったときの負けの文を変える（攻城塔）。
- `onTurn` … 敵のターンのあとに呼ばれる。`spawnU(部隊,[代わりのマス])` で増援を出せる。
- テスト：`tests/bot5.py`（ミレトス）、`tests/bot6.py`（ハリカルナッソス）。
- 章の冒頭の地図：カメラは前の章の最後の地図から動きはじめる。前の章の最後の地図が「舞台」とちがうとき（敵の動きの地図で終わる章など）は、CH の `from:'地図の名前'` で出発点を決める（例：第11章は `from:'alexa'`＝エジプトから）。

### 部隊の向き・マスの色（第12章で追加）
- 部隊に `face:Math.PI` を付けると、はじめの向きを変えられる（上から来る味方を下向きにするなど）。
- BATTLES の `top:{P:['#色1','#色2'],...}` で、その戦いだけマスの上の色を変えられる（雪の谷など）。
