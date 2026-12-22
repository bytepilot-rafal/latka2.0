# PlayCanvas czy Unreal: wyniki

Pomiary z 23 grudnia 2026 na MacBooku z M4 (24 GB), na baterii, w 1920×1080. Zrzuty: `obok_siebie_jazda.png` i `obok_siebie_kosciol.png`.

## Decyzja

**23 grudnia 2026: zostajemy przy PlayCanvas.** Unreala nie budujemy ze źródeł, więc wersja na iPhone'a pozostaje niesprawdzona.

## Uzasadnienie

Główną platformą jest telefon i gra z linku, a tego Unreal na tej instalacji nie potrafi zbudować. Na Macu Unreal daje dokładniejsze odbicia, ale działa kilka razy wolniej i jest ok. 25 razy większy.

**Wersji Unreala na iPhonie nie sprawdzono.** To ważniejsza połowa porównania, więc wniosek opiera się na Macu i na wymaganiach podanych przez Epic.

## Liczby

| | PlayCanvas | Unreal 5.9 (aplikacja na Maca) |
|---|---|---|
| Czas klatki | ok. 13 ms | ok. 62 ms |
| Klatki na sekundę | do ok. 75 (z czasu klatki) | ok. 16 |
| Rozmiar pobierania | 21,6 MB (8,6 MB po gzip) | 555 MB (ZIP) |
| Miejsce na dysku | 21 MB | 1,1 GB |
| Pierwsze uruchomienie | 0,6 s z dysku, bez pobierania z sieci | ok. 15 s |
| Kolejne uruchomienie | jak wyżej | ok. 2 s do pierwszych klatek |

- Płynność mierzono różnie: PlayCanvas wymuszonym rysowaniem klatka po klatce w panelu przeglądarki, Unreal licznikiem Metal HUD. W samym panelu PlayCanvas pokazywał 30 klatek na sekundę, prawdopodobnie przez limit panelu.
- Podczas pierwszego startu aplikacji Unreala w tle mogło trwać pakowanie ZIP, więc 15 s może być zawyżone.
- Lżejszy wariant Unreala, bez sprzętowego ray tracingu i mgły przestrzennej, to ok. 46 ms wobec 70 ms w pełnym (oba uruchomione przez edytor).

## Obraz

- **PlayCanvas:** lepszy klimat, czytelne ściany i chodniki, kolorowa mgła, sierść Łatki.
- **Unreal:** dokładniejsze odbicia, głębsza czerń, ostrzejsze neony. Ściany i chodniki giną w ciemności.
- **Drugi plan:** w obu wersjach słaby, bo to te same proste bryły. Potrzebuje nowych modeli, nie innego silnika.

Porównanie nie jest w pełni równe. Próbka webowa była dopracowywana, a światła w Unrealu ustawiono wstępnie na zrzutach poza ekranem, które okazały się jaśniejsze niż gra. Unreal nie ma też futra, kropli na lakierze ani rozbryzgów. Rozjaśnienie sceny jest łatwe i poprawiłoby jego wygląd, ale nie płynność ani rozmiar.

## Przeglądarka i iPhone

- W zainstalowanym silniku brakuje plików platformy Wasm, a Unreal zgłasza ją jako `INVALID`.
- Epic przy 5.9 Preview podał, że eksport wymaga silnika zbudowanego ze źródeł i projektu C++, a wersje z Launchera na Maca nie mają części plików. Nie potwierdzono, czy zmieniło się to w wydaniu końcowym.
- Według Epic wersja webowa nie obsługuje sprzętowego ray tracingu, Nanite ani wirtualnych cieni, a na telefonach używa uproszczonego renderera. Obrazu ze zrzutów nie należy się więc tam spodziewać.
- Minimum dla iPhone'a to iOS 27.

Źródła: [informacje o wydaniu 5.9](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes), [ogłoszenie 5.9 Preview](https://forums.unrealengine.com/t/unreal-engine-5-9-megajam-preview/2852840).

## Nakład pracy

Przeniesienie sceny zajęło jedną sesję, z czego sporo pochłonęła kompilacja shaderów (jednorazowo ok. 17 minut) i pakowanie (6 minut). Shadery z `web/shaders.js` trzeba było przepisać do `Skrypty/materialy.hlsl`. Jazdy, sterowania i dźwięku nie przeniesiono.
