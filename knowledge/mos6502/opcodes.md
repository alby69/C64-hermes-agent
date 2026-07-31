# MOS 6502 Assembly Opcodes Reference Guide

This guide describes the registers, addressing modes, and core instructions for the MOS 6502 microprocessor used in the Commodore 64.

## Registers

The MOS 6502 CPU contains 6 internal registers:
- **Accumulator (A)**: 8-bit primary register for arithmetic and logical operations.
- **X Index Register (X)**: 8-bit index register, often used for loops and memory indexing.
- **Y Index Register (Y)**: 8-bit index register, similar to X.
- **Program Counter (PC)**: 16-bit register holding the address of the next instruction to execute.
- **Stack Pointer (SP)**: 8-bit register pointing to the stack page ($0100 - $01FF).
- **Status Register (SR)**: 8-bit register containing status flags:
  - **Negative (N)**: Bit 7. Set if result is negative.
  - **Overflow (V)**: Bit 6. Set if signed overflow occurs.
  - **Break (B)**: Bit 4. Set when BRK is executed.
  - **Decimal (D)**: Bit 3. Set decimal mode (BCD).
  - **Interrupt Disable (I)**: Bit 2. Disables maskable interrupts.
  - **Zero (Z)**: Bit 1. Set if result is zero.
  - **Carry (C)**: Bit 0. Set if carry occurs.

## Addressing Modes

- **Immediate**: `#$val` (e.g., `LDA #$01` - loads value $01 into A).
- **Absolute**: `$addr` (e.g., `STA $D020` - stores accumulator into absolute memory $D020).
- **Zero Page**: `$zp` (e.g., `LDA $02` - faster access to address in page $00).
- **Implied**: No arguments (e.g., `INX` - increments X register).
- **Indirect Indexed**: `($zp),Y` (e.g., `LDA ($FB),Y` - indirect access via pointer at $FB indexed by Y).

## Core Instructions

| Mnemonic | Description | Opcode | Bytes | Cycles | Flags Affected |
|----------|-------------|--------|-------|--------|----------------|
| **LDA** | Load Accumulator | $A9 | 2 | 2 | N, Z |
| **STA** | Store Accumulator | $85 | 2 | 3 | None |
| **LDX** | Load X Register | $A2 | 2 | 2 | N, Z |
| **STX** | Store X Register | $86 | 2 | 3 | None |
| **LDY** | Load Y Register | $A0 | 2 | 2 | N, Z |
| **STY** | Store Y Register | $84 | 2 | 3 | None |
| **INX** | Increment X Register | $E8 | 1 | 2 | N, Z |
| **DEX** | Decrement X Register | $CA | 1 | 2 | N, Z |
| **INY** | Increment Y Register | $C8 | 1 | 2 | N, Z |
| **DEY** | Decrement Y Register | $88 | 1 | 2 | N, Z |
| **CMP** | Compare Accumulator | $C9 | 2 | 2 | N, Z, C |
| **BEQ** | Branch if Equal (Z=1) | $F0 | 2 | 2-4 | None |
| **BNE** | Branch if Not Equal (Z=0) | $D0 | 2 | 2-4 | None |
| **JMP** | Jump to Address | $4C | 3 | 3 | None |
| **JSR** | Jump to Subroutine | $20 | 3 | 6 | None |
| **RTS** | Return from Subroutine | $60 | 1 | 6 | None |
| **RTI** | Return from Interrupt | $40 | 1 | 6 | All |
