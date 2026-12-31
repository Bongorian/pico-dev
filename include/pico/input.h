#ifndef PICO_DEV_INPUT_H
#define PICO_DEV_INPUT_H

#include <genesis.h>

/* Pico I/O is read through odd byte addresses. Button bits are active-low. */
#define PICO_IO_UP_BUTTON    0x01
#define PICO_IO_DOWN_BUTTON  0x02
#define PICO_IO_LEFT_BUTTON  0x04
#define PICO_IO_RIGHT_BUTTON 0x08
#define PICO_IO_RED_BUTTON   0x10
#define PICO_IO_PEN_TOUCH    0x80
#define PICO_IO_BUTTON_MASK  0x9F

#define PICO_PEN_X_MIN      0x003C
#define PICO_PEN_X_MAX      0x017C
#define PICO_PEN_PAD_Y_MIN  0x01FC
#define PICO_PEN_PAD_Y_MAX  0x02F7
#define PICO_PEN_BOOK_Y_MIN 0x02F8
#define PICO_PEN_BOOK_Y_MAX 0x03F3
#define PICO_PEN_UP_FLAG    0x8000
#define PICO_PAGE_INVALID   0xFF

typedef struct
{
    u16 x, y;       /* raw, including any emulator pen-up bit */
    u8 io, pageMask, page, version;
} PicoState;

typedef enum { PICO_PEN_NONE, PICO_PEN_PAD, PICO_PEN_BOOK } PicoPenSurface;

static inline u8 PICO_readReg(u8 offset)
{
    return *((const volatile u8*)0x800000UL + offset);
}

static inline u8 PICO_decodePage(u8 mask)
{
    if (mask == 0x2A) return 7;
    /* Normal pages close consecutive sensors starting at bit zero. */
    if ((mask & 0xC0) || (mask & (mask + 1))) return PICO_PAGE_INVALID;
    u8 page = 0;
    while (mask)
    {
        mask >>= 1;
        page++;
    }
    return page;
}

static inline PicoState PICO_readState(void)
{
    PicoState state;
    state.x = (u16)PICO_readReg(0x05) << 8;
    state.x |= PICO_readReg(0x07);
    state.y = (u16)PICO_readReg(0x09) << 8;
    state.y |= PICO_readReg(0x0B);
    state.io = PICO_readReg(0x03);
    state.pageMask = PICO_readReg(0x0D);
    state.page = PICO_decodePage(state.pageMask);
    state.version = PICO_readReg(0x01);
    return state;
}

static inline u8 PICO_buttons(PicoState state)
{
    return (u8)~state.io & PICO_IO_BUTTON_MASK;
}

static inline PicoPenSurface PICO_penSurface(u16 x, u16 y)
{
    x &= ~PICO_PEN_UP_FLAG;
    y &= ~PICO_PEN_UP_FLAG;
    if (x < PICO_PEN_X_MIN || x > PICO_PEN_X_MAX) return PICO_PEN_NONE;
    if (y >= PICO_PEN_PAD_Y_MIN && y <= PICO_PEN_PAD_Y_MAX) return PICO_PEN_PAD;
    if (y >= PICO_PEN_BOOK_Y_MIN && y <= PICO_PEN_BOOK_Y_MAX) return PICO_PEN_BOOK;
    return PICO_PEN_NONE;
}

/* Use only the contact switch on systems reporting hover coordinates
 * without pen-up flags. PicoDrive's Start toggle needs the coordinate path. */
#ifndef PICO_PEN_IO_ONLY
#define PICO_PEN_IO_ONLY 0
#endif
static inline bool PICO_penDown(PicoState state)
{
    if (PICO_penSurface(state.x, state.y) == PICO_PEN_NONE) return FALSE;
    if (PICO_buttons(state) & PICO_IO_PEN_TOUCH) return TRUE;
    return !PICO_PEN_IO_ONLY && ((state.x | state.y) & PICO_PEN_UP_FLAG) == 0;
}

/* Call with a coordinate inside the reported surface. Endpoints map to 0 and 1000. */
static inline u16 PICO_penNormX(u16 x)
{
    x &= ~PICO_PEN_UP_FLAG;
    return ((u16)(x - PICO_PEN_X_MIN) * 25U) >> 3;  /* 1000 / 320 */
}

static inline u16 PICO_penNormY(u16 y, PicoPenSurface surface)
{
    y &= ~PICO_PEN_UP_FLAG;
    u16 dy = y - ((surface == PICO_PEN_BOOK) ? PICO_PEN_BOOK_Y_MIN : PICO_PEN_PAD_Y_MIN);
    return ((u32)dy * 1000U) / 251U;
}

#endif
