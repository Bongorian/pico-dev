# Licenses and upstream / ライセンスと上流

| Scope / 対象 | Terms / 条件 |
| --- | --- |
| pico-dev source and documentation / コード・技術文書 | [MIT](LICENSE), © 2026 Bongorian |
| Taro's Adventure story, artwork, and musical compositions / 「たろうのぼうけん」の物語・絵・楽曲 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt), © 2026 Bongorian |
| SGDK code used by the ROMs and ROM header template / ROM が使う SGDK コードとヘッダー雛形 | [SGDK MIT](LICENSES/SGDK-MIT.txt), © Stéphane Dallongeville and contributors per upstream |
| SGDK's 68000 `libgcc.a` runtime / 68000 用ランタイム | [GPL 3.0](LICENSES/GPL-3.0.txt) with the [GCC Runtime Library Exception 3.1](LICENSES/GCC-exception-3.1.txt) |

The CC BY 4.0 grant includes the original artwork and story in `roms/taro-no-bouken/book/`, `res/image/`, `res/sprite/` and the asset generator, and the musical work encoded in `inc/music_score.h` and its playback arrangement. The generator and sequencer code are MIT. The `res/` and `inc/` paths in this paragraph are relative to `roms/taro-no-bouken/`.

CC BY 4.0 の対象は `roms/taro-no-bouken/` の `book/`、`res/image/`、`res/sprite/` および素材生成スクリプト内の原画・物語と、`inc/music_score.h` および再生処理で表現した楽曲・編曲です。素材生成・再生を行うプログラムには MIT が適用されます。

The Taro gameplay captures in `docs/images/` derive from the same CC BY 4.0 artwork. The HUD uses SGDK’s default font. `docs/images/` のたろうの実行画面は同じ CC BY 4.0 素材を使用し、画面表示には SGDK の標準フォントを使用しています。

Suggested media credit / 素材のクレジット表記例

> Taro's Adventure (たろうのぼうけん), © 2026 Bongorian. CC BY 4.0. Source: https://github.com/Bongorian/pico-dev/tree/main/roms/taro-no-bouken

Link to [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and indicate your changes when adapting the work. 改変した場合は、ライセンスへのリンクと改変内容を添えてください。

## Source provenance / 出典

- **sega-pico-dev** supplied the starter, build scripts and the FM patch on which Taro's sound implementation was based. This checkout begins with a new source snapshot. 元リポジトリのスターター、ビルド手順、FM 診断の設定を元にしています。参照先へのアクセスには元リポジトリの権限が必要です。 [Bongorian/sega-pico-dev at `4f4f0761`](https://github.com/Bongorian/sega-pico-dev/tree/4f4f076126163ccdd3d337ccd28357feb64ad193)
- **Taro's Adventure** originated in Bongorian's `ソース一式_更新版_.zip` v4. The port updates input, canvas transfers, sequencer timing and build scripts. The portrait cover was extracted from the supplied padded spread. 添付 v4 を元に入力、描画転送、再生タイミング、ビルドを調整し、余白付きの表紙画像から中央の原画を切り出しました。
- **SGDK** is fetched at the commit in `dependencies.lock.json`. The native tools are built locally and the runtime is linked from that revision. SGDK は固定リビジョンをローカルへ取得します。 [SGDK `846b1a3c`](https://github.com/Stephane-D/SGDK/tree/846b1a3c8551392eebbab33182b80cf4291fd2e8)
- **PicoDrive** is an optional external emulator under its own license. It was used for ROM and input verification at `91a378c5`. 動作検証に使用した外部エミュレータです。 [PicoDrive license at `91a378c5`](https://github.com/notaz/picodrive/blob/91a378c503e3ae7fa1966b19b55b18f234b98f60/COPYING)
- **Picobrain** supplies the `PBK1` interoperability format and served as a reference for coordinates. The Storyware exporter here implements the format directly. `PBK1` と座標の参照元です。 [Bongorian/Picobrain](https://github.com/Bongorian/Picobrain)
- **Noto CJK JP** is used when regenerating Taro artwork. Install the fonts separately under their SIL Open Font License. 画像を再生成する場合に使うフォントです。 [Noto CJK](https://github.com/notofonts/noto-cjk)
