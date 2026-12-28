#ifndef TARO_CANVAS_H
#define TARO_CANVAS_H

#include <genesis.h>

#define CANVAS_TILE_COLS 40
#define CANVAS_TILE_ROWS 28
#define CANVAS_TILE_COUNT (CANVAS_TILE_COLS * CANVAS_TILE_ROWS)
#define CANVAS_PAPER_TILE (TILE_USER_INDEX + CANVAS_TILE_COUNT)
#define CV_PAPER 1

void CANVAS_init(void);
void CANVAS_enter(void);
void CANVAS_update(void);
void CANVAS_lineTo(u16 nx, u16 ny);
void CANVAS_penUp(void);
void CANVAS_clear(void);
void CANVAS_setColor(u8 paletteIndex);
void CANVAS_setRadius(u8 radius);
u8 CANVAS_getColor(void);
u8 CANVAS_getRadius(void);

#endif
