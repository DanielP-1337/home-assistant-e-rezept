# Tests ohne Gesundheitsdaten

## Integration ab 0.2.0-alpha

Aus dem Stammverzeichnis des Repositorys mit Docker und einer POSIX-Shell ausführen.

```sh
sh tests/docker.sh 2025.1.4
sh tests/docker.sh stable
```

Das Skript lädt das offizielle Image von Home Assistant. Für eine reproduzierbare Versionsauswahl lässt sich anstelle von `stable` auch `2026.12.2` angeben. Der Container hat ein schreibgeschütztes Dateisystem mit einem temporären Verzeichnis. Projektdateien sind nur lesbar eingebunden. Der Testcontainer hat keinen Netzwerkzugang. Er benötigt keine Ports, Anmeldedaten oder vorhandene Home-Assistant-Konfiguration.

`docker_smoke.py` initialisiert Home Assistant Core in zwei frischen Prozessen mit gemeinsamem temporärem Konfigurationsordner. Die Integration wird über den HA-Loader, den Konfigurationsdialog und die regulären Entitätsplattformen eingerichtet. Zwei synthetische Quellsensoren mit der Plattform `mobile_app` liefern die Testmeldungen. Die Prüfung umfasst die Quellenauswahl, doppelte Einrichtung, fünf Entitäten je Telefon, alle sechs Meldungsarten über drei Eingabewege, Erinnerung und sonstige Meldungen, fehlerhafte Zeitstempel, Umbenennung, fehlende Quelle, Neuladen, Entfernen und Wiederherstellung. Beide Kartenvarianten für die Testgeräte werden mit der HA-Template-Engine gerendert.

Die [GitHub-Actions-Prüfungen](../.github/workflows/checks.yml) führen die Docker-Tests für die Mindestversion und die jeweils aktuelle stabile Version sowie Hassfest und HACS aus. Android, tatsächliche Zustellung aus dem Fachdienst, Klicks in der mobilen Oberfläche und der vollständige Marketplace-Updatevorgang sind keine Bestandteile der automatisierten Tests.

## Blueprint aus 0.1.0-alpha

Die Tests lesen direkt die ausgelieferten YAML-Dateien ein, ersetzen die beiden Blueprint-Eingaben und führen deren Jinja-Vorlagen mit fiktiven Zuständen aus. Sie brauchen Python 3.11 oder neuer und keine Verbindung zu Home Assistant. Für die Installation der Testpakete wird eine Internetverbindung benötigt.

Im Projektverzeichnis in einer virtuellen Python-Umgebung ausführen.

```sh
python -m pip install -r tests/requirements.txt
python -m unittest discover -s tests -v
```

Die 16 Tests decken unter anderem alle sechs Meldungsarten jeweils über Titel, Textattribut und Sensorzustand ab. Geprüft werden auch die Verarbeitung in Reihenfolge, Wiederholungen, Zeitumrechnung, fehlende Werte, fremde Apps, ein wiederhergestellter Speicher und der Ausschluss von Rohtext aus der Karte.

### Optionale Prüfung mit Home Assistant Core

Für Entwickler mit einer separaten Testumgebung mit Python 3.12 und HA Core 2025.1.4 steht zusätzlich `python tests/check_ha_core.py` bereit. Dieser Test nutzt versionsabhängige interne Schnittstellen von HA Core. Er prüft das Blueprint-Schema, setzt die Eingaben ein und führt den Zustandsauslöser, die Aktionen und die Kartenvorlage mit fiktiven Zuständen aus. Ein lokaler Testdienst ersetzt den Text-Helfer. Das Skript benötigt keine Anmeldedaten und startet keinen HA-Server.

### Was zusätzlich in Home Assistant zu prüfen ist

1. Den Blueprint in einer Testinstanz importieren und eine Automation mit einem eigenen Test-Helfer erstellen.
2. Eine reguläre Meldung der App abwarten. Bei einer Einnahmeerinnerung erwartest du eine Empfangszeit und noch keinen neuen Rezeptstatus.
3. Beim nächsten tatsächlich ausgestellten Rezept prüfen, ob der passende Hinweis und die Zeit der Android-Benachrichtigung erscheinen.
4. Nach einer späteren Erinnerung müssen Rezepttext und Rezeptzeit unverändert bleiben. Die Empfangszeit muss sich ändern.
5. Die Automation einmal manuell ausführen. Dieselbe Benachrichtigung darf die Empfangszeit nicht verändern.

Die Offline-Tests bilden nur die für diese Vorlagen nötigen Home-Assistant-Funktionen nach. Sie prüfen weder Android-Berechtigungen noch das tatsächliche Push-Verhalten der App. Für Tests sind keine Änderungen an einem Medikamentenplan oder am echten Sensor nötig.

Bitte bei Fehlermeldungen nur Versionsnummern und einen reproduzierbaren Ablauf mit erfundenen Daten teilen. Keine echten Rezepte, IDs, QR-Codes, Screenshots von Sensorattributen oder vollständigen Traces in öffentliche Issues stellen.
