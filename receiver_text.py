"""Labels for the receiver and banner dialogs."""
LANGS = ('en','de','it','pl','tr','gr','es','pt')
ROWS = """tools|Receiver tools|Receiver-Werkzeuge|Strumenti ricevitore|Narzędzia odbiornika|Alıcı araçları|Εργαλεία δέκτη|Herramientas del receptor|Ferramentas do recetor
profiles|Profiles|Profile|Profili|Profile|Profiller|Προφίλ|Perfiles|Perfis
name|Profile name|Profilname|Nome profilo|Nazwa profilu|Profil adı|Όνομα προφίλ|Nombre del perfil|Nome do perfil
host|Local IP|Lokale IP|IP locale|Lokalny IP|Yerel IP|Τοπική IP|IP local|IP local
port|Port|Port|Porta|Port|Bağlantı noktası|Θύρα|Puerto|Porta
user|User|Benutzer|Utente|Użytkownik|Kullanıcı|Χρήστης|Usuario|Utilizador
pass|Password|Passwort|Password|Hasło|Parola|Κωδικός|Contraseña|Palavra-passe
open|Open WebIf|WebIf öffnen|Apri WebIf|Otwórz WebIf|WebIf aç|Άνοιγμα WebIf|Abrir WebIf|Abrir WebIf
save|Save|Speichern|Salva|Zapisz|Kaydet|Αποθήκευση|Guardar|Guardar
remove|Remove profile|Profil entfernen|Elimina profilo|Usuń profil|Profili kaldır|Διαγραφή προφίλ|Eliminar perfil|Remover perfil
vault|System keyring|Systemschlüsselbund|Portachiavi di sistema|Systemowy magazyn haseł|Sistem anahtarlığı|Κλειδοθήκη συστήματος|Llavero del sistema|Porta-chaves do sistema
load|Load login|Login laden|Carica accesso|Wczytaj dane logowania|Girişi yükle|Φόρτωση σύνδεσης|Cargar acceso|Carregar acesso
store|Save login|Login speichern|Salva accesso|Zapisz dane logowania|Girişi kaydet|Αποθήκευση σύνδεσης|Guardar acceso|Guardar acesso
forget|Delete login|Login löschen|Elimina accesso|Usuń dane logowania|Girişi sil|Διαγραφή σύνδεσης|Eliminar acceso|Apagar acesso
check|Live check|Live-Check|Verifica in tempo reale|Sprawdź teraz|Canlı kontrol|Ζωντανός έλεγχος|Comprobar ahora|Verificar agora
online|Online · Clients {c} · Readers {r}|Online · Clients {c} · Reader {r}|In linea · Client {c} · Lettori {r}|Online · Klienci {c} · Czytniki {r}|Çevrimiçi · İstemci {c} · Okuyucu {r}|Σε σύνδεση · Πελάτες {c} · Αναγνώστες {r}|En línea · Clientes {c} · Lectores {r}|Online · Clientes {c} · Leitores {r}
busy|Checking…|Prüfung läuft…|Verifica…|Sprawdzanie…|Kontrol ediliyor…|Έλεγχος…|Comprobando…|A verificar…
invalid|Check input and permissions.|Eingaben und Rechte prüfen.|Controlla dati e permessi.|Sprawdź dane i uprawnienia.|Girişi ve izinleri kontrol edin.|Ελέγξτε δεδομένα και δικαιώματα.|Revise los datos y permisos.|Verifique os dados e as permissões.
denied|Access denied|Zugriff verweigert|Accesso negato|Odmowa dostępu|Erişim reddedildi|Άρνηση πρόσβασης|Acceso denegado|Acesso negado
offline|Check connection, TLS and OSCam status.|Verbindung, TLS und OSCam-Status prüfen.|Controlla connessione, TLS e stato OSCam.|Sprawdź połączenie, TLS i stan OSCam.|Bağlantı, TLS ve OSCam durumunu kontrol edin.|Ελέγξτε σύνδεση, TLS και OSCam.|Verifique la conexión, TLS y el estado de OSCam.|Verifique a ligação, TLS e o estado do OSCam.
secure|Login requires HTTPS. HTTP is unencrypted.|Login erfordert HTTPS. HTTP ist unverschlüsselt.|Accesso solo con HTTPS. HTTP non è cifrato.|Logowanie wymaga HTTPS. HTTP bez szyfrowania.|Giriş için HTTPS gerekir. HTTP şifresizdir.|Σύνδεση μόνο με HTTPS. Το HTTP δεν κρυπτογραφείται.|Acceso solo con HTTPS. HTTP no se cifra.|Acesso só com HTTPS. HTTP sem cifragem.
missing|No login or secure keyring available.|Login oder sicherer Schlüsselbund fehlt.|Accesso o portachiavi non disponibile.|Brak loginu lub magazynu haseł.|Giriş veya anahtarlık yok.|Δεν υπάρχουν στοιχεία ή κλειδοθήκη.|Faltan datos o llavero seguro.|Faltam dados ou porta-chaves seguro.
logs|Log privacy|Log-Datenschutz|Privacy dei log|Prywatność logów|Günlük gizliliği|Απόρρητο καταγραφής|Privacidad del registro|Privacidade do registo
paste|Paste log here. Preview contains counts only.|Log hier einfügen. Vorschau enthält nur Zähler.|Incolla il log. Anteprima con soli conteggi.|Wklej log. Podgląd zawiera tylko liczby.|Günlüğü yapıştırın. Önizlemede yalnız sayılar var.|Επικολλήστε καταγραφή. Μόνο πλήθη στην προεπισκόπηση.|Pegue el registro. Solo se muestran recuentos.|Cole o registo. A pré-visualização só mostra contagens.
preview|Preview|Vorschau|Anteprima|Podgląd|Önizleme|Προεπισκόπηση|Vista previa|Pré-visualização
copy|Copy preview|Vorschau kopieren|Copia anteprima|Kopiuj podgląd|Önizlemeyi kopyala|Αντιγραφή προεπισκόπησης|Copiar vista previa|Copiar pré-visualização
backup|Profile backup|Profilsicherung|Backup profili|Kopia profili|Profil yedeği|Αντίγραφο προφίλ|Copia de perfiles|Cópia de perfis
restore|Restore profiles|Profile wiederherstellen|Ripristina profili|Przywróć profile|Profilleri geri yükle|Επαναφορά προφίλ|Restaurar perfiles|Restaurar perfis
local|Local profiles include names and IPs. Logins stay in the keyring.|Lokale Profile enthalten Namen und IPs. Logins bleiben im Schlüsselbund.|Profili locali con nomi e IP. Accessi nel portachiavi.|Profile lokalne zawierają nazwy i IP. Hasła zostają w magazynie.|Yerel profiller ad ve IP içerir. Girişler anahtarlıkta kalır.|Τοπικά προφίλ με ονόματα και IP. Κωδικοί στην κλειδοθήκη.|Los perfiles incluyen nombres e IP. Accesos en el llavero.|Os perfis incluem nomes e IP. Acessos no porta-chaves.
clean|Quarantine temporary files older than 7 days|Temporäre Dateien älter als 7 Tage isolieren|Isola i file temporanei di oltre 7 giorni|Izoluj pliki tymczasowe starsze niż 7 dni|7 günden eski geçici dosyaları ayır|Απομόνωση προσωρινών αρχείων άνω των 7 ημερών|Aislar temporales de más de 7 días|Isolar temporários com mais de 7 dias
empty|No matching files|Keine passenden Dateien|Nessun file adatto|Brak plików|Dosya bulunamadı|Δεν βρέθηκαν αρχεία|No hay archivos|Sem ficheiros
generate|Generate local configuration|Lokale Konfiguration erzeugen|Genera configurazione locale|Utwórz lokalną konfigurację|Yerel yapılandırma oluştur|Δημιουργία τοπικών ρυθμίσεων|Generar configuración local|Gerar configuração local
private|Local access only. The file contains a random password. Keep it private.|Nur lokaler Zugriff. Die Datei enthält ein Zufallspasswort. Vertraulich aufbewahren.|Solo accesso locale. Proteggi il file con la password casuale.|Tylko lokalnie. Chroń plik z losowym hasłem.|Yalnızca yerel erişim. Rastgele parolalı dosyayı koruyun.|Μόνο τοπικά. Προστατέψτε το αρχείο με τυχαίο κωδικό.|Solo acceso local. Proteja el archivo con la contraseña aleatoria.|Só acesso local. Proteja o ficheiro com a palavra-passe aleatória.
custom_png|Choose my PNG…|Eigene PNG wählen…|Scegli PNG personale…|Wybierz własny PNG…|Kendi PNG dosyanı seç…|Επιλογή δικού μου PNG…|Elegir mi PNG…|Escolher o meu PNG…
original_banner|Original|Original|Originale|Oryginalny|Orijinal|Αρχική εικόνα|Original|Original
banner_preview|Banner preview|Bannervorschau|Anteprima del banner|Podgląd banera|Afiş önizlemesi|Προεπισκόπηση εικόνας|Vista previa del banner|Pré-visualização da faixa
banner|Choose banner|Banner auswählen|Scegli banner|Wybierz baner|Afiş seç|Επιλογή εικόνας|Elegir banner|Escolher imagem
reset|Restore original|Original wiederherstellen|Ripristina originale|Przywróć oryginał|Özgüne dön|Επαναφορά αρχικού|Restaurar original|Restaurar original
build|Open build folder|Build-Ordner öffnen|Apri cartella build|Otwórz folder kompilacji|Derleme klasörünü aç|Άνοιγμα φακέλου μεταγλώττισης|Abrir carpeta de compilación|Abrir pasta de compilação
mix|Style mix|Style-Mix|Cambia stile|Zmień styl|Stil değiştir|Αλλαγή στυλ|Cambiar estilo|Mudar estilo
confirm|Continue?|Fortfahren?|Continuare?|Kontynuować?|Devam edilsin mi?|Συνέχεια;|¿Continuar?|Continuar?
done|Done|Erledigt|Fatto|Gotowe|Tamamlandı|Ολοκληρώθηκε|Listo|Concluído
close|Close|Schließen|Chiudi|Zamknij|Kapat|Κλείσιμο|Cerrar|Fechar
other|Other|Sonstige|Altro|Inne|Diğer|Άλλα|Otros|Outros
error|Errors|Fehler|Errori|Błędy|Hatalar|Σφάλματα|Errores|Erros
warning|Warnings|Warnungen|Avvisi|Ostrzeżenia|Uyarılar|Προειδοποιήσεις|Avisos|Avisos
failed|Failed|Fehlgeschlagen|Falliti|Nieudane|Başarısız|Αποτυχίες|Fallos|Falhas
connected|Connected|Verbunden|Connessi|Połączono|Bağlı|Συνδεδεμένοι|Conectados|Ligados
disconnected|Disconnected|Getrennt|Disconnessi|Rozłączono|Bağlantı kesildi|Αποσυνδέσεις|Desconectados|Desligados
found|Found|Gefunden|Trovati|Znaleziono|Bulundu|Βρέθηκαν|Encontrados|Encontrados
not found|Not found|Nicht gefunden|Non trovati|Nie znaleziono|Bulunamadı|Δεν βρέθηκαν|No encontrados|Não encontrados
rejected|Rejected|Abgelehnt|Rifiutati|Odrzucono|Reddedildi|Απορρίψεις|Rechazados|Rejeitados
timeout|Timeouts|Zeitüberschreitungen|Timeout|Przekroczenia czasu|Zaman aşımı|Λήξεις χρόνου|Tiempos de espera|Tempos de espera"""
LABELS = {lang:{} for lang in LANGS}
for line in ROWS.splitlines():
    key,*values=line.split('|')
    for lang,value in zip(LANGS,values,strict=True):
        LABELS[lang][key]=value
