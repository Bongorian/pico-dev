<div align="center">

# pico-dev

**初代セガ・ピコの ROM と絵本を作る開発キット**

[![GitHub Actions のビルド結果](https://github.com/Bongorian/pico-dev/actions/workflows/build.yml/badge.svg)](https://github.com/Bongorian/pico-dev/actions/workflows/build.yml)
[![コードのライセンスは MIT](https://img.shields.io/badge/code-MIT-27638b)](LICENSE)
[![デモ素材のライセンスは CC BY 4.0](https://img.shields.io/badge/media-CC%20BY%204.0-557a46)](NOTICE.md)

[English](README.md) · [🚀 はじめる](#quick-start) · [🎮 デモ](#demo) · [📖 絵本制作](docs/storyware.ja.md) · [🧪 既知の限界](docs/known-limitations.ja.md)

<img src="roms/taro-no-bouken/book/spread4.png" alt="絵本『たろうのぼうけん』の山の見開き。右ページの山頂に旗と星があり、ふもとにたろうがいる" width="700">

<sub>『たろうのぼうけん』の山の見開き。星を探すヒントは絵本に、登山道はゲーム画面にあります。</sub>

</div>

---

C と SGDK で ROM を作り、絵本をめくったときの場面切り替えや、ペンで触る遊びを実装できます。入力の仕組みを確かめるスターターと、絵本・音楽・お絵描きを組み合わせたデモを収録しています。

| やりたいこと | 入っているもの | コマンド |
| --- | --- | --- |
| 🕹️ ピコの入力を調べる | ペン座標・押下・ページマスクを表示し、ADPCM テスト音を鳴らすスターター | `make starter` |
| ⭐ 絵本と ROM の連動を試す | ページごとの場面と PSG のアレンジ、星集め、お絵描き | `make taro` |
| 📖 デモの絵本も作る | Picobrain 用の `.BIN` と `.PBK`、A4 の確認用 PDF | `make book` |
| 🛠️ 自分の ROM を始める | タイトル設定済みのプロジェクトを生成するスクリプト | `python3 scripts/new-rom.py my-pico-rom` |

<a name="quick-start"></a>

## 🚀 ビルドして起動する

空白のないパスにクローンします。Ubuntu 24.04（WSL では Linux 側のファイルシステム）や、同じパッケージが提供されている Debian では次の手順でビルドできます。

```sh
git clone https://github.com/Bongorian/pico-dev.git
cd pico-dev
sudo apt-get install git build-essential gcc-m68k-linux-gnu binutils-m68k-linux-gnu openjdk-17-jre-headless python3
export PREFIX=m68k-linux-gnu-
./scripts/bootstrap.sh
make check
```

macOS では Xcode Command Line Tools と Homebrew を導入し、クローン先で実行します。

```sh
brew bundle
export PATH="$(brew --prefix openjdk@17)/bin:$PATH"
./scripts/bootstrap.sh
make check
```

`bootstrap.sh` は固定した SGDK を取得し、ホスト用ツールと SGDK ライブラリをビルドします。クロスコンパイラを変えたら再実行し、以降のビルドには同じ `PREFIX` を使います。`make check` は2本の ROM をビルドし、ヘッダー・リセットベクター・チェックサムを検証します。

ビルド時に `toolchain/SGDK-pico` にピコ用の作業コピーを作り直します。SDK や[ピコ向け設定](scripts/prepare-pico-sdk.py)を更新したときも `./scripts/bootstrap.sh` を再実行してください。初代ピコにはメガドライブの Z80 と YM2612 がないため、起動・VBlank・DMA でメガドライブ用のバス制御とコントローラー処理を省いています。入力には `PICO_readState()`、音声には PSG とピコの ADPCM を使います。ハードウェアリセット時は最初から起動します。

`make check` には、入力・FIFO 補給・WAV 変換を開発用 PC で検証する `make test` も含まれます。スターターでは赤ボタンでテスト音を先頭から再生し、十字キーの下で停止します。[ペンの入力方式](roms/starter/README.ja.md)

PicoDrive などの対応エミュレータで `roms/starter/out/rom.bin` または `roms/taro-no-bouken/out/rom.bin` を開きます。

<a name="demo"></a>

## 🎮 デモを遊ぶ

『たろうのぼうけん』では、表紙から山や海を経てお絵描きページへ進みます。PicoDrive の RetroPad では **L／R** でページをめくり、**Y** で絵本のペン操作、**X** でパッドのペン操作に切り替えます。ペン操作中は十字キーで移動し、**Start** で押下を切り替えます。最後のページでは絵本で色を選び、下部パッドに絵を描けます。[デモの全操作と Picobrain 向けの配置手順](roms/taro-no-bouken/README.ja.md)

| 『たろうのぼうけん』の表紙 | ページ4の山 |
| :---: | :---: |
| ![表紙のゲーム画面。家と木の間にたろうがいる](docs/images/taro-cover.png) | ![山のゲーム画面。登山道の上に旗と星がある](docs/images/taro-mountain.png) |
| **ページ6のお絵描き** | **スターターの入力ビューアー** |
| ![たろうのノートに色を変えて描いた三つの星](docs/images/taro-notebook.png) | ![ピコのペン座標、ページマスク、ボタンを表示するスターター](docs/images/starter-registers.png) |

上のゲーム画面は PicoDrive で取得した 320×224 の実行キャプチャです。

## 📖 自分の絵本を作る

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/storyware.py init my-book --title 'My Pico Book'
python3 scripts/storyware.py build my-book/storyware.json --pdf
```

テンプレートを片面の表紙と6枚の見開きに差し替えます。ツールがページ構成とタッチ領域を検証し、Picobrain 用 `.PBK`、A4 の確認用 PDF、ROM が参照できる C ヘッダーを書き出します。`make book` ではデモの ROM と絵本を同じ名前で生成できます。[座標の決め方と書き出し手順](docs/storyware.ja.md)

## 🛠️ 自分の ROM を作る

```sh
python3 scripts/new-rom.py my-pico-rom --title 'MY PICO ROM'
make -C roms/my-pico-rom
```

| 触るファイル | 役割 |
| --- | --- |
| `roms/my-pico-rom/src/main.c` | メインループとゲーム処理 |
| [`include/pico/input.h`](include/pico/input.h) | ページセンサー、ボタン、絵本とパッドのペン座標 |
| [`roms/taro-no-bouken/`](roms/taro-no-bouken/) | ページ連動・音楽・描画・絵本マニフェストの実装例 |
| [`AGENTS.md`](AGENTS.md) | 生成 AI と作業する際の入口。ビルド手順、ファイルの配置、68000 の制約を記載 |

## 🧪 動作確認

| 環境 | 確認状況 |
| --- | --- |
| **Ubuntu 24.04** | CI で付属 ROM とスターターから生成した ROM をビルドし、チェックサムと絵本の書き出しを検証 |
| **PicoDrive** | 2本の ROM の起動、デモのページ送り、音楽、星6個、色選択、描画の保持と全消しを確認 |
| **Picobrain** | 絵本に描かれた星をその位置でタッチして集め、最終見開きの案内どおりにお絵描きできることを利用者が確認 |
| **初代セガ・ピコ実機** | 起動・ペン入力・音声出力は未確認 |

## ⚙️ 実装範囲と既知の限界

スターターは赤ボタンで **ADPCM** のテスト音を鳴らします。再生ヘルパーと 10 kHz PCM16 WAV の変換ツールは、自分の ROM にも使えます。デモのノートと星の取得状態は RAM に保持され、ROM をリセットすると消えます。[ADPCM の使い方](docs/adpcm.ja.md) · [既知の限界](docs/known-limitations.ja.md)

## 📚 ライセンスと出典

コードは MIT、たろうの物語・画像・楽曲は CC BY 4.0 です。元の `sega-pico-dev`、固定バージョンの SGDK、Picobrain フォーマットの出典を記載しています。[ライセンスと上流](NOTICE.md)
