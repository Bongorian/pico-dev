# Play Pico ADPCM

[日本語](adpcm.ja.md) · [Project README](../README.md)

Open the starter ROM in PicoDrive and press the red button (**B** on the RetroPad) to hear a short test tone. The display changes from `ADPCM: PLAYING` to `IDLE` when the sound finishes. Pressing again during playback restarts the clip. Press D-pad down to stop it. Leave PicoDrive pen mode first.

## Convert a WAV file

The encoder takes 10 kHz PCM16 WAV in mono or stereo. Stereo inputs are averaged to mono. Use FFmpeg to prepare your source if needed.

```sh
ffmpeg -i voice.wav -ar 10000 -ac 1 -c:a pcm_s16le voice-10k.wav
python3 scripts/encode-adpcm.py --wav voice-10k.wav --symbol my_voice roms/my-pico-rom/inc/my_voice.h
```

Omit `--symbol` to write a binary command stream suitable for an SGDK `BIN` resource. Use `--test-tone` in place of `--wav` to regenerate the included diagnostic sound.

## Play it from a ROM

A project generated from the starter already has the playback example in `src/main.c`. To use the helper in another ROM, define the implementation macro in one C source file.

```c
#define PICO_ADPCM_IMPLEMENTATION
#include <pico/adpcm.h>
#include "my_voice.h"
```

Call `PICO_adpcmInit()` once at startup with interrupts enabled. Call `PICO_adpcmPlay(my_voice, sizeof(my_voice))` to start a clip and `PICO_adpcmUpdate()` once per frame in the main loop. Keep the buffer valid until playback ends. Use `PICO_adpcmPlaying()` to check its state and `PICO_adpcmStop()` to stop it.

The driver refills the Pico ADPCM FIFO from the level 3 interrupt. Initialization installs SGDK's shared `intCB` callback. Coordinate any other use of that callback in your ROM. A new clip interrupts the current one because the driver plays one stream at a time.

The test tone and a converted 2.2-second WAV played in PicoDrive. The Picobrain ARM926 model also played the test tone in NTSC and PAL. ADPCM playback on physical PW-SH5 and original SEGA Pico hardware remains unverified.

[Playback helper](../include/pico/adpcm.h) · [Starter implementation](../roms/starter/src/main.c) · [Source credits and licenses](../NOTICE.md)
