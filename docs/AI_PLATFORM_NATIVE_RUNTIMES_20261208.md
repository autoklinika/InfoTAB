# AI Platform RM Multi-GPU V1 — InfoTAB
2026-12-08. Zmiana wyłącznie listy usług.
Firmware: 13 pozycji; llama.cpp Radeon / RTX oraz Open WebUI zastępują
Ollama / Ollama RTX / ComfyUI. Backend dodaje trzy nowe klucze i zachowuje
prawdziwe statusy trzech historycznych usług dla wcześniej wgranego firmware.
Nie zmieniamy odczytu zasobów, NAS, UPS, Modbus, uprawnień, portu ani OTA.
Nowe klucze: llama_radeon, llama_rtx, open_webui. Mapowane bezpośrednio
na odpowiednie unity systemd. Nie ma aliasów fałszujących status Ollamy.
Po odbiorze firmware można osobno usunąć historyczne klucze.

## Wersja v0.9.10

- Ustawienia i diagnostyka OTA wyświetlają tę samą wersję.
- Testy backendu/HMI/wygaszacza/kontraktu usług: 32/32 PASS.
- Build lokalny PlatformIO 6.2.0, środowisko infotab_tab5: PASS.
- Rozmiar obrazu: 1028272 B; slot 1310720 B, zapas 282448 B.
- Lokalny audit potwierdza istniejący layout app0/app1 1280 KiB.
  Rzeczywisty slot potwierdzić na urządzeniu przed OTA.
- Narzędzie esp-idf-size zgłosiło nieobsługiwane --ng; końcowy build
  i niezależna kontrola rzeczywistej binarki PASS.
- Wgrywanie tylko aplikacji przez istniejący ręcznie aktywowany OTA,
  bez migracji partycji, erase_flash, zapisu NVS lub zmian firewall.
  Użytkownik potwierdza IP i aktywuje dwuminutowe okno na ekranie.
- OTA i odbiór fizyczny NOT RUN.

## v0.9.11 — korekta dopasowania kluczy (2026-12-08)

OTA v0.9.10: pierwszy transfer zatrzymany na callback TCP 3233,
po dodaniu wąskiej reguły UFW ponowny transfer PASS (exit 0).
Po uruchomieniu urządzenie pokazało nowe pozycje, ale wszystkie
statusy BRAK DANYCH. Odpowiedź HTTP 200 prawidłowa, problem w
parserze: llama_rtx= jest sufiksem ollama_rtx=.
Backend zachowuje stare prawdziwe klucze, umieszczając je po nowych;
niezależny odczyt zgodny z wgranym parserem v0.9.10: 13/13 running.
Poprawka v0.9.11 dopasowuje pełne klucze od początku linii niezależnie
od kolejności. Testy 34/34 PASS, build PASS, 1028288 B,
slot 1310720 B, zapas 282432 B, identyczny układ partycji.
Fizyczne OTA v0.9.11 oraz odbiór wyświetlacza NOT RUN.
