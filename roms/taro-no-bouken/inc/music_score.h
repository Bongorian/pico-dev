/* SPDX-License-Identifier: CC-BY-4.0 */
#ifndef TARO_MUSIC_SCORE_H
#define TARO_MUSIC_SCORE_H

#include <genesis.h>

/* ------------------------------------------------------------------ songs
   Steps are 8th notes. 0 = rest, 255 = hold previous note. Notes are MIDI. */

/* Theme A: 8 bars, C G Am F | C G F G */
static const u8 melodyA[64] =
{
    76,0,79,0,81,0,79,0,
    74,0,79,0,78,0,79,0,
    81,0,79,0,76,0,72,0,
    77,0,81,0,79,0,76,0,
    76,0,79,0,84,0,79,0,
    83,0,79,0,74,0,79,0,
    81,0,77,0,76,0,74,0,
    79,0,74,0,71,255,255,0
};
static const u8 chordsA[8][3] =   /* triads (root, third, fifth), octave 4 */
{
    {60,64,67}, {67,71,74}, {69,72,76}, {65,69,72},
    {60,64,67}, {67,71,74}, {65,69,72}, {67,71,74}
};

/* Theme B (cave): 4 bars, Am Am F E, sparse */
static const u8 melodyB[32] =
{
    69,0,0,0,72,0,0,0,
    76,0,0,0,0,0,74,0,
    72,0,0,0,69,0,0,0,
    71,0,0,0,0,0,0,0
};
static const u8 chordsB[4][3] =
{
    {57,60,64}, {57,60,64}, {53,57,60}, {52,56,59}
};

/* ------------------------------------------------------------- arrangement */
#define ARR_MELODY 0x01
#define ARR_ARP    0x02
#define ARR_BASS   0x04
#define ARR_PAD    0x08
#define ARR_HAT    0x10
#define ARR_SNARE  0x20
#define ARR_LEAD   0x40
#define ARR_ECHO   0x80

typedef struct { u8 song; u8 flags; u8 stepFrames; } Arrangement;
static const Arrangement arrangements[7] =
{
    {0, ARR_MELODY | ARR_BASS | ARR_PAD, 12},                                     /* 0 cover */
    {0, ARR_MELODY | ARR_ARP | ARR_BASS | ARR_PAD | ARR_HAT, 12},                 /* 1 forest */
    {0, ARR_MELODY | ARR_ARP | ARR_BASS | ARR_PAD | ARR_HAT | ARR_SNARE, 12},     /* 2 river */
    {1, ARR_MELODY | ARR_BASS | ARR_PAD | ARR_ECHO, 14},                          /* 3 cave */
    {0, ARR_MELODY | ARR_ARP | ARR_BASS | ARR_PAD | ARR_HAT | ARR_SNARE | ARR_LEAD, 12}, /* 4 mountain */
    {0, ARR_MELODY | ARR_BASS | ARR_PAD, 18},                                     /* 5 sea (half-time feel) */
    {0, ARR_MELODY | ARR_ARP | ARR_BASS | ARR_PAD | ARR_HAT, 12}                  /* 6 home */
};

static const u8 jingleStar[4] = {72, 76, 79, 84};
static const u8 jingleFull[8] = {60, 64, 67, 72, 76, 79, 84, 88};

#endif
