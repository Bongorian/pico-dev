#include <genesis.h>
#include <pico/input.h>
#include "music.h"
#include "gfx.h"
#include "star_pos.h"
#include "canvas.h"
#include "draw_tools.h"
#include "taro_pos.h"

/* TARO NO BOUKEN - a picture-book adventure for SEGA Pico / Picobrain.
   Turn the book page (Pico page register) and the scene + music arrangement
   follow. Touch the star in the book to collect its fragment (6 in all).
   Sound: YM2612 FM + SN76489 PSG only - the sound sources a Pico has. */

#define DRAWING_PAGE 6
#define TARO_TILE_BASE (CANVAS_PAPER_TILE + 1)

static const Image* const scenes[DRAWING_PAGE] =
{
    &img_scene0, &img_scene1, &img_scene2, &img_scene3,
    &img_scene4, &img_scene5
};
/* backdrop (= palette index 0) colour of each scene, as 0xRRGGBB */
static const u32 sceneBackdrop[7] =
{
    0x40B8F8, 0x40B8F8, 0x40B8F8, 0x504080, 0x40B8F8, 0xF8B050, 0xFBF3DC
};
static const char* const pageNames[7] =
{
    "COVER", "1 FOREST", "2 RIVER", "3 CAVE", "4 MOUNTAIN", "5 SEA", "6 DRAWING"
};
static const char* const pageHints[7] =
{
    "TURN THE BOOK PAGE TO START!",
    "TOUCH THE STAR IN THE BOOK!",
    "TOUCH THE STAR BY THE FISH!",
    "FIND THE STAR IN THE DARK...",
    "THE STAR IS BY THE FLAG!",
    "TOUCH THE STAR ON THE BOAT!",
    "PICK A COLOR IN THE BOOK, DRAW ON THE PAD!"
};

static u8 curPage;
static bool collected[7];
static u8 starCount;

static s16 taroX, taroY;
static u16 taroTileIdx[4];
static u8 pacePhase;
static u8 jumpIn;
static u8 waveIn;
static u16 bannerIn;

static void drawTextLine(const char* text, u16 x, u16 y, u16 width)
{
    VDP_clearText(x, y, width);
    VDP_drawText(text, x, y);
}

static void loadScene(u8 page)
{
    PAL_setColor(0, RGB24_TO_VDPCOLOR(sceneBackdrop[page]));
    PAL_setColor(15, (page == DRAWING_PAGE) ? 0x0222 : 0x0EEE);
    if (page == DRAWING_PAGE)
    {
        CANVAS_enter();   /* the last page is a drawing notebook */
        return;
    }
    VDP_drawImageEx(BG_B, scenes[page],
                    TILE_ATTR_FULL(PAL1, FALSE, FALSE, FALSE, TILE_USER_INDEX),
                    0, 0, FALSE, FALSE);
    PAL_setPalette(PAL1, scenes[page]->palette->data, CPU);
}

static void drawHud(void)
{
    char buf[40];
    sprintf(buf, "TARO NO BOUKEN   %s", pageNames[curPage]);
    drawTextLine(buf, 1, 0, 38);
    sprintf(buf, "STAR %u/6", starCount);
    drawTextLine(buf, 32, 1, 8);
    if (curPage == DRAWING_PAGE)
    {
        static const char* const colorNames[12] =
        {
            "", "KESHIGOMU", "SUMI", "AKA", "ORENJI", "KIIRO", "MIDORI",
            "MIZU", "AO", "MURASAKI", "PINKU", "CHA"
        };
        static const char* const penNames[3] = { "HOSOI", "FUTUU", "FUTOI" };
        sprintf(buf, "COLOR:%s  PEN:%s",
                colorNames[CANVAS_getColor()], penNames[CANVAS_getRadius()]);
        drawTextLine(buf, 5, 26, 34);
    }
    else if (starCount >= 6)
        drawTextLine("ALL STARS! THANK YOU!", 9, 26, 24);
    else
        drawTextLine(pageHints[curPage], 5, 26, 34);
    drawTextLine(MUSIC_isEnabled() ? "MUSIC ON " : "MUSIC OFF", 1, 1, 9);
}

static void drawStepDots(void)
{
    /* eight dots showing the position inside the current bar */
    char dots[9];
    u8 i, s = MUSIC_getStep();
    for (i = 0; i < 8; i++) dots[i] = (i == s) ? 'o' : '.';
    dots[8] = 0;
    VDP_drawText(dots, 16, 1);
}

static void setBanner(const char* text, u16 frames)
{
    VDP_clearText(0, 12, 40);
    VDP_drawText(text, (40 - strlen(text)) / 2, 12);
    bannerIn = frames;
}

static void taroToStart(void)
{
    taroX = taroStartX[curPage] - 16;
    taroY = taroFeetY[curPage] - 32;
    pacePhase = 0;
    jumpIn = 0;
    waveIn = 0;
}

static void changePage(u8 page)
{
    curPage = page;
    VDP_clearText(0, 12, 40);
    bannerIn = 0;
    MUSIC_setPage(curPage);
    loadScene(curPage);
    CANVAS_penUp();
    taroToStart();
    drawHud();
}

static void collectStar(void)
{
    collected[curPage] = TRUE;
    starCount++;
    jumpIn = 22;
    waveIn = 0;
    if (starCount >= 6)
    {
        MUSIC_completeJingle();
        setBanner("ALL STARS FOUND!", 240);
    }
    else
    {
        MUSIC_starJingle();
        setBanner("STAR GET!", 150);
    }
    drawHud();
}

static bool nearStarXY(u16 nx, u16 ny)
{
    const s16 dx = (s16)nx - (s16)starX1000[curPage];
    const s16 dy = (s16)ny - (s16)starY1000[curPage];
    return dx > -210 && dx < 210 && dy > -260 && dy < 260;
}

static bool pickTool(u16 nx, u16 ny)
{
    u8 i;
    for (i = 0; i < DRAW_TOOL_COUNT; i++)
    {
        const DrawTool* t = &drawTools[i];
        if (nx >= t->x0 && nx <= t->x1 && ny >= t->y0 && ny <= t->y1)
        {
            if (t->kind == 0) CANVAS_setColor(t->value);
            else if (t->kind == 1) CANVAS_setColor(CV_PAPER);
            else CANVAS_setRadius(t->value);
            MUSIC_penBlip();
            jumpIn = 12;
            return TRUE;
        }
    }
    return FALSE;
}

int main(bool hardReset)
{
    u8 buttonArmed = 0;
    PicoPenSurface prevSurface = PICO_PEN_NONE;
    u8 prevStep = 0xFF;
    u8 i;

    (void) hardReset;

    VDP_setScreenWidth320();
    VDP_setTextPalette(PAL0);
    PAL_setColor(15, RGB24_TO_VDPCOLOR(0xFFFFFF));
    PAL_setColor(1, RGB24_TO_VDPCOLOR(0xF8D838));

    /* taro sprite tiles: 4 frames, loaded once after the BG image area */
    {
        u16 idx = TARO_TILE_BASE;
        Animation* anim = spr_taro.animations[0];
        for (i = 0; i < 4; i++)
        {
            taroTileIdx[i] = idx;
            VDP_loadTileSet(anim->frames[i]->tileset, idx, CPU);
            idx += anim->frames[i]->tileset->numTile;
        }
    }
    PAL_setPalette(PAL2, spr_taro.palette->data, CPU);

    CANVAS_init();
    MUSIC_init();
    const PicoState initial = PICO_readState();
    u8 prevButtons = PICO_buttons(initial);
    u8 prevPage = initial.page;
    changePage(prevPage <= DRAWING_PAGE ? prevPage : 0);

    while (TRUE)
    {
        const PicoState state = PICO_readState();
        const u8 buttons = PICO_buttons(state);
        const u8 pressed = buttons & ~prevButtons & buttonArmed;
        buttonArmed |= (u8)~buttons;
        const u16 penX = state.x & ~PICO_PEN_UP_FLAG;
        const u16 penY = state.y & ~PICO_PEN_UP_FLAG;
        const PicoPenSurface surface = PICO_penDown(state) ?
            PICO_penSurface(penX, penY) : PICO_PEN_NONE;

        /* Sensor changes take priority; a stationary sensor allows manual turns. */
        u8 nextPage = curPage;
        const u8 turn = pressed & (PICO_IO_LEFT_BUTTON | PICO_IO_RIGHT_BUTTON);
        if (state.page <= DRAWING_PAGE && state.page != prevPage)
        {
            nextPage = state.page;
            prevPage = state.page;
        }
        else if (turn == PICO_IO_RIGHT_BUTTON && curPage < DRAWING_PAGE) nextPage++;
        else if (turn == PICO_IO_LEFT_BUTTON && curPage > 0) nextPage--;
        const bool pageChanged = nextPage != curPage;
        if (pageChanged) changePage(nextPage);

        /* ---- colour buttons ---- */
        if (pressed & PICO_IO_RED_BUTTON)
        {
            if (curPage == DRAWING_PAGE)
            {
                CANVAS_clear();
                MUSIC_penBlip();
                setBanner("NOTEBOOK CLEARED!", 120);
            }
            else
            {
                MUSIC_restart();
                setBanner("SONG FROM THE TOP!", 120);
            }
        }
        if (pressed & PICO_IO_UP_BUTTON)
        {
            MUSIC_setEnabled(!MUSIC_isEnabled());
            drawHud();
        }

        /* ---- pen: BOOK surface picks stars and drawing tools,
                PAD surface draws on page 6 and taps elsewhere ---- */
        if (surface == PICO_PEN_BOOK && prevSurface != PICO_PEN_BOOK && !pageChanged)
        {
            u16 nx = PICO_penNormX(penX);
            u16 ny = PICO_penNormY(penY, surface);
            if (curPage == DRAWING_PAGE && pickTool(nx, ny)) drawHud();
            else if (curPage > 0 && !collected[curPage] && nearStarXY(nx, ny)) collectStar();
            else
            {
                jumpIn = 18;
                MUSIC_penBlip();
            }
        }
        if (surface == PICO_PEN_PAD && !pageChanged)
        {
            if (curPage == DRAWING_PAGE)
                CANVAS_lineTo(PICO_penNormX(penX), PICO_penNormY(penY, surface));
            else if (prevSurface != PICO_PEN_PAD)
            {
                jumpIn = 18;
                MUSIC_penBlip();
            }
        }
        else CANVAS_penUp();

        /* ---- music + taro animation ---- */
        MUSIC_update();
        if (curPage == DRAWING_PAGE) CANVAS_update();
        if (MUSIC_getStep() != prevStep)
        {
            prevStep = MUSIC_getStep();
            drawStepDots();
        }

        if (++pacePhase == 192) pacePhase = 0;
        {
            /* pace back and forth around the start point */
            u16 ph = pacePhase;
            s16 off = (ph < 96) ? (s16)(ph >> 2) - 12 : 12 - (s16)((ph - 96) >> 2);
            bool flip = ph >= 96;
            u8 animFrame = (pacePhase >> 3) & 1;
            s16 y = taroY;
            if (jumpIn > 0)
            {
                u8 j = jumpIn;
                y -= (j > 11) ? (22 - j) * 2 : j * 2;
                animFrame = 2;
                jumpIn--;
                if (jumpIn == 0 && collected[curPage]) waveIn = 40;
            }
            if (waveIn > 0) { animFrame = 3; waveIn--; }
            VDP_setSprite(0, taroX + off, y, SPRITE_SIZE(4, 4),
                          TILE_ATTR_FULL(PAL2, TRUE, FALSE, flip,
                                         taroTileIdx[animFrame]));
            VDP_updateSprites(1, DMA);
        }

        if (bannerIn && --bannerIn == 0) VDP_clearText(0, 12, 40);

        prevButtons = buttons;
        prevSurface = surface;
        SYS_doVBlankProcess();
    }

    return 0;
}
