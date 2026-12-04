# OSCam Patch-Manager 2.3.6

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

- ZIP zachowuje katalog główny `oscam_patch_manager_new-master/`. Mechanizm sprawdzania aktualizacji odczytuje z GitHuba wersję `2.3.6` z pliku wersji.
- Aktualizator chroni istniejące katalogi i ustawienia Speedy. Nowy przycisk ładuje plik PYZ z `oscam_build_station/release_bootstrap/` i weryfikuje jego sumę SHA256.
