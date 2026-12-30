"""Builder labels in receiver language order."""
from receiver_text import LANGS

ROWS = """static|Static|Statisch|Statico|Statycznie|Statik|Στατική|Estático|Estático
dynamic|Dynamic|Dynamisch|Dinamico|Dynamicznie|Dinamik|Δυναμική|Dinámico|Dinâmico
start|Starting|Start|Avvio|Uruchamianie|Başlatılıyor|Έναρξη|Inicio|Início
done|Completed|Abgeschlossen|Completato|Ukończono|Tamamlandı|Ολοκληρώθηκε|Completado|Concluído
cancelled|Cancelled|Abgebrochen|Annullato|Anulowano|İptal edildi|Ακυρώθηκε|Cancelado|Cancelado
failed|Operation failed|Vorgang fehlgeschlagen|Operazione non riuscita|Operacja nie powiodła się|İşlem başarısız|Η ενέργεια απέτυχε|Error en la operación|Falha na operação
missing|File or tool not found|Datei oder Werkzeug nicht gefunden|File o strumento non trovato|Nie znaleziono pliku lub narzędzia|Dosya veya araç bulunamadı|Δεν βρέθηκε αρχείο ή εργαλείο|No se encontró el archivo o la herramienta|Ficheiro ou ferramenta em falta
exists|Destination already exists|Ziel bereits vorhanden|Destinazione già esistente|Cel już istnieje|Hedef zaten var|Ο προορισμός υπάρχει ήδη|El destino ya existe|O destino já existe
folders|Choose separate folders for the workspace, sources and tools.|Getrennte Ordner für Arbeitsbereich, Quellen und Werkzeuge wählen.|Scegli cartelle distinte per lavoro, sorgenti e strumenti.|Wybierz osobne katalogi robocze, źródłowe i narzędziowe.|Çalışma alanı, kaynaklar ve araçlar için ayrı klasörler seçin.|Επιλέξτε ξεχωριστούς φακέλους εργασίας, πηγαίου κώδικα και εργαλείων.|Elige carpetas distintas para trabajo, fuentes y herramientas.|Escolha pastas distintas para trabalho, código-fonte e ferramentas.
empty|Select an empty workspace or an existing builder workspace.|Leeren Arbeitsordner oder vorhandenen Builder-Arbeitsordner wählen.|Scegli una cartella vuota o una già usata dal builder.|Wybierz pusty katalog roboczy lub katalog używany przez kompilator.|Boş veya daha önce kullanılan bir derleme klasörü seçin.|Επιλέξτε κενό φάκελο εργασίας ή υπάρχοντα φάκελο του εργαλείου μεταγλώττισης.|Elige una carpeta vacía o una ya utilizada por el compilador.|Escolha uma pasta vazia ou uma já usada pelo compilador.
select_sdk|Multiple SDKs found. Select one.|Mehrere SDKs gefunden. Bitte eines auswählen.|Trovati più SDK. Selezionane uno.|Znaleziono kilka SDK. Wybierz jeden.|Birden fazla SDK bulundu. Birini seçin.|Βρέθηκαν πολλά SDK. Επιλέξτε ένα.|Se encontraron varios SDK. Selecciona uno.|Foram encontrados vários SDK. Selecione um.
checksum|SHA-256 mismatch|SHA-256-Prüfsumme stimmt nicht|Checksum SHA-256 non corrispondente|Niezgodna suma SHA-256|SHA-256 özeti eşleşmiyor|Ασυμφωνία SHA-256|La suma SHA-256 no coincide|A soma SHA-256 não corresponde
compiler|Compiler not found|Compiler nicht gefunden|Compilatore non trovato|Nie znaleziono kompilatora|Derleyici bulunamadı|Δεν βρέθηκε μεταγλωττιστής|Compilador no encontrado|Compilador não encontrado
invalid_binary|Invalid binary or ABI|Ungültige Binärdatei oder ABI|File binario o ABI non valido|Nieprawidłowy plik binarny lub ABI|Geçersiz ikili dosya veya ABI|Μη έγκυρο εκτελέσιμο ή ABI|Binario o ABI no válido|Binário ou ABI inválido
download|Download failed|Download fehlgeschlagen|Scaricamento non riuscito|Pobieranie nie powiodło się|İndirme başarısız|Αποτυχία λήψης|Error de descarga|Falha na transferência
trust_build|Run this Makefile with your user permissions? Use only trusted sources and tools.|Dieses Makefile mit deinen Benutzerrechten ausführen? Nur vertrauenswürdige Quellen und Werkzeuge verwenden.|Eseguire questo Makefile con i tuoi permessi? Usa solo sorgenti e strumenti affidabili.|Uruchomić Makefile z Twoimi uprawnieniami? Używaj tylko zaufanych źródeł i narzędzi.|Bu Makefile kullanıcı izinlerinizle çalıştırılsın mı? Yalnızca güvenilir kaynak ve araçları kullanın.|Εκτέλεση του Makefile με τα δικαιώματά σας; Χρησιμοποιείτε μόνο αξιόπιστο κώδικα και εργαλεία.|¿Ejecutar este Makefile con tus permisos? Usa solo fuentes y herramientas de confianza.|Executar este Makefile com as suas permissões? Use apenas fontes e ferramentas de confiança.
title|Multi-architecture builder|Multi-Architektur-Builder|Builder multiarchitettura|Kompilator wieloarchitekturowy|Çok mimarili derleyici|Μεταγλώττιση πολλών αρχιτεκτονικών|Compilador multiarquitectura|Compilador multiarquitetura
source|OSCam source|OSCam-Quellen|Sorgenti OSCam|Źródła OSCam|OSCam kaynakları|Πηγαίος κώδικας OSCam|Fuentes OSCam|Fontes OSCam
tools|Toolchains|Toolchains|Toolchain|Kompilatory|Araç zincirleri|Εργαλεία μεταγλώττισης|Compiladores|Compiladores
check|Check sources and compilers|Quellen und Compiler prüfen|Verifica sorgenti e compilatori|Sprawdź źródła i kompilatory|Kaynak ve derleyicileri denetle|Έλεγχος πηγών και μεταγλωττιστών|Verificar fuentes y compiladores|Verificar fontes e compiladores
install|Install isolated toolchains|Toolchains isoliert installieren|Installa toolchain isolate|Zainstaluj osobne kompilatory|Araçları ayrı kur|Απομονωμένη εγκατάσταση εργαλείων|Instalar compiladores aislados|Instalar compiladores isolados
all|Build all six|Alle sechs bauen|Compila tutte e sei|Kompiluj wszystkie sześć|Altısını derle|Μεταγλώττιση και των έξι|Compilar las seis|Compilar as seis
open|Open binaries|Binaries öffnen|Apri binari|Otwórz pliki wynikowe|Çıktıları aç|Άνοιγμα αρχείων εξόδου|Abrir binarios|Abrir binários
export|Export ZIP|ZIP exportieren|Esporta ZIP|Eksportuj ZIP|ZIP oluştur|Εξαγωγή ZIP|Exportar ZIP|Exportar ZIP
stop|Cancel job|Vorgang abbrechen|Annulla operazione|Anuluj zadanie|İşlemi iptal et|Ακύρωση εργασίας|Cancelar tarea|Cancelar tarefa
credit|Builder inspiration|Builder-Inspiration|Ispirazione del builder|Inspiracja kompilatora|Derleyici ilhamı|Έμπνευση εργαλείου|Inspiración del compilador|Inspiração do compilador
warning|Legacy libraries|Veraltete Bibliotheken|Librerie obsolete|Przestarzałe biblioteki|Eski kütüphaneler|Παλιές βιβλιοθήκες|Bibliotecas obsoletas|Bibliotecas obsoletas"""
TEXT = {lang: {row.split("|")[0]: row.split("|")[i] for row in ROWS.splitlines()}
        for i, lang in enumerate(LANGS, 1)}
