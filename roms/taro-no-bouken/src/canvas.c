#include "canvas.h"
#include "draw_tools.h"

#define CV_W (CANVAS_TILE_COLS * 4)
#define CV_H (CANVAS_TILE_ROWS * 4)
#define MASK_BYTES (CANVAS_TILE_COLS / 8)
#define UPLOAD_PER_FRAME 48
#define PAPER_PIXELS 0x11

typedef u8 TileMask[CANVAS_TILE_ROWS][MASK_BYTES];

static u8 pix[CV_H][CV_W / 2];
static TileMask dirty;
static TileMask occupied;
static u32 tileData[CANVAS_TILE_COLS][8];
static u8 curColor;
static u8 curRadius;
static bool penActive;
static s16 lastX, lastY;

static const u16 canvasPal[16] = {
    0x0000,
    CV_COL_0, CV_COL_1, CV_COL_2, CV_COL_3, CV_COL_4,
    CV_COL_5, CV_COL_6, CV_COL_7, CV_COL_8, CV_COL_9,
    CV_COL_10, CV_COL_0, CV_COL_0, CV_COL_0, CV_COL_0
};

static void setPix(s16 x, s16 y)
{
    if ((u16)x >= CV_W || (u16)y >= CV_H) return;
    u8* pair = &pix[y][x >> 1];
    u8 updated = (x & 1) ? (*pair & 0xF0) | curColor : (*pair & 0x0F) | (curColor << 4);
    if (*pair == updated) return;
    *pair = updated;
    dirty[y >> 2][x >> 5] |= 1U << ((x >> 2) & 7);
}

static void stamp(s16 cx, s16 cy)
{
    const s16 r = curRadius;
    for (s16 dy = -r; dy <= r; dy++)
        for (s16 dx = -r; dx <= r; dx++)
        {
            if (r == 2 && dx * dx + dy * dy > 5) continue;
            setPix(cx + dx, cy + dy);
        }
}

static void showPaper(void)
{
    const u16 tile = TILE_ATTR_FULL(PAL1, FALSE, FALSE, FALSE, CANVAS_PAPER_TILE);
    VDP_fillTileMapRect(BG_B, tile, 0, 0, CANVAS_TILE_COLS, CANVAS_TILE_ROWS);
}

static void resetPixels(void)
{
    memset(pix, PAPER_PIXELS, sizeof(pix));
    memset(dirty, 0, sizeof(dirty));
    memset(occupied, 0, sizeof(occupied));
    penActive = FALSE;
}

void CANVAS_init(void)
{
    static const u32 paperTile[8] = {
        0x11111111, 0x11111111, 0x11111111, 0x11111111,
        0x11111111, 0x11111111, 0x11111111, 0x11111111
    };
    resetPixels();
    curColor = 2;
    curRadius = 1;
    VDP_loadTileData(paperTile, CANVAS_PAPER_TILE, 1, CPU);
}

void CANVAS_enter(void)
{
    PAL_setPalette(PAL1, canvasPal, CPU);
    showPaper();
    /* Scene images reuse the canvas tiles. Keep pending edits as well as ink. */
    for (u16 y = 0; y < CANVAS_TILE_ROWS; y++)
        for (u16 group = 0; group < MASK_BYTES; group++)
            dirty[y][group] |= occupied[y][group];
}

static u16 doublePixels(u8 pair)
{
    const u16 left = pair >> 4;
    const u16 right = pair & 15;
    return (left << 12) | (left << 8) | (right << 4) | right;
}

static void buildTile(u16 tx, u16 ty, u32* out)
{
    const u8 mask = 1U << (tx & 7);
    bool hasInk = FALSE;
    for (u16 row = 0; row < 4; row++)
    {
        const u8* pair = &pix[ty * 4 + row][tx * 2];
        const u32 word = ((u32)doublePixels(pair[0]) << 16) | doublePixels(pair[1]);
        out[row * 2] = word;
        out[row * 2 + 1] = word;
        hasInk |= word != 0x11111111;
    }
    if (hasInk) occupied[ty][tx >> 3] |= mask;
    else occupied[ty][tx >> 3] &= ~mask;
    dirty[ty][tx >> 3] &= ~mask;
}

static bool isDirty(u16 tx, u16 ty)
{
    return (dirty[ty][tx >> 3] & (1U << (tx & 7))) != 0;
}

void CANVAS_update(void)
{
    u16 budget = UPLOAD_PER_FRAME;
    for (u16 y = 0; y < CANVAS_TILE_ROWS && budget; y++)
    {
        u16 x = 0;
        while (x < CANVAS_TILE_COLS && budget)
        {
            if (!dirty[y][x >> 3])
            {
                x = (x & ~7U) + 8;
                continue;
            }
            if (!isDirty(x, y))
            {
                x++;
                continue;
            }
            const u16 start = x;
            u16 count = 0;
            do
            {
                buildTile(x, y, tileData[count]);
                x++;
                count++;
                budget--;
            }
            while (x < CANVAS_TILE_COLS && budget && isDirty(x, y));

            const u16 tile = TILE_USER_INDEX + y * CANVAS_TILE_COLS + start;
            /* Immediate DMA permits this scratch buffer to be reused for the next run. */
            VDP_loadTileData(tileData[0], tile, count, DMA);
            VDP_fillTileMapRectInc(BG_B, TILE_ATTR_FULL(PAL1, FALSE, FALSE, FALSE, tile),
                                   start, y, count, 1);
        }
    }
}

void CANVAS_lineTo(u16 nx, u16 ny)
{
    const s16 x = (u32)nx * (CV_W - 1) / 1000U;
    const s16 y = (u32)ny * (CV_H - 1) / 1000U;
    if (!penActive)
    {
        stamp(x, y);
        penActive = TRUE;
    }
    else
    {
        /* Bresenham, integer only */
        s16 x0 = lastX, y0 = lastY;
        const s16 dx = (x > x0) ? x - x0 : x0 - x;
        const s16 sx = (x0 < x) ? 1 : -1;
        const s16 dy = (y > y0) ? y0 - y : y - y0;
        const s16 sy = (y0 < y) ? 1 : -1;
        s16 err = dx + dy;
        while (TRUE)
        {
            stamp(x0, y0);
            if (x0 == x && y0 == y) break;
            const s16 twiceError = err * 2;
            if (twiceError >= dy) { err += dy; x0 += sx; }
            if (twiceError <= dx) { err += dx; y0 += sy; }
        }
    }
    lastX = x;
    lastY = y;
}

void CANVAS_penUp(void) { penActive = FALSE; }

void CANVAS_clear(void)
{
    resetPixels();
    showPaper();
}

void CANVAS_setColor(u8 paletteIndex) { curColor = paletteIndex; }
void CANVAS_setRadius(u8 radius) { curRadius = radius; }
u8 CANVAS_getColor(void) { return curColor; }
u8 CANVAS_getRadius(void) { return curRadius; }
