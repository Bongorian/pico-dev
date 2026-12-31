# ピコの ADPCM を鳴らす

[English](adpcm.md) · [リポジトリの README](../README.ja.md)

スターター ROM を PicoDrive で開き、赤ボタンを押すと短いテスト音が鳴ります。RetroPad では **B** です。画面の `ADPCM: PLAYING` が `IDLE` に戻れば再生終了です。再生中に押し直すと先頭から再生します。十字キーの下で停止します。PicoDrive ではペン操作を解除してから下を押します。

## WAV から再生データを作る

入力は 10 kHz の PCM16 WAV で、モノラルまたはステレオに対応します。ステレオは左右を平均します。必要に応じて FFmpeg で入力を整えます。

```sh
ffmpeg -i voice.wav -ar 10000 -ac 1 -c:a pcm_s16le voice-10k.wav
python3 scripts/encode-adpcm.py --wav voice-10k.wav --symbol my_voice roms/my-pico-rom/inc/my_voice.h
```

`--symbol` を省くとヘッダーの代わりにバイナリのコマンド列を出力します。SGDK の `BIN` リソースとして組み込む場合に使えます。付属のテスト音を再生成するには、`--wav` の代わりに `--test-tone` を指定します。

## ROM で再生する

スターターから作ったプロジェクトでは、`src/main.c` に再生ヘルパーの組み込み例があります。別の ROM で使う場合は、1つの C ファイルで実装マクロを定義します。

```c
#define PICO_ADPCM_IMPLEMENTATION
#include <pico/adpcm.h>
#include "my_voice.h"
```

割り込みを許可した通常の起動処理で `PICO_adpcmInit()` を1回呼びます。台詞などを鳴らす箇所で `PICO_adpcmPlay(my_voice, sizeof(my_voice))` を呼び、メインループでは `PICO_adpcmUpdate()` をフレームごとに呼びます。再生データは終了まで ROM などの有効な領域に置きます。`PICO_adpcmPlaying()` で再生状態を読み、`PICO_adpcmStop()` で止められます。

ドライバーはピコの ADPCM FIFO をレベル3割り込みで補給します。初期化で SGDK の共有コールバック `intCB` を設定するので、同じコールバックを使う処理を追加する場合はまとめて管理してください。再生は1ストリームで、新しいクリップは前のクリップを中断します。

PicoDrive でテスト音と WAV から変換した約2.2秒の音を再生し、Picobrain の ARM926 モデルでも NTSC・PAL の両方でテスト音の出力を確認しました。PW-SH5 と初代セガ・ピコの実機での ADPCM 再生は未確認です。

[再生ヘルパー](../include/pico/adpcm.h) · [スターターの実装](../roms/starter/src/main.c) · [実装の出典とライセンス](../NOTICE.md)
