# E-Rezept für Home Assistant

**v0.1.0-alpha · Android · Deutsch · MIT**

Ein neues E-Rezept kommt morgens an, mittags erinnert die App an eine Einnahme. Die Karte zeigt weiter die Rezeptmeldung vom Morgen. Darunter siehst du, wann Home Assistant zuletzt eine Benachrichtigung der E-Rezept-App empfangen hat.

[![Blueprint in Home Assistant importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDanielP-1337%2Fhome-assistant-e-rezept%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fe_rezept.yaml)

[Einrichtung](docs/einrichtung.md) · [Karten-YAML](dashboard/karte.yaml) · [Blueprint](blueprints/automation/e_rezept.yaml) · [Tests](tests/README.md)

| Neues Rezept | Spätere Erinnerung |
| --- | --- |
| ![Die Meldung Neues E-Rezept erhalten und die Übertragung liegen kurz hintereinander.](docs/neu.jpg) | ![Die Apotheke bearbeitet das Rezept seit 11:10 Uhr. Die spätere Erinnerung aktualisiert nur die Übertragungszeit auf 12:15:03 Uhr.](docs/angenommen.jpg) |

*Beide Screenshots stammen aus der Home-Assistant-Kartenvorschau mit frei erfundenen Meldungen und Zeiten.*

## Was die Karte anzeigt

Die Automation erkennt sechs deutsche Meldungen aus der Android-App **Das E-Rezept** der gematik. Sie kann ein neues, in Bearbeitung befindliches, bereitgestelltes, abgelehntes, gelöschtes oder abgerufenes Rezept anzeigen. Dafür genügt der Android-Sensor [Letzte Benachrichtigung](https://companion.home-assistant.io/docs/core/sensors/#last-notification).

- **Letzte Rezeptmeldung** zeigt die zuletzt erkannte Nachricht und den Zeitpunkt, zu dem Android sie angezeigt hat.
- **Letzte erfolgreiche Übertragung** zeigt die letzte verarbeitete Benachrichtigung der App in Home Assistant. Sie kann auch eine Einnahmeerinnerung, Rechnung oder Apothekennachricht sein.

Die Anzeige kann veraltet sein. Das Projekt liest weder die Gesundheitskarte noch den E-Rezept-Fachdienst aus. Es zählt keine offenen Rezepte und bestätigt keine Abholbereitschaft oder Einlösung. Bei mehreren Rezepten oder Profilen gilt die letzte erkannte Meldung für das ganze Gerät. Den aktuellen Stand bitte immer in der E-Rezept-App prüfen.

## In vier Schritten zur Karte

1. **Android vorbereiten.** In der gematik-App die gewünschten Push-Nachrichten erlauben. In der Home Assistant Companion App den Sensor **Letzte Benachrichtigung** aktivieren und nur **E-Rezept** auswählen.
2. **Helfer anlegen.** In Home Assistant einen eigenen Text-Helfer **E-Rezept Speicher** ohne festen Startwert anlegen. Die übliche Maximallänge von 100 Zeichen genügt.
3. **Automation erstellen.** [Blueprint importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDanielP-1337%2Fhome-assistant-e-rezept%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fe_rezept.yaml), daraus eine Automation erstellen, Benachrichtigungssensor und Text-Helfer auswählen und speichern.
4. **Karte hinzufügen.** [Karten-YAML](dashboard/karte.yaml) als manuelle Karte einfügen. Bei abweichender Helfer-ID die Zeile mit `set helfer` anpassen.

Der Import-Button lädt nur die Automationsvorlage. Die [ausführliche Anleitung](docs/einrichtung.md) enthält die manuelle Importadresse, den ersten Test und Lösungen für häufige Probleme. [Home Assistant verteilt Blueprints direkt per URL](https://contributors.home-assistant.io/marketplace/guides/blueprints/). HACS und Marketplace sind für dieses Projekt nicht erforderlich.

> [!IMPORTANT]
> Die Companion App benötigt Android-Benachrichtigungszugriff. Der Quellsensor kann Text, Kennungen und andere sensible Daten an Home Assistant übertragen. Der zusätzliche Helfer speichert nur einen Statuscode und Zeitstempel. Auch diese können privat sein. Bitte lies vor der Einrichtung die [Datenschutzhinweise](docs/einrichtung.md#datenschutz).

## Stand der Alpha

Die Übertragung einer echten Einnahmeerinnerung vom Android-Gerät zu Home Assistant wurde mit der ursprünglichen Automation geprüft. Für die Erkennung der Rezeptmeldungen gibt es [synthetische Tests](tests/README.md). Der durchgängige Test mit einem neu ausgestellten E-Rezept steht noch aus. Änderungen an Sprache, Texten, Paketnamen oder Benachrichtigungskanälen können die Erkennung beeinflussen.

Unabhängiges Community-Projekt. Die Lösung benötigt keine Zugangsdaten der Krankenkasse in Home Assistant. Sie ist für die deutsche gematik-App auf Android ausgelegt. iOS und andere Apps werden in dieser Version nicht unterstützt.

## English summary

This Home Assistant automation blueprint and dashboard card show the latest recognized German e-prescription notification from gematik’s Android app. Medication reminders update the last receipt time while preserving the previous prescription message. The project reads Android notifications only. It cannot list active prescriptions. Treat the source sensor and its history as sensitive.

[MIT-Lizenz](LICENSE) · [Versionshinweise](CHANGELOG.md)
