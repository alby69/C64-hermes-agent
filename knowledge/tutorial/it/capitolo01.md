# Capitolo 1: Introduzione al Commodore 64, BASIC V2 e Assembly

Benvenuto nel primo capitolo del manuale didattico di C64 Hermes Intelligence Platform. In questo capitolo esploreremo i concetti fondamentali dell'architettura a 8-bit del Commodore 64.

## 1.1 L'architettura del Commodore 64
Il Commodore 64 è basato sul microprocessore MOS 6510 (una variante del 6502) operante alla frequenza di circa 1 MHz. Dispone di 64 KB di memoria RAM e di diversi chip specializzati:
- **VIC-II (Video Interface Computer)**: controlla la grafica, la memoria dei caratteri, gli sprite e i raster interrupt.
- **SID (Sound Interface Device)**: controlla la sintesi sonora tramite tre oscillatori indipendenti, filtri analogici ed inviluppi ADSR.
- **CIA 1 & 2 (Complex Interface Adapter)**: gestiscono l'I/O di sistema, la tastiera, le porte dei joystick e i timer di sistema.

## 1.2 Primi Passi con il BASIC V2
Il BASIC V2 è l'ambiente di default caricato all'avvio del Commodore 64. Consente di scrivere semplici programmi numerati.
Esempio classico:
```basic
10 PRINT "HELLO WORLD"
20 GOTO 10
```

## 1.3 L'Assembly MOS 6502
Per sfruttare appieno la potenza del Commodore 64, è necessario programmare direttamente in Assembly 6502. L'Assembly comunica direttamente con i registri della CPU (`A`, `X`, `Y`) e con gli indirizzi hardware dei chip di supporto.
Esempio elementare di caricamento e scrittura sul registro del colore del bordo (`$D020`):
```assembly
* = $c000
    lda #$01    ; Carica il valore 1 (colore bianco) nel registro Accumulatore
    sta $d020   ; Salva il valore all'indirizzo $D020 (VIC Border Color)
    rts         ; Ritorna al BASIC (Return from Subroutine)
```
