# ピコ・スターター

[English](README.md) · [環境構築](../../README.ja.md)

セガ・ピコ向けの最小構成の ROM です。ペンの生座標、押下状態、ページマスクと変換後のページ番号を画面に表示します。ペンを下部パッドと絵本の間で移動すると、入力範囲を確認できます。赤ボタンを押すと ADPCM のテスト音が鳴ります。[ADPCM の使い方](../../docs/adpcm.ja.md)

```sh
make starter
python3 scripts/new-rom.py my-pico-rom --title 'MY PICO ROM'
make -C roms/my-pico-rom
```

リポジトリのルートで実行します。ROM は `roms/<name>/out/rom.bin` に生成されます。新規作成時は `src/rom_header.c` の固定長メタデータと画面タイトルが更新されます。ゲーム処理は `src/main.c`、ピコのレジスタ定義は [`include/pico/input.h`](../../include/pico/input.h) にあります。
