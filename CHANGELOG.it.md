# OSCam Patch-Manager 2.3.7

## OSCam r12033 – Integrazione dei sorgenti e caricamento su GitHub

- Il merge automatico a tre vie conserva le modifiche upstream e le personalizzazioni EMU. Riferimenti verificati supportano il caso testato di cronologie Git indipendenti; i conflitti interrompono l'integrazione in sicurezza.
- L'applicazione della patch e il caricamento verificano l'albero dei sorgenti e il commit di base esatti. Il caricamento conserva la cronologia OSCam, README, banner e workflow GitHub; con alberi identici evita caricamenti inutili o ripristina l'ascendenza mancante.
- Corretti i fine riga Git, l'handshake TLS e la gestione delle richieste WebIF con tempi di attesa limitati; limite richieste EMU: 204800 byte.
- Verificati GUI Windows, compilazioni standard e CacheEX-AIO, cinque test di sicurezza del caricamento e caricamento in produzione con verifica indipendente. Revisione `2.26.12-12033-802`; dimensione della patch ridotta da circa 456 KB a 364,76 KB.

## Finestra di aggiornamento

- La finestra scorrevole carica da GitHub le note di rilascio nella lingua del programma. Se manca la traduzione, mostra le note in inglese. L'aggiornamento resta disponibile anche senza note.

## Creazione, importazione e applicazione delle patch

- Le patch dei sorgenti OSCam gestiscono i blocchi Gitlink con modalità 160000 indipendentemente dal percorso. Il sottomodulo `wiki` e gli altri sottomoduli mantengono le proprie revisioni.
- Le modifiche al codice, ai permessi dei file e ai file binari vengono conservate. Le patch con soli Gitlink e i cambiamenti di tipo rilevati vengono rifiutati.
- Se il passaggio al repository aggiornato dalla patch fallisce, il rollback ripristina la copia di lavoro precedente.

## SpeedyNitro 0.1.3

- Il pulsante di Windows supporta gli aggiornamenti firmati dalle versioni 0.1.1 e 0.1.2, mostra avanzamento ed errori e apre il browser dopo il controllo HTTP.
- La verifica della destinazione vincola firma, commit, archivio, manifesto e processo di avvio. L'aggiornamento salva programma e dati e supporta il ripristino e il rollback.
- La versione firmata 0.1.3 corregge i percorsi delle risorse della dashboard, la navigazione e il cambio di lingua. Le toolchain ARM Vu+ verificate con SHA256 ricevono automaticamente le dipendenze OpenSSL e libatomic.

## Compatibilità degli aggiornamenti

- Lo ZIP mantiene la directory radice `oscam_patch_manager_new-master/`. Il controllo su GitHub legge la versione `2.3.7` dal file di versione.
- L'aggiornamento protegge le directory e le impostazioni Speedy esistenti. Il pulsante carica il PYZ verificato tramite SHA256 da `oscam_build_station/release_bootstrap/`.
