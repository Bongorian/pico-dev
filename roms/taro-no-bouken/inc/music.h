#ifndef _MUSIC_H_
#define _MUSIC_H_

#include <genesis.h>

/* Music engine for TARO NO BOUKEN.
   Sound sources are ONLY the ones a SEGA Pico can play:
     - YM2612 FM (bass / pad / lead) via direct register writes
     - SN76489 PSG (melody / arpeggio / noise percussion) via SGDK PSG calls
   No samples, no DAC streaming, no external sound source. */

void MUSIC_init(void);
void MUSIC_setPage(u8 page);          /* choose arrangement for book page 0..6 */
void MUSIC_setEnabled(bool on);
bool MUSIC_isEnabled(void);
void MUSIC_restart(void);             /* song back to step 0 */
void MUSIC_update(void);              /* call once per frame */
u8   MUSIC_getStep(void);             /* current step in the bar (0..7) */
void MUSIC_starJingle(void);          /* short PSG fanfare for a collected star */
void MUSIC_completeJingle(void);      /* longer fanfare when all 6 are collected */
void MUSIC_penBlip(void);             /* in-key blip for a plain pen touch */

#endif
