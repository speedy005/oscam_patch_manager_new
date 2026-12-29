"""CAM and system tool labels in receiver_text.LANGS order."""
from receiver_text import LANGS, LABELS

ROWS = """system|System tools|System-Werkzeuge|Strumenti di sistema|Narzędzia systemowe|Sistem araçları|Εργαλεία συστήματος|Herramientas del sistema|Ferramentas do sistema
autoback|Auto Backup|Auto Backup|Backup automatico|Automatyczna kopia|Otomatik yedekleme|Αυτόματο αντίγραφο|Copia automática|Cópia automática
cleaner|System Cleaner|System Cleaner|Pulizia sistema|Czyszczenie systemu|Sistem temizleyici|Εκκαθάριση συστήματος|Limpieza del sistema|Limpeza do sistema
quarantine|Move to quarantine|In Quarantäne verschieben|Sposta in quarantena|Przenieś do kwarantanny|Karantinaya taşı|Μεταφορά σε καραντίνα|Mover a cuarentena|Mover para quarentena
cam|CAM management|CAM-Verwaltung|Gestione CAM|Zarządzanie CAM|CAM yönetimi|Διαχείριση CAM|Gestión de CAM|Gestão de CAM
editor|Config editor|Config-Editor|Editor configurazione|Edytor konfiguracji|Yapılandırma editörü|Επεξεργασία ρυθμίσεων|Editor de configuración|Editor de configuração
profile_hint|Select a saved receiver profile first.|Zuerst ein gespeichertes Receiver-Profil auswählen.|Seleziona un profilo ricevitore salvato.|Wybierz zapisany profil odbiornika.|Kayıtlı bir alıcı profili seçin.|Επιλέξτε αποθηκευμένο προφίλ δέκτη.|Seleccione un perfil de receptor guardado.|Selecione um perfil de recetor guardado.
protocol|File transfer|Dateiübertragung|Trasferimento file|Przesyłanie plików|Dosya aktarımı|Μεταφορά αρχείων|Transferencia de archivos|Transferência de ficheiros
directory|Config directory|Config-Verzeichnis|Cartella configurazione|Katalog konfiguracji|Yapılandırma dizini|Φάκελος ρυθμίσεων|Carpeta de configuración|Pasta de configuração
binary|CAM executable|CAM-Binärpfad|Eseguibile CAM|Plik wykonywalny CAM|CAM çalıştırılabilir dosyası|Εκτελέσιμο CAM|Ejecutable de CAM|Executável CAM
service|CAM service|CAM-Dienst|Servizio CAM|Usługa CAM|CAM hizmeti|Υπηρεσία CAM|Servicio CAM|Serviço CAM
manager|Service manager|Dienstverwaltung|Gestore servizi|Menedżer usług|Hizmet yöneticisi|Διαχείριση υπηρεσιών|Gestor de servicios|Gestor de serviços
status|Check status|Status prüfen|Controlla stato|Sprawdź stan|Durumu kontrol et|Έλεγχος κατάστασης|Comprobar estado|Verificar estado
start|Start CAM|CAM starten|Avvia CAM|Uruchom CAM|CAM başlat|Έναρξη CAM|Iniciar CAM|Iniciar CAM
stop|Stop CAM|CAM stoppen|Ferma CAM|Zatrzymaj CAM|CAM durdur|Διακοπή CAM|Detener CAM|Parar CAM
running|CAM running|CAM läuft|CAM attiva|CAM działa|CAM çalışıyor|CAM σε λειτουργία|CAM en ejecución|CAM em execução
stopped|CAM stopped|CAM gestoppt|CAM arrestata|CAM zatrzymana|CAM durduruldu|CAM σε διακοπή|CAM detenida|CAM parado
read|Read file|Datei laden|Leggi file|Wczytaj plik|Dosyayı oku|Ανάγνωση αρχείου|Leer archivo|Ler ficheiro
write|Save to receiver|Auf Receiver speichern|Salva sul ricevitore|Zapisz w odbiorniku|Alıcıya kaydet|Αποθήκευση στον δέκτη|Guardar en receptor|Guardar no recetor
snapshot|Back up config|Config sichern|Backup configurazione|Kopia konfiguracji|Yapılandırmayı yedekle|Αντίγραφο ρυθμίσεων|Respaldar configuración|Guardar cópia da configuração
rollback|Restore backup|Sicherung einspielen|Ripristina backup|Przywróć kopię|Yedeği geri yükle|Επαναφορά αντιγράφου|Restaurar copia|Restaurar cópia
version|Backup (UTC)|Sicherung (UTC)|Backup (UTC)|Kopia (UTC)|Yedek (UTC)|Αντίγραφο (UTC)|Copia (UTC)|Cópia (UTC)
save_cam|Save CAM profile|CAM-Profil speichern|Salva profilo CAM|Zapisz profil CAM|CAM profilini kaydet|Αποθήκευση προφίλ CAM|Guardar perfil CAM|Guardar perfil CAM
plain|FTP sends credentials and files unencrypted.|FTP überträgt Zugangsdaten und Dateien unverschlüsselt.|FTP invia credenziali e file in chiaro.|FTP przesyła hasła i pliki bez szyfrowania.|FTP, kimlik bilgilerini ve dosyaları şifrelemez.|Το FTP μεταδίδει κωδικούς και αρχεία χωρίς κρυπτογράφηση.|FTP envía credenciales y archivos sin cifrar.|O FTP envia credenciais e ficheiros sem cifragem.
conflict|File changed. Reload first.|Datei geändert. Bitte neu laden.|File modificato. Ricaricare.|Plik zmieniony. Wczytaj ponownie.|Dosya değişti. Yeniden yükleyin.|Το αρχείο άλλαξε. Επαναφόρτωση.|El archivo cambió. Vuelva a cargarlo.|O ficheiro mudou. Volte a carregar.
format|Check UTF-8 and size (1 MiB).|UTF-8 und Größe prüfen (1 MiB).|Verifica UTF-8 e dimensione (1 MiB).|Sprawdź UTF-8 i rozmiar (1 MiB).|UTF-8 ve boyutu denetleyin (1 MiB).|Ελέγξτε UTF-8 και μέγεθος (1 MiB).|Verifique UTF-8 y tamaño (1 MiB).|Verifique UTF-8 e tamanho (1 MiB).
keyring|Unlock the system keyring.|Systemschlüsselbund entsperren.|Sbloccare il portachiavi.|Odblokuj magazyn kluczy.|Sistem anahtarlığını açın.|Ξεκλειδώστε την κλειδοθήκη.|Desbloquee el llavero.|Desbloqueie o chaveiro.
archive_error|Backup verification failed.|Sicherungsprüfung fehlgeschlagen.|Verifica del backup fallita.|Weryfikacja kopii nie powiodła się.|Yedek doğrulanamadı.|Αποτυχία ελέγχου αντιγράφου.|No se verificó la copia.|A verificação da cópia falhou.
remote_error|Check connection, file and permissions.|Verbindung, Datei und Rechte prüfen.|Controlla connessione, file e permessi.|Sprawdź połączenie, plik i uprawnienia.|Bağlantıyı, dosyayı ve izinleri kontrol edin.|Ελέγξτε σύνδεση, αρχείο και δικαιώματα.|Revise la conexión, el archivo y los permisos.|Verifique ligação, ficheiro e permissões.
ssh_error|Check SSH login and known_hosts.|SSH-Anmeldung und known_hosts prüfen.|Verifica accesso SSH e known_hosts.|Sprawdź SSH i known_hosts.|SSH girişini ve known_hosts dosyasını kontrol edin.|Ελέγξτε SSH και known_hosts.|Revise SSH y known_hosts.|Verifique SSH e known_hosts.
service_error|Check CAM service, binary and status.|CAM-Dienst, Binärpfad und Status prüfen.|Controlla servizio CAM, eseguibile e stato.|Sprawdź usługę CAM, program i stan.|CAM hizmetini, dosyayı ve durumu kontrol edin.|Ελέγξτε υπηρεσία CAM, εκτελέσιμο και κατάσταση.|Revise servicio CAM, ejecutable y estado.|Verifique serviço CAM, executável e estado.
restored|Write failed. Original verified.|Schreiben fehlgeschlagen. Original geprüft.|Scrittura fallita. Originale verificato.|Błąd zapisu. Sprawdzono oryginał.|Yazma başarısız. Asıl dosya doğrulandı.|Αποτυχία εγγραφής. Ελέγχθηκε το αρχικό.|Falló la escritura. Original verificado.|Falha na escrita. Original verificado.
review|Rollback uncertain. Check receiver and backup.|Rollback unklar. Receiver und Sicherung prüfen.|Ripristino incerto. Verifica ricevitore e backup.|Sprawdź odbiornik i kopię po błędzie przywracania.|Geri yükleme belirsiz. Alıcıyı ve yedeği kontrol edin.|Ελέγξτε δέκτη και αντίγραφο μετά την αποτυχία επαναφοράς.|Restauración incierta. Revise receptor y copia.|Restauro incerto. Verifique recetor e cópia.
discard|Discard unsaved edits?|Ungespeicherte Änderungen verwerfen?|Scartare le modifiche?|Odrzucić niezapisane zmiany?|Kaydedilmemiş değişiklikler silinsin mi?|Απόρριψη αλλαγών;|¿Descartar cambios sin guardar?|Descartar alterações por guardar?"""
TEXT={lang:dict(LABELS[lang]) for lang in LANGS}
for line in ROWS.splitlines():
    key,*values=line.split('|')
    for lang,value in zip(LANGS,values,strict=True):
        TEXT[lang][key]=value
