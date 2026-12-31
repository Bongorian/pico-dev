#ifndef PICO_DEV_ADPCM_H
#define PICO_DEV_ADPCM_H

#include <genesis.h>

/* Define PICO_ADPCM_IMPLEMENTATION in one C file that includes this header. */
void PICO_adpcmInit(void);
/* Play a Pico command stream from ROM or stable memory, replacing any current clip. */
bool PICO_adpcmPlay(const u8* stream, u32 size);
void PICO_adpcmStop(void);
bool PICO_adpcmPlaying(void);
/* Call once per frame to recover if an emulator loses a FIFO interrupt. */
void PICO_adpcmUpdate(void);

#endif

#if defined(PICO_ADPCM_IMPLEMENTATION) && !defined(PICO_ADPCM_IMPLEMENTED)
#define PICO_ADPCM_IMPLEMENTED

#ifndef PICO_ADPCM_FIFO
#define PICO_ADPCM_FIFO (*(volatile u16*)0x800010UL)
#define PICO_ADPCM_CONTROL (*(volatile u16*)0x800012UL)
#endif

enum
{
    PICO_ADPCM_FILTER = 0x0080,
    PICO_ADPCM_IRQ = 0x4000,
    PICO_ADPCM_RESET = 0x8000, /* On read, this bit reports idle. */
    PICO_ADPCM_FIFO_FREE = 0x003F
};

/* Use get-and-set for both ends of a critical section. SGDK's plain setter
 * overwrites the saved mask of an enclosing SYS_disableInts() call. */
static const u8* volatile adpcmNext;
static volatile u32 adpcmRemaining;

static void adpcmRefill(void)
{
    const u8* data = adpcmNext;
    u32 remaining = adpcmRemaining;
    const u32 freeWords = (PICO_ADPCM_FIFO & PICO_ADPCM_FIFO_FREE) >> 1;
    for (u32 i = 0; i < freeWords && remaining; i++)
    {
        u16 word = (u16)*data++ << 8;
        remaining--;
        if (remaining)
        {
            word |= *data++;
            remaining--;
        }
        PICO_ADPCM_FIFO = word;
    }
    adpcmNext = data;
    adpcmRemaining = remaining;
    if (!remaining) PICO_ADPCM_CONTROL = PICO_ADPCM_FILTER;
}

void PICO_adpcmStop(void)
{
    const u16 mask = SYS_getAndSetInterruptMaskLevel(7);
    adpcmRemaining = 0;
    adpcmNext = NULL;
    PICO_ADPCM_CONTROL = PICO_ADPCM_RESET;
    PICO_ADPCM_CONTROL = PICO_ADPCM_FILTER;
    SYS_getAndSetInterruptMaskLevel(mask);
}

void PICO_adpcmInit(void)
{
    PICO_adpcmStop();
    /* SGDK's level 3 vector invokes intCB. Mask level 2 admits FIFO interrupts. */
    intCB = adpcmRefill;
    SYS_setInterruptMaskLevel(2);
}

bool PICO_adpcmPlay(const u8* stream, u32 size)
{
    if (!stream || !size || intCB != adpcmRefill) return FALSE;
    const u16 mask = SYS_getAndSetInterruptMaskLevel(7);
    PICO_ADPCM_CONTROL = PICO_ADPCM_RESET;
    adpcmNext = stream;
    adpcmRemaining = size;
    adpcmRefill();
    PICO_ADPCM_CONTROL = PICO_ADPCM_FILTER | (adpcmRemaining ? PICO_ADPCM_IRQ : 0);
    SYS_getAndSetInterruptMaskLevel(mask);
    return TRUE;
}

bool PICO_adpcmPlaying(void)
{
    return adpcmRemaining != 0 || (PICO_ADPCM_CONTROL & PICO_ADPCM_RESET) == 0;
}

void PICO_adpcmUpdate(void)
{
    if (!adpcmRemaining || (PICO_ADPCM_FIFO & PICO_ADPCM_FIFO_FREE) < 48) return;
    const u16 mask = SYS_getAndSetInterruptMaskLevel(7);
    if (adpcmRemaining) adpcmRefill();
    SYS_getAndSetInterruptMaskLevel(mask);
}
#endif
