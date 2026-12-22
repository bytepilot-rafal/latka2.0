# Porównanie z Unrealem: instrukcja dla sesji na Macu

Ten plik zastępuje historię rozmowy z sesji w chmurze.

## Ustalenia z użytkownikiem

- Nowa gra o Łatce (prawdziwa dalmatynka), jak najbardziej realistyczna. Pierwszy poziom: trójkołowiec przez Serock w klimacie chińskiego cyberpunku.
- **Główna platforma to telefon**, potem Mac. Rozdawana znajomym linkiem, niekoniecznie przez App Store.
- Bez płacenia za serwer. Budżet całości najwyżej 200 zł, najlepiej mniej.
- Praca na prywatnym Macu z M4, nie na służbowym.
- Rozgrywka: wyścigi na czas, ucieczki, pościgi. Łatka może mieć różne wcielenia.
- Zdjęcia miejsc w Serocku tylko jako wzór, mapa Google tylko do podglądu układu.
- Rozmowa po polsku.

> **Decyzja z 23 grudnia 2026: gra powstaje w PlayCanvas.** Ten folder zostaje jako zapis porównania.

## Punkt odniesienia

Próbka w PlayCanvas (`web/`). Na iPhonie 17 Pro Max i na Macu działa płynnie. Według użytkownika najlepsza jest ulica, najgorszy drugi plan (budynki w tle). Skłania się ku tej wersji, ale chce najpierw zobaczyć różnicę.

## Co porównać

1. **Najlepszy obraz na Macu:** Unreal z Lumenem, te same kadry co w `web/`.
2. **To, co zobaczą znajomi:** eksport do przeglądarki (Unreal 5.9, eksperymentalny), otwarty na iPhonie. Liczy się bardziej niż punkt 1. Sprawdź w dokumentacji, czy potrzebna jest wersja silnika ze źródeł; jeśli tak, zapytaj użytkownika przed budowaniem, bo zajmie dużo miejsca i czasu.

Zapisz dla obu wersji: zrzuty w tych samych kadrach, płynność, rozmiar pobierania, czas wczytywania i zużycie pracy. Oceniaj uczciwie, także na niekorzyść PlayCanvas.

## Kroki

1. Otwórz `unreal/LatkaPorownanie.uproject` w Unrealu 5.9.
2. Uruchom `Skrypty/zbuduj_poziom.py` (Tools > Execute Python Script). Sprawdzony w 5.9.0, można go uruchamiać wielokrotnie. Wyniki porównania są w `Porownanie/WYNIKI.md`.
3. Sprawdź jasność świateł i ekspozycję: wartości są przeliczone z watów Blendera na oko.
4. Dorób to, czego skrypt nie robi, a co jest w `web/shaders.js`: kałuże (`puddle.png`), wnętrza sklepów (`rooms.png`), okna wieżowców w tle, deszcz.
5. Zrób zrzuty z kamer `kamera_jazda` i `kamera_kosciol`.

## Zawartość `Zrodla`

| Plik | Co to |
|---|---|
| `ulica.glb`, `latka.glb` | ta sama geometria co w `web/`, kolory w wierzchołkach, nazwy materiałów w slotach |
| `swiatla.json` | 253 światła: położenie, kierunek, rozmiar, kolor, moc |
| `znacznik.glb` | kostka w (10, 20, 30) m do rozpoznania osi po imporcie |
| `*_c`, `*_n`, `*_r` | kolor, normalne i szorstkość |

Paczkę odtwarza `tools/scene.py` i `tools/rider.py` z opcją `--unreal unreal/Zrodla`, a potem `tools/glb_names.py`.
