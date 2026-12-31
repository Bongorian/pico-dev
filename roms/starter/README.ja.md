# ピコ・スターター

[English](README.md) · [環境構築](../../README.ja.md)

セガ・ピコ向けの最小構成の ROM です。ペンの生座標、押下状態、ページマスクと変換後のページ番号を画面に表示します。ペンを下部パッドと絵本の間で移動すると、入力範囲を確認できます。赤ボタンを押すと ADPCM のテスト音が鳴ります。[ADPCM の使い方](../../docs/adpcm.ja.md)

```sh
make starter
python3 scripts/new-rom.py my-pico-rom --title 'MY PICO ROM'
make -C roms/my-pico-rom
```

リポジトリのルートで実行します。ROM は `roms/<name>/out/rom.bin` に生成されます。新規作成時は `src/rom_header.c` の固定長メタデータと画面タイトルが更新されます。ゲーム処理は `src/main.c`、ピコのレジスタ定義は [`include/pico/input.h`](../../include/pico/input.h) にあります。

## 入力の確認

十字キーは `PAD` に U／D／L／R で表示されます。赤で ADPCM を先頭から再生し、下で停止します。PicoDrive でペン移動中は十字キーが移動に使われるので、X または Y で選択中のモードを解除します。

`PICO_penSurface()` と正規化関数には生座標を渡せます。接触判定は有効範囲内で、I/O のビット7が 0、または両座標のビット15が 0 のときです。ペンを浮かせても座標のビット15が変わらない環境では、`<pico/input.h>` の前で `#define PICO_PEN_IO_ONLY 1` と指定してください。ページ 0〜6 のマスクは 00、01、03、07、0F、1F、3F（16進）です。2A はテストページ 7、それ以外は `PICO_PAGE_INVALID` です。
