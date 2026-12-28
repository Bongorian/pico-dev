#ifndef _DRAW_TOOLS_H_
#define _DRAW_TOOLS_H_

/* Generated from the same tables that draw the book's last page
   (tools/generate_assets.py) - do not edit by hand.
   Canvas palette as VDP colours; book swatches use the same RGB. */
#define CV_COL_0  0x0CEE   /* paper (palette index 1) */
#define CV_COL_1  0x0222   /* ink (palette index 2) */
#define CV_COL_2  0x024C   /* red (palette index 3) */
#define CV_COL_3  0x028E   /* orange (palette index 4) */
#define CV_COL_4  0x02AE   /* yellow (palette index 5) */
#define CV_COL_5  0x0484   /* green (palette index 6) */
#define CV_COL_6  0x0882   /* teal (palette index 7) */
#define CV_COL_7  0x0A62   /* blue (palette index 8) */
#define CV_COL_8  0x0A46   /* purple (palette index 9) */
#define CV_COL_9  0x0A8E   /* pink (palette index 10) */
#define CV_COL_10 0x0268   /* brown (palette index 11) */

/* Tool hit rects on the book's last page, normalised 0..1000.
   kind: 0 = colour (value = palette index), 1 = eraser, 2 = pen radius */
typedef struct { u16 x0, y0, x1, y1; u8 kind, value; } DrawTool;
static const DrawTool drawTools[] = {
    { 547, 285, 623, 435, 0, 2 },
    { 627, 285, 703, 435, 0, 3 },
    { 707, 285, 783, 435, 0, 4 },
    { 787, 285, 863, 435, 0, 5 },
    { 867, 285, 943, 435, 0, 6 },
    { 547, 465, 623, 615, 0, 7 },
    { 627, 465, 703, 615, 0, 8 },
    { 707, 465, 783, 615, 0, 9 },
    { 787, 465, 863, 615, 0, 10 },
    { 867, 465, 943, 615, 0, 11 },
    { 570, 665, 680, 815, 1, 1 },
    { 743, 665, 807, 815, 2, 0 },
    { 813, 665, 877, 815, 2, 1 },
    { 883, 665, 947, 815, 2, 2 },
};
#define DRAW_TOOL_COUNT 14

#endif
