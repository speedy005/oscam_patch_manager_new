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
