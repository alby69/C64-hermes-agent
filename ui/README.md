# User Interface (UI) Directory

Questa directory contiene l'interfaccia utente finale per interagire con l'ecosistema C64 Hermes.

### Componenti previsti:

- **cli/**: Un'interfaccia a riga di comando per sviluppatori per lanciare flussi di lavoro, richiedere listati, avviare compilazioni e monitorare il processo di feedback chiuso direttamente dal terminale.
- **web_dashboard/**: Un'applicazione web interattiva che mostra:
  - La chat attiva con Hermes.
  - La console dei log di compilazione ed esecuzione in tempo reale.
  - Un canvas interattivo che mostra lo schermo in tempo reale di VICE (grazie alle catture screenshot) e lo stato dei registri principali della CPU MOS 6502.
  - La struttura dei file del progetto generato.
