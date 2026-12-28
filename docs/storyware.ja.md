# 絵本（Storyware）を作る

[English](storyware.md) · [リポジトリの README](../README.ja.md)

初代セガ・ピコの標準的な絵本は、閉じた表紙がページ0、めくる途中が1〜5、絵本のタッチ面に重なる最終見開きが6です。本体下部のお絵描きパッドは別の入力面です。実機向けの場合は0〜5をページ送りで進められるようにし、絵本へのタッチが必須の操作は6に配置します。Picobrain では全7状態で絵本を直接タッチできます。[Storyware の実機構成](https://www.computinghistory.org.uk/det/39949/Sega-Pico/) · [ページセンサーの資料](https://qufb.gitlab.io/writeups/pico#keyboard-pico)

## 画像を用意する

```sh
python3 -m pip install -r requirements.txt
python3 scripts/storyware.py init my-book --title 'My Pico Book'
```

生成された7枚の PNG を自分の絵に差し替えます。テンプレートは片面表紙が452×500、見開きが904×500です。高解像度で作る場合は縦横比を維持します。最終見開きは片側に色や道具、もう片側に遊び方を置けます。ガイドの帯は見開きの横幅44〜56%にあたる綴じ目付近です。文字・顔・タッチ領域をここから外し、仕上げ時にガイドを消します。

| 状態 | `kind` | `init` の出力例 | 用途 |
| --- | --- | --- | --- |
| 0 | `cover` | `cover.png` | 縦長の片面表紙。デジタル表示では中央に配置 |
| 1〜5 | `spread` | `spread1.png`〜`spread5.png` | ページをめくる順に並べた見開き |
| 6 | `touch` | `spread6.png` | タッチ操作に使う最終見開き |

## タッチ領域を定義する

`storyware.json` に7状態を順番に記述します。既定の `pico` プロファイルではページ6にタッチ領域を定義できます。`"profile": "picobrain"` にすると、それより前のページにも設定できます。ID は小文字の英字で始め、他のページも含めて重複しないようにします。例えばページ6のオブジェクトに次を追加します。

```json
"hotspots": [{"id": "red_ink", "rect": [620, 220, 730, 400]}]
```

座標は見開きの左上を原点とする0〜1000の整数で、`[左, 上, 右, 下]` の順です。デジタル表示の表紙は X 250〜750 に収まります。見開きのタッチ領域が綴じ目の目安に重なるとツールが知らせます。`.PBK` には絵を収録します。ゲーム側は `storyware_hotspots.h` の座標を読み、`PICO_penNormX()`／`PICO_penNormY()` の値と照合します。入力面が `PICO_PEN_BOOK` で、ページ番号が一致することも確認します。

## 書き出して読み込む

```sh
python3 scripts/storyware.py build my-book/storyware.json --pdf \
  --rom roms/my-pico-rom/out/rom.bin
```

既定の出力先は `my-book/out/` です。`--output DIR` で変更できます。ROM の制作前は `--rom` を省略して絵本だけを書き出せます。

- `My Pico Book.PBK` は452×250の画像7枚を RGB565 リトルエンディアンで収めた Picobrain 用 `PBK1` です。
- `My Pico Book.BIN` は指定の ROM を絵本と同名でコピーしたファイルです。Picobrain の同じ `ROMS/PICO/` フォルダに置きます。
- `My Pico Book.pdf` は表紙がA4縦、見開きがA4横の印刷確認用です。実カートリッジに取り付ける場合は筐体とセンサーに合わせた製本・ページタブが別途必要です。
- `storyware_hotspots.h` には各タッチ領域に対応する C の定数が入ります。

[「たろうのぼうけん」のマニフェスト](../roms/taro-no-bouken/book/storyware.json)で画像の構成を確認できます。
