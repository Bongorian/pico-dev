#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>

typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
#define TRUE true
#define FALSE false

static void (*intCB)(void);
static u16 level, savedLevel;

static u16 SYS_getAndSetInterruptMaskLevel(u16 next)
{
    u16 old = level;
    level = next;
    return old;
}

static void SYS_setInterruptMaskLevel(u16 next)
{
    savedLevel = level = next;
}
