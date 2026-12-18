# 3D-Aquarium

[English](README.md) · **Deutsch** · [Italiano](README.it.md)

Interaktives 3D-Aquarium im Browser, gebaut mit [Three.js](https://threejs.org/).

**Live:** https://helmutqualtinger.github.io/aquarium-3d/

![Vorschau](preview.jpg)

## Bewohner

- **Oktopus** – 3D-Scan eines Langarm-Oktopus; Arme bewegen sich, Körper atmet, kriecht über den Sand
- **Languste** – 3D-Scan einer Japanischen Languste; läuft am Boden, Antennen bewegen sich
- **Guppy-Schwarm** – animierte Männchen in mehreren Farbvarianten und graue Weibchen, Schwarmverhalten
- **Zebrabärblinge** – prozedural erzeugt, blau-goldene Längsstreifen, eigener Schwarm
- **Lebende Jakobsmuschel** – öffnet und schließt sich, blaue Augen am Mantelrand
- **Pflanzen** – Seegras-Modelle und Vallisnerien, wiegen sich in der Strömung

Dazu: Sand mit Rippeln, Steine, Wurzel, Wasseroberfläche von unten, Lichtmuster (Kaustiken), Lichtstrahlen, Luftblasen und Schwebeteilchen.

## Bedienung

| Aktion | Steuerung |
|---|---|
| Drehen | Linke Maustaste ziehen |
| Zoomen | Mausrad |
| Verschieben | Rechte Maustaste ziehen |
| Automatisch drehen | Schaltfläche „Auto-rotate“ |
| Anhalten | Schaltfläche „Pause“ |
| Quellenangaben | Schaltfläche „Credits“ |

### URL-Parameter

| Parameter | Werte | Wirkung |
|---|---|---|
| `cam` | `front`, `close`, `top`, `side`, `low` | Startansicht |
| `focus` | `octopus`, `lobster`, `shell`, `guppy`, `zebra` | Kamera folgt einem Tier |
| `rotate` | `1` | Automatische Drehung beim Start |

Beispiel: `https://helmutqualtinger.github.io/aquarium-3d/?focus=octopus`

## Lokal starten

Die Modelle werden per `fetch` geladen – deshalb funktioniert ein direktes Öffnen von `index.html` (`file://`) nicht. Einen lokalen Webserver starten:

```bash
cd Aquarium
python3 -m http.server 8765
```

Dann im Browser öffnen: http://localhost:8765/

## Projektstruktur

| Pfad | Inhalt |
|---|---|
| `index.html` | Komplette Szene (Three.js 0.170 über CDN) |
| `assets/` | Aufbereitete Modelle (reduziert, normiert) |
| `tools/` | Blender-Skripte zum Prüfen, Reduzieren und Rendern der Modelle |
| `preview.jpg` | Vorschaubild für soziale Medien |

Modelle neu aufbereiten (Blender ≥ 4 erforderlich):

```bash
blender -b --factory-startup -P tools/process.py -- <quelle.glb> assets/<ziel.glb> <max. Flächen> [max. Texturgröße]
```

## Quellenangaben

| Modell | Autor | Lizenz |
|---|---|---|
| [Guppy Fish](https://sketchfab.com/3d-models/21e14e4b961e406385539f79eacdb1dc) (Männchen) | BlueMesh | CC BY 4.0 |
| [Guppy ♀](https://sketchfab.com/3d-models/feab250d4ab544de8eb7fda9fc1c2978) (Weibchen) | Nestaeric | CC BY 4.0 |
| [Claret Tall Seaweed](https://sketchfab.com/3d-models/6a07131b52b34d8992861d3c3ba82a29), [Claret Wiggle Seaweed](https://sketchfab.com/3d-models/3f11b36110704b38abafc624a8e99d9c) | Ben Laret | CC BY 4.0 |
| [Scallop Shell](https://sketchfab.com/3d-models/1ec6b6d013c5439bb9dc3002788d9921) | RISD Nature Lab | CC BY 4.0 |
| [Long Arm Octopus, Octopus minor](https://sketchfab.com/3d-models/acf183a0a0214b58b86b6ad2eeb2eefb) | ffish.asia / floraZia.com | CC0 |
| [Japanese Spiny Lobster](https://sketchfab.com/3d-models/29a12f949a53493698568cd76baea8cc) | ffish.asia / floraZia.com | CC0 |

Zebrabärblinge, Vallisnerien, Steine, Sand und Wasser sind prozedural im Code erzeugt.
