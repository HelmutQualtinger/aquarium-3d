# 3D-Aquarium · Acquario 3D

**Live:** https://helmutqualtinger.github.io/aquarium-3d/

![Vorschau / Anteprima](preview.jpg)

[🇩🇪 Deutsch](#deutsch) · [🇮🇹 Italiano](#italiano)

---

## Deutsch

Interaktives 3D-Aquarium im Browser, gebaut mit [Three.js](https://threejs.org/).

### Bewohner

- **Oktopus** – 3D-Scan eines Langarm-Oktopus; schwimmt schnell mit wellenden, nachgezogenen Armen und weicht Steinen und Wurzel aus
- **Languste** – 3D-Scan einer Japanischen Languste; läuft am Boden, Antennen bewegen sich
- **Guppy-Schwarm** – animierte Männchen in mehreren Farbvarianten und graue Weibchen, Schwarmverhalten
- **Zebrabärblinge** – prozedural erzeugt, blau-goldene Längsstreifen, eigener Schwarm
- **Lebende Jakobsmuschel** – öffnet und schließt sich, blaue Augen am Mantelrand
- **Katze** – sitzt auf einem Hocker vor dem Becken und folgt dem Guppy-Schwarm mit dem Blick; atmet, dreht bei großen Kopfwinkeln langsam den Körper mit
- **Pflanzen** – Seegras-Modelle und Vallisnerien, wiegen sich in der Strömung

Dazu: Sand mit Rippeln, Steine, Wurzel, Wasseroberfläche von unten, Lichtmuster (Kaustiken), Lichtstrahlen, Luftblasen und Schwebeteilchen.

### Bedienung

| Aktion | Steuerung |
|---|---|
| Guppys anlocken | Maus über das Becken bewegen – der Schwarm folgt (nach 6 s Ruhe schwimmt er wieder frei) |
| Drehen | Linke Maustaste ziehen |
| Zoomen | Mausrad |
| Verschieben | Rechte Maustaste ziehen |
| Automatisch drehen | Schaltfläche „Auto-rotate“ |
| Anhalten | Schaltfläche „Pause“ |
| Quellenangaben | Schaltfläche „Credits“ |

#### URL-Parameter

| Parameter | Werte | Wirkung |
|---|---|---|
| `cam` | `front`, `close`, `top`, `side`, `low`, `cat` | Startansicht |
| `focus` | `octopus`, `lobster`, `shell`, `guppy`, `zebra`, `cat` | Kamera folgt einem Tier |
| `rotate` | `1` | Automatische Drehung beim Start |

Beispiel: `https://helmutqualtinger.github.io/aquarium-3d/?focus=octopus`

### App installieren

**Web-App (PWA) – Mac, Windows, Android, iPhone/iPad:**
- Chrome / Edge: Seite öffnen → Schaltfläche „Install app“ unten oder Installieren-Symbol in der Adressleiste
- Safari (Mac): Ablage → „Zum Dock hinzufügen“
- iPhone/iPad: Teilen → „Zum Home-Bildschirm“

Nach dem ersten Öffnen läuft die App auch offline.

**macOS-App (DMG):** [Releases](https://github.com/HelmutQualtinger/aquarium-3d/releases/latest)
- `3D-Aquarium-…-arm64.dmg` für Apple-Silicon-Macs (M1–M4), `…-x64.dmg` für Intel-Macs
- DMG öffnen, „3D Aquarium“ in den Programme-Ordner ziehen
- Die App ist nicht signiert: beim ersten Start **Rechtsklick → Öffnen → Öffnen**. Falls macOS meldet, die App sei beschädigt: `xattr -dr com.apple.quarantine "/Applications/3D Aquarium.app"`
- Läuft komplett offline, ohne Besucherzählung

Desktop-App selbst bauen: `cd desktop && npm install && npm run dist`

### Lokal starten

Die Modelle werden per `fetch` geladen – deshalb funktioniert ein direktes Öffnen von `index.html` (`file://`) nicht. Einen lokalen Webserver starten:

```bash
cd Aquarium
python3 -m http.server 8765
```

Dann im Browser öffnen: http://localhost:8765/

### Projektstruktur

| Pfad | Inhalt |
|---|---|
| `index.html` | Komplette Szene (Three.js 0.170 über CDN) |
| `assets/` | Aufbereitete Modelle (reduziert, normiert) |
| `desktop/` | Electron-Projekt für die macOS-App |
| `sw.js`, `manifest.webmanifest`, `icons/` | Web-App (PWA): Offline-Speicher, Icons |
| `tools/` | Blender-Skripte zum Prüfen, Reduzieren und Rendern der Modelle |
| `preview.jpg` | Vorschaubild für soziale Medien |

Modelle neu aufbereiten (Blender ≥ 4 erforderlich):

```bash
blender -b --factory-startup -P tools/process.py -- <quelle.glb> assets/<ziel.glb> <max. Flächen> [max. Texturgröße]
```

### Quellenangaben

| Modell | Autor | Lizenz |
|---|---|---|
| [Guppy Fish](https://sketchfab.com/3d-models/21e14e4b961e406385539f79eacdb1dc) (Männchen) | BlueMesh | CC BY 4.0 |
| [Guppy ♀](https://sketchfab.com/3d-models/feab250d4ab544de8eb7fda9fc1c2978) (Weibchen) | Nestaeric | CC BY 4.0 |
| [Claret Tall Seaweed](https://sketchfab.com/3d-models/6a07131b52b34d8992861d3c3ba82a29), [Claret Wiggle Seaweed](https://sketchfab.com/3d-models/3f11b36110704b38abafc624a8e99d9c) | Ben Laret | CC BY 4.0 |
| [Scallop Shell](https://sketchfab.com/3d-models/1ec6b6d013c5439bb9dc3002788d9921) | RISD Nature Lab | CC BY 4.0 |
| [Long Arm Octopus, Octopus minor](https://sketchfab.com/3d-models/acf183a0a0214b58b86b6ad2eeb2eefb) | ffish.asia / floraZia.com | CC0 |
| [Japanese Spiny Lobster](https://sketchfab.com/3d-models/29a12f949a53493698568cd76baea8cc) | ffish.asia / floraZia.com | CC0 |
| [Bengal Cat](https://sketchfab.com/3d-models/6d82596b5db94f7b9093814a4a88caa9) | ItsKrish7 | CC BY 4.0 |

Zebrabärblinge, Vallisnerien, Steine, Sand und Wasser sind prozedural im Code erzeugt.

---

## Italiano

Acquario 3D interattivo nel browser, realizzato con [Three.js](https://threejs.org/).

### Abitanti

- **Polpo** – scansione 3D di un polpo dalle braccia lunghe; nuota veloce con le braccia ondeggianti al seguito ed evita rocce e radice
- **Aragosta** – scansione 3D di un'aragosta giapponese; cammina sul fondo, antenne in movimento
- **Banco di guppy** – maschi animati in diverse varianti di colore e femmine grigie, comportamento di banco
- **Pesci zebra (Danio rerio)** – generati proceduralmente, strisce longitudinali blu e oro, banco separato
- **Capasanta viva** – si apre e si chiude, occhi blu sul bordo del mantello
- **Gatto** – seduto su uno sgabello davanti all'acquario, segue con lo sguardo il banco di guppy; respira e, se deve girare molto la testa, ruota lentamente anche il corpo
- **Piante** – modelli di alghe e vallisneria che ondeggiano nella corrente

Inoltre: sabbia con increspature, rocce, radice, superficie dell'acqua vista dal basso, caustiche, raggi di luce, bolle d'aria e particelle in sospensione.

### Comandi

| Azione | Comando |
|---|---|
| Attirare i guppy | Muovere il mouse sopra l'acquario – il banco lo segue (dopo 6 s di pausa torna a nuotare libero) |
| Ruotare | Trascinare con il tasto sinistro |
| Zoom | Rotellina del mouse |
| Spostare | Trascinare con il tasto destro |
| Rotazione automatica | Pulsante «Auto-rotate» |
| Pausa | Pulsante «Pause» |
| Crediti | Pulsante «Credits» |

#### Parametri URL

| Parametro | Valori | Effetto |
|---|---|---|
| `cam` | `front`, `close`, `top`, `side`, `low`, `cat` | Vista iniziale |
| `focus` | `octopus`, `lobster`, `shell`, `guppy`, `zebra`, `cat` | La telecamera segue un animale |
| `rotate` | `1` | Rotazione automatica all'avvio |

Esempio: `https://helmutqualtinger.github.io/aquarium-3d/?focus=octopus`

### Installare l'app

**Web app (PWA) – Mac, Windows, Android, iPhone/iPad:**
- Chrome / Edge: aprire la pagina → pulsante «Install app» in basso oppure icona di installazione nella barra degli indirizzi
- Safari (Mac): Archivio → «Aggiungi al Dock»
- iPhone/iPad: Condividi → «Aggiungi alla schermata Home»

Dopo la prima apertura l'app funziona anche offline.

**App per macOS (DMG):** [Releases](https://github.com/HelmutQualtinger/aquarium-3d/releases/latest)
- `3D-Aquarium-…-arm64.dmg` per Mac con Apple Silicon (M1–M4), `…-x64.dmg` per Mac Intel
- Aprire il DMG e trascinare «3D Aquarium» nella cartella Applicazioni
- L'app non è firmata: al primo avvio **clic destro → Apri → Apri**. Se macOS dice che l'app è danneggiata: `xattr -dr com.apple.quarantine "/Applications/3D Aquarium.app"`
- Funziona completamente offline, senza conteggio dei visitatori

Compilare l'app desktop: `cd desktop && npm install && npm run dist`

### Avvio in locale

I modelli vengono caricati tramite `fetch`, quindi aprire `index.html` direttamente (`file://`) non funziona. Avviare un server web locale:

```bash
cd Aquarium
python3 -m http.server 8765
```

Poi aprire nel browser: http://localhost:8765/

### Struttura del progetto

| Percorso | Contenuto |
|---|---|
| `index.html` | Scena completa (Three.js 0.170 via CDN) |
| `assets/` | Modelli elaborati (ridotti, normalizzati) |
| `desktop/` | Progetto Electron per l'app macOS |
| `sw.js`, `manifest.webmanifest`, `icons/` | Web app (PWA): cache offline, icone |
| `tools/` | Script Blender per controllare, ridurre e renderizzare i modelli |
| `preview.jpg` | Immagine di anteprima per i social media |

Rielaborare i modelli (richiede Blender ≥ 4):

```bash
blender -b --factory-startup -P tools/process.py -- <sorgente.glb> assets/<destinazione.glb> <max. facce> [max. dimensione texture]
```

### Crediti

| Modello | Autore | Licenza |
|---|---|---|
| [Guppy Fish](https://sketchfab.com/3d-models/21e14e4b961e406385539f79eacdb1dc) (maschio) | BlueMesh | CC BY 4.0 |
| [Guppy ♀](https://sketchfab.com/3d-models/feab250d4ab544de8eb7fda9fc1c2978) (femmina) | Nestaeric | CC BY 4.0 |
| [Claret Tall Seaweed](https://sketchfab.com/3d-models/6a07131b52b34d8992861d3c3ba82a29), [Claret Wiggle Seaweed](https://sketchfab.com/3d-models/3f11b36110704b38abafc624a8e99d9c) | Ben Laret | CC BY 4.0 |
| [Scallop Shell](https://sketchfab.com/3d-models/1ec6b6d013c5439bb9dc3002788d9921) | RISD Nature Lab | CC BY 4.0 |
| [Long Arm Octopus, Octopus minor](https://sketchfab.com/3d-models/acf183a0a0214b58b86b6ad2eeb2eefb) | ffish.asia / floraZia.com | CC0 |
| [Japanese Spiny Lobster](https://sketchfab.com/3d-models/29a12f949a53493698568cd76baea8cc) | ffish.asia / floraZia.com | CC0 |
| [Bengal Cat](https://sketchfab.com/3d-models/6d82596b5db94f7b9093814a4a88caa9) | ItsKrish7 | CC BY 4.0 |

Pesci zebra, vallisneria, rocce, sabbia e acqua sono generati proceduralmente nel codice.
