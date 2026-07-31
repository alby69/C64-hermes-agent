# CIA Complex Interface Adapters Reference Guide

The Commodore 64 uses two MOS 6526 Complex Interface Adapter (CIA) chips for keyboard scanning, joysticks, timers, hardware interrupts, and serial communication.

## CIA 1 ($DC00 - $DC0F)

Controls Keyboard scanning, Joysticks, and Timer A/B interrupts for BASIC/KERNAL system execution.

- **$DC00** (56320): Keyboard matrix columns scan / Joystick Port 2 data.
- **$DC01** (56321): Keyboard matrix rows scan / Joystick Port 1 data.
- **$DC02**: Data Direction Register Port A.
- **$DC03**: Data Direction Register Port B.
- **$DC04 / $DC05**: Timer A Latch Low/High.
- **$DC06 / $DC07**: Timer B Latch Low/High.
- **$DC0D** (56333): Interrupt Control Register (Read to clear IRQs, write to enable Timer A/B interrupts).
- **$DC0E / $DC0F**: Timer A / Timer B Control Register (Start/stop timer, configure mode).

## CIA 2 ($DD00 - $DD0F)

Controls VIC-II video bank selection, serial bus (IEC) communications, and User Port I/O.

- **$DD00** (56576): IEC lines and VIC-II Memory Bank Selection:
  - Bits 0-1 set VIC-II Bank:
    - `%11` (3): Bank 0 ($0000-$3FFF)
    - `%10` (2): Bank 1 ($4000-$7FFF)
    - `%01` (1): Bank 2 ($8000-$BFFF)
    - `%00` (0): Bank 3 ($C000-$FFFF)
- **$DD0D**: Interrupt Control Register (CIA 2 generates non-maskable interrupts / NMI).

## Joystick Port 2 Data Byte Reading
Read location `$DC00` to get joystick status:
- Bit 0: Up (0 = pressed, 1 = released)
- Bit 1: Down
- Bit 2: Left
- Bit 3: Right
- Bit 4: Fire button
