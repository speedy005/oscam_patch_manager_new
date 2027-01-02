# OSCam Patch-Manager 3.4.5

- I pulsanti del menu principale hanno etichette su una riga, altezza e caratteri uniformi per ogni scala. La musica parte automaticamente solo se attivata. Le sessioni precedenti non sovrascrivono più la scelta alla chiusura. Grazie a Kurtaran per la segnalazione.
- La modalità pubblica di GitHub mostra separatamente la revisione OSCam e le patch pubblicate per EMU 802 e 803. Distingue i flussi non riusciti dalle approvazioni di sicurezza in sospeso.
- Su suggerimento di Kurtaran, il lettore salva brano, posizione, volume e stato. Se attivo, riprende dalla posizione salvata dopo un riavvio o un aggiornamento. Gli effetti sonori si possono disattivare senza interrompere la musica.
- Il download delle patch include la fonte esterna MOHAMED19OS/oscam-emu-patch con origine, revisione, EMU e SHA-256. Solo salvataggio manuale, senza applicazione automatica né approvazione da speedy005.

---

# OSCam Patch-Manager 3.4.4

- Il builder consente di scegliere le singole toolchain e riutilizzare i download verificati. I colori delle azioni non modificano l’altezza dei pulsanti. Se speedy OSCam Git è indietro, lo stato lampeggia in arancione con entrambe le revisioni. Quando le fonti coincidono, lampeggia in verde insieme alla domanda. Streamboard e GitHub sono distinti. Grazie a Kurtaran per il suggerimento.
- GitHub Control Center riunisce i controlli privati delle revisioni e gli avvii confermati dei workflow. La console mostra passaggi, collegamenti e log disponibili. Rimosso il pulsante separato per l’automazione delle patch.

---

# OSCam Patch-Manager 3.4.3

- Controllo di configurazione e reader OSCam con numeri di riga, diagnosi CAM in sola lettura e conferma per ricevitore e slot attivo in Multi-Box Sync. Auto-Diff mostra le modifiche Git prima di salvare una nuova patch. Grazie a Del Piero per le idee della versione 1.8.

---

# OSCam Patch-Manager 3.4.2

- I pulsanti del menu principale hanno la stessa altezza di «Crea patch». Testo, icone e spaziatura si adattano dal 50% al 200%. Il titolo della console è leggermente più in alto.

---

# OSCam Patch-Manager 3.4.1

- Annulla chiude la schermata iniziale, interrompe subito il suono e apre la finestra principale una sola volta, anche dopo un aggiornamento.
- I pulsanti delle patch e degli strumenti occupano tutta la riga. Spaziatura e altezza si adattano alla scala, alle icone e alle etichette.

---

# OSCam Patch-Manager 3.4.0

- La cartella del programma conserva CAM, script di avvio e configurazioni cifrate per ricevitore e slot verificato. Dopo la sostituzione viene ripristinato lo stato precedente del servizio. In caso di dubbi sul ripristino viene conservato il registro.
- S3, S4 e NCam usano oscam-emu.patch per EMU 802 e 803. La patch precedente resta in un file .bak con data.
- Il suono iniziale si interrompe sia in caso di annullamento sia alla fine normale.

---

# OSCam Patch-Manager 3.3.9

- Per aggiornare dalla 3.3.8 avvia separatamente il programma di aggiornamento verificato della 3.3.9. Il vecchio pulsante può causare errori con i backup del programma di installazione e sovrascrivere backup.zip.
- Con Delpiero: panoramica di ricevitori, multiboot e CAM, diagnostica anonima, cronologia backup, spazio e designer CSS WebIF locale.
- Disattivando la musica, la riproduzione si interrompe subito. Il lettore e la finestra principale mostrano la stessa selezione.
- Il backup di aggiornamento lascia intatti i backup del programma di installazione e conserva il precedente archivio ZIP.

---

# OSCam Patch-Manager 3.3.8

- Il riavvio conserva gli argomenti di avvio. Il cambio di profilo ripristina la scheda e la porta. Se il portachiavi è bloccato, le vecchie credenziali non vengono cercate. Il ripristino CAM controlla il servizio prima e dopo il backup.
- La posizione della finestra si adatta alle variazioni dei DPI. Il confronto CFG riconosce le intestazioni di altri file. La conferma del caricamento verifica la destinazione e il commit.
- Le revisioni di OSCam e della patch sono indicate separatamente per EMU 802 e 803. Se differiscono, è possibile confermare la base verificata della patch pubblicata.

---

# OSCam Patch-Manager 3.3.7

- Annulla nella schermata di avvio interrompe l’avvio senza aprire la finestra principale.
- La distribuzione CAM include confronto dei file, backup e ripristino. Git Sync mostra la revisione verificata del mirror e lo stato dei flussi EMU. Sono stati rivisti la riproduzione audio e i dialoghi di aggiornamento.
- Grazie a Delpiero per il prototipo di distribuzione delle CAM e le idee per i passaggi numerati, lo spazio di lavoro locale e l’editor integrato degli script di avvio.

# OSCam Patch-Manager 3.3.6

- Finestre di aggiornamento più compatte con dimensioni iniziali limitate e titolo evidenziato.
- Il compilatore ricorda le dimensioni della finestra. Prima di installare o compilare può creare la cartella di lavoro dopo conferma. Se il campo è vuoto propone OSCam-Builder nella cartella personale.
- La finestra CAM mostra le impronte SSH previste e ricevute nello stato scorrevole. In caso di conflitto la connessione resta bloccata.
- Nuovo controllo dell’uscita audio dopo l’avvio. La chiusura della finestra e il riavvio dopo l’aggiornamento attendono il suono finale.
- Grazie al suggerimento di Kurtaran, il pulsante del compilatore multiarchitettura è ora il primo negli strumenti di compilazione personalizzati.
- Il centro del ricevitore supporta profili multiboot separati con impostazioni WebIf e CAM, porte, servizi e percorsi propri. Per SSH e SFTP verifica sul ricevitore l’impronta SHA256 di ogni immagine e porta. Salva, carica o elimina gli accessi nel portachiavi di sistema. FTP non è cifrato.
- Seleziona manualmente l’immagine attiva. Le chiavi host delle immagini e gli accessi salvati richiedono un portachiavi di sistema sbloccato. Linux supporta Secret Service. Cambiando connessione si svuotano i campi delle password.
- Il profilo base consente di confrontare le impronte SSH e SFTP cambiate in una finestra senza accettazione automatica.
- Il pulsante di caricamento EMU 802/803 è nascosto. Le funzioni e le interfacce interne restano disponibili.
- La ricerca CAM riconosce systemd, init.d e i processi OSCam e NCam anche con percorsi dinamici. Restano disponibili cartelle personalizzate e selezione manuale. La scansione SFTP gestisce i timeout. Lo stato usa il percorso effettivo del programma.
- La finestra CAM è più compatta. Il test di ascolto su Windows da 3.3.5 a 3.3.6 ha confermato i clic e gli effetti sonori dopo il riavvio automatico e il suono di chiusura.
- Per i servizi nativi riconosciuti, il controllo CAM verifica processi e file PID, avvisa in caso di killall e verifica il riavvio. Possono essere coinvolti processi omonimi. Se il proprietario della cartella è diverso, si può autorizzare una volta o per profilo e servizio con possibilità di revoca. Il proprietario potrebbe sostituire il programma dopo la verifica.
- La gestione CAM mostra i programmi rilevati e lo stato dei processi. I percorsi di script, eseguibili e configurazioni si possono scegliere via SFTP e salvare per immagine. In caso di ambiguità è richiesta una scelta. Gli script non sicuri restano esclusi dal controllo.
- Alla chiusura e al riavvio dopo un aggiornamento il lettore salva la posizione e rilascia il file musicale e l’uscita audio. Il volume viene mantenuto.
- Su suggerimento di Kurtaran, il builder multiarchitettura segnala le patch CFG/EMU duplicate e le opzioni incompatibili per le librerie statiche. Non effettua modifiche automatiche. In Windows, la sola variazione dell’ora di accesso non impedisce più la pulizia delle vecchie copie di sicurezza delle patch.

---

# OSCam Patch-Manager 3.3.5

- Finestre di aggiornamento con versioni, avanzamento e registro di installazione più chiari.
- Centro di sistema e Centro del ricevitore con nuove icone, finestre adattabili e nomi in otto lingue.
- Le colonne del compilatore si adattano alla finestra. Guida tramite pulsante o F1.
- I clic e gli altri effetti ricontrollano l’uscita audio all’avvio e al cambio di dispositivo per gestire brevi ritardi dopo gli aggiornamenti.
- La schermata iniziale usa chord.wav come alternativa per la selezione automatica di Impact.

---

# OSCam Patch-Manager 3.3.4

- Grazie a Kurtaran per la segnalazione sulle dimensioni delle finestre. La conferma degli aggiornamenti e il registro di installazione si adattano allo schermo all’apertura e al cambio di monitor. Restano ridimensionabili.
- In Strumenti di sistema → Custom Build Tools è disponibile il nuovo builder multiarchitettura sviluppato in modo indipendente. Grazie a Delpiero per l’ispirazione, ora ricordata nei crediti.
- Il builder memorizza le cartelle di lavoro, dei sorgenti e delle toolchain, verifica i compilatori e rileva le versioni di OSCam ed EMU nei sorgenti selezionati. Il collegamento al repository EMU resta disponibile. Le patch non vengono applicate automaticamente.
- Compilazione statica e dinamica per ARM, Mipsel e SH4, singola o in un ciclo di sei varianti. GigaBlue ha un profilo dinamico separato. Su Linux e Windows con WSL sono disponibili registro in tempo reale, avanzamento, annullamento, verifica dei binari ed esportazione ZIP.
- Gli SDK vengono scaricati separatamente dopo la conferma e verificati con SHA-256. Il builder segnala le versioni obsolete di OpenSSL. Usare solo sorgenti e strumenti affidabili.
- L’interfaccia supporta otto lingue e 85 temi. Pulsanti, suggerimenti e messaggi del builder sono tradotti. Gli strumenti esterni mantengono i messaggi originali.
- SSH e SFTP si interrompono prima dell’accesso se la chiave host confermata per la sessione è in conflitto con quella salvata.

---

# OSCam Patch-Manager 3.3.3

Strumenti di compilazione con cartella di lavoro, copia e avvio confermato degli script con registro in tempo reale. Tre schede CAM, editor più grande e diagnostica. Verifica le impronte SSH prima di autorizzarle per la sessione. Messaggi di installazione nella finestra di aggiornamento. Corretta la sovrapposizione dei pulsanti delle patch al cambio di tema o lingua.

---

# OSCam Patch-Manager 3.3.2

Strumenti di sistema ridimensionabili ed editor più grande. Gestione CAM a tema e test di accesso FTP, FTPS, SFTP e SSH. Backup non ricorsivi con data e ora in Auto-Backup nella cartella del programma, apribile direttamente. Corretta la visualizzazione HTML nella console. Test SSH separato con verifica della chiave host. Rilevamento di unità systemd e script init.d, salvataggio del servizio o percorso personalizzato nel profilo e verifica dello stato del processo. Selezione dei file esistenti. Alla chiusura si può salvare, scartare o annullare. Backup automatico e verifica senza riavviare la CAM. Strumenti di sistema → Apri cartella patch Emu (portable/output/). Aggiornati i messaggi sulle autorizzazioni per i componenti aggiuntivi e il caricamento delle cartelle.

---

# OSCam Patch-Manager 3.3.1

Profili ricevitore, editor FTP/FTPS/SFTP con backup cifrato e ripristino. Controllo SSH di una CAM tramite systemd o init.d. Strumenti di sistema con Style Mix, Auto Backup e System Cleaner con quarantena.

---

# OSCam Patch-Manager 3.3.0

File EMU separati, controllo della destinazione e backup prima della sostituzione. oscam-emu-802.patch / oscam-emu-803.patch

EMU 803 · https://github.com/speedy005/oscam-emu-803.git

La versione 3.3.0 include le funzioni della versione di sviluppo 3.2.10. Corretti i testi in turco del pulsante di aggiornamento e del ridimensionamento dell’interfaccia. Aggiornamento dalla versione 3.2.9.

---

# OSCam Patch-Manager 3.2.10

Rinnova patch offre i quattro metodi locali per EMU 802 e 803. La modalità classica 803 seleziona il repository corretto anche con la sorgente 802 predefinita. Le revisioni fissate e i rami personalizzati non vengono trasferiti. Il controllo della versione resta attivo.

---

# OSCam Patch-Manager 3.2.9

Creazione classica e confronto GitHub per EMU 802 e 803 con verifica della versione. Finestra più ampia con barra, percentuale e registro in tempo reale. Riavvio facoltativo dopo l’installazione riuscita.

I nuovi comandi, i messaggi di avanzamento, gli errori di versione e il registro di installazione sono disponibili in tutte e otto le lingue.

La barra di aggiornamento usa un colore a contrasto del tema. Gli errori di aggiornamento all’avvio mostrano la causa una sola volta.

---

# OSCam Patch-Manager 3.2.8

La copia del registro e quella dello stato in tempo reale sono separate. I conteggi restano invariati dopo un controllo o un cambio di scheda. Non è possibile copiare o tagliare il testo originale. La finestra ricorda dimensioni e posizione. Su Windows i backup dei profili si trovano in Receiver-Sicherungen su D:.

---

# OSCam Patch-Manager 3.2.7

Strumenti ricevitore precede Scegli patch. I contatori OSCam si possono copiare senza nomi, indirizzi o canali. HTTPS supporta Digest e Basic su richiesta del server. Messaggi distinti per TLS, HTTP 401 e HTTP 403. Il salvataggio del profilo mantiene le credenziali in memoria. L’accesso HTTP locale e il controllo ogni 30 secondi richiedono conferma esplicita per il ricevitore scelto. Preferisci HTTPS.

Il controllo in tempo reale elabora lo stato XML di OSCam e scarta il registro CDATA finale. La diagnosi mostra percorso API, codice HTTP, tipo di contenuto e fase di analisi. XML-OK conferma la lettura dello stato. Si copiano solo conteggi anonimi. HTTP resta in chiaro anche con Digest. Usalo solo su una rete locale fidata.

# OSCam Patch-Manager 3.2.6

Un grazie speciale a Delpiero per le sue idee e le nuove funzionalità che ha introdotto con la sua mod!

- Gestisci i profili dei ricevitori, apri WebIf nel browser e controlla in tempo reale il numero di client e lettori. Puoi salvare le credenziali nel portachiavi di sistema.
- L’anteprima del registro mostra solo i tipi di evento e i conteggi. Prima delle modifiche viene salvata una copia dei profili. Lo strumento di pulizia mette in quarantena i vecchi file temporanei.
- Genera un file oscam.conf locale e apri direttamente la cartella di compilazione.
- Visualizza il giorno della settimana e prova Style Mix, i quattro temi di Delpiero e Speedy005 Neon Green. Puoi vedere in anteprima e salvare un banner personalizzato o ripristinare l’originale.


---

# OSCam Patch-Manager 3.2.5

- Dopo la verifica viene conservato solo l’ultimo backup automatico della patch. Prima di eliminare i vecchi backup automatici, il programma verifica SHA-256 e rilegge la nuova patch. InfoScreen mostra percorsi, pulizia e controlli dello ZIP.

# OSCam Patch-Manager 3.2.4

- Il programma di installazione verifica il commit e l’albero dei sorgenti della versione. Lo ZIP firmato include i sorgenti verificati. Le dipendenze Python vengono sempre controllate tramite hash predefiniti.
- Corretti i permessi della cartella di stato privata su Linux. Prima della firma viene provata una nuova installazione su Linux e Windows.

# OSCam Patch-Manager 3.2.3

- La schermata informativa centra saluto, copyright, intestazione, statistiche e avanzamento indipendentemente dalla riga precedente. Le informazioni di sistema mantengono la formattazione originale e i normali messaggi di registro restano allineati a sinistra.

# OSCam Patch-Manager 3.2.2

- La finestra di aggiornamento è ridimensionabile e si apre al centro con 800 × 600 pixel logici se lo spazio lo consente. Lo scorrimento indipendente delle novità mantiene visibili i pulsanti.
- Più spazio per testi e pulsanti nella cronologia dei log di compilazione, in Patch Doctor, nel lettore musicale e nelle impostazioni di avvio.

# OSCam Patch-Manager 3.2.1

- La console mostra avanzamento, avvisi ed esiti delle finestre di dialogo. Le verifiche conservano la cronologia. Scorri verso l’alto per leggere i messaggi precedenti e torna in fondo per seguire quelli nuovi. Le credenziali riconosciute vengono oscurate. Il testo segue la scala dell’interfaccia.
- La finestra principale si apre ingrandita. Ripristinala per ridimensionarla. F11 attiva e disattiva lo schermo intero.

# OSCam Patch-Manager 3.2.0

- La finestra principale, il confronto delle patch, il lettore musicale e le finestre di dialogo sono ridimensionabili. Le barre di scorrimento facilitano l’accesso ai comandi con DPI elevati. Le prime tre finestre ricordano dimensioni e posizione. F11 attiva o disattiva lo schermo intero nella finestra principale.

---

# OSCam Patch-Manager 3.1.9

- La riga del copyright resta centrata anche dopo un messaggio [MUSIC].
- Il cambio di scala non interrompe più i tre lampeggi sincronizzati. La revisione lampeggia anche se il banner è nascosto. Se la revisione è confermata come aggiornata, il numero resta rosso e lo stato verde in grassetto.

---

# OSCam Patch-Manager 3.1.8

- Il testo semplice, HTML e formattato della console segue la stessa scala dell’interfaccia. Colori, grassetto e simboli restano invariati.
- Il banner «Cosa compiliamo oggi?» scorre con la barra di avanzamento e si può nascondere nelle impostazioni di scala. La revisione continua a lampeggiare anche con il banner nascosto.

---

# OSCam Patch-Manager 3.1.7

- Per EMU 802/803 è possibile scegliere un repository salvato e vedere il ramo di destinazione. I permessi GitHub e la protezione del ramo si verificano su richiesta. Il caricamento resta bloccato.
- Entrambi i metodi di creazione delle patch evitano suoni duplicati e rispettano la modalità silenziosa. Annullamento e confronto senza differenze hanno segnali distinti. I file WAV originali restano invariati.
- La scala dal 50 al 200% si applica al testo formattato già presente e nuovo nella console, alle revisioni e alle finestre adattive. Sugli schermi piccoli i pulsanti sono più leggibili, con altezze e spaziature uniformi.

---

# OSCam Patch-Manager 3.1.6

- La scala va dal 50 al 200%. La regolazione automatica considera lo spazio disponibile, i DPI logici e le righe a capo. Le finestre di dialogo e i pulsanti si adattano alle traduzioni sugli schermi piccoli. La scala salvata viene mantenuta.
- Il monitor di sistema verifica speedy OSCam Emu New subito dopo speedy OSCam Emu.
- Gli effetti rispettano il volume e la modalità silenziosa. Patch e aggiornamenti segnalano il risultato senza suoni duplicati. La prova audio è disponibile in tutte e sei le lingue.
- Le operazioni sulle patch usano i file WAV originali anche senza interfaccia grafica. La modalità silenziosa blocca anche i suoni di riserva. Il controllo automatico non emette un secondo suono di avvio.

---

# OSCam Patch-Manager 3.1.5

- Un singolo controllo fallito non indica più che la rete è offline. Si distinguono timeout, Git non disponibile, accesso negato ed esiti non confermati.
- Se manca l’autore, appare «Non impostato» e le due modalità usano «unknown» nell’intestazione. I nomi salvati restano invariati.
- Il registro identifica il metodo. Entrambe le finestre mostrano le varianti. «Stato patch» mostra solo l’ultimo stato e non crea file.
- Il metodo classico confronta gli interi commit selezionati. Il confronto GitHub usa due rami master fissi ed esclude .github, .gitlab ed emu.

---

# OSCam Patch-Manager 3.1.4

- Dopo tre lampeggi sincronizzati, il numero di revisione verificato rimane rosso e il messaggio di stato verde. L’intera riga è in grassetto.
- I dettagli del file sono in grassetto e in colori distinti. La dimensione è indicata in KiB con due decimali.

---

# OSCam Patch-Manager 3.1.3

- Il controllo delle revisioni continua in background. Il registro mostra il primo risultato e poi solo le variazioni di stato o revisione.
- Dopo la creazione o il download di una patch e dopo la creazione dello ZIP, la console evidenzia a colori la revisione OSCam-Emu, la dimensione esatta in byte, il nome del file e il percorso completo.

---

# OSCam Patch-Manager 3.1.2

- I pulsanti della console occupano la larghezza disponibile con spazi uniformi. I pulsanti delle cartelle e dei repository sono allineati in quattro colonne uguali. La larghezza tiene conto delle traduzioni e della scala dell’interfaccia.
- La revisione OSCam verificata è verde nella console e nell’indicatore di stato. Lampeggia in rosso tre volte insieme a «Cosa compiliamo oggi?» e poi rimane verde. Un solo timer controlla le tre indicazioni.
- Percorsi portabili e destinazioni salvate per S3, S3-Speedy, NCam Bonecrew e S4. La pulizia rimuove solo la patch e lo ZIP. Git verifica le modifiche locali. Copia e archiviazione controllano i commit selezionati.

---

# OSCam Patch-Manager 3.1.1

- Dopo un aggiornamento l’interfaccia attende la chiusura del processo precedente. Schermo intero, scala salvata, caratteri e dimensioni dei pulsanti seguono la stessa sequenza dell’avvio manuale.
- Le cartelle di lavoro, i file generati e le copie delle patch si trovano per impostazione predefinita in `portable/workspaces`, `portable/output` e `portable/backups` nella cartella del programma. I percorsi relativi partono da questa cartella. I dati e le credenziali esistenti restano al loro posto.
- La revisione e «Cosa compiliamo oggi?» lampeggiano tre volte con un solo timer. Dopo ogni lampo rosso solo la revisione confermata torna verde. Senza confronto la revisione online resta arancione.

---

# OSCam Patch-Manager 3.1.0

- Quando i commit verificati di Streamboard e speedy OSCam Git coincidono, la revisione corrente di OSCam appare in verde. Lo stato locale è indicato separatamente.
- Se Streamboard non è raggiungibile, viene mostrata la revisione online verificata di speedy OSCam Git con un avviso che il confronto non è disponibile. L’avviso di mancata sincronizzazione compare solo per due commit verificati diversi.
- La revisione e la domanda «Cosa compiliamo oggi?» lampeggiano insieme tre volte in tutte e sei le lingue.
- Entrambi i metodi salvano `oscam-emu.patch` nella cartella dei dati dell’applicazione. Prima di sostituire un file diverso, viene creata e verificata una copia di sicurezza nella stessa cartella. Intestazione, dati di revisione e controlli restano invariati.
- I pulsanti e le descrizioni delle finestre «Crea patch» e «Rinnova patch» sono più chiari in tutte e sei le lingue. I pulsanti si adattano alla dimensione dei caratteri e alla lunghezza del testo.

---

# OSCam Patch-Manager 3.0.9

- La durata minima predefinita della schermata iniziale è scesa da 22 a 2 secondi. Tutti i controlli necessari all’avvio vengono comunque completati.
- SpeedyNitro è stato rimosso completamente.
- Speedy OSCam Build Tool è stato rimosso.
- La pulizia elimina i vecchi file del programma solo se le impronte SHA-256 corrispondono a quelle originali. I file personali, i file modificati e i collegamenti simbolici rimangono intatti.
- Tutti i 201 test automatici sono stati superati.

---

# OSCam Patch-Manager 3.0.8

- La finestra di conferma della chiusura non avvia più la barra animata delle attività. L’animazione finale inizia solo dopo la conferma e la conclusione delle attività in background.
- Cursore di scala più grande e leggibile, percentuale durante il trascinamento e anteprima al rilascio.

---

# OSCam Patch-Manager 3.0.7

- Maggiore spazio verticale tra il titolo della sezione di creazione delle patch e la prima riga di pulsanti. La disposizione dei pulsanti rimane invariata.

---

# OSCam Patch-Manager 3.0.6

- I messaggi audio Qt revision e click sono centrati sotto il completamento del controllo di sistema, con colori distinti e caratteri da 14 pt. I messaggi di errore audio restano nel registro normale.
- Dopo la conferma di uscita e la fine delle attività in background, la barra arcobaleno si riempie da sinistra a destra, anche con audio disattivato.

---

# OSCam Patch-Manager 3.0.5

- La barra della console si adatta alla larghezza della finestra. Centro di controllo, confronto patch, obiettivi e guida rimangono uniti; tutti e nove i pulsanti sono sulla stessa riga quando c’è spazio.

---

# OSCam Patch-Manager 3.0.4

- Corretta l’eccezione Qt all’apertura della cartella del programma e in altre indicazioni di attività (importazione QPainter).

---

# OSCam Patch-Manager 3.0.3

- La riga del copyright e il messaggio finale del controllo di sistema sono centrati. I quattro messaggi audio Qt per info, login, start e success vengono nascosti; i suoni e le diagnostiche degli errori restano attivi.

---

# OSCam Patch-Manager 3.0.2

- Aiuto è sulla stessa riga subito dopo gli obiettivi. I dieci moduli del centro di controllo offrono testo più grande, A−/A+, ripristino a 16 pt, dimensione del testo salvata per modulo e contenuti scorrevoli.

---

# OSCam Patch-Manager 3.0.1

- Il centro di controllo OSCam offre testo più grande e regolabile (16 pt, A−/A+, 12–24 pt), schede adattabili e salvataggio di dimensioni, stato massimizzato e dimensione del testo. Gli obiettivi sono accanto al confronto patch; l’assistente AI non è più accessibile dall’interfaccia.
- I controlli del sistema e della revisione partono subito dopo l'inizializzazione. I cinque controlli di raggiungibilità esistenti vengono eseguiti in parallelo e l'anteprima provvisoria del mirror è consentita dopo un secondo anziché cinque. Il lampeggio sincronizzato richiede ancora la verifica della revisione e il completamento del controllo del sistema.

---

# OSCam Patch-Manager 3.0.0

- Testo della guida più grande, controlli per la dimensione del testo e salvataggio delle dimensioni della finestra, della massimizzazione e del carattere.

---

# OSCam Patch-Manager 2.9.9

- Nuovo centro assistenza offline con 12 argomenti in sei lingue, ricerca nel testo e selezione automatica della lingua.

---

# OSCam Patch-Manager 2.9.8

- Gestione unificata dei suoni dell’interfaccia, riproduzione alternativa su Windows e Linux e test dei suoni.

---

# OSCam Patch-Manager 2.9.7

- La barra di avanzamento condivisa è visibile quando si avvia un’azione. Rimossi i valori automatici del 15% e del 100%; i dati reali di avanzamento hanno la precedenza.

---

# OSCam Patch-Manager 2.9.6

- Controllo anticipato e stato provvisorio del mirror GitHub in parallelo. La verifica completa resta necessaria.

---

# OSCam Patch-Manager 2.9.5

- Rimosso il pulsante Speedy OSCam Build Tool; le protezioni e le altre funzioni restano invariate.

- Il pulsante di rinnovo apre un dialogo di stato, senza rinnovare patch.

---

# OSCam Patch-Manager 2.9.4

- La panoramica segnala i conflitti tra cartelle e consente di aprire separatamente quelle esistenti, senza modificare la configurazione.

---

# OSCam Patch-Manager 2.9.3

- L'avviso separato sulla base locale viene ora visualizzato in grassetto arancione a 26 px.

---

# OSCam Patch-Manager 2.9.2

- Accesso diretto alla cartella programma e confronto indipendente del commit locale con l'ultimo HEAD online verificato.

---

# OSCam Patch-Manager 2.9.1

- Indicatore di revisione verde e compatto, con distinzione della verifica online. Tre lampeggi sincronizzati, ripristino dei colori della console e pulsanti del dialogo in verticale.
- Nuova vista dei percorsi in sola lettura: cartella del programma e percorsi dati effettivi separati.

---

# OSCam Patch-Manager 2.9.0

- Nuova diagnostica Git locale: stato della cartella e HEAD separati dall’ultimo controllo online. Messaggio chiaro se manca il repository. Nessun checkout o modifica dei metodi.

---

# OSCam Patch-Manager 2.8.9

- Ripristinata l’animazione di avvio anche con base online verificata e checkout locale assente. Revisione online in blu e stato locale visibile; controlli invariati.

---

# OSCam Patch-Manager 2.8.8

- Il dialogo di scelta del metodo mostra separatamente l’ultima base online verificata e HEAD locale; consente un nuovo controllo. Nessuna selezione o modifica automatica della base.

---

# OSCam Patch-Manager 2.8.7

- Informazione neutra se la base online è verificata ma manca il checkout locale. Controlli Git invariati.

---

# OSCam Patch-Manager 2.8.6

- Il pulsante EMU 802/803 apre una vista in sola lettura con HEAD locale, albero e riferimenti di archivio noti. Nessun caricamento.

---

# OSCam Patch-Manager 2.8.5

- Il confronto locale compatibile con GitHub salva ora oscam-emu.patch nella cartella dati utente condivisa con gli strumenti esistenti. Il backup rimane attivo.

---

# OSCam Patch-Manager 2.8.4

- Il confronto locale compatibile con GitHub salva oscam-emu.patch, con backup del file esistente se diverso. Il metodo precedente rimane invariato.

---

# OSCam Patch-Manager 2.8.3

- Scelta tra la creazione esistente e un confronto locale compatibile con GitHub. Intestazione esistente con commit e albero verificati, senza upload o avvio di workflow.

---

# OSCam Patch-Manager 2.8.2

- Stato upstream nel dialogo, contatori di commit separati, direzione di confronto corretta e pulsanti più brevi. Nessuna sincronizzazione automatica.

---

# OSCam Patch-Manager 2.8.1

- Collegamenti al confronto e a Sync fork per il proprietario verificato, con conferma manuale su GitHub.

---

# OSCam Patch-Manager 2.8.0

- Preferenze Actions, token facoltativo in Gestione credenziali Windows, reinstallazione delle dipendenze bloccate e aggiornamento delta firmato.

---

# OSCam Patch-Manager 2.7.9

- Versione di manutenzione per verificare l'aggiornamento firmato da 2.7.8 a 2.7.9. Nessuna modifica funzionale o rotazione della chiave.

---

# OSCam Patch-Manager 2.7.8 (2026-12-25)

- **Rotazione della chiave:** la versione 2.7.8 usa una nuova chiave pubblica Ed25519. Da 2.7.7 e versioni precedenti è necessaria un’installazione manuale verificata una sola volta; la verifica delle firme resta attiva.
- **GitHub Actions: modalità pubblica predefinita.** Accesso ai file pubblicati tramite il downloader esistente e verifica dello stato dei workflow pubblici senza account GitHub o token. Le richieste pubbliche non possono avviare workflow.
- **Modalità sviluppatore facoltativa.** Gli sviluppatori autorizzati possono selezionare repository e branch, avviare esplicitamente workflow esistenti con un proprio token e monitorarli tramite l'ID confermato. Nessun token è incluso o salvato dal dialogo.
- Le funzioni locali di build, download e upload esistenti restano invariate. Superati 27 test offline; la versione 2.7.8 è preparata come candidato al rilascio da firmare.

---

# OSCam Patch-Manager 2.7.7 (2026-12-23)

- **Aggiornamento ufficiale 2.7.4 → 2.7.7.** L’aggiornamento diretto tramite lo strumento integrato conserva profili, impostazioni e credenziali. Per una nuova installazione usare il pacchetto completo firmato.
- **Crea patch** genera una patch Git Standard anche per i file binari. Il programma verifica l’applicazione, la corrispondenza esatta con l’albero di destinazione e la possibilità di annullare la patch.
- L’intestazione automatica riporta entrambi i commit. Restano disponibili i campi per autore ed e-mail. La patch mantiene il nome generato nella cartella del programma in esecuzione. Il registro mostra il percorso completo.
- **Rinnova patch**, **Speedy 802** e **Speedy 803** restano disattivati. È possibile creare solo patch Standard.

---

# OSCam Patch-Manager 2.7.6 (2026-12-23)

- Versione di prova per patch Git standard con intestazione automatica.

---

# OSCam Patch-Manager 2.7.4 (2026-12-21)

- Su Windows e Linux il caricamento su GitHub verifica la patch r12082 già completata senza riapplicare estensioni come oscam-cccam-emu.patch.
- I due rami vengono verificati separatamente prima del caricamento congiunto. Standard rimane priva delle estensioni Speedy. Speedy 802 esclude le modifiche aggiuntive TVCAS/Conax e Speedy 803 le conserva. Lo stile WebIF scelto viene mantenuto.

---

# OSCam Patch-Manager 2.7.3 (2026-12-21)

- Su Windows il programma e la copia di lavoro Git o il clone temporaneo possono trovarsi su unità diverse. Git deve ancora confermare la radice esatta del repository.
- Dopo la sincronizzazione, il checkout, il pull o la creazione della patch, lo stato confronta nuovamente il commit locale con la fonte verificata. Se la cronologia è diversa, rimane visibile un avviso.
- Il monitor di sistema esclude i dispositivi loop di Linux e le relative partizioni.
- Quando scade il tempo di attesa per un blocco di file su Windows, il programma chiude il descrittore in attesa e segnala il timeout. Il blocco esistente rimane attivo.
- Su Windows il backup del progetto calcola l’hash sui byte originali e preserva i fine riga CRLF e i dati binari nel confronto tra anteprima e archivio. Anche la migrazione conserva ogni byte degli archivi ZIP, delle patch e delle impostazioni esistenti.
- Editor, verifica, copie locali ed esportazione ZIP usano l’ultima patch generata nella cartella dati dell’utente anche dopo un cambio di versione EMU o di stile WebIF. L’editor evita di sovrascrivere patch più recenti.
- La scelta viene salvata. La variante standard include la correzione necessaria del modulo WebIF senza extra Speedy. Il CSS personalizzato è facoltativo per entrambe le varianti Speedy.

Standard · EMU 802 originale di oscam-mirror senza estensioni locali, con CSS originale.

Speedy EMU 802 · Estensioni comuni senza l’emulatore TVCAS/Conax aggiuntivo. Il lettore Conax originale resta invariato.

Speedy EMU 803 · Estensioni comuni ed emulatore TVCAS/Conax aggiuntivo.

Entrambe le varianti Speedy includono importazione di CCcam.cfg ed editor WebIF, registro ECM/CW, ECMBIN con icona, diagnostica dei file aggiornata e inizializzazione del mutex anche senza Stream Relay.

Il codice Nagra-Tiger è già nel lettore OSCam r12081. L’inclusione dipende dalla compilazione. Schede e dispositivi non sono stati testati.

Nei rami Speedy verificati per r12081 cambia solo EMU_VERSION. Influisce su versione visualizzata, registro e numero di serie del lettore. Non risultano correzioni o vantaggi di compatibilità aggiuntivi.

- Per r12082 le due sorgenti Git devono coincidere. Prima di trasferire la patch verificata, il programma controlla i file modificati dei lettori e dei test, la riga della versione e il commit genitore.

Sulla base OSCam r12082 corretta, GNU `patch --fuzz=0` ha applicato tutti i 1001 blocchi delle cinque combinazioni di patch senza spostamenti di riga né blocchi rifiutati. La patch archiviata della versione 2.7.2 per r12081 si è applicata esattamente su r12081. Su r12082, la simulazione con le impostazioni predefinite di GNU patch ha segnalato `fuzz 2` in `globals.h` perché la riga di contesto `CS_VERSION` era cambiata. Git e la verifica rigorosa hanno rifiutato la patch. Se la base è diversa, rigenera la patch per il commit corrispondente.

---

# OSCam Patch-Manager 2.7.2 (2026-12-21)

- La scelta della revisione OSCam segue master. I commit salvati o incollati estranei alla sua cronologia vengono rifiutati prima del checkout.
- AutoFix supporta il master verificato di oscam-mirror per r12081. Per i rami Speedy emu-802 ed emu-803 aggiornati vengono verificati il commit esatto, la base OSCam e l’albero Git.

---

# OSCam Patch-Manager 2.7.1 (2026-12-21)

- AutoFix risolve i conflitti in quattro file per OSCam r12081 con Speedy `master` (EMU 802 e 803). Se la sorgente non corrisponde o il conflitto è sconosciuto, la generazione si interrompe.
- La ricarica dei lettori mantiene la gestione degli errori di OSCam. ECMBIN si ricarica solo dopo la sostituzione riuscita della lista. WebIF salva la configurazione prima del riavvio dei lettori e codifica i caratteri speciali del testo visualizzato.
- Gli script di avvio per Windows usano CRLF, verificano Python 3.10–3.15 e inoltrano gli argomenti da qualsiasi cartella di lavoro. Il programma di installazione accetta percorsi tra virgolette.

---

# OSCam Patch-Manager 2.7.0 (2026-12-18)

- Nelle finestre di selezione di file e cartelle, Qt usa il PNG esistente per l’icona del computer se disponibile nel tema hicolor. Questo evita gli avvisi sul buffer SVG in WSLg.
- Il programma di installazione per Windows usa percorsi temporanei brevi per Python e pip e verifica prima dell’installazione che il percorso consenta anche il ripristino.
- Il programma di avvio e il programma di installazione controllano le librerie grafiche, tra cui QtMultimedia e, su Linux, PulseAudio. Prima della sostituzione vengono verificati lo SHA256 dell’intero elenco dei pacchetti e il nuovo ambiente. La CLI supporta anche `doctor --strict --gui`.
- Il comando CLI `doctor --strict` verifica la presenza di Git 2.40 o successivo e prova entrambe le modalità di merge. La diagnostica distingue armv8l da ARM64.
- Con i sorgenti OSCam r12079 verificati di Speedy e Mirror, la creazione di EMU 802 e 803 evita la doppia integrazione di CCcam. Entrambi i modelli WebIF vengono mantenuti. I conflitti sconosciuti continuano a interrompere la procedura.
- La selezione manuale di EMU verifica insieme repository, ramo e commit. Le intestazioni delle patch sono indipendenti dalla lingua. Corretti il backup e il ripristino del progetto su Windows e migliorato il contrasto degli errori nella barra di avanzamento.
- La riga di comando (CLI) funziona senza ambiente grafico. Nel centro di controllo OSCam, Patch Doctor verifica le patch tramite commit, oggetti Git e hash SHA256 senza modificare i file sorgente.
- La finestra principale e il centro di controllo si adattano allo schermo. In WSLg, con temi hicolor compatibili, l’icona del computer usa la variante PNG per evitare gli avvisi sul buffer SVG.
- Su Ubuntu 22.04 il controllo iniziale riconosce libxkbfile1. Sono ancora necessari Git 2.40 o successivo e il superamento di entrambe le prove di merge.
- Aggiunti lock SHA256 delle dipendenze specifici per piattaforma e versione Python; l’installazione richiede hash e pacchetti binari.
- Il programma di installazione prepara un ambiente virtuale separato, lo verifica prima dell’attivazione, conserva quello precedente come backup e recupera le migrazioni interrotte tramite un journal persistente.
- Impostazioni utente, backup e launcher esistenti vengono conservati. Symlink non sicuri, lock non validi, spazio insufficiente o permessi non sicuri causano l’arresto.
- Se le impostazioni cambiano durante la lettura, l’anteprima segnala un conflitto e conserva le modifiche salvate.

---

# OSCam Patch-Manager 2.6.1 (2026-12-14)

- La preparazione del caricamento congiunto di EMU 802 e 803 mantiene le terminazioni di riga dei file Git anche su Windows. Il controllo continua a rilevare le differenze tra i file esportati e l’albero Git.
- Live Auto-Fix riconosce i conflitti noti di Speedy master e Mirror master per r12076 e r12077 indipendentemente dalla lingua dei messaggi di Git. Le impostazioni personalizzate di diff non interferiscono più con la creazione delle patch. Le 14 regole firmate e i controlli di provenienza restano invariati.
- Nello stato del sistema, i LED spenti o fissi e l’intervallo di lampeggio scelto vengono mantenuti dopo i riavvii e gli aggiornamenti. Se il salvataggio non riesce, il cursore torna all’ultimo valore salvato.
- Al termine dell’avvio, la revisione e il messaggio di benvenuto lampeggiano insieme esattamente tre volte. Ogni accensione è accompagnata da un breve segnale acustico. Il cambio di lingua non ripete i segnali.
- Il cambio di tema mantiene le impostazioni del suono di avvio, del volume e dei profili audio. Su Windows la musica di sottofondo riprende dalla posizione salvata nel brano corretto, anche con percorsi salvati da versioni precedenti.

---

# OSCam Patch-Manager 2.6.0 (2026-12-13)

- La creazione di patch per r12077 supporta speedy005/master, emu-802, emu-803 e oscam-mirror/master. EMU 802 e 803 mantengono le correzioni di CacheEx anche con CSS WebIF personalizzato.
- Il controllo Git distingue i ritardi di sincronizzazione dalle cronologie divergenti. Le combinazioni non verificate restano bloccate.
- La pulizia indica i file e le cartelle interessati, impedisce operazioni simultanee e comunica il risultato una sola volta. Se la rigenerazione fallisce, la patch precedente e la copia .alt restano intatte.

---

# OSCam Patch-Manager 2.5.9 (2026-12-13)

- Durante la creazione della patch e del repository Git locale, ogni messaggio di registro viene visualizzato una sola volta.
- La barra di avanzamento gestisce correttamente le percentuali durante le operazioni Git e i caricamenti.
- Il caricamento congiunto di EMU 802 e 803 riconosce le sorgenti verificate di Speedy e Mirror da r12073 a r12076, con o senza CSS per WebIF. Le estensioni CCcam già integrate non vengono applicate di nuovo.

---

# OSCam Patch-Manager 2.5.8 (2026-12-13)

- La creazione delle patch per EMU 802 e 803 supporta i sorgenti verificati di speedy005/master e oscam-mirror fino alla revisione r12076. Le modifiche del WebIF per HTTP keep-alive vengono mantenute. I conflitti sconosciuti interrompono la creazione.
- Il ramo EMU selezionato viene associato al repository corrispondente. Se la versione scelta è incompatibile, la patch esistente e la copia di sicurezza rimangono intatte.
- Il controllo del sistema e il pannello di monitoraggio riconoscono Windows 11 in modo più affidabile. Il registro principale nasconde la diagnostica interna del layout e dei clic e mostra tutti i messaggi di Git e del compilatore.

---

# OSCam Patch-Manager 2.5.7 (2026-12-13)

- Live Auto-Fix riconosce i sorgenti verificati di oscam-mirror/oscam-emu per r12076. Tre nuove regole risolvono i conflitti di WebIF, CCcam e registrazione ECM solo per le revisioni verificate. Le undici regole precedenti restano valide. I conflitti sconosciuti interrompono la creazione della patch.
- Il controllo automatico di Git rileva nuovi commit anche a parità di revisione OSCam e distingue gli errori DNS, di rete, di timeout e di recupero dei dati.
- È possibile creare e aggiornare le patch per EMU 802 e 803 su r12076 con o senza CSS per WebIF. Dopo la conferma, il programma verifica in background applicazione, albero di destinazione, annullamento e compilazione di prova.
- Il controllo di 68 file funzionali protegge la patch precedente e la copia di sicurezza in caso di conflitti, cambio di sorgente o verifiche non riuscite. Gli aggiornamenti conservano le patch personali e le impostazioni. All’avvio la preferenza dei LED viene letta senza riscriverla.
- Seasonal Effects & Holiday Edition offre otto temi con grafica originale e auguri tradotti. Il programma ricorda la selezione automatica per data, la scelta manuale o la disattivazione. Le animazioni si fermano durante la creazione della patch.
- I colori del registro si adattano ai temi chiari e scuri per migliorare il contrasto. I messaggi e gli errori conservano orari e righe vuote. Finestre di dialogo, suggerimenti e avanzamento sono disponibili in sei lingue. La diagnostica di Git e del compilatore resta invariata.

# OSCam Patch-Manager 2.5.6 (2026-12-12)

- Corretto un arresto all’avvio su Windows nelle installazioni autonome dal pacchetto completo. Il pulsante Build Tool usa il programma di avvio incluso se manca la Build Station locale opzionale.
- Tre bozze di regole coprono il conflitto riprodotto durante l’unione dell’importazione EMU dal mirror OSCam r12049 con r12073. Verificano commit, alberi sorgente, base di merge, stadi Git e risultati esatti.
- Il conflitto segnalato è stato riprodotto esattamente con il commit bcce1a42 del ramo master del mirror. L’albero completo del conflitto e tutti e tre gli stadi Git coincidono. Gli altri commit sorgente vengono rifiutati anche quando gli stadi coincidono.

# OSCam Patch-Manager 2.5.5 (2026-12-12)

- Live Auto-Fix supporta due schemi storici di conflitto WebIF verificati per EMU 802 e 803. I conflitti sconosciuti interrompono ancora la creazione della patch.
- Il registro dei conflitti indica l’URL della sorgente senza credenziali, il ramo, il commit selezionato e la base di merge Git.
- È possibile selezionare direttamente i due stati dei rami EMU 802 e 803 su r12073 verificati in modo indipendente. Il controllo della provenienza continua a rifiutare i commit non verificati.

# OSCam Patch-Manager 2.5.4 (2026-12-11)

- Patch Manager richiede Git 2.40 o successivo e verifica entrambe le modalità di merge necessarie. Seleziona automaticamente una versione compatibile. Se non è disponibile, il programma di avvio propone di installare o aggiornare Git dopo conferma.
- Su Ubuntu 22.04 il programma di avvio controlla le fonti APT configurate e spiega come procedere se offrono solo versioni precedenti di Git.

# OSCam Patch-Manager 2.5.3 (2026-12-08)

- Nelle impostazioni è possibile inserire, verificare, sostituire ed eliminare il token dedicato per OSCam Git Sync. I token verificati sono salvati esclusivamente nell’archivio credenziali del sistema operativo.
- L’applicazione delle patch separa il trasferimento degli oggetti Git dal checkout. I conflitti noti possono essere risolti tramite un archivio di regole firmato. OSCam Git Sync è riservato all’account sviluppatore verificato.
- OSCam r12073 è supportato mediante una risoluzione verificata per tre file in conflitto. L’inizializzazione della priorità nice introdotta a monte e la registrazione ECM sono preservate.
- La risoluzione verificata dei conflitti WebIF supporta anche OSCam r12065. Controlla gli stadi di conflitto Git, i permessi dei file e il blob risultante indipendentemente dal numero di revisione. La generazione della patch si interrompe in caso di conflitto sconosciuto.

---

# OSCam Patch-Manager 2.5.2 (2026-12-08)

- L’aggiornamento online esegue in background il download, la verifica delle firme, il backup, l’installazione e il ripristino. L’interfaccia rimane reattiva e mostra l’avanzamento del download. Il test online su Windows ha verificato il riavvio e l’interruzione controllata alla scadenza del tempo limite.

---

# OSCam Patch-Manager 2.5.1 (2026-12-08)

- Aggiunti file per creazione e applicazione delle patch (`oscam_patch_addons/oscam-r12064-webif-resolution.patch`).
- Modifiche a creazione e applicazione delle patch (`oscam_source_integration.py`, `patch_operations.py`).

---

# OSCam Patch-Manager 2.5.0 (2026-12-08)

- La generazione automatica delle patch supporta OSCam r12064 per EMU 802 e 803. La risoluzione verificata del conflitto WebIF conserva il salvataggio dei lettori, l’escaping e l’output API di upstream, oltre all’importazione CCcam, al logging ECM e a ECMBIN.
- Il clone completo di Streamboard ora dispone di un massimo di 120 secondi.

---

# OSCam Patch-Manager 2.4.9 (2026-12-08)

- L’opzione «Integra lo stile WebIF nella patch», disattivata per impostazione predefinita, include il CSS selezionato da GitHub o da un file locale durante la creazione o il rinnovo della patch EMU 802/803. L’impostazione viene salvata in config.json.
- Da WebIF Styles sono stati rimossi la sostituzione del CSS nei sorgenti e i selettori della cartella sorgente e della variante OSCam/EMU.
- WebIF Styles carica CSS da GitHub e da file locali. I profili dei ricevitori supportano FTP, FTPS e SFTP, password protette, backup cifrati e attivazione facoltativa tramite httpcss.
- È possibile creare, modificare, duplicare ed eliminare i profili dei ricevitori. L’interfaccia mostra il numero di profili e ripristina l’ultimo selezionato al successivo avvio.
- L’anteprima HTML/CSS massimizzabile mostra Stato, Lettori, Servizi, Configurazione e Registri con gli stili GitHub o CSS locali. Incorpora i banner, blocca le richieste esterne e funziona senza JavaScript.
- I programmi di avvio per Windows, Linux e WSL2 verificano Python, Git e le dipendenze. I pacchetti mancanti vengono installati dopo conferma. WebEngine usa la stessa versione di manutenzione di Qt.
- Gli aggiornamenti firmati sincronizzano il file di versione installato e mantengono eseguibili gli script di avvio. Il ripristino recupera il file di versione precedente.
- Il primo avvio su Windows usa percorsi più brevi per l’ambiente Python e i file temporanei dei pacchetti, così Qt WebEngine può essere installato senza modificare l’impostazione di Windows per i percorsi lunghi.
- Tutti i metodi di avvio verificano le dipendenze prima di aprire l’interfaccia, anche l’avvio diretto con Python e il riavvio dopo un aggiornamento. I moduli che non si caricano possono essere riparati dopo conferma.
- La selezione delle cartelle del ricevitore rileva le cartelle standard OSCam, iCAM ed EMU accessibili tramite FTP o SFTP. I percorsi personalizzati restano disponibili e il caricamento CSS richiede la conferma della destinazione.
- I profili del ricevitore indicano se la password è salvata. Lasciare il campo vuoto conserva la password salvata. La finestra WebIF Styles è ridimensionabile e ingrandibile.
- I profili dei ricevitori e le selezioni WebIF Styles vengono salvati in config.json. I profili esistenti vengono importati e le password restano nell’archivio di sistema. Gli errori FTP indicano la fase non riuscita e i server senza MLSD possono usare LIST.
- I percorsi delle cartelle del ricevitore sono accettati con o senza barra finale. FTP e SFTP usano percorsi normalizzati per configurazione, caricamenti e backup.
- Le prove FTP e SFTP su un ricevitore hanno confermato il caricamento CSS, i backup cifrati, httpcss e il ripristino byte per byte in cartelle di prova separate. OSCam non è stato riavviato.

---

# OSCam Patch-Manager 2.4.8 (2026-12-08)

- Icone uniformi e ad alto contrasto per i pulsanti della finestra principale e delle finestre di dialogo. Le icone seguono la scala dell’interfaccia e restano visibili nei temi chiari e scuri e al passaggio del puntatore.

---

# OSCam Patch-Manager 2.4.7 (2026-12-07)

- Un nuovo pulsante prima di Scala mostra la versione EMU attiva. La scelta salvata tra 802 e 803 vale per Crea patch e Rinnova patch. EMU 803 resta la versione predefinita. Entrambe le varianti includono le estensioni locali di OSCam.
- Copia patch in S3 salva la patch S3 esistente e copia l’ultima patch generata. Il cambio di versione con riavvio, le operazioni sulle patch e gli alberi di destinazione, nonché il backup e la copia in S3 sono stati verificati su Windows e Linux.
- I file patch di GitHub per EMU 802 e 803 sono gestiti separatamente. Solo il caricamento della 803 aggiorna anche il collegamento predefinito esistente. Il download online offre entrambe le varianti e verifica versione, completezza e formato diff.
- Il caricamento dei sorgenti su GitHub verifica EMU 802 e 803 sulla stessa base OSCam. Dopo la conferma aggiorna entrambi i rami in modo atomico. Il flusso genera i tre file patch e il caricamento mantiene master e i collegamenti di download predefiniti.
- La verifica della provenienza riconosce la revisione OSCam integrata anche dopo commit che modificano solo i flussi GitHub. Le revisioni precedenti e le modifiche non verificate al sorgente vengono ancora rifiutate.
- Creazione delle patch, caricamento dei sorgenti e flusso GitHub confrontano Streamboard con il mirror GitHub e usano la stessa base OSCam attuale verificata per entrambe le versioni EMU. Una base obsoleta, divergente o non verificabile blocca il caricamento. Un cambio a monte prima del push conserva i file patch esistenti.
- La creazione delle patch per OSCam r12049 risolve automaticamente il conflitto WebIF verificato, mantenendo l’escape dell’upstream e tutti e sei i campi di registrazione ECM. Gli stati dei file non riconosciuti vengono ancora rifiutati. EMU 802 e 803 sono state applicate e compilate con e senza SSL.

---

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
