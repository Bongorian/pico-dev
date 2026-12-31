#include <genesis.h>
#include "music.h"
#include "music_score.h"
#include "music_tables.h"

/* ------------------------------------------------------------------ PSG */
static u8 psgEnv[4];
static u8 psgDecayPeriod[4];
static u8 psgDecayIn[4];

static void psgEnvelope(u8 ch, u8 env, u8 decay)
{
    PSG_setEnvelope(ch, env);
    psgEnv[ch] = env;
    psgDecayPeriod[ch] = decay;
    psgDecayIn[ch] = decay;
}

static void psgNote(u8 ch, u8 midi, u8 env, u8 decay)
{
    if (midi < NOTE_LO || (midi - NOTE_LO) >= 57) return;
    PSG_setTone(ch, psgTone[midi - NOTE_LO]);
    psgEnvelope(ch, env, decay);
}

static void psgOff(u8 ch)
{
    psgEnvelope(ch, 15, 0);
}

static void noiseHit(u8 type, u8 freq, u8 env, u8 decay)
{
    PSG_setNoise(type, freq);
    psgEnvelope(3, env, decay);
}

/* ---------------------------------------------------------------- engine */
static bool enabled;
static bool needsTrigger;
static u8 curPage;
static u8 step;
static u8 frameInStep;
static s8 jingleStep;      /* >=0 while a jingle overrides PSG ch1 */
static u8 jingleKind;      /* 0 = star, 1 = complete */

static const Arrangement* arr(void) { return &arrangements[curPage]; }
static u8 songSteps(void) { return arr()->song ? 32 : 64; }
static const u8* melody(void) { return arr()->song ? melodyB : melodyA; }
static const u8* chordAt(u8 bar)
{
    /* song B has 4 bars; bar is masked so a mid-song page switch can
       never read past the table */
    return arr()->song ? chordsB[bar & 3] : chordsA[bar & 7];
}

static void silenceAll(void)
{
    u8 ch;
    for (ch = 0; ch < 4; ch++) psgOff(ch);
}

static void triggerStep(void)
{
    const u8* mel = melody();
    u16 steps = songSteps();
    u8 bar = (step >> 3) & 7;
    u8 s = step & 7;
    const u8* chord = chordAt(bar);
    u8 flags = arr()->flags;
    u8 note = mel[step];   /* step is kept < steps by MUSIC_update/setPage */

    /* jingles ride on PSG ch1, one note per step */
    if (jingleStep >= 0)
    {
        const u8* seq = (jingleKind == 0) ? jingleStar : jingleFull;
        u8 len = (jingleKind == 0) ? 4 : 8;
        if (jingleStep < len) psgNote(1, seq[(u8)jingleStep++], 3, 3);
        else { jingleStep = -1; psgOff(1); }
    }

    /* melody: PSG ch0 */
    if (flags & ARR_MELODY)
    {
        if (note == 0)
        {
            psgOff(0);
        }
        else if (note != 255)
        {
            psgNote(0, note, 2, 4);
        }
    }

    /* arpeggio / cave echo: PSG ch1 */
    if (jingleStep < 0)
    {
        if (flags & ARR_ARP)
        {
            static const u8 arpIdx[4] = {0, 1, 2, 1};
            psgNote(1, chord[arpIdx[s & 3]] + 12, 6, 2);
        }
        else if (flags & ARR_ECHO)
        {
            u16 prev = (step >= 2) ? (step - 2) : (step + steps - 2);
            u8 echo = mel[prev];
            if (echo != 0 && echo != 255) psgNote(1, echo, 9, 3);
            else if ((s & 3) == 0) psgOff(1);
        }
        else psgOff(1);
    }

    /* percussion: PSG noise */
    if ((flags & ARR_HAT) && (s & 1))
        noiseHit(PSG_NOISE_TYPE_WHITE, PSG_NOISE_FREQ_CLOCK8, 9, 1);
    if ((flags & ARR_SNARE) && (s == 2 || s == 6))
        noiseHit(PSG_NOISE_TYPE_WHITE, PSG_NOISE_FREQ_CLOCK4, 5, 2);

    /* cave water drip */
    if (arr()->song && (step == 7 || step == 23))
    {
        PSG_setTone(2, 3579545 / (32 * 1568));
        psgEnvelope(2, 8, 1);
    }
}

void MUSIC_init(void)
{
    PSG_reset();
    enabled = TRUE;
    curPage = 0;
    MUSIC_restart();
}

void MUSIC_setPage(u8 page)
{
    if (page > 6) page = 6;
    if (page == curPage) return;
    curPage = page;
    if (step >= songSteps()) step = 0;
    /* keep the song position; only the arrangement changes at the next step */
}

void MUSIC_setEnabled(bool on)
{
    enabled = on;
    if (!on)
    {
        silenceAll();
        jingleStep = -1;
    }
}

bool MUSIC_isEnabled(void) { return enabled; }

void MUSIC_restart(void)
{
    silenceAll();
    step = 0;
    frameInStep = 0;
    jingleStep = -1;
    needsTrigger = TRUE;
}

u8 MUSIC_getStep(void) { return step & 7; }
void MUSIC_starJingle(void) { if (enabled) { jingleKind = 0; jingleStep = 0; } }
void MUSIC_completeJingle(void) { if (enabled) { jingleKind = 1; jingleStep = 0; } }

void MUSIC_penBlip(void)
{
    if (!enabled) return;
    const u8* chord = chordAt(step >> 3);
    psgNote(2, chord[2] + 24, 5, 2);
}

void MUSIC_update(void)
{
    /* PSG envelope decay */
    for (u8 ch = 0; ch < 4; ch++)
    {
        if (psgEnv[ch] < 15 && --psgDecayIn[ch] == 0)
        {
            PSG_setEnvelope(ch, ++psgEnv[ch]);
            psgDecayIn[ch] = psgDecayPeriod[ch];
        }
    }

    if (needsTrigger)
    {
        needsTrigger = FALSE;
        if (enabled) triggerStep();
    }
    else if (++frameInStep >= arr()->stepFrames)
    {
        frameInStep = 0;
        step++;
        if (step >= songSteps()) step = 0;
        if (enabled) triggerStep();
    }
}
