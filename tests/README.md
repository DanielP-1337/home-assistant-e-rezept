# Tests ohne Gesundheitsdaten

Die Tests lesen direkt die ausgelieferten YAML-Dateien ein, ersetzen die beiden Blueprint-Eingaben und führen deren Jinja-Vorlagen mit fiktiven Zuständen aus. Sie brauchen Python 3.11 oder neuer und keine Verbindung zu Home Assistant. Für die Installation der Testpakete wird eine Internetverbindung benötigt.

Im Projektverzeichnis in einer virtuellen Python-Umgebung ausführen.

```sh
python -m pip install -r tests/requirements.txt
python -m unittest discover -s tests -v
```

Die 16 Tests decken unter anderem alle sechs Meldungsarten jeweils über Titel, Textattribut und Sensorzustand ab. Geprüft werden auch die Verarbeitung in Reihenfolge, Wiederholungen, Zeitumrechnung, fehlende Werte, fremde Apps, ein wiederhergestellter Speicher und der Ausschluss von Rohtext aus der Karte.

## Optionale Prüfung mit Home Assistant Core

Für Entwickler mit einer separaten Testumgebung mit Python 3.12 und HA Core 2025.1.4 steht zusätzlich `python tests/check_ha_core.py` bereit. Dieser Test nutzt versionsabhängige interne Schnittstellen von HA Core. Er prüft das Blueprint-Schema, setzt die Eingaben ein und führt den Zustandsauslöser, die Aktionen und die Kartenvorlage mit fiktiven Zuständen aus. Ein lokaler Testdienst ersetzt den Text-Helfer. Das Skript benötigt keine Anmeldedaten und startet keinen HA-Server.

## Was zusätzlich in Home Assistant zu prüfen ist

1. Den Blueprint in einer Testinstanz importieren und eine Automation mit einem eigenen Test-Helfer erstellen.
2. Eine reguläre Meldung der App abwarten. Bei einer Einnahmeerinnerung erwartest du eine Empfangszeit und noch keinen neuen Rezeptstatus.
3. Beim nächsten tatsächlich ausgestellten Rezept prüfen, ob der passende Hinweis und die Zeit der Android-Benachrichtigung erscheinen.
4. Nach einer späteren Erinnerung müssen Rezepttext und Rezeptzeit unverändert bleiben. Die Empfangszeit muss sich ändern.
5. Die Automation einmal manuell ausführen. Dieselbe Benachrichtigung darf die Empfangszeit nicht verändern.

Die Offline-Tests bilden nur die für diese Vorlagen nötigen Home-Assistant-Funktionen nach. Sie prüfen weder Android-Berechtigungen noch das tatsächliche Push-Verhalten der App. Für Tests sind keine Änderungen an einem Medikamentenplan oder am echten Sensor nötig.

Bitte bei Fehlermeldungen nur Versionsnummern und einen reproduzierbaren Ablauf mit erfundenen Daten teilen. Keine echten Rezepte, IDs, QR-Codes, Screenshots von Sensorattributen oder vollständigen Traces in öffentliche Issues stellen.
