# Commodore 64 BASIC V2 Reference Guide

The Commodore 64 features an on-board BASIC V2 interpreter stored in ROM. This guide lists core commands, variables, and error message definitions.

## Key BASIC V2 Commands

- **PRINT**: Outputs text or values to the screen. (Abbreviation: `?`)
  - *Example*: `10 PRINT "HELLO WORLD"`
- **GOTO**: Jumps execution to a specified line number.
  - *Example*: `20 GOTO 10`
- **IF...THEN**: Conditional statement.
  - *Example*: `30 IF X = 5 THEN GOTO 50`
- **FOR...NEXT**: Loop control structure.
  - *Example*: `40 FOR I = 1 TO 10: PRINT I: NEXT I`
- **DIM**: Declares dimensions for arrays.
  - *Example*: `50 DIM A(10, 10)`
- **INPUT**: Prompts user for keyboard input.
  - *Example*: `60 INPUT "ENTER NAME"; N$`
- **GET**: Reads a single keystroke without waiting.
  - *Example*: `70 GET K$: IF K$ = "" THEN 70`
- **PEEK**: Returns the byte value stored at a specified memory address.
  - *Example*: `80 V = PEEK(53280)` (reads border color)
- **POKE**: Writes a byte value into a specified memory address.
  - *Example*: `90 POKE 53280, 1` (sets border color to white)
- **SYS**: Executes a machine language program at a given memory address.
  - *Example*: `100 SYS 49152` (starts assembly program at $C000)
- **RUN**: Clears variables and starts BASIC program execution.
- **LIST**: Displays all or part of the currently loaded BASIC program.
- **NEW**: Erases the currently loaded BASIC program and variables.

## Memory Organization & Tokenization

BASIC memory starts at `$0801` (2049) by default. Each line has:
- 2 bytes pointing to the next line address.
- 2 bytes representing the line number.
- Stream of tokenized bytes (keywords are converted to 1-byte tokens, e.g., `PRINT` is tokenized as `$99`).
- A null terminator byte `$00`.

## Common Error Messages

- **?SYNTAX ERROR**: The interpreter encountered unrecognized syntax or commands.
- **?OUT OF MEMORY**: No free memory remains for variables or programs.
- **?ILLEGAL QUANTITY**: Parameter out of acceptable range (e.g., `POKE 53280, 256` or negative parameters).
- **?REDO FROM START**: Bad data type provided to an numeric `INPUT` prompt.
