#include <assert.h>
#include <pico/input.h>

static u16 fifo, control;
#define PICO_ADPCM_FIFO fifo
#define PICO_ADPCM_CONTROL control
#define PICO_ADPCM_IMPLEMENTATION
#include <pico/adpcm.h>

static void input(void)
{
    for (unsigned m = 0; m < 256; ++m)
    {
        u8 page = m == 0x2A ? 7 : PICO_PAGE_INVALID;
        for (unsigned n = 0; n <= 6; ++n)
            if (m == (1U << n) - 1) page = n;
        assert(PICO_decodePage(m) == page);
    }
    PicoState s = {.io = 0xFF, .x = 0x803C, .y = 0x81FC};
    assert(!PICO_buttons(s) && !PICO_penDown(s));
    assert(PICO_penSurface(s.x, s.y) == PICO_PEN_PAD);
    assert(PICO_penNormX(s.x) == 0 && PICO_penNormY(s.y, PICO_PEN_PAD) == 0);
    s.io = 0x6E;
    assert(PICO_buttons(s) == (PICO_IO_RED_BUTTON | PICO_IO_UP_BUTTON | PICO_IO_PEN_TOUCH));
    assert(PICO_penDown(s));
    s.io = 0xFF;
    s.x = 0x17C;
    assert(!PICO_penDown(s));
    s.y = 0x2F7;
    assert(PICO_penDown(s) == !PICO_PEN_IO_ONLY);
    assert(PICO_penNormX(s.x) == 1000);
    assert(PICO_penNormY(s.y, PICO_PEN_PAD) == 1000);
    assert(PICO_penSurface(s.x, 0x2F8) == PICO_PEN_BOOK);
    assert(PICO_penNormY(0x82F8, PICO_PEN_BOOK) == 0);
    assert(PICO_penNormY(0x83F3, PICO_PEN_BOOK) == 1000);
    s.y = 0x3F4;
    assert(!PICO_penDown(s));
    assert(PICO_penSurface(0x17D, 0x2F8) == PICO_PEN_NONE);
}

static void playback(void)
{
    const u8 data[] = {0x12, 0x34, 0x56, 0x78, 0x9A};
    assert(!PICO_adpcmPlay(data, sizeof data));
    PICO_adpcmInit();
    assert(level == 2 && intCB);
    assert(!PICO_adpcmPlay(NULL, 1) && !PICO_adpcmPlay(data, 0));
    level = 7;  /* Simulate an outer SYS_disableInts(). */
    fifo = 3;
    assert(PICO_adpcmPlay(data, sizeof data));
    assert(level == 7 && savedLevel == 2);
    assert(fifo == 0x1234 && control == 0x4080);
    level = savedLevel;
    fifo = 1;
    intCB();
    assert(fifo == 1);
    fifo = 2;
    intCB();
    assert(fifo == 0x5678 && control == 0x4080);
    fifo = 47;
    PICO_adpcmUpdate();
    assert(fifo == 47);
    fifo = 48;
    PICO_adpcmUpdate();
    assert(fifo == 0x9A00 && control == 0x80 && level == 2);
    assert(PICO_adpcmPlaying()); /* FIFO drain still in progress. */
    control |= 0x8000;
    assert(!PICO_adpcmPlaying());
    fifo = 0;
    assert(PICO_adpcmPlay(data, sizeof data));
    fifo = 63;
    assert(PICO_adpcmPlay(data + 2, 2));
    assert(fifo == 0x5678 && control == 0x80);
    PICO_adpcmStop();
    fifo = 63;
    intCB();
    assert(fifo == 63 && level == 2);
}

int main(void)
{
    input();
    playback();
}
