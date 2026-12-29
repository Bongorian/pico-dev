# たろうのぼうけん

[English](README.md) · [環境構築](../../README.ja.md) · [絵・楽曲のクレジット](../../NOTICE.md) · [既知の限界](../../docs/known-limitations.ja.md)

表紙からお絵描きページまで、絵本をめくると場面と FM／PSG のアレンジが切り替わります。ページ1〜6の星をペンでタッチしてかけらを集めます。ページ6では絵本で色・消しゴム・太さを選び、下部パッドで描きます。

```sh
make taro   # ROM のみ
make book   # 同名の BIN/PBK と A4 確認用 PDF。Pillow が必要。
```

リポジトリのルートで実行します。出力は `roms/taro-no-bouken/out/` に入ります。Picobrain では `Taro Adventure.BIN` と `Taro Adventure.PBK` を同じ `ROMS/PICO/` に置きます。PicoDrive では ROM 単体で起動できます。

| 操作 | 動作 |
| --- | --- |
| 絵本のページセンサー、または十字キー左右 | ページ送り |
| 赤ボタン | 曲を先頭に戻す。ページ6では絵を消す |
| 十字キー上 | 消音の切り替え |
| 絵本をペンでタッチ | 星を集める、描画ツールを選ぶ |
| パッドをペンでタッチ | ページ6で描く |

PicoDrive の RetroPad では L/R がページセンサー、X がパッド、Y が絵本、Start がペンの押下切り替えです。ペンモードでは十字キーでペンが移動します。実機で絵本をタッチできるのは最終見開きです。それより前の星集めは、Picobrain や全ページの本タッチに対応するエミュレータモード向けです。

絵を再生成する場合は、任意の Python 依存と Noto Sans／Serif CJK JP の Regular・Bold を導入します。PNG と座標ヘッダーがまとめて更新され、`book/` に高解像度の印刷版が生成されます。

```sh
python3 roms/taro-no-bouken/tools/generate_assets.py
```

Fontconfig でフォントが見つからない場合は `--font-dir /path/to/fonts` で指定できます。通常の ROM や絵本のビルドには、同梱した画像を使えます。
