# OSCam Patch-Manager 2.4.6 (2026-12-06)

- Corretta la mancata corrispondenza dell’albero di destinazione durante l’applicazione delle patch su Windows. L’indice Git acquisisce direttamente dalla patch i permessi dei file, anche per i nuovi file. La verifica esatta dell’albero di destinazione resta attiva.
- Le patch Standard ed EMU sono state create e applicate con successo su Windows e Linux. In ogni caso l’albero Git ottenuto coincideva con quello atteso.

---

# OSCam Patch-Manager 2.4.5 (2026-12-06)

- Corretto il ripiego sulla configurazione JSON durante la creazione della patch. Un’importazione locale di `json` poteva interrompere l’operazione prima della scrittura di `oscam-emu.patch`.
- Corretto il messaggio finale dell’interfaccia. Dopo un errore, l’interfaccia non segnala più un successo, non porta l’avanzamento al 100% e non tenta di aprire la patch mancante.

---

# OSCam Patch-Manager 2.4.4 (2026-12-06)

- Sei nuove impostazioni globali in **Config → Global → Logging** nel WebIF di r12034. OSCam le salva nella sezione `[global]` di `oscam.conf`.
- **Registrazione ECM/CW.** `Ecmcw log dir`, `Record ecm start byte` e `Record ecm end byte` impostano la cartella di destinazione e l’intervallo di byte ECM per le registrazioni testuali.
- **Lettore ECMBIN.** `Bin folder`, `Ecmbin start byte` e `Ecmbin end byte` impostano la cartella dei file binari e l’intervallo di byte. Ricaricare i lettori per applicare le modifiche.
- La registrazione EMM continua a usare l’impostazione `emmlogdir` esistente e lo stesso percorso di destinazione.
- L’integrazione automatica della patch CCcam-WebIF ha superato le prove di creazione e rigenerazione in Qt senza duplicare le modifiche. Le varianti Standard, EMU e AIO hanno superato le prove dal vivo via HTTP e la variante SSL ha superato la prova via HTTPS.
- Il menu File mostra CCcam.cfg quando il supporto per l’importazione è compilato. Per aprire e salvare il file nella cartella di configurazione di OSCam servono le credenziali WebIF. La modalità di sola lettura impedisce il salvataggio.

---

# OSCam Patch-Manager 2.4.3 (2026-12-06)

- Modifiche a schermata di avvio (`dialogs_splash.py`).
- Modifiche a creazione e applicazione delle patch (`oscam-emu.patch`, `oscam_patch_addons/README.md`, `oscam_patch_addons/preimages.pack`, `oscam_source_integration.py`).
- Aggiunti file per creazione e applicazione delle patch (`oscam_patch_addons/oscam-cccam-webif.patch`).

---

# OSCam Patch-Manager 2.4.2 (2026-12-06)

- Modifiche a documentazione (`README.md`).

---

# OSCam Patch-Manager 2.3.9 (2026-12-06)

- La schermata di avvio mostra la versione corrente da `APP_VERSION` in tutti e sei i temi. In Matrix la riga della versione mantiene posizione e colori. In Nebula il logo animato non la copre.

---

# OSCam Patch-Manager 2.3.8 (2026-12-06)

## OSCam r12034 ed EMU 803

- La generazione delle patch integra automaticamente il supporto TVCAS/Conax e l’importazione di CCcam.cfg nel sorgente OSCam selezionato con il merge a tre vie di Git. Riconosce le modifiche già presenti e conserva l’ultima patch verificata in caso di conflitto.
- EMU passa da 802 a 803 dopo l’applicazione corretta di entrambe le patch. Prima di sostituire il file generato, il programma verifica il risultato dell’applicazione rispetto all’albero Git atteso.
- L’importazione di CCcam.cfg si abilita nella configurazione globale. Dopo il ricaricamento dei reader, i limiti di riconnessione configurati si applicano ai reader C importati.

## Aggiornamenti firmati dell’applicazione

- Prima dell’installazione, il programma verifica la firma del manifesto SHA256, il checksum SHA256 dello ZIP e la firma dello ZIP con la chiave pubblica Ed25519 incorporata. Usa un delta compatibile o il pacchetto ZIP completo firmato.
- Gli elenchi di eliminazione firmati valgono per la versione di partenza indicata e rimuovono soltanto i file idonei il cui contenuto è rimasto invariato. In caso di errore di installazione, il ripristino recupera i file eliminati e sostituiti.

---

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
