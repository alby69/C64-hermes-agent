# C64 Hermes Intelligence Platform

Benvenuto nella **C64 Hermes Intelligence Platform**, l'evoluzione cognitiva del progetto *C64-Intelligence-SDK*.

Questa piattaforma non si limita a fungere da semplice assistente o chatbot sul retrocomputing, ma si propone come un vero e proprio **agente intelligente autonomo** specializzato in Commodore 64, programmazione BASIC V2, linguaggio Assembly MOS 6502 e architettura hardware retrocomputing (VIC-II, SID, CIA). Sfruttando le capacità avanzate di ragionamento, pianificazione e tool-use di **NousResearch Hermes Agent**, la piattaforma è in grado di progettare, scrivere, testare (tramite emulatori), documentare e correggere codice per C64 in un ciclo chiuso di feedback continuo.

---

## 🌌 La Visione

Invece di un semplice sistema RAG per consultare manuali storici, la C64 Hermes Intelligence Platform integra:
- **Un motore cognitivo (Hermes Agent)** con memoria a breve e lungo termine.
- **Agenti Specializzati (Multi-Agent System)** dedicati a compiti verticali (BASIC, ASM, Hardware, Reverse Engineering, Visione).
- **Integrazione MCP (Model Context Protocol)** per controllare emulatori (VICE), assemblatori (KickAssembler, ACME) e strumenti di analisi.
- **Un ciclo di feedback closed-loop**: Scrittura codice ➔ Compilazione ➔ Esecuzione su emulatore ➔ Screenshot & Analisi visiva ➔ Correzione automatica degli errori.

---

## 🛠️ Architettura di Integrazione & Git Submodules

Per garantire la massima pulizia architetturale ed evitare i conflitti di merge derivanti da un fork diretto del repository `nousresearch/hermes-agent`, si è scelto di adottare un'**architettura a plugin / dipendenza esterna**:

*   **Hermes Agent come Framework**: Il framework Hermes-Agent viene trattato come una libreria/runtime esterno e non viene modificato direttamente all'interno della base di codice C64.
*   **Git Submodule**: Il repository originale di NousResearch è integrato come sottomodulo Git nella cartella `vendor/hermes-agent/`.
*   **Plugin Architecture**: I nostri agenti, le skill custom, i server MCP e i database vettoriali risiedono interamente nel nostro repository (`c64-hermes-agent`) e vengono caricati dinamicamente o invocati dal runtime Hermes.

### Come Inizializzare il Repository

Per clonare il progetto includendo tutte le dipendenze esterne ed il sottomodulo di Hermes Agent, usa il comando:

```bash
git clone --recursive https://github.com/alby69/C64-hermes-agent.git
```

Se hai già clonato il repository senza sottomoduli, puoi inizializzarli in qualsiasi momento eseguendo:

```bash
git submodule update --init --recursive
```

Per aggiornare Hermes Agent all'ultima versione disponibile upstream senza rischiare conflitti con le tue personalizzazioni C64:

```bash
git submodule update --remote --merge
```

---

## 🏗️ Architettura Generale

La piattaforma adotta un'architettura monorepo modulare, dove Hermes orchestrerà i vari moduli attraverso un protocollo standardizzato (MCP).

```text
┌────────────────────────────────────────┐
│               Frontend                 │
│      Web UI / CLI / VSCode Plugin      │
└───────────────────┬────────────────────┘
                    │
                    ▼
┌────────────────────────────────────────┐
│             Hermes Agent               │
│     (Runtime in vendor/hermes-agent)   │
└───────────────────┬────────────────────┘
                    │
      ┌─────────────┼─────────────┐
      ▼             ▼             ▼
┌──────────┐   ┌─────────┐   ┌───────────┐
│   RAG    │   │   MCP   │   │  Memory   │
└────┬─────┘   └───┬─────┘   └─────┬─────┘
     │             │               │
     ▼             ▼               ▼
  Qdrant      Tool Servers      SQLite
               - Python
               - VICE
               - KickAssembler
               - Docs
```

---

## 📂 Struttura del Progetto (Monorepo)

Il monorepo è organizzato secondo la seguente struttura logica per dividere chiaramente responsabilità, agenti, competenze, sottomoduli e dati:

```text
c64-hermes/
│
├── vendor/             # Sottomoduli e dipendenze esterne
│   └── hermes-agent/   # Sottomodulo Git di nousresearch/hermes-agent
│
├── agents/             # Definizione e prompt degli agenti specializzati
├── skills/             # Competenze riutilizzabili fornite agli agenti
├── knowledge/          # Manuali, guide, sorgenti storici (Raw data)
├── rag/                # Pipeline di ingestione, embedding e recupero dati
├── mcp/                # Server Model Context Protocol (VICE, Assembler, ecc.)
├── tools/              # Tooling locale (compilatori, emulatori binari, exomizer)
├── memory/             # Database per la memoria a breve e lungo termine
├── workflows/          # Orchestrazione di pipeline di generazione e test automatico
├── emulator/           # Script di controllo ed esecuzione degli emulatori
├── docs/               # Documentazione di sistema e manuali generati
├── tests/              # Suite di test della piattaforma e del codice generato
└── ui/                 # Interfacce utente (CLI, Web dashboard)
```

---

## 🤖 I Componenti Principali

### 1. Livello Agenti (`agents/`)
La piattaforma non si affida a un singolo modello generico, ma a un team di specialisti coordinati:
*   **Project Orchestrator**: Gestisce gli obiettivi utente di alto livello, scompone i task e delega il lavoro agli agenti adatti.
*   **BASIC Expert**: Specializzato in BASIC V2, Simon's Basic e moduli di estensione.
*   **6502 Expert**: Specializzato in codice macchina MOS 6502, cicli macchina, ottimizzazione delle routine e tabelle di look-up.
*   **Hardware Expert**: Conosce i registri di I/O, i timing del VIC-II, la sintesi sonora del SID e la gestione degli interrupt tramite CIA.
*   **Reverse Engineer**: Specializzato nell'analisi di file `.PRG`, disassemblaggio, mappe di memoria e cracking etico.
*   **Visual Debugger**: Agente basato su Vision-LLM per analizzare gli screenshot inviati dall'emulatore e diagnosticare bug visivi o crash.
*   **Documentation Writer**: Genera manuali utente, guide di riferimento in formato markdown o PDF per i progetti creati.

### 2. Livello Skills (`skills/`)
Le skills sono routine o moduli riutilizzabili richiamabili dagli agenti per eseguire operazioni specifiche, ad esempio:
*   `generate_basic`: Generazione di codice BASIC sintatticamente corretto.
*   `optimize_6502`: Ottimizzazione di istruzioni Assembly (es. riduzione dell'uso di cicli di clock).
*   `create_sprite`: Progettazione e codifica binaria di sprite grafici.
*   `build_irq`: Generazione del codice per la deviazione dei vettori di interrupt della CPU.
*   `disassemble_prg`: Trasformazione di codice binario compilato in listati assembly leggibili.

### 3. Knowledge Base & RAG (`knowledge/` & `rag/`)
Per evitare allucinazioni su un dominio storico specifico, la Knowledge Base è completamente integrata e supporta:
*   **Motore di Ricerca Semantica Locale (RAG)**: Implementato in `rag/qdrant_client.py` con persistenza in `memory/qdrant_store.json` e un motore di pertinenza TF-IDF per ordinare i risultati per rilevanza (con particolare rilevanza per i registri hardware esatti).
*   **Documenti di Riferimento Storici**: Manuali tecnici completi in markdown strutturato inseriti in sotto-cartelle specifiche di `knowledge/`:
    - `knowledge/mos6502/opcodes.md` (istruzioni CPU e timing).
    - `knowledge/basic_v2/reference.md` (comandi BASIC V2, token e codici errore).
    - `knowledge/vicii/registers.md` (registri video, colori e sprite, es. `$D020`).
    - `knowledge/sid/registers.md` (registri audio, ADSR, filtri, inviluppi).
    - `knowledge/cia/registers.md` (controller I/O, porte joystick `$DC00`, scansione tastiera).
    - `knowledge/kernal/routines.md` (routine ROM standard KERNAL, es. `$FFD2` CHROUT, `$FFE4` GETIN).
    - `knowledge/examples/code_snippets.md` (snippet e pattern assembly pre-fatti come raster interrupt e sprite manipulation).
*   **Strumento di Sincronizzazione (`sync`)**: Il tool `sync` scansiona ricorsivamente tutte le sotto-cartelle di `knowledge/`, estrae i registri hardware tramite espressioni regolari e indicizza in automatico ogni sezione su Qdrant.
*   **Grafo Concettuale di Relazioni (`get_graph`)**: Esporta dinamicamente le relazioni di dipendenza e diposizione dei chip del C64 (es. CPU ➔ KERNAL ➔ VIC-II) per consentire all'agente di ragionare graficamente.

### 4. MCP Servers (`mcp/`)
I server MCP consentono a Hermes di interagire fisicamente con il computer ospite e gli strumenti di emulazione:
*   **MCP VICE**: Consente ad Hermes di lanciare l'emulatore `x64sc`, caricare file `.PRG` o `.D64`, simulare la pressione dei tasti, eseguire un reset ed estrarre screenshot.
*   **MCP KickAssembler / ACME**: Automatizza la compilazione dei file sorgenti Assembly producendo binari ed etichette di debug.
*   **MCP Disassembler**: Consente l'interfacciamento con tool come `da65` o disassemblatori custom per estrarre la logica da file binari.

---

## 🔄 Il Flusso di Lavoro Autonomo (Killer Feature)

Il vero potenziale di questa architettura risiede nel **loop chiuso di auto-correzione**:

1. **Richiesta**: L'utente richiede un effetto grafico, ad esempio: *"Crea una demo con uno sprite che si muove lungo lo schermo usando il raster interrupt"*.
2. **Generazione**: Il *6502 Expert* e l'*Hardware Expert* collaborano, interrogano la KB tramite il RAG per i registri esatti del VIC-II (`$D011`, `$D012`, `$D015`, ecc.) e scrivono il sorgente in KickAssembler.
3. **Compilazione**: L'agente chiama il tool `KickAssembler` tramite l'MCP. Se ci sono errori di sintassi, Hermes analizza i log di errore e corregge il codice finché non compila con successo.
4. **Esecuzione**: Il file `.PRG` viene caricato nell'emulatore VICE (`x64sc`) tramite l'MCP VICE.
5. **Verifica Visiva**: L'emulatore cattura uno screenshot dopo un tempo stabilito. Il *Visual Debugger* analizza l'immagine:
   - *Lo sprite si vede?*
   - *I raster bar sono stabili o tremano?*
   - *Ci sono crash o schermate nere?*
6. **Correzione / Memorizzazione**:
   - Se il risultato è errato, l'agente riceve il feedback visivo, modifica il codice e ripete il ciclo.
   - Se il risultato è corretto, la soluzione (sorgente + screenshot + parametri) viene archiviata nella **Memoria a lungo termine** per essere riutilizzata all'istante nei compiti futuri.

---

## ⚙️ Requisiti di Sistema e Installazione

La piattaforma richiede la presenza di alcuni strumenti esterni installati sul sistema ospite.

### 1. Dipendenze di Sistema (Ubuntu / Debian)
Per installare i cross-assembler, l'emulatore VICE e il server grafico virtuale headless (Xvfb):

```bash
sudo apt-get update && sudo apt-get install -y acme vice xvfb default-jre
```

### 2. ROM Ufficiali di VICE
A causa di motivi di licenza, le ROM di sistema ufficiali del Commodore 64 non sono pre-confezionate. Devono essere inserite nelle cartelle appropriate di VICE:

- **C64 System ROMs**: Scaricare `basic.901226-01.bin`, `kernal.901227-03.bin` e `characters.901225-01.bin` da [Zimmers](https://www.zimmers.net/anonftp/pub/cbm/firmware/computers/c64/) e posizionarli sotto `/usr/share/vice/C64/` rinominandoli o creando collegamenti simbolici rispettivamente come `basic-901226-01.bin`, `kernal-901227-03.bin` e `chargen-901225-01.bin`.
- **1541 Disk Drive ROM**: Scaricare `1541-c000.325302-01.bin` e `1541-e000.901229-05.bin` da [Zimmers Drive Firmware](https://www.zimmers.net/anonftp/pub/cbm/firmware/drives/new/1541/), concatenarli in un unico file di 16KB e salvarlo come `/usr/share/vice/DRIVES/dos1541-325302-01+901229-05.bin`.

### 3. KickAssembler
`KickAssembler` viene scaricato e installato automaticamente sotto `tools/kickassembler/` tramite l'archivio ufficiale di `theweb.dk`. Richiede Java Runtime Environment (JRE) attivo.

---

## 💻 Interfaccia dei Compilatori (ACME & KickAssembler)

I server MCP supportano la compilazione trasparente e lo switch a runtime tra assemblatori differenti tramite il parametro `assembler`:

- **ACME Cross-Assembler (Predefinito)**:
  ```json
  {
    "name": "assemble_6502",
    "arguments": {
      "assembly_code": "*=$c000\n lda #$01\n rts",
      "assembler": "acme"
    }
  }
  ```

- **KickAssembler (Macro e Scripting Avanzato)**:
  ```json
  {
    "name": "assemble_6502",
    "arguments": {
      "assembly_code": "*=$c000\n lda #$02\n rts",
      "assembler": "kickass"
    }
  }
  ```

Il compilatore analizza in tempo reale lo standard output per rilevare fallimenti, restituendo all'agente un report dettagliato con file, linea, colonna e tipo di errore per consentire l'autocorrezione automatica del codice (Self-Healing).

---

## 🔌 Come avviare il Server MCP Standard (Stdio)

Il server MCP unificato in `mcp/mcp_server.py` consente l'integrazione immediata con tutti i client compatibili con il protocollo **Model Context Protocol** (come **Claude Desktop**, **Cursor** o **Windsurf**) esponendo oltre 40 tool dei nostri 10 agenti specializzati in un singolo processo standard.

Per eseguire il server standard MCP tramite stdio:

```bash
PYTHONPATH=. python mcp/mcp_server.py
```

### Esempio di Configurazione con Claude Desktop

Per configurare il server con Claude Desktop, aggiungi il seguente blocco di configurazione nel tuo file `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "c64-hermes-platform": {
      "command": "python",
      "args": ["-m", "mcp.mcp_server"],
      "env": {
        "PYTHONPATH": "/percorso/della/tua/repository"
      }
    }
  }
}
```

---

## 🚀 Prossimi Passi

Fai riferimento al file [ROADMAP.md](ROADMAP.md) per scoprire nel dettaglio il piano di implementazione suddiviso in fasi temporali, dalla chat specializzata con RAG fino all'automazione completa multi-agente con loop di feedback visivo.
