class Codebase64Spider:
    """
    Scraper stub representing the C64-Scrapy spider for codebase64.org.
    Simulates fetching and parsing wiki tables, articles, and source snippets.
    """
    def __init__(self):
        self.name = "codebase64"
        self.allowed_domains = ["codebase64.org"]

    def scrape_articles(self) -> list:
        # Returns mock articles with frontmatter YAML simulating parsed results
        return [
            {
                "url": "https://codebase64.org/doku.php?id=base:stable_raster_interrupt",
                "title": "Stable Raster Interrupt",
                "content": """---
title: Stable Raster Interrupt
source: codebase64.org
author: Groepaz
category: VIC-II
tags: [raster, interrupt, stable]
---
To achieve a double-irq or stable raster interrupt on the C64:
1. Trigger initial interrupt on line Y.
2. In the interrupt handler, set next interrupt to line Y+1 and change interrupt vector.
3. Save SP, trigger CLI, and wait in a NOP loop.
4. Second interrupt occurs precisely 1 cycle jittered.
5. Fix jitter by inspecting cycle counter or executing standard jitter-fix assembly code.
"""
            },
            {
                "url": "https://codebase64.org/doku.php?id=base:double_buffering_sprites",
                "title": "Double Buffering Sprites",
                "content": """---
title: Double Buffering Sprites
source: codebase64.org
category: VIC-II
tags: [sprites, animation]
---
Double buffering C64 hardware sprites involves:
- Allocating two blocks of 64 bytes for sprite pointers ($07F8-$07FF).
- Swapping the active sprite pointers pointer on the vertical blank (raster line 240+).
- This avoids sprite tearing and glitching during heavy screen rendering.
"""
            }
        ]
