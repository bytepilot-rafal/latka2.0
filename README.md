# latka2.0
Druga część przygód Łatki.

## Próbka: Nocny Serock

Krótki przejazd trójkołowcem przez nocną, deszczową ulicę. Działa w przeglądarce na telefonie i komputerze.

- **Silnik:** [PlayCanvas](https://playcanvas.com) (WebGL2), dołączony w `web/lib/`. Porównanie z Unrealem 5.9 (grudzień 2026) wypadło na korzyść PlayCanvas: gra ma działać z linku na telefonie.
- **Grafika:** ulica, światło i postać powstają skryptami w Blenderze (`tools/`). Światło jest policzone wcześniej w Cycles i zapisane w lightmapie, a na żywo liczą się odbicia, deszcz i reflektor.
- Wszystkie tekstury są wygenerowane, bez cudzych zdjęć i modeli.

### Uruchomienie

```bash
cd web && python3 -m http.server 8000
```

Potem otwórz <http://localhost:8000>.

### Przebudowa grafiki

Zmiana samych wieżowców (`tools/miasto.py`) nie wymaga wypalania światła: wystarczy `python tools/scene.py web/assets ROBOCZY --geom`.

Potrzebny Python 3.13 z pakietami `bpy==5.3.1 pillow scipy scikit-image pyoidn tbb` oraz folder z fontami z Google Fonts (Noto Sans SC, ZCOOL KuaiLe, Tilt Neon, Bebas Neue, Saira Condensed Bold).

| Krok | Polecenie |
|---|---|
| Materiały i neony | `python tools/textures.py FONTY web/assets` |
| Podgląd ulicy | `python tools/scene.py web/assets ROBOCZY --preview` |
| Ulica i wypalanie światła | `python tools/scene.py web/assets ROBOCZY --spp 48` |
| Kodowanie światła | `python tools/finish_bake.py ROBOCZY web/assets` |
| Motor i Łatka | `python tools/rider.py FONTY web/assets ROBOCZY` |

### Pliki

| Plik | Zawartość |
|---|---|
| `tools/scene.py` | ulica, światła, kościół i wypalanie |
| `tools/miasto.py` | wieżowce w tle, w trzech planach |
| `tools/rider.py` | motor i Łatka, umaszczenie według jej zdjęć |
| `web/game.js` | wczytywanie, jazda, kamera, dźwięk, dopasowanie jakości do telefonu |
| `web/shaders.js` | mokra jezdnia, ściany, wnętrza za szybami, neony, deszcz, futro i lakier |
