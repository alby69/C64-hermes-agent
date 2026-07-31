# SID Sound Interface Device Reference Guide

The MOS 6581/8580 (SID) provides 3 independent hardware sound channels (voices), each with customizable ADSR envelopes, resonant filters, multi-wave generators, and ring modulation.

## Voice Registers ($D400 - $D41C)

Each voice utilizes 7 registers to define frequency, pulse width, control flags, and ADSR:

### Voice 1
- **$D400**: Frequency Low Byte
- **$D401**: Frequency High Byte
- **$D402**: Pulse Width Low Byte
- **$D403**: Pulse Width High Byte
- **$D404**: Control Register (Gate, Sync, Ring Mod, Test, Tri, Saw, Pulse, Noise)
- **$D405**: Attack/Decay rates
- **$D406**: Sustain/Release rates

### Voice 2
- **$D407**: Frequency Low Byte
- **$D408**: Frequency High Byte
- **$D409**: Pulse Width Low Byte
- **$D40A**: Pulse Width High Byte
- **$D40B**: Control Register
- **$D40C**: Attack/Decay rates
- **$D40D**: Sustain/Release rates

### Voice 3
- **$D40E**: Frequency Low Byte
- **$D40F**: Frequency High Byte
- **$D410**: Pulse Width Low Byte
- **$D411**: Pulse Width High Byte
- **$D412**: Control Register
- **$D413**: Attack/Decay rates
- **$D414**: Sustain/Release rates

## Filter & Volume Controls

- **$D415**: Filter Cutoff Frequency Low
- **$D416**: Filter Cutoff Frequency High
- **$D417**: Resonance and Filter Routing
- **$D418**: Volume & Filter Mode Select (Low-pass, Band-pass, High-pass, Volume 0-15)

## Basic ADSR Envelope Settings

- **Attack (A)**: Time taken to reach peak volume.
- **Decay (D)**: Time taken to drop from peak to sustain level.
- **Sustain (S)**: Constant volume level after decay.
- **Release (R)**: Time taken to drop to silence after gate is cleared.
- **Gate bit**: Control register bit 0. Set to 1 to trigger/play note; set to 0 to release note.
