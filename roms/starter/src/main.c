#include <genesis.h>
#include <pico/input.h>

#define PICO_ADPCM_IMPLEMENTATION
#include <pico/adpcm.h>
#include "adpcm_test.h"

#define ROM_TITLE "SEGA PICO STARTER"

static void drawHex(const char* label, u16 value, u16 digits, u16 row)
{
    char text[16];
    strcpy(text, label);
    intToHex(value, text + strlen(label), digits);
    VDP_drawText(text, 4, row);
}

int main(bool hardReset)
{
    (void)hardReset;
    VDP_setScreenWidth320();
    VDP_setTextPalette(PAL0);
    PAL_setColor(0, RGB24_TO_VDPCOLOR(0x101018));
    PAL_setColor(15, RGB24_TO_VDPCOLOR(0xFFFFFF));
    VDP_drawText(ROM_TITLE, (40 - (sizeof(ROM_TITLE) - 1)) / 2, 3);
    VDP_drawText("PICO REGISTER VIEW", 11, 5);
    VDP_drawText("RED: PLAY ADPCM TEST", 4, 23);
    VDP_drawText("DOWN: STOP", 26, 23);
    PICO_adpcmInit();

    PicoState previous = PICO_readState();
    bool first = TRUE;
    bool wasPlaying = FALSE;
    while (TRUE)
    {
        PicoState state = PICO_readState();
        if (first || state.x != previous.x) drawHex("PEN X $", state.x, 4, 8);
        if (first || state.y != previous.y) drawHex("PEN Y $", state.y, 4, 9);
        if (first || state.pageMask != previous.pageMask)
        {
            drawHex("MASK  $", state.pageMask, 2, 12);
            drawHex("PAGE  $", state.page, 2, 13);
        }
        if (first || state.io != previous.io) drawHex("IO    $", state.io, 2, 16);
        if (first || state.version != previous.version) drawHex("VER   $", state.version, 2, 17);

        const u8 pressed = PICO_buttons(state) & ~PICO_buttons(previous);
        if (pressed & PICO_IO_DOWN_BUTTON) PICO_adpcmStop();
        else if (pressed & PICO_IO_RED_BUTTON)
            PICO_adpcmPlay(pico_test_tone, sizeof(pico_test_tone));
        PICO_adpcmUpdate();
        const bool playing = PICO_adpcmPlaying();
        if (first || playing != wasPlaying)
            VDP_drawText(playing ? "ADPCM: PLAYING" : "ADPCM: IDLE   ", 4, 24);
        wasPlaying = playing;

        if (first || state.x != previous.x || state.y != previous.y || state.io != previous.io)
        {
            const PicoPenSurface surface = PICO_penSurface(state.x, state.y);
            VDP_drawText(surface == PICO_PEN_BOOK ? "AREA: BOOK" :
                         surface == PICO_PEN_PAD ? "AREA: PAD " : "AREA: ----", 23, 8);
            VDP_drawText(surface != PICO_PEN_NONE && PICO_penDown(state) ?
                         "PEN: DOWN " : "PEN: UP   ", 23, 9);
            const u8 buttons = PICO_buttons(state);
            char dpad[] = "PAD: ----";
            if (buttons & PICO_IO_UP_BUTTON) dpad[5] = 'U';
            if (buttons & PICO_IO_DOWN_BUTTON) dpad[6] = 'D';
            if (buttons & PICO_IO_LEFT_BUTTON) dpad[7] = 'L';
            if (buttons & PICO_IO_RIGHT_BUTTON) dpad[8] = 'R';
            VDP_drawText(dpad, 23, 17);
            VDP_drawText(buttons & PICO_IO_RED_BUTTON ?
                         "RED: DOWN " : "RED: UP   ", 23, 16);
        }
        previous = state;
        first = FALSE;
        SYS_doVBlankProcess();
    }
    return 0;
}
