# 📋 Piano di Integrazione C64-Hermes-Agent — Documento per Google Jules

> **Progetto Target:** [C64-hermes-agent](https://github.com/alby69/C64-hermes-agent)  
> **Data:** 2026-07-31  
> **Autore:** Analisi AI per Google Jules  
> **Scope:** Integrazione codice dai repository isolati dell'ecosistema C64-Intelligence-SDK nel monorepo C64-Hermes-Agent

---

## 1. Executive Summary

Il progetto **C64 Hermes Intelligence Platform** è un monorepo che integra il framework **NousResearch Hermes Agent** con un ecosistema di strumenti per lo sviluppo autonomo su Commodore 64. La ROADMAP attuale indica che le Fasi 0-5 sono in stato avanzato (completate o in completamento), mentre la **Fase 6 (Funzionalità Avanzate & Polish)** è marcata come **Futuribile**.

Questo documento propone un piano dettagliato — da fornire a **Google Jules** — per l'estrazione, l'adattamento e l'integrazione del codice ancora presente nei repository isolati, con particolare attenzione a:
- **C64-KB-Agent** → dati già elaborati per l'agente KB
- **C64-LLM** → agenti specializzati, pipeline nanoGPT, UI Gradio
- **C64-Debugger** → bridge VICE e analisi runtime
- **C64-Code** → tokenizer BASIC e gestione immagini disco
- **PYC64** → compilatore Python→6502 e TUI IDE
- **C64GameTutorial** → contenuti didattici e template
- **C64-Scrapy** → spider di crawling
- **C64-OS** → supporto GeckOS

---

## 2. Stato Attuale della ROADMAP (Analisi Critica)

| Fase | Stato ROADMAP | Stato Reale Stimato | Gap Identificato |
|------|---------------|---------------------|------------------|
| **Fase 0** — Preparazione Infrastrutturale | ✅ Completata | Completata | — |
| **Fase 1** — MVP Core + KB Migrata | 🔄 In completamento | Parzialmente completata | **C64-KB-Agent**: dati non completamente migrati; **C64-Scrapy**: spiders non integrati come skills |
| **Fase 2** — Debug & Memoria + PYC64 | 🔄 In completamento | Parzialmente completata | **PYC64**: core compiler migrato ma TUI IDE non integrata; **C64-Debugger**: bridge parziale |
| **Fase 3** — Multi-Assembler & Agenti | ✅ Completata | Completata | — |
| **Fase 4** — Loop Autonomo & Training | ✅ Completata | Completata | — |
| **Fase 5** — RAG Layer & Consolidamento | ✅ Completata | Completata | — |
| **Fase 6** — Funzionalità Avanzate | 🔮 Futuribile | **Non avviata** | **TUTTI i repo isolati** hanno codice utile per questa fase |

### ⚠️ Osservazione Critica

La ROADMAP dichiara molte fasi "completate", ma i repository isolati contengono ancora **codice funzionante, dati elaborati e funzionalità non ancora integrate** nel monorepo. Questo documento identifica esattamente cosa manca e come integrarlo.

---

## 3. Mappatura Repository Isolati → Componenti Hermes

### 3.1 C64-KB-Agent → `agents/kb/` + `rag/` + `memory/`

**Stato attuale in Hermes:**
- `rag/dedup/sha256_dedup.py` — deduplicazione SHA256 ✅
- `rag/chunking/semantic_chunker.py` — chunker semantico ✅
- `memory/short_term/` — SQLite FTS5 ✅

**Cosa manca dal repo isolato:**

| Asset | Percorso in C64-KB-Agent | Destinazione Hermes | Priorità |
|-------|--------------------------|---------------------|----------|
| **Dataset JSONL elaborato** | `data/dataset/scraped_dataset.jsonl` | `rag/ingest/legacy_kb_dataset.jsonl` → re-ingestione | 🔴 P0 |
| **Knowledge Graph** | `data/dataset/knowledge_graph.json` | `knowledge/c64_wiki_graph.json` (merge/estensione) | 🟡 P1 |
| **Indice API** | `data/dataset/api_index.json` | `rag/vectorstore/api_index.json` | 🟡 P1 |
| **Docs puliti con frontmatter** | `data/docs/` (tutte le sottocartelle) | `knowledge/` (merge per categoria) | 🔴 P0 |
| **Search Index SQLite FTS5** | `data/dataset/search_index.db` | `memory/short_term/legacy_search_index.db` → migrazione dati | 🟢 P2 |
| **Pipeline GitHub Actions** | `.github/workflows/` | `workflows/ingest/` (adattamento) | 🟢 P2 |

**Piano di integrazione per Google Jules:**

```
FASE KB-1: Estrazione Dati
├── Clonare C64-KB-Agent come sottomodulo temporaneo
├── Eseguire audit SHA256 di tutti i record in scraped_dataset.jsonl
├── Confrontare con dedup esistente in rag/dedup/
├── Identificare record unici non presenti in Hermes
└── Output: lista_record_mancanti.json

FASE KB-2: Re-ingestione
├── Scrivere script rag/ingest/kb_agent_migration.py
├── Chunking semantico dei record mancanti
├── Embedding con modello corrente (Qdrant)
├── Merge knowledge_graph.json con c64_wiki_graph.json
└── Verifica integrità: pytest tests/test_kb_migration.py

FASE KB-3: Deprecazione
├── Aggiornare C64-KB-Agent README con redirect a Hermes
├── Archiviare repo (impostare come read-only)
└── Rimuovere sottomodulo temporaneo
```

---

### 3.2 C64-LLM → `agents/` + `workflows/` + `skills/`

**Stato attuale in Hermes:**
- Agenti specializzati mappati da C64-LLM ✅ (Fase 3)
- Prompt YAML standardizzati ✅

**Cosa manca dal repo isolato:**

| Asset | Percorso in C64-LLM | Destinazione Hermes | Priorità |
|-------|---------------------|---------------------|----------|
| **nanoGPT Pipeline completa** | `pipeline/nanogpt_prepper.py`, `nanogpt_trainer.py` | `workflows/training/nanogpt_pipeline/` | 🟡 P1 |
| **Backend nanoGPT locale** | `agent/model_backend.py` (classe NanoGPTBackend) | `agents/backends/nanogpt_backend.py` | 🟡 P1 |
| **UI Gradio Pro (11 tab)** | `agent/agent_pro.py` | `ui/gradio_dashboard.py` (estrazione componenti) | 🔵 P3 |
| **Retro Editor Monaco** | In `agent/agent_pro.py` (tab 8) | `ui/components/retro_editor.py` | 🔵 P3 |
| **Emulatore VICE HTML5/Canvas** | In `agent/agent_pro.py` (tab 9) | `ui/components/vice_embedded.py` | 🔵 P3 |
| **Galleria Asset Visivi** | In `agent/agent_pro.py` (tab 10) | `ui/components/asset_gallery.py` | 🔵 P3 |
| **Mappa Memoria Interattiva** | In `agent/agent_pro.py` (tab 11) | `ui/components/memory_map.py` | 🔵 P3 |
| **Wiki Graph SVG (87 nodi)** | Integrato in UI | `knowledge/c64_wiki_graph.json` (già presente, verificare completezza) | 🟢 P2 |
| **Docker Compose** | `docker-compose.yml` | `docker-compose.yml` (merge servizi) | 🟢 P2 |
| **Suite test completa** | `tests/` (pytest) | `tests/legacy/` (adattamento) | 🟢 P2 |

**Piano di integrazione per Google Jules:**

```
FASE LLM-1: Backend nanoGPT
├── Estrarre NanoGPTBackend da agent/model_backend.py
├── Adattare interfaccia al protocollo agente Hermes
├── Integrare in agents/backends/ come provider opzionale
├── Test: pytest tests/test_nanogpt_backend.py
└── Documentare in docs/backends.md

FASE LLM-2: Pipeline Training
├── Migrare nanogpt_prepper.py → workflows/training/nanogpt_prepper.py
├── Migrare nanogpt_trainer.py → workflows/training/nanogpt_trainer.py
├── Adattare path corpus (da C64-KB-Agent a knowledge/)
├── Integrare con workflow closed-loop per auto-training
└── Test E2E: generazione corpus → training → inference

FASE LLM-3: UI Components (Fase 6)
├── Estrarre ogni tab Gradio come componente UI standalone
├── Rifattorizzare per usare framework UI di Hermes (se diverso da Gradio)
├── Integrare Retro Editor con skills/generate_basic/
├── Integrare Mappa Memoria con mcp/debugger_server.py
└── Test: pytest tests/test_ui_components.py
```

---

### 3.3 C64-Debugger → `mcp/debugger_server.py` + `agents/debugger/`

**Stato attuale in Hermes:**
- `mcp/debugger_server.py` — stub/base ✅
- Agenti debugger con tracing ✅

**Cosa manca dal repo isolato:**

| Asset | Percorso in C64-Debugger | Destinazione Hermes | Priorità |
|-------|--------------------------|---------------------|----------|
| **VICERemoteMonitorBridge** | `vice_bridge.py` | `mcp/debugger_server.py` (merge/estensione) | 🔴 P0 |
| **C64DebuggerCore** | `debugger_core.py` | `agents/debugger/core.py` | 🟡 P1 |
| **C64DebuggerAgentHelper** | `debugger_core.py` (classe helper) | `agents/debugger/helper.py` | 🟡 P1 |
| **Analisi crash dump avanzata** | In `debugger_core.py` | `skills/analyze_crash/` | 🟡 P1 |
| **Gestione breakpoint/watchpoint** | In `debugger_core.py` | `mcp/debugger_server.py` (estensione MCP) | 🟡 P1 |

**Piano di integrazione per Google Jules:**

```
FASE DBG-1: Bridge VICE
├── Analizzare vice_bridge.py per API esposte
├── Confrontare con mcp/debugger_server.py esistente
├── Identificare funzionalità mancanti:
│   ├── Lettura/scrittura memoria RAM diretta
│   ├── Gestione breakpoint condizionali
│   ├── Stepping istruzioni con limiti cicli
│   └── Avvio headless VICE con parametri custom
├── Merge codice in mcp/debugger_server.py
└── Test: pytest tests/test_debugger_bridge.py

FASE DBG-2: Core Debugger
├── Estrarre C64DebuggerCore → agents/debugger/core.py
├── Estrarre C64DebuggerAgentHelper → agents/debugger/helper.py
├── Integrare con Hermes Agent memory (short_term/long_term)
├── Implementare skill analyze_crash:
│   ├── detect_stack_overflow()
│   ├── detect_stack_underflow()
│   ├── detect_infinite_loop()
│   └── detect_invalid_rts()
└── Test: pytest tests/test_debugger_core.py
```

---

### 3.4 C64-Code (readycode_py) → `tools/` + `mcp/` + `skills/`

**Stato attuale in Hermes:**
- Nessuna integrazione esplicita di readycode_py

**Cosa può offrire:**

| Asset | Percorso in C64-Code | Destinazione Hermes | Priorità |
|-------|----------------------|---------------------|----------|
| **Tokenizer BASIC V2** | `readycode_py/tokenizer.py` | `skills/generate_basic/tokenizer.py` | 🔴 P0 |
| **PRG Converter** | `readycode_py/tokenizer.py` (PrgConverter) | `tools/prg_converter.py` | 🔴 P0 |
| **Disk Image Editor (D64/D81)** | `readycode_py/diskimage.py` | `tools/disk_editor.py` | 🟡 P1 |
| **Minify/Prettify BASIC** | `readycode_py/transform.py` | `skills/generate_basic/transform.py` | 🟢 P2 |
| **PETSCII conversion** | `readycode_py/petscii.py` | `skills/generate_basic/petscii.py` | 🟢 P2 |
| **VICE binary monitor client** | `readycode_py/vice_client.py` | `mcp/vice_emulator_server.py` (estensione) | 🟡 P1 |
| **C64 Ultimate REST/FTP** | `readycode_py/ultimate_client.py` | `mcp/hardware_bridge_server.py` | 🔵 P3 |
| **CLI readycode** | `readycode_py/cli.py` | `tools/cli/readycode_cli.py` | 🟢 P2 |

**Piano di integrazione per Google Jules:**

```
FASE CODE-1: Tokenizer & PRG
├── Estrarre PrgConverter e BasicTokenizer
├── Integrare in skills/generate_basic/ come utility
├── Esporre tramite MCP: convert_basic_to_prg(), convert_prg_to_basic()
├── Aggiornare agente BASIC Expert per usare tokenizer nativo
└── Test: pytest tests/test_basic_tokenizer.py

FASE CODE-2: Disk Image
├── Estrarre DiskImage, DiskGeometry, C64UFileKind
├── Creare tools/disk_editor.py con API Python
├── Esporre tramite MCP: disk_create(), disk_inject(), disk_extract(), disk_list()
├── Integrare con workflow closed-loop (salvataggio .D64)
└── Test: pytest tests/test_disk_editor.py

FASE CODE-3: Hardware Bridges
├── Estrarre ViceClient → estendere mcp/vice_emulator_server.py
├── Estrarre C64UltimateClient → mcp/hardware_bridge_server.py
├── Implementare tool MCP: c64u_run(), c64u_mount(), vice_monitor_peek()
└── Test: pytest tests/test_hardware_bridges.py
```

---

### 3.5 PYC64 → `tools/pyc64/` + `mcp/pyc64_server/` + `ui/`

**Stato attuale in Hermes:**
- `tools/pyc64/` — core compiler migrato ✅ (Fase 2)
- `mcp/pyc64_server/` — wrapper MCP ✅ (Fase 2)

**Cosa manca dal repo isolato:**

| Asset | Percorso in PYC64 | Destinazione Hermes | Priorità |
|-------|-------------------|---------------------|----------|
| **TUI IDE (Textual)** | `pyc64_ui/` | `ui/tui_ide.py` | 🔵 P3 |
| **6502 Simulator integrato** | `pyc64c/` (simulator) | `tools/pyc64/simulator.py` | 🟡 P1 |
| **Macro Assembler built-in** | `pyc64c/` (assembler) | `tools/pyc64/macro_asm.py` | 🟢 P2 |
| **Examples completi** | `examples/` | `knowledge/examples/pyc64/` | 🟢 P2 |
| **Docker Compose** | `docker-compose.yml` | Merge con docker-compose.yml esistente | 🟢 P2 |

**Piano di integrazione per Google Jules:**

```
FASE PYC64-1: Simulator
├── Estrarre 6502 simulator da pyc64c/
├── Integrare in tools/pyc64/simulator.py
├── Esporre tramite MCP: simulate_6502(code, max_cycles)
├── Integrare con Validator agent per dry-run pre-compilazione
└── Test: pytest tests/test_pyc64_simulator.py

FASE PYC64-2: TUI IDE
├── Estrarre pyc64_ui/ come package standalone
├── Adattare a framework UI di Hermes (o mantenere Textual)
├── Integrare con editor retro-styled di C64-LLM
├── Aggiungere funzionalità: compile-on-save, error highlighting
└── Test: pytest tests/test_tui_ide.py
```

---

### 3.6 C64GameTutorial → `knowledge/tutorial/` + `agents/tutorial/`

**Stato attuale in Hermes:**
- `knowledge/tutorial/` — struttura creata ✅ (Fase 1)
- Script di ingestione tutorial ✅

**Cosa manca dal repo isolato:**

| Asset | Percorso in C64GameTutorial | Destinazione Hermes | Priorità |
|-------|----------------------------|---------------------|----------|
| **Manuale IT completo (27 cap)** | `docs/it/` | `knowledge/tutorial/it/` (verifica completezza) | 🟢 P2 |
| **Manuale EN completo (27 cap)** | `docs/en/` | `knowledge/tutorial/en/` (verifica completezza) | 🟢 P2 |
| **Soluzioni esercizi (28 file .asm)** | `soluzioni/` | `knowledge/tutorial/soluzioni/` | 🟡 P1 |
| **Template gioco multi-file** | `game/` (13 file) | `knowledge/tutorial/game/` | 🟡 P1 |
| **Tools (validate, size-report, vice-test)** | `tools/` | `tests/tutorial_tools/` | 🟢 P2 |
| **PDF manuali di riferimento** | `manuali/` | `knowledge/manuals/` | 🟢 P2 |
| **Makefile** | `Makefile` | `Makefile` (merge target) | 🟢 P2 |

**Piano di integrazione per Google Jules:**

```
FASE TUT-1: Audit Contenuti
├── Confrontare file in C64GameTutorial con knowledge/tutorial/ in Hermes
├── Identificare file mancanti o divergenti
├── Verificare metadati YAML frontmatter nei .md
└── Output: audit_tutorial_diff.json

FASE TUT-2: Migrazione Soluzioni & Template
├── Copiare soluzioni/ → knowledge/tutorial/soluzioni/
├── Copiare game/ → knowledge/tutorial/game/
├── Scrivere script di ingestione specifico per .asm
├── Aggiungere metadati: capitolo, difficoltà, concetti
└── Test: pytest tests/test_tutorial_ingest.py

FASE TUT-3: Agente Tutorial
├── Creare agents/tutorial/ con prompt specializzato
├── Integrare con RAG per query contestuali ("spiegami il capitolo 7")
├── Implementare skill: verify_exercise(chapter, solution_asm)
└── Test: pytest tests/test_tutorial_agent.py
```

---

### 3.7 C64-Scrapy → `skills/crawl_web/` + `workflows/ingest/`

**Stato attuale in Hermes:**
- `skills/crawl_web/` — spiders migrati ✅ (Fase 1)
- `workflows/ingest/scrape_and_index.py` — pipeline runner ✅

**Cosa manca dal repo isolato:**

| Asset | Percorso in C64-Scrapy | Destinazione Hermes | Priorità |
|-------|------------------------|---------------------|----------|
| **Spider bbcelite** | `c64_scraper/spiders/bbcelite.py` | `skills/crawl_web/spiders/` (verifica) | 🟢 P2 |
| **Spider codebase64** | `c64_scraper/spiders/codebase64.py` | `skills/crawl_web/spiders/` (verifica) | 🟢 P2 |
| **Spider c64wiki** | `c64_scraper/spiders/c64wiki.py` | `skills/crawl_web/spiders/` (verifica) | 🟢 P2 |
| **Spider archiveorg** | `c64_scraper/spiders/archiveorg.py` | `skills/crawl_web/spiders/` (verifica) | 🟢 P2 |
| **Spider github** | `c64_scraper/spiders/github.py` | `skills/crawl_web/spiders/` (verifica) | 🟢 P2 |
| **Content Processor** | `c64_scraper/utils/processor.py` | `skills/crawl_web/processor.py` (verifica) | 🟢 P2 |
| **Docker Compose scraping** | `docker-compose.yml` | Merge | 🟢 P2 |
| **GitHub Actions CI/CD** | `.github/workflows/` | `workflows/ingest/` (adattamento) | 🟢 P2 |

**Piano di integrazione per Google Jules:**

```
FASE SCRAPY-1: Audit Spiders
├── Confrontare ogni spider C64-Scrapy con skills/crawl_web/spiders/
├── Identificare differenze di logica, selector, gestione errori
├── Verificare che il processor.py in Hermes gestisca tutti i tipi di contenuto
└── Output: audit_spiders_diff.json

FASE SCRAPY-2: Sincronizzazione
├── Merge modifiche dai repo isolati se più aggiornati
├── Aggiornare schema frontmatter YAML se necessario
├── Testare pipeline end-to-end: spider → processor → dedup → chunk → Qdrant
└── Test: pytest tests/test_scrapy_pipeline.py
```

---

### 3.8 C64-OS → `agents/geckos/` + `knowledge/geckos/`

**Stato attuale in Hermes:**
- `agents/geckos/` — stub creato ✅

**Cosa può offrire:**

| Asset | Percorso in C64-OS | Destinazione Hermes | Priorità |
|-------|-------------------|---------------------|----------|
| **Sorgenti GeckOS/A65** | `kernel/`, `lib6502/`, `devices/`, `include/` | `knowledge/geckos/src/` | 🔵 P3 |
| **Applicazioni lib6502** | `apps/` | `knowledge/geckos/apps/` | 🔵 P3 |
| **Sysapps OS/A65** | `sysapps/` | `knowledge/geckos/sysapps/` | 🔵 P3 |
| **Documentazione asciidoc** | `doc/` | `knowledge/geckos/docs/` | 🔵 P3 |
| **Release notes** | `RELEASE NOTES` | `knowledge/geckos/` | 🔵 P3 |

**Piano di integrazione per Google Jules:**

```
FASE OS-1: Ingestione Documentazione
├── Copiare doc/ → knowledge/geckos/docs/
├── Convertire asciidoc → markdown per RAG
├── Chunking e indicizzazione in Qdrant
└── Test: pytest tests/test_geckos_ingest.py

FASE OS-2: Agente GeckOS
├── Creare agents/geckos/ con prompt specializzato su multitasking 6502
├── Integrare con RAG per query su API GeckOS
├── Implementare skill: generate_geckos_app(template)
└── Test: pytest tests/test_geckos_agent.py
```

---

## 4. Piano Dettagliato per Google Jules — Fasi di Implementazione

### FASE A: Preparazione & Audit Esteso (Settimana 1)

**Obiettivo:** Creare una mappa completa di tutto il codice disponibile nei repo isolati.

| Task | Descrizione | Output |
|------|-------------|--------|
| A.1 | Clonare tutti i 9 repo come sottomoduli temporanei in `vendor/legacy/` | Struttura mirror |
| A.2 | Eseguire `cloc` su ogni repo per statistiche righe di codice | Report LOC |
| A.3 | Generare albero delle dipendenze interne (C64-LLM dipende da C64-KB-Agent, ecc.) | Dependency graph |
| A.4 | Confrontare file-per-file con il monorepo Hermes | Diff report |
| A.5 | Identificare codice duplicato, obsoleto o già migrato | Dedup analysis |
| A.6 | Classificare ogni asset per: Priorità, Destinazione, Stima sforzo | Asset registry |

**Deliverable:** `docs/INTEGRATION_AUDIT_REPORT.md`

---

### FASE B: Integrazione Knowledge Base & Dati (Settimane 2-3)

**Obiettivo:** Consolidare tutti i dati elaborati nei repo isolati.

| Task | Repo sorgente | Destinazione | Sforzo stimato |
|------|--------------|--------------|----------------|
| B.1 | Migrazione dataset C64-KB-Agent | `rag/ingest/legacy_kb_dataset.jsonl` | 2 giorni |
| B.2 | Merge knowledge graph | `knowledge/c64_wiki_graph.json` | 1 giorno |
| B.3 | Migrazione docs C64GameTutorial | `knowledge/tutorial/` | 2 giorni |
| B.4 | Migrazione manuali PDF | `knowledge/manuals/` | 1 giorno |
| B.5 | Re-ingestione completa in Qdrant | `rag/vectorstore/` | 2 giorni |
| B.6 | Test deduplicazione | `tests/test_kb_migration.py` | 1 giorno |

**Deliverable:** KB unificata con coverage ≥95% dei contenuti legacy

---

### FASE C: Integrazione Strumenti & Compilazione (Settimane 4-5)

**Obiettivo:** Portare tutti i tool di sviluppo nel monorepo.

| Task | Repo sorgente | Destinazione | Sforzo stimato |
|------|--------------|--------------|----------------|
| C.1 | Tokenizer BASIC (C64-Code) | `skills/generate_basic/tokenizer.py` | 2 giorni |
| C.2 | Disk Image Editor (C64-Code) | `tools/disk_editor.py` | 2 giorni |
| C.3 | VICE Monitor Bridge (C64-Debugger) | `mcp/debugger_server.py` | 3 giorni |
| C.4 | C64DebuggerCore (C64-Debugger) | `agents/debugger/core.py` | 2 giorni |
| C.5 | PYC64 Simulator | `tools/pyc64/simulator.py` | 2 giorni |
| C.6 | PETSCII & Transform (C64-Code) | `skills/generate_basic/` | 1 giorno |
| C.7 | Hardware Bridges (C64-Code) | `mcp/hardware_bridge_server.py` | 2 giorni |

**Deliverable:** Suite tool completa con MCP wrappers

---

### FASE D: Integrazione Agenti & Backend (Settimane 6-7)

**Obiettivo:** Arricchire gli agenti con funzionalità avanzate dai repo isolati.

| Task | Repo sorgente | Destinazione | Sforzo stimato |
|------|--------------|--------------|----------------|
| D.1 | nanoGPT Backend (C64-LLM) | `agents/backends/nanogpt_backend.py` | 3 giorni |
| D.2 | nanoGPT Pipeline (C64-LLM) | `workflows/training/` | 3 giorni |
| D.3 | Crash Analyzer (C64-Debugger) | `skills/analyze_crash/` | 2 giorni |
| D.4 | Agente Tutorial (C64GameTutorial) | `agents/tutorial/` | 2 giorni |
| D.5 | Agente GeckOS (C64-OS) | `agents/geckos/` | 2 giorni |
| D.6 | Wiki Graph completo (C64-LLM) | `knowledge/c64_wiki_graph.json` | 1 giorno |

**Deliverable:** Agenti specializzati con backend alternativo (nanoGPT)

---

### FASE E: Integrazione UI & UX (Settimane 8-9)

**Obiettivo:** Creare un'interfaccia utente unificata.

| Task | Repo sorgente | Destinazione | Sforzo stimato |
|------|--------------|--------------|----------------|
| E.1 | Retro Editor Monaco (C64-LLM) | `ui/components/retro_editor.py` | 3 giorni |
| E.2 | Mappa Memoria (C64-LLM) | `ui/components/memory_map.py` | 2 giorni |
| E.3 | Galleria Asset (C64-LLM) | `ui/components/asset_gallery.py` | 2 giorni |
| E.4 | TUI IDE (PYC64) | `ui/tui_ide.py` | 3 giorni |
| E.5 | Emulatore VICE Embedded (C64-LLM) | `ui/components/vice_embedded.py` | 3 giorni |
| E.6 | Dashboard unificata | `ui/dashboard.py` | 3 giorni |

**Deliverable:** UI web + TUI funzionanti

---

### FASE F: Testing & Consolidamento (Settimana 10)

**Obiettivo:** Validare l'intero sistema e deprecare i repo isolati.

| Task | Descrizione | Output |
|------|-------------|--------|
| F.1 | Test suite migrazione | `tests/test_migration.py` | Pass |
| F.2 | Test E2E closed-loop | `tests/test_closed_loop.py` | Pass |
| F.3 | Test RAG accuracy | `tests/test_rag_accuracy.py` | ≥90% |
| F.4 | Test compilazione multi-backend | `tests/test_multi_compiler.py` | Pass |
| F.5 | Documentazione migrazione | `docs/MIGRATION_COMPLETE.md` | Doc |
| F.6 | Deprecazione repo isolati | README redirect + archiviazione | Done |

---

## 5. Matrice di Tracciabilità: Repo Isolato → Agente Hermes

| Repo Isolato | Agente/Componente Hermes Target | Asset Chiave | Stato ROADMAP |
|--------------|--------------------------------|------------|---------------|
| **C64-KB-Agent** | `agents/kb/`, `rag/`, `memory/` | Dataset JSONL, Knowledge Graph, Search Index | Fase 1 (in completamento) |
| **C64-LLM** | `agents/*`, `workflows/training/`, `ui/` | nanoGPT, Gradio UI, Wiki Graph, Docker | Fase 3-4 (completata, UI mancante) |
| **C64-Debugger** | `agents/debugger/`, `mcp/debugger_server.py` | VICE Bridge, DebuggerCore, Crash Analyzer | Fase 2 (in completamento) |
| **C64-Code** | `skills/generate_basic/`, `tools/`, `mcp/` | Tokenizer, Disk Editor, PETSCII, VICE Client | Non in ROADMAP |
| **PYC64** | `tools/pyc64/`, `ui/`, `mcp/pyc64_server/` | TUI IDE, 6502 Simulator, Macro Assembler | Fase 2 (parziale) |
| **C64GameTutorial** | `knowledge/tutorial/`, `agents/tutorial/` | Manuale IT/EN, Soluzioni .asm, Template game | Fase 1 (in completamento) |
| **C64-Scrapy** | `skills/crawl_web/`, `workflows/ingest/` | Spiders, Processor, CI/CD | Fase 1 (completata, verifica) |
| **C64-OS** | `agents/geckos/`, `knowledge/geckos/` | Sorgenti GeckOS, Docs asciidoc | Non in ROADMAP |

---

## 6. Rischi e Mitigazioni

| Rischio | Probabilità | Impatto | Mitigazione |
|---------|-------------|---------|-------------|
| Conflitti di merge tra codice legacy e nuovo | Alta | Medio | Usare branch feature per ogni repo, test prima del merge |
| Dipendenze circolari (C64-LLM ↔ C64-KB-Agent) | Media | Alto | Risolvere in FASE A con dependency graph |
| Incompatibilità licenze (GPLv3 vs altre) | Bassa | Alto | Audit legale in FASE A, mantenere attribution |
| Degradamento performance RAG con ingest massiva | Media | Medio | Batch processing, monitoraggio Qdrant |
| Obsolescenza codice nei repo isolati | Media | Basso | Valutare freshness prima della migrazione |

---

## 7. Checklist per Google Jules

Prima di iniziare l'implementazione, Jules deve avere:

- [ ] Accesso in scrittura al repo `C64-hermes-agent`
- [ ] Permessi per creare branch e PR
- [ ] Environment di test con Qdrant, VICE, ACME, KickAssembler installati
- [ ] Sottomoduli legacy clonati in `vendor/legacy/`
- [ ] Suite test esistente (`pytest`) che passa al 100%
- [ ] Documentazione API MCP aggiornata

---

## 8. Conclusione

Il progetto **C64-hermes-agent** ha una ROADMAP solida ma presenta **gap significativi** nell'integrazione effettiva del codice dai repository isolati. In particolare:

1. **C64-KB-Agent** contiene dati già elaborati (dataset JSONL, knowledge graph) che devono essere re-ingestiti
2. **C64-Debugger** ha un bridge VICE e un core debugger avanzato non completamente integrati
3. **C64-Code** offre un tokenizer BASIC e un disk editor non presenti nel monorepo
4. **PYC64** ha un simulatore 6502 e una TUI IDE da integrare
5. **C64-LLM** ha una UI Gradio ricca (11 tab) e un backend nanoGPT da portare
6. **C64-OS** apre un nuovo fronte per lo sviluppo OS su 6502

Il piano proposto richiede **~10 settimane** di lavoro concentrato, con priorità su KB (P0) e strumenti di compilazione/debug (P1), per arrivare a un monorepo veramente unificato e autosufficiente.

---

*Documento generato per Google Jules — C64 Hermes Intelligence Platform*
