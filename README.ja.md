# pico-dev

[English](README.md) · [絵本の作り方](docs/storyware.ja.md) · [ライセンスと上流](NOTICE.md)

C と SGDK で、初代セガ・ピコ向けの自作 ROM と絵本を作るためのリポジトリです。新規制作の出発点となる入力ビューアーと、ページに連動する FM／PSG 音楽やお絵描きを備えた絵本デモが入っています。

| プロジェクト | 内容 | ビルド |
| --- | --- | --- |
| [スターター](roms/starter/README.ja.md) | ペン座標・ページセンサー・ボタンの表示 | `make starter` |
| [たろうのぼうけん](roms/taro-no-bouken/README.ja.md) | 絵本の7状態、星集め、お絵描き | `make taro` |

## Linux／WSL でビルド

空白のないパスにクローンしてください。Ubuntu 24.04 や対応するパッケージがある Debian では、次のコマンドで準備します。

```sh
git clone https://github.com/Bongorian/pico-dev.git
cd pico-dev
sudo apt-get install git build-essential gcc-m68k-linux-gnu binutils-m68k-linux-gnu openjdk-17-jre-headless python3
export PREFIX=m68k-linux-gnu-
./scripts/bootstrap.sh
make check
```

`bootstrap.sh` は固定した SGDK を取得し、ホスト用ツールと SGDK ライブラリをビルドします。クロスコンパイラを変えたら再実行し、以降のビルドにも同じ `PREFIX` を設定してください。`make check` は2本の ROM をビルドし、ヘッダー・リセットベクター・チェックサムを検証します。

## macOS でビルド

Xcode Command Line Tools と Homebrew を導入し、クローン先で実行します。

```sh
brew bundle
export PATH="$(brew --prefix openjdk@17)/bin:$PATH"
./scripts/bootstrap.sh
make check
```

`roms/starter/out/rom.bin` または `roms/taro-no-bouken/out/rom.bin` を PicoDrive などの対応エミュレータで開きます。

## 自分の ROM を作る

```sh
python3 scripts/new-rom.py my-pico-rom --title 'MY PICO ROM'
make -C roms/my-pico-rom
```

メインループは `roms/my-pico-rom/src/main.c`、共通の入力処理は [`include/pico/input.h`](include/pico/input.h) にあります。生成 AI 向けのビルド手順、実機の制約、ファイルの案内は [`AGENTS.md`](AGENTS.md) にまとめています。

## 絵本を作る

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/storyware.py init my-book --title 'My Pico Book'
python3 scripts/storyware.py build my-book/storyware.json --pdf
```

テンプレートを縦長の表紙と6枚の見開き画像に差し替えます。ツールが構成とタッチ領域を検証し、Picobrain 用 `.PBK` と印刷確認用 PDF を出力します。`make book` はデモの `.BIN`、`.PBK`、PDF を作ります。[絵本制作ガイド](docs/storyware.ja.md)

コードは MIT、たろうの物語・画像・楽曲は CC BY 4.0 です。各ライセンスと上流のリビジョンは [NOTICE.md](NOTICE.md) に記載しています。
