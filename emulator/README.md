# Emulator Layer Directory

Questa directory contiene gli script di controllo di basso livello, i file di configurazione degli emulatori e le utility necessarie per automatizzare l'esecuzione del software Commodore 64.

### Componenti:

- **vice/**: Script e configurazioni per l'emulatore VICE (`x64sc`). Impostazioni per il rendering video accelerato, tastiere virtuali e mappatura di porte joystick.
- **x64sc/**: File di snapshot, file temporanei di RAM e salvataggi intermedi dell'esecutivo.
- **c64debugger/**: Integrazione o configurazione per l'uso di debugger interattivi utili all'agente per ispezionare registri interni ed eseguire istruzioni passo-passo.
- **scripts/**: Script Bash o Python per automatizzare l'esecuzione, iniettare file `.PRG`, convertire file di log o simulare input utente ad alta velocità.
