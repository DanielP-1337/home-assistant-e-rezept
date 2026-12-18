<img src="custom_components/e_rezept/brand/icon.png" width="82" height="82" align="right" alt="Rezeptblatt mit Häkchen">

# E-Rezept für Home Assistant

**v0.2.0-alpha · Android · Deutsch und Englisch · MIT**

Ein neues E-Rezept kommt morgens an, mittags erinnert die App an eine Einnahme. Die Karte zeigt weiter den Hinweis vom Morgen. Darunter siehst du, wann Home Assistant zuletzt eine Benachrichtigung der E-Rezept-App empfangen hat und um welche Art von Meldung es sich handelte.

[![Home Assistant Tests](https://github.com/DanielP-1337/home-assistant-e-rezept/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/DanielP-1337/home-assistant-e-rezept/actions/workflows/checks.yml)
[Einrichtung und Datenschutz](docs/integration.md) · [Dashboard-Karte](dashboard/integration.yaml) · [Tests](tests/README.md) · [Änderungen](CHANGELOG.md)

> [!IMPORTANT]
> Die Integration verarbeitet Android-Benachrichtigungen der gematik-App **Das E-Rezept**. Sie hat keinen Zugriff auf die Gesundheitskarte oder den E-Rezept-Fachdienst. Sie zählt keine offenen Rezepte und bestätigt weder eine Einlösung noch eine Abholbereitschaft. Bitte den aktuellen Stand in der App prüfen.

## In vier Schritten zur Integration

1. **Smartphone vorbereiten.** In der Android Companion App den Sensor **Letzte Benachrichtigung** aktivieren. Nur **E-Rezept** in die App-Liste aufnehmen. Der [Quellsensor](https://companion.home-assistant.io/docs/core/sensors/#last-notification) kann sensible Inhalte an Home Assistant übermitteln. Lies zuerst die [Datenschutzhinweise](docs/integration.md#datenschutz).
2. **Installieren.** [Benutzerdefiniertes Repository in HACS oder Marketplace öffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=DanielP-1337&repository=home-assistant-e-rezept&category=integration) und die Integration installieren. Dies ist eine Vorabversion. Wenn sie nicht angeboten wird, findest du in der [Anleitung](docs/integration.md) auch den manuellen Weg.
3. **Gerät hinzufügen.** Nach der Installation unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **E-Rezept** suchen. Benachrichtigungssensor und Namen auswählen. Für weitere Smartphones den Schritt mit einem anderen Namen wiederholen.
4. **Dashboard einrichten.** Entitäten direkt verwenden oder [integration.yaml](dashboard/integration.yaml) als manuelle Karte einfügen. Die Karte ist optional. Der Marketplace aktualisiert die Integration. Eine kopierte Karte musst du bei Änderungen separat aktualisieren.

Für die Integration brauchst du weder eine eigene Automation noch einen Text-Helfer. Die Einrichtung erfolgt über die Oberfläche. Erforderlich sind Home Assistant ab 2025.1.4 und die deutsche E-Rezept-App auf Android. Die Oberfläche unterstützt Deutsch und Englisch, die Erkennung ist auf deutschsprachige Benachrichtigungen ausgelegt.

## Fünf Entitäten pro Smartphone

Beispiel für den Namen **E-Rezept** mit den von Home Assistant vorgeschlagenen Entitäts-IDs.

| Entität | Was sie anzeigt |
| --- | --- |
| `sensor.e_rezept_status` | Letzte erkannte Rezeptmeldung, etwa „Apotheke bearbeitet das Rezept“ |
| `sensor.e_rezept_letzte_meldung` | Zeitpunkt der letzten erkannten Rezeptmeldung auf Android |
| `sensor.e_rezept_letzte_uebertragung` | Empfangszeit der jüngsten verarbeiteten App-Meldung in Home Assistant |
| `sensor.e_rezept_meldungstyp` | Rezept, Erinnerung, Apothekennachricht, Rechnung oder sonstige Meldung |
| `binary_sensor.e_rezept_sensor_verfuegbar` | Ob der Quellsensor in HA gerade einen nutzbaren Zustand hat |

Die Integration unterscheidet neue, in Bearbeitung befindliche, bereitgestellte, abgelehnte, gelöschte und abgerufene Rezepte. Andere Benachrichtigungen derselben App aktualisieren nur die Übertragungszeit und den Meldungstyp. Die letzte erkannte Rezeptmeldung bleibt über Neustarts hinweg erhalten. Die Speicherung erfolgt lokal pro Smartphone. Mehrere Profile in derselben App sind nicht getrennt.

## Bestehenden Blueprint weiterverwenden

Die [Blueprint-Anleitung](docs/einrichtung.md), [Automation](blueprints/automation/e_rezept.yaml) und [bisherige Karte](dashboard/karte.yaml) bleiben verfügbar. Der [optionale Wechsel zur Integration](docs/integration.md#vom-blueprint-wechseln) verändert den alten Helfer nicht. Es gibt keine automatische Übernahme seines Verlaufs.

| Neue Verordnung | Spätere Erinnerung |
| --- | --- |
| ![Fiktive Meldung eines neuen E-Rezepts](docs/neu.jpg) | ![Die Meldung der Apotheke bleibt nach einer späteren Erinnerung erhalten](docs/angenommen.jpg) |

*Fiktive Beispiele aus der Kartenvorschau der Blueprint-Version. Die neue Integrationskarte zeigt zusätzlich den Meldungstyp.*

## Teststand

Die [Docker-Tests](tests/README.md) prüfen die Einrichtung, zwei Geräte, Meldungserkennung, Kartenausgabe und Wiederherstellung mit synthetischen Daten. Bei der ursprünglichen Automation wurde auch die Übertragung einer echten Einnahmeerinnerung geprüft. Ein durchgängiger Test mit einem neu ausgestellten Rezept steht noch aus. Bitte keine persönlichen Gesundheitsdaten in Issues veröffentlichen.

## English summary

An independent Home Assistant custom integration for German notifications from gematik’s Android app. Set it up once per phone using the Companion App’s Last notification sensor. Five entities expose the last recognized prescription message, two timestamps, the latest notification type and source availability. Medication reminders preserve the previous prescription message. The integration stores only fixed codes and timestamps. The source sensor can contain sensitive data. This project cannot retrieve prescriptions or verify their current validity.

[MIT-Lizenz](LICENSE) · Unabhängiges Community-Projekt.
