; Game Template: Struttura di Gioco Semplice per C64
* = $c000
    sei         ; Disabilita interrupt
    jsr init_game
    cli         ; Riabilita interrupt

game_loop:
    jsr read_joystick
    jsr update_sprites
    jsr check_collisions
    jmp game_loop

init_game:
    lda #$00
    sta $d020   ; Bordo Nero
    sta $d021   ; Sfondo Nero
    rts

read_joystick:
    lda $dc00   ; Leggi Joystick Porta 2
    sta player_input
    rts

update_sprites:
    ; Spostamento sprite basato su input
    rts

check_collisions:
    rts

player_input:
    .byte 0
