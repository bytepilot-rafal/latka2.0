# latka2.0
Druga część przygód Łatki.

## Próbka: Nocny Serock

Przejazd trójkołowcem przez prawdziwy Serock nocą i w deszczu: spod kościoła, przez rynek i Brukową, przez bulwar i plażę na molo nad Narwią (1,48 km). Hotel Narvil stoi na razie na drugim brzegu, na wprost molo; naprawdę jest 1,8 km na południe. Działa w przeglądarce na telefonie i komputerze.

- **Silnik:** [PlayCanvas](https://playcanvas.com) (WebGL2), dołączony w `web/lib/`. Porównanie z Unrealem 5.9 (grudzień 2026) wypadło na korzyść PlayCanvas: gra ma działać z linku na telefonie.
- **Grafika:** ulica, światło i postać powstają skryptami w Blenderze (`tools/`). Światło jest policzone wcześniej w Cycles i zapisane w lightmapie, a na żywo liczą się odbicia, deszcz i reflektor.
- Tekstury i modele są wygenerowane, bez cudzych zdjęć i modeli. Wyjątek to logotypy sklepów w `tools/loga` (Żabka, Dino i Netto z Wikimedia Commons, Biedronka z pliku od autora gry). To znaki towarowe: przed publicznym udostępnieniem gry trzeba zgody albo własnych szyldów.
- **Mapa:** układ ulic i obrysy domów © autorzy OpenStreetMap (ODbL), wysokości © Copernicus DEM.

### Uruchomienie

```bash
cd web && python3 -m http.server 8000
```

Potem otwórz <http://localhost:8000>.

### Przebudowa grafiki

Zmiana samych wieżowców (`tools/miasto.py`) nie wymaga wypalania światła: wystarczy `python tools/serock.py ROBOCZY web/assets --geom`.

Potrzebny Python 3.13 z pakietami `bpy==5.3.1 pillow scipy scikit-image pyoidn tbb shapely` oraz folder z fontami z Google Fonts (Noto Sans SC, ZCOOL KuaiLe, Tilt Neon, Bebas Neue, Saira Condensed Bold).

| Krok | Polecenie |
|---|---|
| Materiały i neony | `python tools/textures.py FONTY web/assets` |
| Wnętrza sklepów i mieszkań | `python tools/wnetrza.py ROBOCZY web/assets` |
| Szybka próba światła | `python tools/serock.py ROBOCZY web/assets --spp 8 --maly` |
| Miasto i wypalanie światła | `python tools/serock.py ROBOCZY web/assets --spp 32` |
| Kodowanie światła | `python tools/finish_bake.py ROBOCZY web/assets` |
| Motor i Łatka | `python tools/rider.py FONTY web/assets ROBOCZY` |
| Pływający na e-foilu | `python tools/foil.py FONTY web/assets ROBOCZY` |
| Wujek Artur na skuterze wodnym (korzysta z `tools/foil.py`; w grze `web/artur.js`) | `python tools/artur.py FONTY web/assets ROBOCZY` |
| Liście | `python tools/liscie.py web/assets` |
| Łatka na czterech łapach | `python tools/latka4.py FONTY web/assets ROBOCZY` |
| Kotka Mila | `python tools/mila.py FONTY web/assets ROBOCZY` |
| Kajaki, łodzie i załogi na zalewie | `python tools/wodniacy.py FONTY web/assets ROBOCZY` |
| Auta, łódki, przechodnie, przedmioty | `python tools/modele.py FONTY web/assets ROBOCZY` |
| Mapka w rogu | `python tools/mapka.py FONTY web/assets` (po wypaleniu) |

### Pliki

| Plik | Zawartość |
|---|---|
| `tools/mapa.json`, `mapa_dane.py` | obrysy domów, ulice, woda i wysokości prawdziwego Serocka |
| `tools/trasa.py` | przebieg trasy: kościół, rynek, Brukowa, Niska, Bulwar Nadnarwiański, plaża, molo |
| `tools/klocki.py` | elementy: ściany, dachy, okna, szyldy, latarnie, auta, drzewa |
| `tools/serock.py` | układ miasta: teren, rynek z ratuszem, kościół, domy, plaża, molo, Narvil |
| `tools/plaza.py`, `bulwar.py`, `farna.py`, `molo.py` | dojazd do plaży, wjazd na bulwar, okolice kościoła, molo z kładką |
| `tools/wypal.py` | eksport siatek i wypalanie światła |
| `tools/wnetrza.py` | wnętrza widoczne za szybami |
| `tools/miasto.py` | wieżowce w tle, w trzech planach |
| `tools/rider.py` | motor i Łatka, umaszczenie według jej zdjęć |
| `tools/lapy.py` | odgłosy psich łap |
| `web/pies4.js`, `web/spacer.js` | chód Łatki na czterech łapach; spacer: zejście z motoru, zachowania, pływanie |
| `tools/mila.py`, `web/mila.js` | kotka Mila, postać pomocnicza: model i kocie zachowania; w planszach `MIL.postaw`, `MIL.idz`, `MIL.rob` |
| `tools/wodniacy.py`, `web/lodzie.js` | łodzie, kajaki i ich załogi; pływanie po zalewie i fale |
| `tools/modele.py` | auta (maski szyb, lamp i szczelin w `auta.webp`), łódki, przechodnie, pachołki; węzły z tyldą to lżejsze wersje z daleka |
| `tools/zycie.py` | dane dla ruchomej części miasta: lampy, trasy przechodniów, włazy z parą |
| `tools/auto_mondeo.py` | szare kombi w garażu, z lekko wgniecioną maską |
| `tools/barierki.py`, `web/barierki.js` | poręcze kładek łamane jak drewno; skrypt powtórzyć po każdym wypaleniu plaży, potem `drzewa_dane.py` i `trawa_brzeg.py` |
| `tools/naw_popraw.py web/assets` | mapa nawierzchni zgodna z tym, co leży na wierzchu (trawa nie wyrasta z kostki); po przebudowie miasta albo placu |
| `tools/swiatlo_latka.py web/assets plaza paving 244.0 246.8 219.6 222.4` | zdejmuje z wypalonego światła cień po usuniętej rzeczy |
| `tools/neon.py web/assets` | rozstawia listwy LED, szyldy, ekrany i moduły na elewacjach → `neon.json`; po zmianie domów |
| `tools/neon_moduly.py`, `tools/neon_atlas.py <fonty> web/assets` | modele klimatyzatorów, kabli, anten i paneli; atlas neonowych szyldów (`web/neon.js` rysuje wszystko instancjami, `web/panele.js` to okładziny ścian) |
| `tools/szczeliny.py` | łaty w szczelinach nawierzchni i pokładu molo (`laty.json`); powtórzyć po zmianie siatki miasta lub sektora |
| `tools/sektor_szkola_srodek.py`, `web/podjazdy.js` | wnętrze szkoły; rampy, odskocznia i salta w locie |
| `tools/szkola_ton.py` | przygasza nocne światło we wnętrzu szkoły; po każdym wypaleniu szkoły, potem `pogodna_koniec.py` |
| `tools/woda_dziury.py` | łaty na tafli wody między sektorami |
| `web/ogien.js` | płonąca choinka: zwęglanie, płomienie, dym i światło |
| `web/fizyka.js` | nawierzchnie, zawieszenie, poślizg, biegi, przewracane przedmioty |
| `web/zycie.js` | auta, łódki, przechodnie, para, rozbryzgi spod kół |
| `web/tryby.js` | rama trybów gry: karty w menu, odliczanie, pasek stanu, wyniki i rekordy |
| `web/wyscig.js`, `web/rywale.js`, `web/trasa.js` | Neonowy Wyścig (solo albo podzielony ekran) i Trzy żywioły: reguły, rywalki na skuterach, trasa |
| `web/tor.js` | neonowe listwy, które pokazują cały przebieg trasy, i barierki wyścigów (10–30 m) tam, gdzie wynosi z ostrego łuku, przy latarniach i po przyspieszaczu; miasto zostaje takie samo jak w jeździe swobodnej |
| `tools/pieski.py`, `web/pieski_skuter.js` | Funia i Aqua: modele i jazda na skuterach |
| `tools/zwin.py` | usuwa z gotowej siatki miasta drobną rzecz stojącą na przejeździe; potem `szczeliny.py` |
| `web/zywioly.js`, `web/centrum.js`, `tools/centrum.py` | Trzy żywioły: przemiany pojazdu w ruchu, pierścienie; pełne centrum Warszawy z ulicami |
| `web/drugi.js`, `web/mila_skuter.js`, `web/skuter_fiz.js`, `tools/mila_skuter.py` | drugi gracz na podzielonym ekranie: Mila na skuterze |
| `web/rozpad.js` | przeszkody Serock Run rozpadają się na prawdziwe części: deski, pudła, opony, jabłka |
| `tools/muzyka.py` | składa utwory CC0 do plików `web/assets/muz-*.json` (źródła w `dzwieki-autorzy.txt`) |
| `web/bieg.js`, `tools/bieg.py` | Serock Run: bieg pieszo trzema pasami, rzędy przeszkód, bonusy, trzy życia; `bieg.py` modeluje i wypala przeszkody |
| `web/kurier.js`, `tools/kurier.py` | Kurier Łatka: zlecenia spod sklepów, klienci (`mieszkancy.js`, rola `klient`), pole odległości do nawigacji, rzut paczką; `kurier.py` modeluje ładunki, torbę i strzałkę |
| `web/nos.js`, `web/zapach.js`, `tools/nos.py`, `tools/nos_dzwiek.py` | Nocny Nos: Łatka na łapach szuka zgub po zapachu; `nos.js` układa sprawy (właściciel, trop, fałszywe tropy, kryjówki, Mila), `zapach.js` rysuje wstęgi, odciski i falę węchu, `nos.py` modeluje zguby, `nos_dzwiek.py` dokłada nagrania |
| `web/pierscienie.js`, `tools/pierscienie.py`, `tools/pierscienie_dzwiek.py` | Pierścienie nad Narwią: slalom odrzutowcem w trzech trasach; bramki, most wantowy (stoi tylko w tym trybie), punktacja i pomoc w celowaniu; lot liczy `web/lot.js` (`naPas`, `wolny`), muzyka `muz-lot.json` powstaje z `tools/muzyka.py lot=plik=130` |
| `web/bieg_fx.js` | Efekty Serock Run: holograficzne bramy z korektorem w rytm muzyki, aury bonusów wokół Łatki i konfetti |
| `web/splyw.js`, `web/fale.js`, `tools/splyw.py`, `tools/splyw_dzwiek.py` | Spływ Narwią: ponton z prądem od mariny do molo w dwóch wariantach. `fale.js` trzyma jeden wzór fal dla shadera i fizyki (poza trybem amplituda wynosi zero); w `splyw.js` są trasa, bramki, skały, tama ze skocznią, dwa duże wiry, ławica ryb, sum olbrzym, kaczuszki, w tle z rzadka Rafał na e-foilu i wujek Artur na skuterze wodnym oraz punktacja. Muzyka `muz-rzeka.json` („Canyon Rapids”, CC0) powstaje z `tools/muzyka.py` |
| `web/duchy.js`, `web/duch.js`, `tools/duchy.py`, `tools/duchy_dzwiek.py` | Duchy z Narwi (tylko w nocy): pięć fal na plaży, Łatka broni siedmiu lampionów szczekaniem, na końcu Retman na widmowej tratwie. `duch.js` rysuje przezroczyste postacie (najpierw sama głębia, potem barwa), fale szczeku i opar. Muzyka `muz-duchy.json` („Haunted Graveyard”) i `muz-retman.json` („Spooky Tune”), CC0, z `tools/muzyka.py` |
| `web/narew.js` | Życie na Narwi w jeździe swobodnej: łabędzie (spłoszone odlatują), kaczki z małymi, grążele i boje szlaku; modele `narew.json` zapisuje `tools/splyw.py` |
| `web/szklo.js` | Szklane wieżowce za Narwią: odbicia miasta z dwóch sześcianów, pokoje z głębią za szybami, neony i ekrany LED |
| `web/miasto_fx.js` | Szyldy, hologramy, powietrzny ruch i snopy reflektorów nad centrum |
| `web/swiatelka.js` | Małe świetlne bojki wzdłuż toru na wodzie i w powietrzu |
| `web/wstega.js` | Świetlna smuga za biegnącą postacią |
| `web/domownicy.js` | Imiona domowników i pasujące do nich postacie w wyzwaniach |
| `web/drogi.js` | wspólna siatka przejść: pole odległości i gładka linia do celu (Kurier Łatka, Nocny Nos) |
| `tools/trasy.py` | przebieg tras trybów (`trasy.json`) z kontrolą szerokości i odstępu od budynków, latarni i słupków; najpierw `centrum.py` |
| `tools/skuter.py`, `rekwizyty.py`, `web/modele.js` | skuter, bramy, pierścienie, boje i skrzynki |
| `web/game.js` | wczytywanie, jazda, kamera, dźwięk, dopasowanie jakości do telefonu |
| `web/shaders.js` | mokra jezdnia, ściany, wnętrza za szybami, neony, deszcz, futro i lakier |
