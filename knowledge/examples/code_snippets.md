# Searchable Commodore 64 Code Snippets & Patterns

This collection contains standard assembly templates for common graphical and system effects on the Commodore 64.

## 1. Border and Background Color Flash
Flashes the border color of the screen.
```assembly
* = $c000
loop:
    inc $d020   ; Increment border color
    lda $dc01   ; Read keyboard row
    cmp #$ff    ; Check if keys are pressed
    beq loop    ; Repeat indefinitely
    rts
```

## 2. Dynamic Sprite Setup
Initializes sprite 0 at the center of the screen with visual data.
```assembly
* = $c000
    ; 1. Set sprite pointer for Sprite 0
    ; Default screen base is $0400, sprite pointer is at $07F8
    lda #$20        ; Point Sprite 0 data to $0800 ($20 * 64 = $0800)
    sta $07f8

    ; 2. Initialize sprite shape data
    ldx #0
clear_sprite:
    lda #$ff        ; Solid block
    sta $0800,x
    inx
    cpx #63
    bne clear_sprite

    ; 3. Enable Sprite 0 and set coordinates
    lda #$01
    sta $d015        ; Enable Sprite 0

    lda #150
    sta $d000        ; Sprite 0 X position
    sta $d001        ; Sprite 0 Y position

    lda #5
    sta $d027        ; Sprite 0 color to green
    rts
```

## 3. High Performance Raster Interrupt Loop
A standard raster line IRQ setup to swap border colors and execute clean screen transitions.
```assembly
* = $c000
    sei             ; Disable interrupts

    ; Turn off CIA Timer interrupts so VIC raster interrupt can run exclusively
    lda #$7f
    sta $dc0d
    sta $dd0d

    ; Setup VIC raster interrupt
    lda #$01
    sta $d01a        ; Enable raster interrupt mask

    ; Set target raster line
    lda #120
    sta $d012        ; Target line = 120
    lda $d011
    and #$7f         ; Clear most significant bit of target line
    sta $d011

    ; Redirect IRQ vector
    lda #<irq_handler
    sta $0314
    lda #>irq_handler
    sta $0315

    cli             ; Enable interrupts
    rts             ; Return to BASIC

irq_handler:
    ; Acknowledge raster interrupt
    lda #$01
    sta $d019

    ; Swap border color to green, wait, then back to blue
    lda #$05
    sta $d020
    ldx #20
delay:
    dex
    bne delay
    lda #$06
    sta $d020

    ; Finalize interrupt handling
    jmp $ea31       ; Jump to standard KERNAL interrupt exit
```
