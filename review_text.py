"""Shared labels for read-only checks and confirmed exports."""
from receiver_text import LANGS

ROWS = """shared343|Shared CAM binary (optional)|Gemeinsame CAM-Datei (optional)|Binario CAM comune (facoltativo)|Wspólny plik CAM (opcjonalnie)|Ortak CAM dosyası (isteğe bağlı)|Κοινό αρχείο CAM (προαιρετικό)|Binario CAM común (opcional)|Binário CAM comum (opcional)
repo343|Select Git repository|Git-Repository wählen|Scegli repository Git|Wybierz repozytorium Git|Git deposu seç|Επιλογή αποθετηρίου Git|Elegir repositorio Git|Escolher repositório Git
doctor|CAM diagnostics|CAM-Notfall-Doktor|Diagnosi CAM|Diagnostyka CAM|CAM tanısı|Διάγνωση CAM|Diagnóstico CAM|Diagnóstico CAM
audit|Config and reader check|Config und Reader prüfen|Verifica config e reader|Sprawdź konfigurację i czytniki|Yapılandırma ve okuyucu denetimi|Έλεγχος ρυθμίσεων και reader|Revisar configuración y lectores|Verificar configuração e leitores
local343|Check local folder|Lokalen Ordner prüfen|Verifica cartella locale|Sprawdź folder lokalny|Yerel klasörü denetle|Έλεγχος τοπικού φακέλου|Revisar carpeta local|Verificar pasta local
remote343|Check receiver files|Receiver-Dateien prüfen|Verifica file del ricevitore|Sprawdź pliki odbiornika|Alıcı dosyalarını denetle|Έλεγχος αρχείων δέκτη|Revisar archivos del receptor|Verificar ficheiros do recetor
clean343|No findings in checked fields|Geprüfte Felder ohne Befund|Nessun problema nei campi controllati|Sprawdzone pola bez uwag|Denetlenen alanlar sorunsuz|Χωρίς ευρήματα στα ελεγμένα πεδία|Sin problemas en los campos revisados|Sem problemas nos campos verificados
missing343|Missing file. Check selection.|Datei fehlt. Auswahl prüfen.|File mancante. Verifica selezione.|Brak pliku. Sprawdź wybór.|Dosya eksik. Seçimi denetle.|Λείπει αρχείο. Ελέγξτε την επιλογή.|Falta archivo. Revise la selección.|Falta ficheiro. Verifique a seleção.
syntax343|Check section or key=value|Abschnitt oder Schlüssel=Wert prüfen|Verifica sezione o chiave=valore|Sprawdź sekcję lub klucz=wartość|Bölüm veya anahtar=değer denetle|Ελέγξτε ενότητα ή κλειδί=τιμή|Revise sección o clave=valor|Verifique secção ou chave=valor
label343|Add a unique reader label|Eindeutiges Reader-Label ergänzen|Assegna un nome univoco al reader|Nadaj czytnikowi unikalną nazwę|Benzersiz okuyucu etiketi ekle|Ορίστε μοναδικό όνομα reader|Asigne un nombre único al lector|Atribua um nome único ao leitor
port343|Check port range 1–65535|Portbereich 1–65535 prüfen|Verifica porta 1–65535|Sprawdź port 1–65535|1–65535 arası bağlantı noktası seç|Ελέγξτε θύρα 1–65535|Revise puerto 1–65535|Verifique porta 1–65535
repeat343|Check duplicate binding or field|Doppelte Bindung oder Feld prüfen|Verifica campo o associazione duplicata|Sprawdź duplikat pola lub powiązania|Yinelenen alanı veya bağlantıyı denetle|Ελέγξτε διπλό πεδίο ή σύνδεση|Revise campo o enlace duplicado|Verifique campo ou ligação duplicada
unknown343|Not verified. Check manually.|Nicht prüfbar. Manuell kontrollieren.|Non verificato. Controlla manualmente.|Nie zweryfikowano. Sprawdź ręcznie.|Doğrulanamadı. Elle denetle.|Δεν επαληθεύτηκε. Ελέγξτε χειροκίνητα.|Sin verificar. Revise manualmente.|Não verificado. Verifique manualmente.
encoding343|Check UTF-8 and file size|UTF-8 und Dateigröße prüfen|Verifica UTF-8 e dimensione|Sprawdź UTF-8 i rozmiar|UTF-8 ve boyutu denetle|Ελέγξτε UTF-8 και μέγεθος|Revise UTF-8 y tamaño|Verifique UTF-8 e tamanho
queue343|Add preview to queue|Vorschau vormerken|Accoda anteprima|Dodaj podgląd do kolejki|Önizlemeyi sıraya ekle|Προσθήκη προεπισκόπησης στην ουρά|Añadir vista previa a la cola|Adicionar pré-visualização à fila
targets343|Select at least two separate receivers. Review each before transfer.|Mindestens zwei getrennte Receiver wählen. Vor Übertragung einzeln prüfen.|Seleziona almeno due ricevitori distinti. Verifica ciascuno prima del trasferimento.|Wybierz co najmniej dwa różne odbiorniki. Sprawdź każdy przed przesłaniem.|En az iki farklı alıcı seçin. Aktarımdan önce her birini denetleyin.|Επιλέξτε τουλάχιστον δύο δέκτες. Ελέγξτε τους πριν τη μεταφορά.|Seleccione al menos dos receptores distintos. Revise cada uno antes de transferir.|Selecione pelo menos dois recetores distintos. Verifique cada um antes da transferência.
halt343|Queue stopped. Check last target.|Ablauf angehalten. Letztes Ziel prüfen.|Coda interrotta. Verifica ultima destinazione.|Zatrzymano kolejkę. Sprawdź ostatni cel.|Sıra durdu. Son hedefi denetle.|Διακοπή ουράς. Ελέγξτε τον τελευταίο στόχο.|Cola detenida. Revise el último destino.|Fila parada. Verifique o último destino.
working343|Working tree|Arbeitskopie|Copia di lavoro|Kopia robocza|Çalışma ağacı|Δέντρο εργασίας|Copia de trabajo|Cópia de trabalho
new343|Include selected new files|Ausgewählte neue Dateien einbeziehen|Includi nuovi file selezionati|Dołącz wybrane nowe pliki|Seçilen yeni dosyaları ekle|Συμπερίληψη επιλεγμένων νέων αρχείων|Incluir archivos nuevos seleccionados|Incluir novos ficheiros selecionados
empty343|No changes|Keine Änderungen|Nessuna modifica|Brak zmian|Değişiklik yok|Χωρίς αλλαγές|Sin cambios|Sem alterações
reject343|Unsafe path, sensitive or unsupported data|Unsicherer Pfad, sensible oder nicht unterstützte Daten|Percorso non sicuro o dati sensibili o non supportati|Niebezpieczna ścieżka, dane poufne lub nieobsługiwane|Güvensiz yol, hassas veya desteklenmeyen veri|Μη ασφαλής διαδρομή ή ευαίσθητα ή μη υποστηριζόμενα δεδομένα|Ruta insegura, datos sensibles o no compatibles|Caminho inseguro, dados sensíveis ou incompatíveis
git343|Check repository, conflicts and Git|Repository, Konflikte und Git prüfen|Verifica repository, conflitti e Git|Sprawdź repozytorium, konflikty i Git|Depoyu, çakışmaları ve Git'i denetle|Ελέγξτε αποθετήριο, διενέξεις και Git|Revise repositorio, conflictos y Git|Verifique repositório, conflitos e Git
export343|Save new patch|Neuen Patch speichern|Salva nuova patch|Zapisz nową łatkę|Yeni yamayı kaydet|Αποθήκευση νέου patch|Guardar parche nuevo|Guardar novo patch
preview343|Preview|Vorschau|Anteprima|Podgląd|Önizleme|Προεπισκόπηση|Vista previa|Pré-visualização
multi343|Multi-Box Sync|Multi-Box Sync|Sincronizza ricevitori|Synchronizacja odbiorników|Çoklu alıcı eşitleme|Συγχρονισμός δεκτών|Sincronizar receptores|Sincronizar recetores"""
LABELS = {lang: {} for lang in LANGS}
for row in ROWS.splitlines():
    key, *words = row.split('|')
    for lang, word in zip(LANGS, words, strict=True):
        LABELS[lang][key] = word
