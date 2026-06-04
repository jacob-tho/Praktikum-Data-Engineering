# Praktikum Data Engineering

Dieses Repository enthält ein Data-Engineering-Projekt, in dem eine ETL-Pipeline für Musikdaten umgesetzt wurde. Das Projekt entstand im Rahmen eines Praxismoduls und verbindet Daten aus Last.fm, MusicBrainz und einer relationalen Datenbank zu einem einfachen Data-Warehouse-ähnlichen System.

Die Pipeline extrahiert Hör- und Trackdaten aus externen Musikdatenquellen, bereinigt und standardisiert diese Daten, ergänzt fehlende Metadaten und lädt die Ergebnisse anschließend in ein selbst definiertes Datenbankschema. Zusätzlich enthält das Repository Hilfsfunktionen zur Duplikaterkennung, einfache Auswertungs- und Visualisierungsmöglichkeiten, Tests sowie Benchmark-Skripte.

## Projektziel

Ziel des Projekts ist der Aufbau einer vollständigen ETL-Pipeline für Musikdaten. Dabei werden aktuelle Höraktivitäten von Last.fm-Nutzerinnen und -Nutzern erfasst, mit Metadaten aus MusicBrainz ergänzt und anschließend in einer Oracle-Datenbank gespeichert.

Im Fokus stehen dabei typische Data-Engineering-Aufgaben:

- Extraktion von Daten aus APIs und Webquellen
- asynchrone Verarbeitung mehrerer API-Anfragen
- Bereinigung und Transformation heterogener Musikdaten
- Duplikaterkennung und Ähnlichkeitsvergleich
- Anreicherung von Tracks, Artists und Alben mit Metadaten
- Laden der Daten in ein relationales Data-Warehouse-Schema
- Logging, Benchmarking und einfache Visualisierung

## Datenquellen

Das Projekt nutzt mehrere Datenquellen.

### Last.fm

Last.fm wird verwendet, um Musikdaten aus Nutzeraktivitäten zu extrahieren. Ausgehend von einem Artist werden Top-Listener ermittelt. Für diese Nutzerinnen und Nutzer werden anschließend die zuletzt gehörten Tracks abgefragt. Die Last.fm-Daten enthalten unter anderem Tracknamen, Artists, Alben, URLs, MusicBrainz-IDs und Zeitstempel.

### MusicBrainz

MusicBrainz wird genutzt, um fehlende oder zusätzliche Metadaten zu Artists, Alben und Tracks zu ergänzen. Dazu gehören beispielsweise MusicBrainz-IDs, Tracklängen, Länderinformationen, Albuminformationen, Labels, Veröffentlichungsjahre, Sprachen und Genres.

### Oracle-Datenbank

Die transformierten und angereicherten Daten werden in eine Oracle-Datenbank geladen. Das Projekt verwendet dafür eigene Datenbank-Helper-Klassen und einen Warehouse-Wrapper, der die Tabellen für Artists, Albums, Tracks und Facts verwaltet.

## ETL-Prozess

Die Pipeline ist in drei Hauptphasen gegliedert.

### 1. Extraction

Die Extraktion befindet sich im Ordner `Extraction/`.

Die Datei `lastfm.py` enthält Funktionen zur Kommunikation mit der Last.fm-API sowie zum Scraping von Listener-Informationen. Neben synchronen Requests werden auch asynchrone API-Aufrufe mit `aiohttp` und `asyncio` verwendet, um Daten für mehrere Nutzer effizient abzurufen.

Die Datei `musicbrainz.py` enthält Funktionen zur Abfrage von MusicBrainz-Metadaten. Diese Metadaten werden später genutzt, um die Last.fm-Daten zu standardisieren und in das Datenbankschema einzupassen.

### 2. Transformation

Die Transformation befindet sich im Ordner `Transforms/`.

Die Datei `clean.py` übernimmt zentrale Bereinigungsschritte. Dazu gehört das Entfernen unvollständiger Einträge, das Umwandeln von Zeitstempeln in Datumswerte sowie das Extrahieren und Normalisieren verschachtelter Last.fm-Felder wie Artist- und Albuminformationen.

Ein weiterer wichtiger Bestandteil ist die Funktion zur Metadatenanreicherung. Dabei wird geprüft, ob Artists, Alben und Tracks bereits in der Datenbank vorhanden sind. Falls nicht, werden die Informationen über MusicBrainz ergänzt und anschließend in das Warehouse geschrieben.

Zur Vermeidung redundanter Einträge nutzt das Projekt Ähnlichkeitsvergleiche. Dadurch können leicht unterschiedliche Schreibweisen von Artists, Tracks oder Alben erkannt und zusammengeführt werden.

### 3. Loading

Das Laden der Daten befindet sich im Ordner `Loading/`.

Die Datei `data_warehouse.py` definiert die Klasse `Warehouse`. Diese Klasse kapselt den Zugriff auf die einzelnen Datenbankbereiche für Artists, Albums, Tracks und Facts. Sie stellt Methoden bereit, um neue Artists, Alben und Tracks hinzuzufügen sowie Fact-Daten zu aktualisieren.

Die Fact-Tabelle enthält aggregierte Hörinformationen, zum Beispiel wie oft ein Track an einem bestimmten Tag gehört wurde und wie viele unterschiedliche Nutzerinnen und Nutzer ihn gehört haben.

## Pipeline-Ablauf

Der zentrale Einstiegspunkt ist `main.py`.

Der Ablauf ist grob:

1. Auswahl eines Artists als Startpunkt
2. Ermittlung relevanter Last.fm-Listener zu diesem Artist
3. Abruf der zuletzt gehörten Tracks dieser Nutzerinnen und Nutzer
4. Bereinigung der extrahierten Daten
5. Duplikaterkennung
6. Umbenennung und Standardisierung relevanter Spalten
7. Anreicherung mit MusicBrainz-Metadaten
8. Schreiben von Artists, Alben und Tracks in das Warehouse
9. Aggregation der Hörinformationen
10. Aktualisierung der Fact-Tabelle
11. Logging von Laufzeit und verarbeitetem Datenvolumen

Im aktuellen Stand wird die Pipeline beispielhaft mit folgendem Artist gestartet:

```python
main("System of a Down")
```

Der Artist kann in `main.py` angepasst werden.

## Dashboard

Das Repository enthält außerdem `dashboard.py`.

Das Dashboard ist eine einfache Auswertungskomponente. Es fragt für einen gegebenen Track und Artist die gespeicherten Fact-Daten aus der Datenbank ab und visualisiert anschließend die zeitliche Entwicklung von:

- gesamten Hörvorgängen
- eindeutigen Nutzerinnen und Nutzern

Die Visualisierung erfolgt mit `matplotlib`.

## Benchmarks und Profiling

Im Ordner `benchmarks/` befinden sich Skripte zur Laufzeitmessung und Performanceanalyse. Außerdem enthält das Repository das Shell-Skript `run_etl.sh`, das die ETL-Pipeline automatisiert starten kann.

Das Skript:

- wechselt in das Projektverzeichnis
- erstellt ein Tages-Logfile
- wartet eine zufällige Zeitspanne, um API-Limits zu schonen
- aktiviert die virtuelle Umgebung
- führt `main.py` mit `cProfile` aus
- speichert Profiling-Ergebnisse im Ordner `profile/`

Dadurch kann die Pipeline regelmäßig ausgeführt und gleichzeitig hinsichtlich Performance analysiert werden.

## Tests

Im Ordner `tests/` befinden sich Pytest-Tests für verschiedene Projektbestandteile.

Getestet werden unter anderem:

- Datenbankfunktionen
- Duplikaterkennung
- Last.fm-Funktionen
- MusicBrainz-Funktionen
- zentrale Pipeline-Logik

Die Tests können mit folgendem Befehl ausgeführt werden:

```bash
pytest
```

Optional kann auch Testabdeckung gemessen werden:

```bash
pytest --cov
```

## Projektstruktur

Eine vereinfachte Projektstruktur sieht wie folgt aus:

```text
.
├── Extraction/
│   ├── __init__.py
│   ├── lastfm.py
│   └── musicbrainz.py
├── Loading/
│   ├── __init__.py
│   └── data_warehouse.py
├── Transforms/
│   ├── __init__.py
│   └── clean.py
├── benchmarks/
│   ├── __init__.py
│   ├── benchmark_lastfm.py
│   └── benchmark_main.py
├── tests/
│   ├── pytest.ini
│   ├── test_database.py
│   ├── test_duplicates.py
│   ├── test_lastfm.py
│   ├── test_main.py
│   └── test_musicbrainz.py
├── utils/
│   ├── db/
│   ├── db_helpers.py
│   ├── duplicates.py
│   ├── lastFM_user.py
│   └── oracleDB_connector.py
├── dashboard.py
├── main.py
├── requirements.txt
├── run_etl.sh
├── setup.py
└── README.md
```

## Installation

Repository klonen:

```bash
git clone https://github.com/jacob-tho/Praktikum-Data-Engineering.git
cd Praktikum-Data-Engineering
```

Virtuelle Umgebung erstellen:

```bash
python -m venv project
```

Virtuelle Umgebung aktivieren:

Unter Linux/macOS:

```bash
source project/bin/activate
```

Unter Windows PowerShell:

```powershell
project\Scripts\Activate.ps1
```

Abhängigkeiten installieren:

```bash
pip install -r requirements.txt
```

Optional kann das Projekt im editable mode installiert werden:

```bash
pip install -e .
```

## Wichtige Abhängigkeiten

Das Projekt verwendet unter anderem folgende Bibliotheken:

- `pandas`
- `numpy`
- `requests`
- `aiohttp`
- `beautifulsoup4`
- `lxml`
- `musicbrainzngs`
- `oracledb`
- `sqlalchemy`
- `python-levenshtein`
- `pytest`
- `pytest-cov`
- `flake8`
- `snakeviz`

Die vollständigen Abhängigkeiten stehen in `requirements.txt`.

## Konfiguration

Für die Nutzung der Pipeline werden Zugangsdaten und API-Konfigurationen benötigt.

Dazu gehören insbesondere:

- Last.fm API Key
- MusicBrainz User-Agent
- Oracle-Datenbank-Zugangsdaten
- Host, Port und SID der Datenbank


## Verwendung

Die ETL-Pipeline kann direkt über `main.py` gestartet werden:

```bash
python main.py
```

Standardmäßig wird im aktuellen Code ein bestimmter Artist als Startpunkt verwendet. Dieser kann in `main.py` angepasst werden:

```python
main("System of a Down")
```

Während der Ausführung werden Logs geschrieben. Die Pipeline gibt unter anderem aus, wie viele Tupel vor und nach der Duplikaterkennung verarbeitet wurden und wie lange der Lauf gedauert hat.

## Automatisierte Ausführung

Das Skript `run_etl.sh` kann verwendet werden, um die Pipeline automatisiert auszuführen:

```bash
bash run_etl.sh
```

Das Skript legt Logs im Ordner `logs/` ab und speichert Profiling-Dateien im Ordner `profile/`.

Je nach lokaler Umgebung muss der Pfad im Skript angepasst werden:

```bash
cd /home/thorwaja/Coding/Praktikum_Data_Engineering
```

## Visualisierung

Für eine einfache Visualisierung gespeicherter Hörinformationen kann `dashboard.py` ausgeführt werden:

```bash
python dashboard.py
```

Anschließend können Tracktitel und Artistname eingegeben werden. Das Skript erstellt einen Plot mit der Entwicklung der gesamten Hörvorgänge und der eindeutigen Nutzerinnen und Nutzer über die Zeit.

## Datenbankschema

Das Projekt verwendet ein relationales Schema mit mehreren logisch getrennten Bereichen:

- Artist-Daten
- Album-Daten
- Track-Daten
- Fact-Daten

Die Fact-Daten verknüpfen Tracks mit Tagesinformationen und enthalten aggregierte Hörmetriken. Dadurch ähnelt die Struktur einem einfachen Data-Warehouse-Modell, bei dem Stammdaten in Dimensionstabellen und Hörereignisse bzw. aggregierte Kennzahlen in einer Faktentabelle gespeichert werden.

## Qualitätssicherung

Zur Qualitätssicherung enthält das Repository automatisierte Tests mit `pytest`. Zusätzlich werden Logging, Profiling und Benchmarking verwendet, um Fehler leichter nachvollziehen und Performance-Engpässe erkennen zu können.

Empfohlene Befehle:

```bash
pytest
pytest --cov
flake8 .
```

## Hinweise zu API-Limits

Da sowohl Last.fm als auch MusicBrainz externe Dienste sind, sollte die Pipeline vorsichtig mit Rate Limits umgehen. Im Code werden asynchrone Requests mit begrenzter Parallelität verwendet. Zusätzlich enthält `run_etl.sh` eine zufällige Wartezeit vor der Ausführung, um wiederholte automatisierte Requests zeitlich zu verteilen.

## Mögliche Verbesserungen

Mögliche nächste Schritte für das Projekt wären:

- Ergänzung einer `.env.example`
- robustere Fehlerbehandlung bei API-Ausfällen
- stärkere Trennung von Konfiguration, Pipeline-Code und Ausführung
- Dockerisierung der Anwendung
- Erweiterung des Dashboards
- automatisierte CI-Pipeline für Tests und Linting
- genauere Dokumentation des Datenbankschemas
- Export von aggregierten Ergebnissen als CSV oder Parquet
- Ausbau der Benchmark-Auswertung
- Ausgiebige Analyse der Daten

## Fazit

Das Projekt zeigt eine vollständige Data-Engineering-Pipeline von der Datenextraktion über Transformation und Metadatenanreicherung bis zum Laden in eine relationale Datenbank. Besonders relevant sind die Kombination externer Musikdatenquellen, die asynchrone Verarbeitung von API-Anfragen, die Duplikaterkennung sowie die Speicherung in einem Data-Warehouse-ähnlichen Schema.

Damit bietet das Repository eine praxisnahe Grundlage für typische Aufgaben im Bereich Data Engineering: API-Integration, Datenbereinigung, Datenmodellierung, Datenbankanbindung, Automatisierung, Testing und Performanceanalyse.

