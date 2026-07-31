# VIC-II Video Controller Chip Reference Guide

The MOS 6567/6569 (VIC-II) controls all video modes, screen layout, borders, sprites, and raster line synchronizations in the Commodore 64.

## Core Registers ($D000 - $D02E)

| Register | Hex | Description |
|----------|-----|-------------|
| **$D000** | 53248 | Sprite 0 X Coordinate |
| **$D001** | 53249 | Sprite 0 Y Coordinate |
| **$D010** | 53264 | Most Significant Bit of Sprite 0-7 X Coordinates |
| **$D011** | 53265 | Screen Control Register 1 (Raster Bit 8, Screen blank, 25-row mode) |
| **$D012** | 53266 | Raster Register (Current raster line / target for interrupt) |
| **$D015** | 53269 | Sprite Enable Register (Bits 0-7 enable sprites 0-7) |
| **$D016** | 53270 | Screen Control Register 2 (Multi-color, 40-column mode, horizontal scroll) |
| **$D018** | 53272 | Memory Pointers (Character/Screen Memory matrix setup) |
| **$D019** | 53273 | VIC Interrupt Flag Register (Acknowledge interrupts by writing $01) |
| **$D01A** | 53274 | VIC Interrupt Mask Register (Enable raster interrupts by setting bit 0) |
| **$D01C** | 53276 | Sprite Multi-color Select |
| **$D01E** | 53278 | Sprite-to-background Collision Flag Register |
| **$D01F** | 53279 | Sprite-to-sprite Collision Flag Register |
| **$D020** | 53280 | Border Color Register |
| **$D021** | 53281 | Background Color 0 Register |

## Memory Mapping Defaults

- **Screen Memory**: Default is `$0400 - $07E7` (1024 - 2023 decimal, 1000 bytes matrix).
- **Color RAM**: Always mapped at `$D800 - $DBE7` (55296 - 56295 decimal).
- **Sprite Pointers**: Screen RAM base + `$03F8` to `$03FF` (default is `$07F8 - $07FF`).
- **VIC-II Access limits**: Can address only 16KB of memory at a time (Bank 0: $0000-$3FFF, Bank 1: $4000-$7FFF, Bank 2: $8000-$BFFF, Bank 3: $C000-$FFFF).

## How to Change Screen Colors
To set the border color to red and the background color to black, write to `$D020` and `$D021`:
- POKE 53280, 2 (Border to Red)
- POKE 53281, 0 (Background to Black)

Assembly:
```assembly
LDA #$02
STA $D020
LDA #$00
STA $D021
RTS
```
