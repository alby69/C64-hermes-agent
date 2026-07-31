# Chapter 14: Raster Interrupts

In this chapter we will discuss how to program raster interrupts on the Commodore 64 to create advanced graphical demos, split-screen effects, and stable raster bars.

## 14.1 What is a Raster Interrupt?
The VIC-II chip draws the screen row by row. A raster interrupt pauses normal execution when a specific raster line is reached, letting a custom routine execute (e.g. changing screen colors or sprite data) before resuming main execution.
