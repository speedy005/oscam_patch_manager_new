# OSCam Patch-Manager 3.4.5

- Przyciski menu głównego mają jednowierszowe etykiety, jednakową wysokość i rozmiar czcionki dla każdej skali. Muzyka uruchamia się automatycznie tylko po włączeniu tej opcji. Starsze sesje nie nadpisują wyboru przy zamykaniu. Dziękujemy za zgłoszenie, Kurtaran.
- Tryb publiczny GitHub pokazuje osobno rewizję OSCam i opublikowane łatki EMU 802 i 803. Odróżnia błędy przepływów od oczekiwania na zgodę zabezpieczeń.
- Zgodnie z sugestią Kurtarana odtwarzacz zapisuje utwór, pozycję, głośność i stan. Jeśli był włączony, po ponownym uruchomieniu lub aktualizacji wznawia odtwarzanie od zapisanej pozycji. Efekty dźwiękowe można wyciszyć niezależnie od muzyki.
- Dodatkowe zewnętrzne źródło MOHAMED19OS/oscam-emu-patch pokazuje pochodzenie, rewizję, EMU i SHA-256. Tylko ręczny zapis, bez automatycznego zastosowania i zatwierdzenia przez speedy005.

---

# OSCam Patch-Manager 3.4.4

- Wybieraj osobne zestawy narzędzi i ponownie korzystaj ze sprawdzonych plików. Kolor akcji nie zmienia wysokości przycisków. Gdy speedy OSCam Git jest w tyle, status miga na pomarańczowo i pokazuje obie rewizje. Po synchronizacji miga na zielono w rytm pytania. Streamboard i GitHub są rozróżniane. Dziękujemy użytkownikowi Kurtaran za sugestię.
- GitHub Control Center łączy prywatne sprawdzanie rewizji z zatwierdzaniem uruchomień. Konsola pokazuje etapy, łącza i dostępne dzienniki. Usunięto osobny przycisk automatyzacji poprawek.

---

# OSCam Patch-Manager 3.4.3

- Kontrola konfiguracji i czytników OSCam ze wskazaniem wiersza, diagnostyka CAM tylko do odczytu i osobne potwierdzenie odbiornika oraz aktywnego slotu w Multi-Box Sync. Auto-Diff pokazuje zmiany Git przed zapisaniem nowej łatki. Dziękujemy Del Piero za pomysły z wersji 1.8.

---

# OSCam Patch-Manager 3.4.2

- Przyciski menu głównego mają taką samą wysokość jak przycisk tworzenia łatki. Tekst, ikony i odstępy skalują się od 50% do 200%. Nagłówek konsoli przesunięto nieco wyżej.

---

# OSCam Patch-Manager 3.4.1

- Anuluj zamyka ekran powitalny, natychmiast wyłącza dźwięk i otwiera okno główne tylko raz, również po aktualizacji.
- Przyciski łatek i narzędzi wypełniają całe wiersze. Odstępy i wysokości uwzględniają skalę, ikony i przetłumaczone napisy.

---

# OSCam Patch-Manager 3.4.0

- Program zapisuje CAM, skrypt startowy i zaszyfrowane ustawienia w swoim katalogu oddzielnie dla każdego odbiornika i sprawdzonego slotu. Po wymianie przywraca poprzedni stan usługi. Jeśli wynik odzyskiwania jest niepewny, zachowuje dziennik.
- S3, S4 i NCam używają oscam-emu.patch dla EMU 802 i 803. Poprzednia łatka pozostaje w pliku .bak z datą.
- Dźwięk powitalny kończy się po anulowaniu lub zamknięciu ekranu powitalnego.

---

# OSCam Patch-Manager 3.3.9

- Przy aktualizacji z wersji 3.3.8 uruchom osobno zweryfikowany aktualizator 3.3.9. Stary przycisk może spowodować błąd przy kopiach instalatora i nadpisać backup.zip.
- Z udziałem Delpiero: przegląd odbiorników, multiboot i CAM, anonimowa diagnostyka, historia kopii, miejsce na dysku i lokalny projektant CSS WebIF.
- Wyłączenie muzyki natychmiast zatrzymuje odtwarzanie. Odtwarzacz i okno główne pokazują ten sam wybrany utwór.
- Aktualizacja zachowuje kopie instalatora oraz poprzednie archiwum ZIP z kopią zapasową.

---

# OSCam Patch-Manager 3.3.8

- Ponowne uruchomienie zachowuje argumenty startowe. Zmiana profilu przywraca kartę i port. Zablokowany magazyn kluczy nie powoduje wyszukiwania starych danych logowania. Przywracanie CAM sprawdza stan usługi przed utworzeniem kopii zapasowej i po nim.
- Położenie okna dostosowuje się do zmian DPI. Porównanie CFG uwzględnia nagłówki kolejnych plików. Potwierdzenie wysyłania wymaga zgodności celu i zatwierdzenia Git.
- Wersje OSCam i łatki są wyświetlane osobno dla EMU 802 i 803. W razie różnic można zatwierdzić zweryfikowaną bazę opublikowanej łatki.

---

# OSCam Patch-Manager 3.3.7

- Anulowanie na ekranie startowym przerywa uruchamianie bez otwierania okna głównego.
- Wdrażanie CAM obejmuje porównywanie plików, kopie zapasowe i przywracanie. Git Sync pokazuje zweryfikowaną rewizję kopii lustrzanej i stan procesów EMU. Zmieniono odtwarzanie dźwięku i okna aktualizacji.
- Dziękujemy Delpiero za prototyp wdrażania CAM oraz pomysły na numerowane kroki, lokalny obszar roboczy i wbudowany edytor skryptów startowych.

# OSCam Patch-Manager 3.3.6

- Mniejsze okna aktualizacji z ograniczonym rozmiarem początkowym i wyróżnionym tytułem.
- Kompilator zapamiętuje rozmiar okna. Przed instalacją lub kompilacją może po potwierdzeniu utworzyć katalog roboczy. Puste pole sugeruje OSCam-Builder w katalogu domowym.
- Okno CAM pokazuje oczekiwany i odebrany odcisk SSH w przewijanym polu stanu. Niezgodność nadal blokuje połączenie.
- Ponowne sprawdzenie wyjścia audio po starcie. Zamykanie okna i restart po aktualizacji pozwalają odtworzyć dźwięk końcowy.
- Dzięki uwadze Kurtarana przycisk kompilatora dla wielu architektur znajduje się teraz na górze narzędzi kompilacji niestandardowej.
- Centrum odbiornika obsługuje oddzielne profile multiboot z własnymi ustawieniami WebIf i CAM, portami, usługami i ścieżkami. SSH i SFTP wymagają odcisku SHA256 sprawdzonego na odbiorniku dla każdego obrazu i portu. Dane logowania można zapisać, wczytać lub usunąć w magazynie systemowym. FTP nie szyfruje danych.
- Wybierz aktywny obraz ręcznie. Klucze hosta obrazu i zapisane dane logowania wymagają odblokowanego magazynu systemowego. Linux obsługuje Secret Service. Zmiana połączenia czyści pola haseł.
- W profilu podstawowym można porównać zmienione odciski SSH i SFTP w oknie bez automatycznej akceptacji.
- Przycisk przesyłania EMU 802/803 jest ukryty. Funkcje wewnętrzne i interfejsy pozostają dostępne.
- Wyszukiwanie CAM wykrywa systemd, init.d oraz procesy OSCam i NCam także przy dynamicznych ścieżkach. Nadal można wybrać własne katalogi skryptów i usługi ręcznie. Skanowanie SFTP obsługuje przekroczenia czasu. Status sprawdza rzeczywistą ścieżkę programu.
- Okno CAM jest mniejsze. Test odsłuchowy w systemie Windows przy przejściu z 3.3.5 na 3.3.6 potwierdził dźwięki kliknięć i efekty po automatycznym restarcie oraz dźwięk zamykania.
- Dla rozpoznanych usług natywnych panel CAM sprawdza procesy i pliki PID, ostrzega przed killall i weryfikuje ponowne uruchomienie. Może to objąć inne procesy o tej samej nazwie. Przy innym właścicielu katalogu można wyrazić zgodę jednorazową lub odwoływalną dla profilu i usługi. Właściciel może podmienić program po weryfikacji.
- Panel CAM wyświetla wykryte programy i stan procesów. Ścieżki skryptów, programów i konfiguracji można wybierać przez SFTP i zapisywać dla każdego obrazu. Niejednoznaczne konfiguracje wymagają wyboru. Niebezpieczne skrypty nie sterują usługami.
- Przy zamykaniu i ponownym uruchomieniu po aktualizacji odtwarzacz zapisuje pozycję i zwalnia plik muzyczny oraz wyjście audio. Głośność zostaje zachowana.
- Dzięki uwagom Kurtarana narzędzie do kompilacji dla wielu architektur ostrzega o powielonych łatkach CFG/EMU i sprzecznych opcjach bibliotek statycznych. Nie wprowadza zmian automatycznie. W systemie Windows sama zmiana czasu dostępu nie blokuje już usuwania starych kopii zapasowych łatek.

---

# OSCam Patch-Manager 3.3.5

- Czytelniejszy widok wersji, postępu i dziennika instalacji w oknach aktualizacji.
- Centrum systemu i Centrum odbiornika mają nowe ikony, elastyczne okna i nazwy w ośmiu językach.
- Kolumny kompilatora dopasowują się do okna. Instrukcję otwiera przycisk pomocy lub F1.
- Kliknięcia i inne efekty ponownie sprawdzają wyjście audio przy starcie i zmianie urządzenia, aby uwzględnić krótkie opóźnienia po aktualizacji.
- Przy automatycznym wyborze efektu Impact ekran startowy może użyć pliku chord.wav.

---

# OSCam Patch-Manager 3.3.4

- Dziękujemy za uwagi o rozmiarze okien, Kurtaran! Okna potwierdzenia aktualizacji i dziennika instalacji dopasowują się do ekranu przy otwieraniu i zmianie monitora. Nadal można zmieniać ich rozmiar.
- Narzędzia systemowe → Custom Build Tools zawierają niezależnie opracowane narzędzie do kompilacji dla wielu architektur. Dziękujemy za inspirację, Delpiero! Informacja ta pojawia się też w podziękowaniach.
- Program zapamiętuje katalog roboczy, katalog źródeł i zestawu narzędzi, sprawdza kompilatory oraz wykrywa wersje OSCam i EMU w wybranych źródłach. Skrót do repozytorium EMU pozostaje dostępny. Łatki nie są stosowane automatycznie.
- ARM, Mipsel i SH4 można kompilować statycznie lub dynamicznie, osobno albo w serii sześciu wariantów. GigaBlue ma oddzielny profil dynamiczny. Linux i Windows z WSL obsługują dziennik na żywo, postęp, anulowanie, weryfikację plików binarnych i eksport ZIP.
- Pakiety SDK są pobierane oddzielnie po potwierdzeniu i sprawdzane za pomocą SHA-256. Program ostrzega o przestarzałych wersjach OpenSSL. Używaj tylko zaufanych źródeł i narzędzi.
- Interfejs obsługuje osiem języków i 85 motywów. Przyciski, podpowiedzi i komunikaty kompilacji są przetłumaczone. Narzędzia zewnętrzne zachowują oryginalne komunikaty.
- SSH i SFTP przerywają połączenie przed logowaniem, jeśli klucz hosta potwierdzony dla sesji różni się od zapisanego.

---

# OSCam Patch-Manager 3.3.3

Narzędzia kompilacji z wyborem katalogu, kopiowaniem i potwierdzaniem skryptów z dziennikiem na żywo. Trzy karty CAM, większy edytor i diagnostyka. Sprawdź odcisk SSH przed zatwierdzeniem na sesję. Komunikaty instalacji w oknie aktualizacji. Usunięto nakładanie się przycisków łatek podczas zmiany motywu lub języka.

---

# OSCam Patch-Manager 3.3.2

Większe okno narzędzi systemowych i edytor. Aktywny motyw CAM i testy logowania FTP, FTPS, SFTP i SSH. Kopie bez podkatalogów z datą i godziną w Auto-Backup w katalogu programu z przyciskiem otwierania. Poprawiono wyświetlanie HTML w konsoli. Osobny test SSH z weryfikacją klucza hosta. Wykrywanie usług systemd i skryptów init.d, zapis wyboru lub ścieżki w profilu i sprawdzanie stanu procesu. Wybór istniejących plików. Przy zamykaniu można zapisać, odrzucić zmiany lub anulować. Automatyczna kopia i kontrola zapisu bez restartu CAM. Narzędzia systemowe → Otwórz folder łatek Emu (portable/output/). Zaktualizowano komunikaty o uprawnieniach do integracji dodatków i przesyłania folderów.

---

# OSCam Patch-Manager 3.3.1

Profile odbiorników, edytor FTP/FTPS/SFTP z szyfrowaną kopią i przywracaniem. Sterowanie jedną usługą CAM przez SSH (systemd lub init.d). Narzędzia systemowe ze Style Mix, Auto Backup i System Cleaner z kwarantanną.

---

# OSCam Patch-Manager 3.3.0

Osobne pliki EMU, sprawdzanie celu i kopia zapasowa przed zastąpieniem. oscam-emu-802.patch / oscam-emu-803.patch

EMU 803 · https://github.com/speedy005/oscam-emu-803.git

Wersja 3.3.0 zawiera funkcje wersji rozwojowej 3.2.10. Poprawiono tureckie teksty przycisku aktualizacji i skalowania interfejsu. Aktualizacja jest przeznaczona dla wersji 3.2.9.

---

# OSCam Patch-Manager 3.2.10

Odnów łatkę udostępnia cztery metody lokalne dla EMU 802 i 803. Klasyczna opcja 803 wybiera właściwe repozytorium nawet przy ustawieniu 802. Przypięte rewizje i własne gałęzie nie są przenoszone między źródłami. Kontrola wersji pozostaje aktywna.

---

# OSCam Patch-Manager 3.2.9

Tworzenie klasyczne i porównanie GitHub dla EMU 802 i 803 z kontrolą wersji. Większe okno z paskiem, procentami i dziennikiem na żywo. Po udanej instalacji można wybrać ponowne uruchomienie.

Nowe przyciski, komunikaty o postępie, błędy wersji i dziennik instalacji są dostępne we wszystkich ośmiu językach.

Pasek aktualizacji używa kontrastowego koloru motywu. Przyczyna błędu sprawdzania aktualizacji przy uruchomieniu pojawia się tylko raz.

---

# OSCam Patch-Manager 3.2.8

Kopiowanie dziennika i bieżącego stanu działa niezależnie. Sprawdzenie stanu i zmiana karty zachowują liczniki. Nie można kopiować ani wycinać tekstu źródłowego. Okno zapamiętuje rozmiar i położenie. W systemie Windows kopie profili trafiają do folderu Receiver-Sicherungen na dysku D:.

---

# OSCam Patch-Manager 3.2.7

Narzędzia odbiornika znajdują się przed przyciskiem Wybierz poprawkę. Można pobrać i skopiować liczniki OSCam bez nazw, adresów i kanałów. HTTPS obsługuje Digest i Basic na żądanie serwera. Osobne komunikaty dla TLS, HTTP 401 i HTTP 403. Po zapisaniu profilu dane logowania pozostają w pamięci. Logowanie przez lokalne HTTP i odświeżanie co 30 sekund wymagają wyraźnej zgody dla wybranego odbiornika. Zalecane HTTPS.

Kontrola na żywo odczytuje stan OSCam w XML i pomija końcowy dziennik CDATA. Diagnostyka pokazuje ścieżkę API, kod HTTP, typ treści i etap analizy. XML-OK potwierdza odczyt stanu. Kopiowane są jedynie anonimowe liczniki. HTTP nie szyfruje danych nawet z Digest. Używaj go tylko w zaufanej sieci lokalnej.

# OSCam Patch-Manager 3.2.6

Serdeczne podziękowania dla Delpiero za jego pomysły i nowe funkcje, które wprowadził w swojej modyfikacji!

- Zarządzaj profilami odbiorników, otwieraj WebIf w przeglądarce i sprawdzaj na żywo liczbę klientów i czytników. Dane logowania możesz zapisać w systemowym magazynie poświadczeń.
- Podgląd dziennika pokazuje tylko typy zdarzeń i liczbę ich wystąpień. Przed zmianami powstaje kopia zapasowa profili. Narzędzie czyszczące przenosi stare pliki tymczasowe do kwarantanny.
- Wygeneruj lokalny plik oscam.conf i otwórz bezpośrednio folder kompilacji.
- Sprawdź dzień tygodnia i wypróbuj Style Mix, cztery motywy Delpiero oraz Speedy005 Neon Green. Możesz podejrzeć i zapisać własny baner lub przywrócić oryginał.


---

# OSCam Patch-Manager 3.2.5

- Po weryfikacji pozostaje tylko najnowsza automatyczna kopia łatki. Przed usunięciem starszych kopii program sprawdza SHA-256 i ponownie odczytuje nową łatkę. InfoScreen pokazuje ścieżki, wyniki czyszczenia i kontroli ZIP.

# OSCam Patch-Manager 3.2.4

- Instalator sprawdza commit i drzewo źródeł tej wersji. Podpisane archiwum ZIP zawiera zweryfikowane źródła. Zależności Pythona nadal są sprawdzane na podstawie ustalonych skrótów.
- Poprawiono uprawnienia prywatnego katalogu stanu w systemie Linux. Przed podpisaniem sprawdzana jest nowa instalacja w systemach Linux i Windows.

# OSCam Patch-Manager 3.2.3

- Ekran informacji wyśrodkowuje powitanie, prawa autorskie, nagłówek, statystyki i postęp niezależnie od poprzedniego wpisu. Informacje systemowe zachowują oryginalne formatowanie, a zwykłe wpisy dziennika pozostają wyrównane do lewej.

# OSCam Patch-Manager 3.2.2

- Okno aktualizacji otwiera się na środku i ma rozmiar 800 × 600 pikseli logicznych, jeśli jest wystarczająco dużo miejsca. Można zmieniać jego rozmiar i przewijać listę zmian bez ukrywania przycisków.
- Więcej miejsca na napisy i przyciski w historii dzienników kompilacji, w narzędziu Patch Doctor, w odtwarzaczu muzyki i w ustawieniach uruchamiania.

# OSCam Patch-Manager 3.2.1

- Konsola pokazuje postęp, ostrzeżenia i wyniki z okien dialogowych. Kontrole zachowują historię. Przewiń w górę, aby przeczytać wcześniejsze wpisy, i wróć na dół, aby śledzić nowe. Rozpoznane dane logowania są maskowane. Tekst skaluje się wraz z interfejsem.
- Okno główne uruchamia się zmaksymalizowane. Przywróć je, aby zmienić rozmiar. F11 przełącza tryb pełnoekranowy.

# OSCam Patch-Manager 3.2.0

- Można zmieniać rozmiar głównego okna, porównania łatek, odtwarzacza muzyki i okien dialogowych. Paski przewijania zapewniają dostęp do elementów sterujących przy wysokim DPI. Pierwsze trzy okna zapamiętują rozmiar i położenie. F11 przełącza tryb pełnoekranowy głównego okna.

---

# OSCam Patch-Manager 3.1.9

- Wiersz praw autorskich pozostaje wyśrodkowany również po komunikacie [MUSIC].
- Zmiana skali nie przerywa już trzech zsynchronizowanych mignięć. Numer rewizji miga także po ukryciu banera. Po potwierdzeniu aktualności rewizji numer pozostaje czerwony, a komunikat zielony i pogrubiony.

---

# OSCam Patch-Manager 3.1.8

- Zwykły tekst, HTML i tekst sformatowany w konsoli mają wspólną skalę zgodną z interfejsem. Zachowano kolory, pogrubienie i symbole.
- Baner „Co dziś kompilujemy?” przewija się z paskiem postępu i można go ukryć w ustawieniach skalowania. Numer rewizji miga również po ukryciu banera.

---

# OSCam Patch-Manager 3.1.7

- Dla EMU 802/803 można wybrać zapisane repozytorium i zobaczyć gałąź docelową. Uprawnienia GitHub i ochronę gałęzi można sprawdzić na żądanie. Wysyłanie pozostaje zablokowane.
- Obie metody tworzenia łatek respektują wyciszenie i unikają podwójnych dźwięków. Anulowanie i brak różnic mają osobne sygnały. Oryginalne pliki WAV pozostają bez zmian.
- Skalowanie od 50 do 200% obejmuje istniejący i nowy tekst sformatowany w konsoli, wskaźniki rewizji i adaptacyjne okna dialogowe. Na małych ekranach poprawiono czytelność przycisków oraz wyrównano wysokość wierszy i odstępy.

---

# OSCam Patch-Manager 3.1.6

- Zakres skalowania wynosi teraz 50–200%. Automatyczne dopasowanie uwzględnia dostępny obszar, logiczne DPI i zawijanie wierszy. Okna dialogowe i przyciski na małych ekranach dopasowują się do tłumaczeń. Zapisana skala zostaje zachowana.
- Monitor systemu sprawdza speedy OSCam Emu New zaraz po speedy OSCam Emu.
- Efekty uwzględniają wyciszenie i głośność. Wyniki tworzenia łatek i aktualizacji są sygnalizowane bez powtórzeń. Test dźwięku jest dostępny we wszystkich sześciu językach.
- Operacje na łatkach używają oryginalnych plików WAV również bez interfejsu graficznego. Wyciszenie obejmuje odtwarzanie awaryjne. Automatyczna kontrola nie dodaje drugiego dźwięku startowego.

---

# OSCam Patch-Manager 3.1.5

- Pojedynczy nieudany test nie oznacza już braku sieci. Rozróżniane są przekroczenie czasu, brak Git, odmowa dostępu i niepotwierdzone wyniki.
- Brak autora jest oznaczony jako „Nie ustawiono”. Obie metody wpisują wtedy „unknown” w nagłówku. Zapisane nazwy pozostają bez zmian.
- Dziennik wskazuje metodę. Oba okna pokazują dostępność wariantów. „Stan łatki” wyświetla ostatni stan i nie tworzy pliku.
- Metoda klasyczna porównuje całe wybrane rewizje. Porównanie GitHub używa dwóch stałych gałęzi master i pomija .github, .gitlab oraz emu.

---

# OSCam Patch-Manager 3.1.4

- Po trzech zsynchronizowanych mignięciach numer potwierdzonej rewizji pozostaje czerwony, a komunikat stanu zielony. Cały wiersz jest pogrubiony.
- Informacje o pliku są pogrubione i wyróżnione kolorami. Rozmiar jest podawany w KiB z dwoma miejscami po przecinku.

---

# OSCam Patch-Manager 3.1.3

- Sprawdzanie rewizji nadal działa w tle. Dziennik wyświetla pierwszy wynik, a następnie tylko zmiany stanu lub rewizji.
- Po utworzeniu lub pobraniu łatki oraz po utworzeniu archiwum ZIP konsola wyróżnia kolorami rewizję OSCam-Emu, dokładny rozmiar w bajtach, nazwę pliku i pełną ścieżkę.

---

# OSCam Patch-Manager 3.1.2

- Przyciski konsoli wypełniają szerokość wiersza z równymi odstępami. Przyciski folderów i repozytoriów są wyrównane w czterech równych kolumnach. Szerokość uwzględnia tłumaczenia i skalę interfejsu.
- Potwierdzona rewizja OSCam jest zielona w konsoli i na wskaźniku stanu. Miga trzy razy na czerwono razem z „Co dziś kompilujemy?”, po czym pozostaje zielona. Jeden zegar steruje wszystkimi trzema elementami.
- Przenośne ścieżki i zapisane cele dla S3, S3-Speedy, NCam Bonecrew i S4. Czyszczenie usuwa tylko łatkę i ZIP. Git sprawdza lokalne zmiany. Kopiowanie i archiwizacja weryfikują wybrane rewizje.

---

# OSCam Patch-Manager 3.1.1

- Po aktualizacji interfejs czeka na zakończenie poprzedniego procesu. Pełny ekran, zapisana skala, czcionki i rozmiary przycisków są ustawiane tak jak przy ręcznym uruchomieniu.
- Domyślne katalogi robocze, wyniki i kopie łatek trafiają do `portable/workspaces`, `portable/output` i `portable/backups` w katalogu programu. Ścieżki względne odnoszą się do katalogu programu. Istniejące dane i dane logowania pozostają na miejscu.
- Numer rewizji i „Co dziś kompilujemy?” migają razem trzy razy dzięki jednemu zegarowi. Po każdym czerwonym błysku tylko potwierdzona aktualna rewizja wraca do zieleni. Bez porównania rewizja online pozostaje pomarańczowa.

---

# OSCam Patch-Manager 3.1.0

- Gdy zweryfikowane commity ze Streamboard i speedy OSCam Git są identyczne, aktualna rewizja OSCam jest wyświetlana na zielono. Stan lokalny jest podawany oddzielnie.
- Gdy Streamboard jest niedostępny, wyświetlana jest zweryfikowana rewizja online z speedy OSCam Git oraz informacja o braku możliwości porównania. Ostrzeżenie o braku synchronizacji pojawia się tylko dla dwóch różnych zweryfikowanych commitów.
- Rewizja i pytanie „Co dziś kompilujemy?” migają razem trzy razy we wszystkich sześciu językach.
- Obie metody zapisują `oscam-emu.patch` w katalogu danych aplikacji. Przed zastąpieniem pliku o innej zawartości aplikacja tworzy i sprawdza jego kopię zapasową w tym samym katalogu. Nagłówek, informacje o rewizji i kontrole pozostają bez zmian.
- Zaktualizowano nazwy przycisków i opisy w oknach „Utwórz łatkę” i „Odnów łatkę” we wszystkich sześciu językach. Rozmiar przycisków dostosowuje się do czcionki i długości tekstu.

---

# OSCam Patch-Manager 3.0.9

- Domyślny minimalny czas wyświetlania ekranu powitalnego skrócono z 22 do 2 sekund. Wszystkie wymagane kontrole przy uruchamianiu nadal są wykonywane w całości.
- Całkowicie usunięto SpeedyNitro.
- Usunięto narzędzie Speedy OSCam Build Tool.
- Podczas porządkowania stare pliki programu są usuwane tylko wtedy, gdy ich sumy kontrolne SHA-256 są zgodne z oryginalnymi. Pliki użytkownika, zmodyfikowane pliki i dowiązania symboliczne pozostają bez zmian.
- Wszystkie 201 testów automatycznych zakończyło się pomyślnie.

---

# OSCam Patch-Manager 3.0.8

- Okno potwierdzenia zamknięcia nie uruchamia już ruchomego paska zadań. Animacja końcowa rozpoczyna się dopiero po potwierdzeniu i zakończeniu zadań w tle.
- Większy suwak skalowania, wskazanie procentów podczas przeciągania i podgląd po zwolnieniu.

---

# OSCam Patch-Manager 3.0.7

- Większy odstęp pionowy między nagłówkiem sekcji tworzenia poprawek a pierwszym rzędem przycisków. Układ przycisków pozostaje bez zmian.

---

# OSCam Patch-Manager 3.0.6

- Komunikaty audio Qt revision i click są wyśrodkowane pod zakończeniem kontroli systemu, z różnymi kolorami i czcionką 14 pt. Błędy dźwięku pozostają w zwykłym dzienniku.
- Po potwierdzeniu wyjścia i zakończeniu zadań w tle tęczowy pasek wypełnia się od lewej do prawej, także przy wyłączonym dźwięku.

---

# OSCam Patch-Manager 3.0.5

- Pasek konsoli dopasowuje się do szerokości okna. Centrum sterowania, porównanie patchy, osiągnięcia i pomoc pozostają razem; przy wystarczającej szerokości wszystkie dziewięć przycisków mieści się w jednym wierszu.

---

# OSCam Patch-Manager 3.0.4

- Naprawiono wyjątek Qt podczas otwierania folderu programu i wyświetlania innych aktywności (import QPainter).

---

# OSCam Patch-Manager 3.0.3

- Wiersz praw autorskich oraz końcowy komunikat kontroli systemu są wyśrodkowane. Cztery standardowe komunikaty audio Qt dla info, login, start i success są ukryte; dźwięki oraz diagnostyka błędów pozostają.

---

# OSCam Patch-Manager 3.0.2

- Pomoc znajduje się w tym samym wierszu po osiągnięciach. Wszystkie dziesięć modułów centrum sterowania ma większy tekst, A−/A+, przywrócenie 16 pt, osobny zapis rozmiaru czcionki i przewijanie.

---

# OSCam Patch-Manager 3.0.1

- Centrum sterowania OSCam ma większą, regulowaną czcionkę (16 pt, A−/A+, 12–24 pt), elastyczne karty i zapis rozmiaru okna, maksymalizacji oraz czcionki. Osiągnięcia są obok porównania patchy; asystent AI usunięto z interfejsu.
- Kontrola systemu i rewizji rozpoczyna się zaraz po inicjalizacji. Pięć istniejących kontroli dostępności działa równolegle; wstępny podgląd mirrora jest dopuszczany po jednej sekundzie zamiast pięciu. Zsynchronizowane miganie nadal wymaga potwierdzonej rewizji i zakończonej kontroli systemu.

---

# OSCam Patch-Manager 3.0.0

- Większy tekst pomocy, regulacja rozmiaru tekstu oraz zapamiętywanie rozmiaru okna, maksymalizacji i czcionki.

---

# OSCam Patch-Manager 2.9.9

- Nowe centrum pomocy offline z 12 tematami w sześciu językach, wyszukiwaniem i automatycznym wyborem języka.

---

# OSCam Patch-Manager 2.9.8

- Wspólny menedżer dźwięków interfejsu, odtwarzanie awaryjne w Windows i Linux oraz test dźwięków.

---

# OSCam Patch-Manager 2.9.7

- Wspólny pasek postępu jest widoczny po uruchomieniu akcji. Usunięto automatyczne wartości 15% i 100%; rzeczywisty postęp ma pierwszeństwo.

---

# OSCam Patch-Manager 2.9.6

- Wcześniejszy start kontroli i równoległy, tymczasowy stan mirroru GitHub. Pełne potwierdzenie nadal wymagane.

---

# OSCam Patch-Manager 2.9.5

- Usunięto przycisk Speedy OSCam Build Tool. Pozostałe funkcje i zabezpieczenia bez zmian.

- Przycisk odnawiania otwiera okno stanu, bez odnawiania łatki.

---

# OSCam Patch-Manager 2.9.4

- Przegląd ścieżek wskazuje konflikty katalogów i pozwala otwierać istniejące foldery oddzielnie, bez zmiany konfiguracji.

---

# OSCam Patch-Manager 2.9.3

- Oddzielna informacja o lokalnej bazie jest teraz wyświetlana pogrubioną pomarańczową czcionką 26 px.

---

# OSCam Patch-Manager 2.9.2

- Bezpośredni dostęp do katalogu programu i niezależne porównanie lokalnego commita z ostatnim zweryfikowanym HEAD online.

---

# OSCam Patch-Manager 2.9.1

- Kompaktowy zielony wskaźnik rewizji z rozróżnieniem weryfikacji online. Trzy zsynchronizowane mignięcia, przywrócone kolory konsoli i pionowy układ przycisków.
- Nowy podgląd ścieżek tylko do odczytu: oddzielnie katalog programu i rzeczywiste ścieżki danych.

---

# OSCam Patch-Manager 2.9.0

- Nowa lokalna diagnostyka Git: stan katalogu i HEAD oddzielnie od ostatniej kontroli online. Jasny komunikat o braku repozytorium. Bez checkoutu i zmian metod.

---

# OSCam Patch-Manager 2.8.9

- Przywrócono animację startową również dla zweryfikowanej bazy online bez lokalnej kopii roboczej. Rewizja online pozostaje niebieska, a brak lokalnej bazy widoczny; kontrole bez zmian.

---

# OSCam Patch-Manager 2.8.8

- Okno wyboru metody pokazuje osobno ostatnio zweryfikowaną bazę online i lokalny HEAD oraz umożliwia ponowną kontrolę. Bez automatycznego wyboru lub zmiany bazy.

---

# OSCam Patch-Manager 2.8.7

- Neutralna informacja, gdy zweryfikowano bazę online, ale brak lokalnej kopii roboczej. Kontrole Git bez zmian.

---

# OSCam Patch-Manager 2.8.6

- Przycisk EMU 802/803 otwiera widok tylko do odczytu z lokalnym HEAD, drzewem i znanymi tagami archiwum. Bez przesyłania.

---

# OSCam Patch-Manager 2.8.5

- Lokalne porównanie zgodne z GitHub zapisuje teraz oscam-emu.patch we wspólnym katalogu danych użytkownika. Kopie zapasowe pozostają aktywne.

---

# OSCam Patch-Manager 2.8.4

- Lokalne porównanie zgodne z GitHub zapisuje oscam-emu.patch i tworzy kopię zapasową poprzedniego pliku, jeśli się różni. Dotychczasowa metoda pozostaje bez zmian.

---

# OSCam Patch-Manager 2.8.3

- Wybór dotychczasowej metody lub lokalnego porównania zgodnego z GitHub. Dotychczasowy nagłówek ze zweryfikowanymi commitami i drzewem, bez przesyłania ani uruchamiania workflow.

---

# OSCam Patch-Manager 2.8.2

- Stan upstream w oknie dialogowym, osobne liczniki commitów, poprawny kierunek porównania i krótsze przyciski. Bez automatycznej synchronizacji.

---

# OSCam Patch-Manager 2.8.1

- Skróty porównania i synchronizacji forka dla zweryfikowanego właściciela, z ręcznym potwierdzeniem na GitHub.

---

# OSCam Patch-Manager 2.8.0

- Zapamiętywanie ustawień Actions, opcjonalny token w Menedżerze poświadczeń Windows, ponowna instalacja przypiętych zależności i podpisana aktualizacja delta.

---

# OSCam Patch-Manager 2.7.9

- Wydanie konserwacyjne testujące podpisaną aktualizację z 2.7.8 do 2.7.9. Bez zmian funkcji ani klucza.

---

# OSCam Patch-Manager 2.7.8 (2026-12-25)

- **Zmiana klucza podpisu:** wersja 2.7.8 korzysta z nowego klucza publicznego Ed25519. Aktualizacja z 2.7.7 i starszych wersji wymaga jednorazowej, ręcznej i zweryfikowanej instalacji. Weryfikacja podpisów pozostaje aktywna.
- **GitHub Actions: domyślny tryb publiczny.** Dostęp do opublikowanych plików przez dotychczasowy mechanizm pobierania i sprawdzanie stanu publicznych workflow bez konta GitHub ani tokenu. Żądania publiczne nie mogą uruchamiać workflow.
- **Opcjonalny tryb deweloperski.** Uprawnieni deweloperzy mogą wybrać repozytorium i gałąź, jawnie uruchamiać istniejące workflow za pomocą własnego tokenu i monitorować je na podstawie potwierdzonego ID. Token nie jest dołączany ani zapisywany przez okno dialogowe.
- Lokalne funkcje kompilacji, pobierania i przesyłania pozostają bez zmian. Wszystkie 27 testów offline zakończyło się pomyślnie. Wersja 2.7.8 jest przygotowywana do podpisania.

---

# OSCam Patch-Manager 2.7.7 (2026-12-23)

- **Oficjalna aktualizacja 2.7.4 → 2.7.7.** Bezpośrednia aktualizacja za pomocą wbudowanego narzędzia zachowuje profile, ustawienia i dane logowania. Do nowej instalacji służy pełny podpisany pakiet.
- **Utwórz łatkę** tworzy łatkę Git w wariancie Standard, również dla plików binarnych. Program sprawdza zastosowanie łatki, zgodność całego drzewa docelowego oraz możliwość cofnięcia zmian.
- Automatyczny nagłówek zawiera identyfikatory obu commitów. Pola autora i adresu e-mail pozostają dostępne. Łatka zachowuje wygenerowaną nazwę w katalogu uruchomionego programu. Dziennik pokazuje pełną ścieżkę.
- **Odśwież patch**, **Speedy 802** i **Speedy 803** pozostają wyłączone. Można tworzyć wyłącznie łatki Standard.

---

# OSCam Patch-Manager 2.7.6 (2026-12-23)

- Wersja testowa standardowych poprawek Git z automatycznym nagłówkiem.

---

# OSCam Patch-Manager 2.7.4 (2026-12-21)

- W systemach Windows i Linux podczas wysyłania do GitHub program sprawdza gotową łatkę r12082 bez ponownego stosowania dodatków takich jak oscam-cccam-emu.patch.
- Przed wspólnym wysłaniem program sprawdza obie gałęzie oddzielnie. Wariant Standard pozostaje bez rozszerzeń Speedy. Speedy 802 nie zawiera dodatkowych zmian TVCAS/Conax, a Speedy 803 je zachowuje. Wybrany styl WebIF zostaje zachowany.

---

# OSCam Patch-Manager 2.7.3 (2026-12-21)

- W systemie Windows aplikacja i katalog roboczy Git lub klon tymczasowy mogą być na różnych dyskach. Git nadal musi potwierdzić dokładny katalog główny repozytorium.
- Po synchronizacji, zmianie rewizji, wykonaniu git pull lub utworzeniu łatki program ponownie porównuje lokalny commit ze zweryfikowanym źródłem. Ostrzeżenie pozostaje widoczne, jeśli historia jest inna.
- Monitor systemu pomija urządzenia pętli zwrotnej Linux i ich partycje.
- Po upływie czasu oczekiwania na blokadę pliku w systemie Windows program zamyka oczekujący uchwyt i zgłasza przekroczenie limitu czasu. Istniejąca blokada pozostaje aktywna.
- W systemie Windows kopia zapasowa projektu używa sumy kontrolnej oryginalnych bajtów pliku. Porównanie podglądu z archiwum zachowuje końce wierszy CRLF i dane binarne. Migracja zachowuje też każdy bajt istniejących plików ZIP, poprawek i ustawień.
- Edytor, weryfikacja, kopie lokalne i eksport ZIP używają ostatniej poprawki z folderu danych użytkownika również po zmianie wersji EMU lub stylu WebIF. Edytor chroni nowsze poprawki przed nadpisaniem.
- Wybór jest zapisywany. Wersja standardowa zawiera wymaganą poprawkę formularza WebIF bez dodatków Speedy. Własny CSS jest opcjonalny dla obu wersji Speedy.

Standardowa · Oryginalny EMU 802 z oscam-mirror bez lokalnych rozszerzeń, z oryginalnym CSS.

Speedy EMU 802 · Wspólne rozszerzenia bez dodatkowego emulatora TVCAS/Conax. Oryginalny czytnik Conax pozostaje.

Speedy EMU 803 · Wspólne rozszerzenia i dodatkowy emulator TVCAS/Conax.

Obie wersje Speedy zawierają import CCcam.cfg i edytor WebIF, rejestrowanie ECM/CW, ECMBIN z ikoną, zmienioną diagnostykę plików i inicjalizację muteksu także bez Stream Relay.

Kod Nagra-Tiger jest już w czytniku OSCam r12081. Jego dołączenie zależy od kompilacji. Kart i urządzeń nie testowano.

Sprawdzone gałęzie Speedy dla r12081 różnią się tylko EMU_VERSION. Wpływa to na wyświetlaną wersję, dziennik i numer seryjny czytnika. Nie potwierdzono dodatkowych poprawek ani lepszej zgodności.

- Dla r12082 oba źródła Git muszą być zgodne. Przed przeniesieniem zweryfikowanej poprawki program sprawdza zmienione pliki czytników i testów, wiersz wersji i poprzedni commit.

Na właściwej bazie OSCam r12082 polecenie GNU `patch --fuzz=0` zastosowało wszystkie 1001 fragmentów zmian w pięciu kombinacjach łatek bez przesunięć wierszy ani odrzuconych fragmentów. Archiwalna łatka z wersji 2.7.2 dla r12081 pasowała dokładnie do r12081. Na r12082 próba z domyślnymi ustawieniami GNU patch wykazała `fuzz 2` w pliku `globals.h`, ponieważ zmienił się wiersz kontekstu `CS_VERSION`. Git i ścisła weryfikacja odrzuciły łatkę. Jeśli baza jest inna, wygeneruj łatkę ponownie dla właściwego commitu.

---

# OSCam Patch-Manager 2.7.2 (2026-12-21)

- Lista rewizji OSCam korzysta z gałęzi master. Zapisane lub wklejone commity spoza jej historii są odrzucane przed zmianą rewizji.
- AutoFix obsługuje sprawdzoną gałąź master oscam-mirror dla r12081. Dla zaktualizowanych gałęzi Speedy emu-802 i emu-803 program sprawdza dokładny commit, bazę OSCam i drzewo Git.

---

# OSCam Patch-Manager 2.7.1 (2026-12-21)

- AutoFix rozwiązuje konflikty w czterech plikach dla OSCam r12081 z gałęzią Speedy `master` (EMU 802 i 803). Niezgodne źródło lub nieznany konflikt nadal zatrzymuje tworzenie poprawki.
- Przeładowanie czytników zachowuje obsługę błędów OSCam. ECMBIN jest przeładowywany dopiero po pomyślnej wymianie listy czytników. WebIF zapisuje konfigurację przed ponownym uruchomieniem czytników i koduje znaki specjalne w wyświetlanym tekście.
- Skrypty startowe Windows używają CRLF, sprawdzają wersję Pythona (3.10–3.15) i przekazują argumenty z dowolnego katalogu roboczego. Instalator akceptuje ścieżki w cudzysłowie.

---

# OSCam Patch-Manager 2.7.0 (2026-12-18)

- W oknach wyboru plików i folderów Qt używa ikony komputera w formacie PNG, jeśli jest dostępna w motywie hicolor. Zapobiega to ostrzeżeniom o buforze SVG w WSLg.
- Instalator Windows używa krótkich ścieżek tymczasowych dla Pythona i pip. Najpierw sprawdza, czy długość ścieżki docelowej pozwoli przywrócić poprzednią wersję.
- Program uruchamiający i instalator sprawdzają biblioteki graficzne, w tym QtMultimedia i w systemie Linux także PulseAudio. Instalator weryfikuje sumę SHA256 całej listy pakietów i sprawdza nowe środowisko przed zamianą. CLI obsługuje też `doctor --strict --gui`.
- Polecenie CLI `doctor --strict` sprawdza, czy wersja Git to co najmniej 2.40, i testuje oba tryby scalania. Diagnostyka odróżnia armv8l od ARM64.
- Dla zweryfikowanych źródeł OSCam r12079 ze Speedy i Mirror wersje EMU 802 i 803 powstają bez podwójnej integracji CCcam. Oba szablony WebIF zostają zachowane. Nieznane konflikty nadal przerywają proces.
- Ręczny wybór EMU sprawdza jednocześnie repozytorium, gałąź i commit. Nagłówki łatek nie zależą od języka interfejsu. Poprawiono tworzenie i przywracanie kopii projektu w systemie Windows oraz kontrast komunikatów o błędach na pasku postępu.
- Wiersz poleceń (CLI) działa bez środowiska graficznego. W centrum sterowania OSCam narzędzie Patch Doctor sprawdza poprawki na podstawie zatwierdzeń, obiektów Git i sum SHA256 bez zmiany plików źródłowych.
- Okno główne i centrum sterowania dopasowują się do ekranu. W WSLg ikona komputera korzysta z wariantu PNG w zgodnych motywach hicolor, aby uniknąć ostrzeżeń o buforze SVG.
- W Ubuntu 22.04 kontrola przy uruchamianiu rozpoznaje pakiet libxkbfile1. Nadal wymagany jest Git w wersji co najmniej 2.40, który przejdzie oba testy scalania.
- Dodano blokady zależności SHA256 dla platform i wersji Pythona; instalacja wymaga hashy i wyłącznie pakietów binarnych.
- Instalator przygotowuje osobne środowisko wirtualne, sprawdza je przed aktywacją, zachowuje poprzednie jako kopię zapasową i odzyskuje przerwane migracje z trwałego dziennika.
- Ustawienia użytkownika, kopie zapasowe i istniejące programy startowe są zachowywane. Niebezpieczne symlinki, błędne blokady, brak miejsca lub niebezpieczne uprawnienia powodują bezpieczne przerwanie.
- Jeśli ustawienia zmienią się podczas odczytu, podgląd zgłasza konflikt i zachowuje zapisane zmiany.

---

# OSCam Patch-Manager 2.6.1 (2026-12-14)

- Podczas przygotowywania wspólnego wysyłania EMU 802 i 803 program zachowuje zakończenia wierszy w plikach Git również w systemie Windows. Nadal wykrywa różnice między wyeksportowanymi plikami a drzewem Git.
- Live Auto-Fix rozpoznaje znane konflikty w gałęziach Speedy master i Mirror master dla r12076 i r12077 niezależnie od języka komunikatów Git. Własne ustawienia diff nie wpływają już na tworzenie łatek. Wszystkie 14 podpisanych reguł i kontrole pochodzenia pozostają bez zmian.
- Po ponownym uruchomieniu i aktualizacji diody LED stanu systemu zachowują wybrany tryb wyłączenia lub stałego świecenia oraz ustawiony odstęp między mignięciami. Jeśli zapis się nie powiedzie, suwak wraca do ostatniej zapisanej wartości.
- Po uruchomieniu programu numer rewizji i powitanie migają razem dokładnie trzy razy. Każdemu rozbłyskowi towarzyszy krótki dźwięk. Zmiana języka nie powoduje ponownego odtworzenia sygnałów.
- Zmiana motywu zachowuje ustawienia dźwięku startowego, głośność i profile dźwiękowe. W systemie Windows odtwarzanie muzyki w tle jest wznawiane od zapisanej pozycji we właściwym utworze, również w przypadku ścieżek zapisanych przez starsze wersje.

---

# OSCam Patch-Manager 2.6.0 (2026-12-13)

- Tworzenie łatek dla r12077 obsługuje speedy005/master, emu-802, emu-803 i oscam-mirror/master. EMU 802 i 803 zachowują poprawki CacheEx także z własnym arkuszem CSS WebIF.
- Kontrola Git odróżnia opóźnienie synchronizacji od rozbieżnych historii. Niezweryfikowane kombinacje pozostają zablokowane.
- Czyszczenie wskazuje pliki i foldery, blokuje równoczesne operacje i wyświetla wynik tylko raz. Jeśli ponowne utworzenie łatki się nie powiedzie, poprzednia łatka i kopia .alt pozostają bez zmian.

---

# OSCam Patch-Manager 2.5.9 (2026-12-13)

- Podczas tworzenia łatki i lokalnego repozytorium Git każdy wpis dziennika pojawia się tylko raz.
- Pasek postępu poprawnie wyświetla wartości procentowe podczas operacji Git i przesyłania plików.
- Przy wspólnym przesyłaniu EMU 802 i 803 program rozpoznaje zweryfikowane źródła Speedy i Mirror od r12073 do r12076, z arkuszem CSS dla WebIF lub bez niego. Nie stosuje ponownie zintegrowanych rozszerzeń CCcam.

---

# OSCam Patch-Manager 2.5.8 (2026-12-13)

- Tworzenie poprawek dla EMU 802 i 803 obsługuje zweryfikowane źródła speedy005/master i oscam-mirror do rewizji r12076. Zachowano zmiany WebIF dotyczące HTTP keep-alive. Nieznane konflikty przerywają tworzenie poprawki.
- Wybrana gałąź EMU jest przypisana do właściwego repozytorium. W przypadku niezgodności wersji dotychczasowa poprawka i jej kopia zapasowa pozostają bez zmian.
- Kontrola systemu i panel monitorowania dokładniej rozpoznają Windows 11. Główne okno dziennika ukrywa wewnętrzne komunikaty diagnostyczne dotyczące układu i kliknięć. Wszystkie komunikaty Git i kompilatora pozostają widoczne.

---

# OSCam Patch-Manager 2.5.7 (2026-12-13)

- Live Auto-Fix rozpoznaje zweryfikowany kod źródłowy oscam-mirror/oscam-emu dla r12076. Trzy nowe reguły rozwiązują konflikty w WebIF, CCcam i rejestrowaniu ECM wyłącznie dla sprawdzonych wersji kodu. Zachowano wszystkie jedenaście dotychczasowych reguł. Nieznane konflikty zatrzymują tworzenie łatki.
- Automatyczna kontrola Git wykrywa nowe zatwierdzenia nawet przy tym samym numerze rewizji OSCam. Rozróżnia błędy DNS, sieci, przekroczenia czasu i pobierania danych.
- Automatyczne tworzenie i odświeżanie łatek EMU 802 i 803 dla r12076 działa z arkuszem CSS dla WebIF lub bez niego. Po potwierdzeniu program sprawdza w tle zastosowanie łatki, drzewo docelowe, cofnięcie zmian i kompilację próbną.
- Kontrola obejmuje 68 plików funkcjonalnych. W razie konfliktu, zmiany źródła lub nieudanej weryfikacji poprzednia łatka i kopia zapasowa pozostają nienaruszone. Aktualizacje zachowują własne łatki i ustawienia użytkownika. Przy uruchomieniu ustawienie diod LED jest odczytywane bez ponownego zapisu.
- Seasonal Effects & Holiday Edition oferuje osiem motywów z autorską grafiką i przetłumaczonymi życzeniami. Program zapamiętuje wybór według daty, wybór ręczny lub wyłączenie efektów. Podczas tworzenia łatki animacje są wstrzymane.
- Kontrastowe kolory dziennika dostosowują się do jasnych i ciemnych motywów. Komunikaty i błędy zachowują znaczniki czasu i puste wiersze. Okna dialogowe, podpowiedzi i informacje o postępie są dostępne w sześciu językach. Diagnostyka Git i kompilatora pozostaje bez zmian.

# OSCam Patch-Manager 2.5.6 (2026-12-12)

- Naprawiono awarię podczas uruchamiania w systemie Windows po samodzielnej instalacji z pełnego ZIP-a. Przy braku opcjonalnej lokalnej Build Station przycisk Build Tool używa dołączonego programu uruchamiającego.
- Trzy projekty reguł obejmują odtworzony konflikt przy scalaniu importu EMU z mirrora OSCam r12049 z r12073. Weryfikują dokładne commity, drzewa źródłowe, bazę scalania, etapy Git i wyniki.
- Zgłoszony konflikt odtworzono dokładnie dla commitu bcce1a42 z gałęzi master mirrora. Zgodne są całe drzewo konfliktu i wszystkie trzy etapy Git. Inne commity są odrzucane nawet przy identycznych etapach Git.

# OSCam Patch-Manager 2.5.5 (2026-12-12)

- Live Auto-Fix obsługuje dwa zweryfikowane historyczne wzorce konfliktów WebIF dla EMU 802 i 803. Nieznane konflikty nadal przerywają tworzenie patcha.
- Dziennik konfliktów podaje adres URL źródła bez danych logowania, gałąź, wybrany commit i bazę scalania Git.
- Można bezpośrednio wybrać niezależnie zweryfikowane stany gałęzi EMU 802 i 803 dla r12073. Kontrola pochodzenia nadal odrzuca niezweryfikowane commity.

# OSCam Patch-Manager 2.5.4 (2026-12-11)

- Patch Manager wymaga Git 2.40 lub nowszego i sprawdza oba wymagane tryby scalania. Automatycznie wybiera zgodną instalację. Jeśli takiej nie ma, program uruchamiający proponuje instalację lub aktualizację Git po potwierdzeniu.
- W Ubuntu 22.04 program uruchamiający sprawdza skonfigurowane źródła APT i wyjaśnia dalsze kroki, jeżeli dostępne są tylko starsze wersje Git.

# OSCam Patch-Manager 2.5.3 (2026-12-08)

- W ustawieniach można wprowadzić, sprawdzić, wymienić i usunąć osobny token szczegółowy dla OSCam Git Sync. Zweryfikowane tokeny są przechowywane wyłącznie w systemowym magazynie poświadczeń.
- Nakładanie patchy rozdziela pobieranie obiektów Git od pobrania plików do katalogu roboczego. Znane konflikty można rozwiązać przy użyciu podpisanego archiwum reguł. OSCam Git Sync jest zastrzeżony dla zweryfikowanego konta dewelopera.
- OSCam r12073 jest obsługiwany dzięki zweryfikowanemu rozwiązaniu konfliktów w trzech plikach. Zachowano nową inicjalizację priorytetu nice z projektu źródłowego i rejestrowanie ECM.
- Zweryfikowane rozwiązywanie konfliktów WebIF obsługuje również OSCam r12065. Sprawdza etapy konfliktu Git, tryby plików i wynikowy obiekt blob niezależnie od numeru rewizji. Nieznany konflikt przerywa tworzenie patcha.

---

# OSCam Patch-Manager 2.5.2 (2026-12-08)

- Aktualizator online pobiera pliki, weryfikuje podpisy, tworzy kopie zapasowe, instaluje aktualizacje i wycofuje zmiany w tle. Interfejs pozostaje responsywny i wyświetla postęp pobierania. Test online w systemie Windows potwierdził ponowne uruchomienie i kontrolowane przerwanie po przekroczeniu limitu czasu.

---

# OSCam Patch-Manager 2.5.1 (2026-12-08)

- Dodano pliki dla obszaru tworzenie i stosowanie łatek (`oscam_patch_addons/oscam-r12064-webif-resolution.patch`).
- Zmiany w obszarze tworzenie i stosowanie łatek (`oscam_source_integration.py`, `patch_operations.py`).

---

# OSCam Patch-Manager 2.5.0 (2026-12-08)

- Automatyczne tworzenie patchy obsługuje OSCam r12064 z EMU 802 i 803. Sprawdzone rozwiązanie konfliktu WebIF zachowuje zapis czytników, kodowanie danych i odpowiedzi API z upstreamu oraz import CCcam, rejestrowanie ECM i ECMBIN.
- Limit czasu pełnego klonowania Streamboard wynosi teraz 120 sekund.

---

# OSCam Patch-Manager 2.4.9 (2026-12-08)

- Domyślnie wyłączona opcja „Dołącz styl WebIF do patcha” dodaje wybrany CSS z GitHuba lub pliku lokalnego podczas tworzenia lub odnawiania zwykłego patcha EMU 802/803. Ustawienie jest zapisywane w config.json.
- Z WebIF Styles usunięto podmianę CSS w źródłach oraz wybór katalogu źródłowego i wariantu OSCam/EMU.
- WebIF Styles wczytuje CSS z GitHuba i z lokalnych plików. Profile odbiorników obsługują FTP, FTPS i SFTP, chronione hasła, zaszyfrowane kopie i opcjonalną aktywację przez httpcss.
- Profile odbiorników można tworzyć, edytować, duplikować i usuwać. Interfejs pokazuje ich liczbę i przywraca ostatnio wybrany profil przy następnym uruchomieniu.
- Maksymalizowany podgląd HTML/CSS pokazuje Stan, Czytniki, Usługi, Konfigurację i Dzienniki dla stylów GitHub i lokalnych plików CSS. Osadza banery, blokuje połączenia zewnętrzne i działa bez JavaScript.
- Programy startowe Windows, Linux i WSL2 sprawdzają Python, Git i zależności aplikacji. Brakujące pakiety są instalowane po potwierdzeniu. WebEngine używa tej samej wersji poprawkowej co Qt.
- Podpisane aktualizacje synchronizują zainstalowany plik wersji i zachowują wykonywalność skryptów startowych. Wycofanie aktualizacji przywraca poprzedni plik wersji.
- Pierwsze uruchomienie w systemie Windows używa krótszych ścieżek do środowiska Pythona i plików tymczasowych pakietów, dzięki czemu Qt WebEngine można zainstalować bez zmiany ustawienia długich ścieżek.
- Wszystkie sposoby uruchamiania sprawdzają zależności przed otwarciem interfejsu, także bezpośrednio przez Python i po aktualizacji. Moduły, których nie można zaimportować, można naprawić po potwierdzeniu.
- Wybór folderu odbiornika wykrywa dostępne przez FTP lub SFTP standardowe katalogi OSCam, iCAM i EMU. Nadal można wskazać własną ścieżkę, a wysłanie CSS wymaga potwierdzenia katalogu docelowego.
- Profile odbiornika pokazują, czy hasło jest zapisane. Puste pole zachowuje zapisane hasło. Okno WebIF Styles można powiększać i maksymalizować.
- Profile odbiorników i wybory WebIF Styles są zapisywane w config.json. Istniejące profile są importowane, a hasła pozostają w systemowym magazynie poświadczeń. Błędy FTP wskazują etap, który się nie powiódł. Serwery bez MLSD mogą użyć LIST.
- Ścieżki katalogów odbiornika są akceptowane z końcowym ukośnikiem i bez niego. FTP i SFTP używają ujednoliconych ścieżek do konfiguracji, przesyłania plików i kopii zapasowych.
- Testy FTP i SFTP na odbiorniku potwierdziły wysyłanie CSS, szyfrowane kopie zapasowe, httpcss oraz przywracanie bajt po bajcie w osobnych katalogach testowych. OSCam nie został ponownie uruchomiony.

---

# OSCam Patch-Manager 2.4.8 (2026-12-08)

- Spójne ikony o wysokim kontraście na przyciskach w oknie głównym i oknach dialogowych. Ikony skalują się z interfejsem i pozostają czytelne w jasnych i ciemnych motywach oraz po najechaniu kursorem.

---

# OSCam Patch-Manager 2.4.7 (2026-12-07)

- Nowy przycisk przed opcją Skalowanie pokazuje aktywną wersję EMU. Zapisany wybór 802 lub 803 obowiązuje podczas tworzenia i odnawiania patcha. Domyślna pozostaje wersja 803. Obie wersje zawierają lokalne rozszerzenia OSCam.
- Kopiuj patch do S3 tworzy kopię zapasową istniejącego patcha S3 i kopiuje ostatni utworzony patch. Zmianę wersji z ponownym uruchomieniem, operacje na patchach, drzewa docelowe oraz kopię zapasową i kopiowanie do S3 sprawdzono w Windows i Linuksie.
- Pliki patchy GitHub dla EMU 802 i 803 są zarządzane oddzielnie. Tylko przesłanie wersji 803 aktualizuje również dotychczasowe łącze domyślne. Pobieranie online oferuje obie wersje i sprawdza wersję, kompletność oraz format diff.
- Przesyłanie źródeł do GitHuba sprawdza EMU 802 i 803 względem tej samej bazy OSCam. Po potwierdzeniu aktualizuje atomowo obie gałęzie źródłowe. Przepływ tworzy trzy pliki patchy, a przesyłanie zachowuje master i domyślne łącza pobierania.
- Weryfikacja pochodzenia rozpoznaje zintegrowaną rewizję OSCam także po commitach zmieniających wyłącznie przepływy GitHub. Starsze rewizje i niezweryfikowane zmiany kodu nadal są odrzucane.
- Tworzenie patchy, przesyłanie źródeł i przepływ GitHub porównują Streamboard z kopią GitHub i używają tej samej zweryfikowanej aktualnej bazy OSCam dla obu wersji EMU. Nieaktualna, rozbieżna lub niemożliwa do zweryfikowania baza blokuje przesyłanie. Zmiana źródła przed wysłaniem z przepływu pozostawia dotychczasowe pliki patchy.
- Tworzenie patchy dla OSCam r12049 automatycznie rozwiązuje zweryfikowany konflikt WebIF, zachowując mechanizm kodowania znaków ze źródła i wszystkie sześć pól logowania ECM. Nieznane stany plików nadal są odrzucane. Obie wersje EMU zastosowano i skompilowano z SSL oraz bez SSL.

---

# OSCam Patch-Manager 2.4.6 (2026-12-06)

- Naprawiono rozbieżność drzewa docelowego podczas stosowania łatki w systemie Windows. Indeks Git przejmuje tryby plików, także nowych, bezpośrednio z łatki. Dokładna weryfikacja drzewa docelowego pozostaje włączona.
- Łatki Standard i EMU pomyślnie utworzono i zastosowano w systemach Windows i Linux. W każdym przypadku uzyskane drzewo Git było zgodne z oczekiwanym drzewem docelowym.

---

# OSCam Patch-Manager 2.4.5 (2026-12-06)

- Naprawiono awaryjny odczyt konfiguracji JSON podczas tworzenia łatki. Lokalny import `json` mógł przerwać operację przed zapisaniem pliku `oscam-emu.patch`.
- Poprawiono komunikat końcowy interfejsu. Po niepowodzeniu interfejs nie zgłasza sukcesu, nie ustawia postępu na 100% ani nie próbuje otworzyć brakującej łatki.

---

# OSCam Patch-Manager 2.4.4 (2026-12-06)

- Sześć nowych ustawień globalnych w sekcji **Config → Global → Logging** interfejsu WebIF w r12034. OSCam zapisuje je w sekcji `[global]` pliku `oscam.conf`.
- **Rejestrowanie ECM/CW.** Opcje `Ecmcw log dir`, `Record ecm start byte` i `Record ecm end byte` określają katalog wyjściowy i zakres bajtów ECM zapisywanych w plikach tekstowych.
- **Czytnik ECMBIN.** Opcje `Bin folder`, `Ecmbin start byte` i `Ecmbin end byte` określają katalog plików binarnych i zakres bajtów. Zmiany zaczynają obowiązywać po ponownym wczytaniu czytników.
- Rejestrowanie EMM nadal korzysta z istniejącego ustawienia `emmlogdir` i tej samej ścieżki wyjściowej.
- Automatyczna integracja łatki CCcam-WebIF przeszła testy tworzenia i ponownego generowania w Qt bez powielania zmian. Warianty Standard, EMU i AIO przeszły testy przez HTTP, a wariant SSL przeszedł test przez HTTPS.
- Menu plików pokazuje CCcam.cfg, jeśli obsługa importu została wkompilowana. Otwieranie i zapisywanie pliku w katalogu konfiguracji OSCam wymaga danych logowania do WebIF. Tryb tylko do odczytu blokuje zapis.

---

# OSCam Patch-Manager 2.4.3 (2026-12-06)

- Zmiany w obszarze ekran startowy (`dialogs_splash.py`).
- Zmiany w obszarze tworzenie i stosowanie łatek (`oscam-emu.patch`, `oscam_patch_addons/README.md`, `oscam_patch_addons/preimages.pack`, `oscam_source_integration.py`).
- Dodano pliki dla obszaru tworzenie i stosowanie łatek (`oscam_patch_addons/oscam-cccam-webif.patch`).

---

# OSCam Patch-Manager 2.4.2 (2026-12-06)

- Zmiany w obszarze dokumentacja (`README.md`).

---

# OSCam Patch-Manager 2.3.9 (2026-12-06)

- Ekran startowy pokazuje bieżącą wersję z `APP_VERSION` we wszystkich sześciu motywach. W Matrix wiersz z wersją zachowuje położenie i kolory. W Nebuli ruchome logo go nie zasłania.

---

# OSCam Patch-Manager 2.3.8 (2026-12-06)

## OSCam r12034 i EMU 803

- Generator automatycznie integruje obsługę TVCAS/Conax oraz import CCcam.cfg z wybranym kodem OSCam dzięki scalaniu trójstronnemu Git. Rozpoznaje już obecne zmiany i w razie konfliktu zachowuje ostatnią zweryfikowaną łatkę.
- EMU przechodzi z wersji 802 na 803 po poprawnym zastosowaniu obu łatek. Generator porównuje wynik zastosowania łatki z oczekiwanym drzewem Git przed zastąpieniem pliku wynikowego.
- Import CCcam.cfg można włączyć w konfiguracji globalnej. Po ponownym wczytaniu czytników skonfigurowane limity ponownych połączeń obejmują zaimportowane czytniki C.

## Podpisane aktualizacje aplikacji

- Przed instalacją aktualizator sprawdza podpis manifestu SHA256, sumę SHA256 archiwum ZIP i jego podpis przy użyciu wbudowanego klucza publicznego Ed25519. Używa zgodnego pakietu różnicowego albo pełnego podpisanego archiwum ZIP.
- Podpisane listy usuwania dotyczą określonej wersji wyjściowej i usuwają tylko dozwolone pliki, których treść się nie zmieniła. Po błędzie instalacji wycofanie aktualizacji przywraca usunięte i zastąpione pliki.

---

# OSCam Patch-Manager 2.3.7

## OSCam r12033 – Integracja kodu źródłowego i przesyłanie do GitHuba

- Automatyczne scalanie trójstronne zachowuje zmiany kodu upstream i modyfikacje EMU. Zweryfikowane odwołania obsługują przetestowany przypadek niezależnych historii Git; konflikty bezpiecznie przerywają integrację.
- Stosowanie poprawek i przesyłanie weryfikują dokładne drzewo źródeł i commit bazowy. Zachowywane są historia OSCam, README, baner i przepływy pracy GitHub; przy identycznych drzewach pomijane jest zbędne przesyłanie lub uzupełniana jest brakująca historia.
- Poprawiono zakończenia linii Git, negocjację TLS i obsługę żądań WebIF z ograniczonym czasem oczekiwania. Limit żądań EMU: 204800 bajtów.
- Zweryfikowano GUI Windows, kompilacje standardowe i CacheEX-AIO, pięć testów bezpieczeństwa przesyłania oraz przesłanie produkcyjne z niezależną weryfikacją. Rewizja `2.26.12-12033-802`; rozmiar poprawki zmniejszono z około 456 KB do 364,76 KB.

## Okno aktualizacji

- Przewijane okno pobiera z GitHuba informacje o wydaniu w języku programu. Gdy brakuje tłumaczenia, wyświetla wersję angielską. Aktualizacja jest dostępna także bez listy zmian.

## Tworzenie, importowanie i stosowanie poprawek

- Poprawki kodu OSCam obsługują bloki Gitlink o trybie 160000 niezależnie od ścieżki. Podmoduł `wiki` i inne istniejące podmoduły zachowują swoje rewizje.
- Zachowywane są zmiany kodu, trybu plików i plików binarnych. Poprawki zawierające tylko wpisy Gitlink oraz wykryte zmiany typu pliku są odrzucane.
- Jeśli przejście na repozytorium z poprawką się nie powiedzie, przywracana jest poprzednia kopia robocza.

## SpeedyNitro 0.1.3

- Przycisk w systemie Windows obsługuje podpisane aktualizacje z wersji 0.1.1 i 0.1.2, pokazuje postęp i błędy oraz otwiera przeglądarkę po udanej kontroli HTTP.
- Weryfikacja wiąże podpis, commit, archiwum, manifest i proces uruchamiania. Aktualizacja tworzy kopię zapasową programu i danych oraz umożliwia odzyskanie i wycofanie zmian.
- Podpisane wydanie 0.1.3 naprawia ścieżki zasobów panelu, nawigację i zmianę języka. Zestawy narzędzi ARM dla Vu+ zweryfikowane za pomocą SHA256 otrzymują automatycznie zależności OpenSSL i libatomic.

## Zgodność aktualizacji

- ZIP zachowuje katalog główny `oscam_patch_manager_new-master/`. Mechanizm sprawdzania aktualizacji odczytuje z GitHuba wersję `2.3.7` z pliku wersji.
- Aktualizator chroni istniejące katalogi i ustawienia Speedy. Nowy przycisk ładuje plik PYZ z `oscam_build_station/release_bootstrap/` i weryfikuje jego sumę SHA256.
