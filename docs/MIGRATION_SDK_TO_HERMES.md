# Guida alla Migrazione: Da C64-Intelligence-SDK a C64-Hermes-Agent

Questo documento descrive i dettagli del refactoring evolutivo e fornisce istruzioni per utenti e sviluppatori interessati a comprendere la transizione della base tecnologica dall'architettura monolitica di **C64-Intelligence-SDK** all'architettura agentica modulare di **C64 Hermes Intelligence Platform** (basata su **Hermes Agent** e **Model Context Protocol**).

---

## 1. MAPPATURA ARCHITETTURALE DEI COMPONENTI

I vecchi moduli e repository orfani sono stati completamente integrati nativamente nel monorepo unificato di Hermes:

| Vecchio Componente / Repo | Destinazione nel Monorepo Hermes | Descrizione del Porting / Re-ingegnerizzazione |
|---|---|---|
| **C64GameTutorial** | `knowledge/tutorial/` | Ogni capitolo MkDocs è stato convertito in sorgente documentale strutturata per l'ingestore RAG vettoriale e testuale. Gli esercizi assembly `.asm` e il template di gioco si trovano ora sotto la base di conoscenza dell'agente. |
| **C64-KB-Agent** | `rag/`, `memory/` | Le logiche di deduplicazione SHA256 deterministica e chunking semantico ottimizzato per C64 sono state migrate sotto `rag/dedup/` e `rag/chunking/`. La memoria locale supporta SQLite FTS5 e la persistenza Qdrant JSON. |
| **C64-Scrapy** | `skills/crawl_web/` | Gli spider Scrapy storici (`bbcelite`, `codebase64`, `c64wiki`) sono stati adattati in moduli Python nativi (`skills/crawl_web/spiders/`) invocabili come skill dall'agente o tramite la pipeline `workflows/ingest/scrape_and_index.py`. |
| **PYC64** | `tools/pyc64/`, `mcp/pyc64_server/` | Il core compiler transpiler Python-to-6502 (C64PY) è ospitato sotto `tools/pyc64/core/` ed esposto come tool standard MCP per consentire compilazione duale (Assembly 6502 o C64PY). |
| **C64-LLM** | `agents/` | I template di prompt YAML storici e i ruoli di "Researcher", "Coder", "Validator" e "Orchestrator" sono stati mappati ed estesi nei profili di agenti specializzati conformi a Hermes (`basic_expert`, `asm6502_expert`, `hardware_expert`, `debugger`, ecc.). |

---

## 2. COME USARE I NUOVI STRUMENTI DI COMPILAZIONE

### 2.1 Compilazione Duale (Assembly e Python-to-6502)

Il compilatore unificato di Hermes Agent supporta sia la compilazione assembly standard (ACME/KickAssembler) sia la compilazione C64PY:

- **Tramite Server MCP unificato (`mcp/mcp_server.py`)**:
  Potete chiamare lo stdio MCP server per compilare codice Assembly standard o C64PY a seconda del vostro prompt, esponendo gli oltre 40 tool degli agenti.

- **Esempio di Transpilazione ed Esecuzione C64PY**:
  Il compiler transpiler analizza il codice Python-like e produce listati 6502 ottimizzati con commenti esplicativi:
  ```python
  # C64PY Code snippet
  border_color = 5  # Verde
  background_color = 0  # Nero
  print("HELLO")
  ```
  Viene tradotto in:
  ```assembly
  * = $c000
      lda #5
      sta $d020
      lda #0
      sta $d021
      ldx #0
  print_loop:
      lda message_text,x
      beq print_done
      jsr $ffd2
      inx
      jmp print_loop
  print_done:
      rts
  message_text:
      .text "HELLO"
      .byte 13, 0
  ```

---

## 3. COME ESEGUIRE I TEST SUITE DI MIGRAZIONE

Tutte le funzionalità migrate sono interamente protette da test suite dedicati e automatici. Potete verificare la corretta installazione delle ROM ufficiali del C64, l'accuratezza del RAG, la deduplicazione SHA256 e il corretto funzionamento del compilatore C64PY eseguendo:

```bash
PYTHONPATH=. pytest tests/test_platform.py tests/test_migration.py
```

La suite di test esegue anche verifiche headless sul monitor di VICE in tempo reale, garantendo la totale stabilità e accuratezza semantica dell'ambiente.
