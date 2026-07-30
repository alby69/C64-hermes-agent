# Memory Layer Directory

In questa directory risiede l'infrastruttura di persistenza delle informazioni di Hermes, strutturata su due livelli distinti.

### Struttura della Memoria:

- **Short Term Memory (Memoria a breve termine)**: Gestita tramite un database leggero SQLite. Registra i messaggi della conversazione corrente, lo stato del progetto in corso, gli obiettivi correnti (`current_goal`) e i log intermedi di esecuzione.
- **Long Term Memory (Memoria a lungo termine)**: Gestita tramite Qdrant o un archivio semantico dedicato. Memorizza le soluzioni di successo, i bugfix trovati durante i cicli di debug visivo, frammenti di codice ottimali e configurazioni hardware verificate.

Quando l'utente chiede di generare un nuovo programma, Hermes interroga prima la memoria a lungo termine per vedere se ha già affrontato ed ottimizzato una problematica simile in passato.
