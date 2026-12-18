# E-Rezept als Integration einrichten

[Übersicht](../README.md) · [Karte](../dashboard/integration.yaml) · [Tests](../tests/README.md) · [Blueprint-Variante](einrichtung.md)

Die Integration benötigt Home Assistant ab 2025.1.4, die Android Companion App und **Das E-Rezept** der gematik mit deutschsprachigen Benachrichtigungen. Das Handy muss bereits mit deiner HA-Instanz verbunden sein. Die Erkennung erfolgt lokal anhand des Benachrichtigungssensors. Die Integration benötigt weder einen Zugang zur Krankenkasse noch eine eigene Internetverbindung.

## Datenschutz

Lies diesen Abschnitt vor dem Aktivieren des Sensors.

- Android gewährt der Companion App weitreichenden Zugriff auf Benachrichtigungen. Begrenze anschließend die App-Auswahl für diesen Sensor auf **E-Rezept**. Prüfe vor dem Ändern der Liste, ob bestehende Automationen weitere Apps benötigen.
- Der [HA-Quellsensor](https://companion.home-assistant.io/docs/core/sensors/#last-notification) kann Originaltexte und Kennungen enthalten. Sie können auch in Verlauf und Sicherungen vorkommen. Eine eingeschränkte Dashboard-Sichtbarkeit schützt die dahinterliegenden Entitäten allein nicht.
- Die Integration speichert pro eingerichtetem Smartphone den letzten Stand in einer eigenen Datei unter `.storage`. Darin stehen drei Zeitstempel sowie je ein kurzer Code für Status und Meldungstyp. Die Konfiguration referenziert den Eintrag der HA-Entitätsregistrierung und enthält den gewählten Namen. Die Integration speichert keine Kopie des Meldungstextes. Auch die abgeleiteten Entitäten können persönliche Informationen verraten.
- Verwende eine vertrauenswürdige HA-Instanz und prüfe die Zugriffsrechte. Poste keine echten Sensorattribute, Traces, Rezept-IDs, QR-Codes oder persönlichen Screenshots in öffentlichen Issues.

Wenn du künftige Verlaufseinträge vermeiden möchtest, kannst du den Quellsensor und die fünf neuen Entitäten im [Recorder](https://www.home-assistant.io/integrations/recorder/#configure-filter) ausschließen. Passe die Beispiel-IDs an. Ergänze einen vorhandenen `recorder`-Abschnitt in `configuration.yaml`, prüfe die Konfiguration und starte Home Assistant danach neu.

```yaml
recorder:
  exclude:
    entities:
      - sensor.beispiel_last_notification
      - sensor.e_rezept_status
      - sensor.e_rezept_letzte_meldung
      - sensor.e_rezept_letzte_uebertragung
      - sensor.e_rezept_meldungstyp
      - binary_sensor.e_rezept_sensor_verfuegbar
```

Der Ausschluss löscht keine vorhandenen Daten. Der aktuelle Sensorzustand und der lokale Speicher der Integration bleiben erhalten.

## 1. Smartphone vorbereiten

1. Erlaube unter Android die Benachrichtigungen der gematik-App. Aktiviere in deinem angemeldeten Profil unter **Push Nachrichten** die gewünschten Meldungen für neue Rezepte und Statusänderungen. Die Bezeichnungen hängen von der App-Version ab.
2. Öffne in der Home Assistant Companion App **Einstellungen → Companion App → Sensoren verwalten → Letzte Benachrichtigung** (*Last notification*). Aktiviere den Sensor und erteile den gewünschten Benachrichtigungszugriff.
3. Öffne die erlaubten Apps (*Allow List*) des Sensors. Suche nach **E-Rezept** oder **gematik** und wähle nur `de.gematik.ti.erp.app`. Lasse die Pflicht zur App-Auswahl aktiv.
4. Prüfe unter **Einstellungen → Geräte & Dienste → Entitäten**, ob „Letzte Benachrichtigung“ beim richtigen Smartphone aktiviert ist. Nach der Einrichtung kann es bis zur ersten zulässigen Nachricht dauern, bis die Entität erscheint.

## 2. Integration installieren

Wähle einen der folgenden Wege. Installiere die Integration nur einmal pro HA-Instanz. Für weitere Smartphones genügt Schritt 3.

### Marketplace oder HACS

[Benutzerdefiniertes Repository öffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=DanielP-1337&repository=home-assistant-e-rezept&category=integration)

Das Projekt ist eine Vorabversion außerhalb des Standardkatalogs. Für benutzerdefinierte Repositories braucht der [Marketplace](https://www.home-assistant.io/integrations/marketplace/#custom-repositories) eine Verbindung mit GitHub.

1. Ab HA 2026.11 unter **Einstellungen → Marketplace → Über Link hinzufügen** die Adresse `https://github.com/DanielP-1337/home-assistant-e-rezept` eintragen. In älteren Installationen mit HACS das Menü **Benutzerdefinierte Repositories** verwenden.
2. Als Typ **Integration** auswählen, das Repository hinzufügen und öffnen. Bei Bedarf Vorabversionen einblenden und `v0.2.0-alpha` auswählen. Beachte, dass `v0.1.0-alpha` ausschließlich den Blueprint enthält.
3. Die Installation bestätigen. Falls HA einen Neustart anfordert, diesen durchführen. Wird die Alpha nicht angeboten, den folgenden manuellen Weg verwenden.

### Manuell

1. Im [Release v0.2.0-alpha](https://github.com/DanielP-1337/home-assistant-e-rezept/releases/tag/v0.2.0-alpha) die Datei **e_rezept.zip** herunterladen und entpacken.
2. Den vollständigen Ordner `e_rezept` mit `brand` und `translations` in den Ordner `custom_components` deiner HA-Konfiguration kopieren. Danach muss die Datei `custom_components/e_rezept/manifest.json` vorhanden sein. Im alternativen Archiv **Source code (zip)** liegt der benötigte Ordner unter `custom_components/e_rezept`.
3. Home Assistant neu starten. Manuelle Installationen auch manuell aktualisieren.

## 3. Smartphone hinzufügen

Öffne **Einstellungen → Geräte & Dienste → Integration hinzufügen → E-Rezept**. Wähle den gewünschten Benachrichtigungssensor und einen Namen. Der Vorschlag **E-Rezept** passt zur Beispielkarte. Für ein zweites Gerät verwende einen unterscheidbaren Namen, etwa **E-Rezept Tablet**.

Die Auswahlliste enthält nur aktivierte Sensoren der Integration `mobile_app` mit dem Companion-Schlüssel `last_notification`. Die Integration erkennt umbenannte Entitäten an ihrem Registrierungseintrag. Dasselbe Gerät lässt sich mit derselben Quellentität nur einmal einrichten. Falls der Quellsensor aus HA gelöscht und neu registriert wird, hat er eine neue Identität. Richte diesen dann als neue Quelle ein.

Beim Einrichten übernimmt die Integration die aktuell vorliegende gültige App-Meldung. Sie kann keine älteren Meldungen nachladen. Eine Einnahmeerinnerung als erste Nachricht ergibt daher eine Übertragungszeit und einen leeren Rezeptstatus.

## 4. Karte hinzufügen

Öffne das gewünschte Dashboard, wähle **Bearbeiten → Karte hinzufügen → Nach Karte → Manuell** und kopiere den gesamten Inhalt von [integration.yaml](../dashboard/integration.yaml) in den Editor. Bei einem zweiten Gerät mit dem Namen **E-Rezept Tablet** passe die Anfangszeile entsprechend an.

```jinja
{%- set basis = 'e_rezept_tablet' -%}
```

Vergleiche bei fehlenden Werten die tatsächlichen IDs auf der Geräteseite mit den fünf Zeilen am Anfang der Karte. Bei Namenskonflikten kann HA Nummern anhängen. Der Link zur [Android-App](https://companion.home-assistant.io/docs/integrations/android-webview/#links) ist für die Companion App auf dem Smartphone mit installierter E-Rezept-App gedacht. Falls er dort nicht funktioniert, öffne die App direkt.

## Was bedeutet die Anzeige?

Die folgenden Werte sind für eigene Automationen geeignet. Die Oberfläche zeigt übersetzte Texte an.

| Entität bei Standardnamen | Rohwert und Bedeutung |
| --- | --- |
| `sensor.e_rezept_status` | `leer`, `neu`, `angenommen`, `bereit`, `abgelehnt`, `geloescht` oder `abgerufen` |
| `sensor.e_rezept_letzte_meldung` | Android-Zeit der letzten erkannten Rezeptmeldung, bis dahin `unknown` |
| `sensor.e_rezept_letzte_uebertragung` | HA-Empfang der letzten verarbeiteten App-Benachrichtigung, bis dahin `unknown` |
| `sensor.e_rezept_meldungstyp` | `keine`, `rezept`, `erinnerung`, `apotheke`, `rechnung` oder `sonstige` |
| `binary_sensor.e_rezept_sensor_verfuegbar` | `on` bei nutzbarem Quellzustand, andernfalls `off` |

Die Rezeptzeit kommt aus `post_time`. Für die Übertragung zählt [`last_updated` des HA-Quellsensors](https://www.home-assistant.io/docs/configuration/state_object/). Bei der Ersteinrichtung kann der Zeitpunkt der letzten Sensoränderung vom ursprünglichen Empfang abweichen. Die Verfügbarkeit sagt nichts über eine aktive Netzwerkverbindung des Smartphones oder die Erreichbarkeit des E-Rezept-Dienstes aus.

- Ein bekannter deutscher Titel oder Meldungstext von `fcm_push_channel` oder ohne Kanal kann den Rezeptstatus ändern. Die App kann durch Updates andere Texte verwenden.
- Erinnerungen, Rechnungen, allgemeine Meldungen und Apothekenchats derselben App aktualisieren den Meldungstyp und die Übertragungszeit. Die letzte Rezeptmeldung bleibt erhalten.
- Andere Apps, fehlende oder ungültige Zeitstempel, doppelte und ältere Meldungen werden übersprungen. Dasselbe gilt für Meldungen mit einer Android-Zeit mehr als 24 Stunden in der Zukunft. Bei Problemen die Uhren beider Geräte prüfen.
- Pro Smartphone gibt es einen letzten Stand. Bei mehreren Rezepten und Profilen wird nicht zugeordnet, zu welchem Rezept eine Nachricht gehört. „Bereitgestellt“ ist keine verbindliche Abholbestätigung. Bitte immer den aktuellen Stand in der gematik-App prüfen.

Für einen Übertragungstest genügt eine ohnehin geplante Erinnerung. Ein Test erfordert keine Änderung des Einnahmeplans. Prüfe, ob der Meldungstyp auf **Einnahmeerinnerung** wechselt und der letzte Rezeptstatus erhalten bleibt.

## Vom Blueprint wechseln

1. Den bisherigen Text-Helfer und die Automation zunächst unverändert lassen. Richte die Integration mit derselben Quelle ein. Sie liest und bearbeitet den alten Helfer nicht.
2. Füge die neue Karte separat hinzu. Vergleiche beide Anzeigen nach der nächsten erkannten Rezeptmeldung. Wenn beim Wechsel nur eine Erinnerung im Quellsensor steht, kann allein die alte Karte noch die frühere Rezeptmeldung zeigen.
3. Sobald die neue Anzeige die gewünschten Meldungen erfasst, kannst du die alte Automation deaktivieren. Die alte Karte und der Helfer können als Rückfallmöglichkeit erhalten bleiben. Eine Rückkehr ist über die [Blueprint-Anleitung](einrichtung.md) möglich.

## Updates und Entfernung

Die [Marketplace-Updateverwaltung](https://www.home-assistant.io/integrations/marketplace/) bezieht benutzerdefinierte Repositories über GitHub. Bei Bedarf auf der Marketplace-Geräteseite des Projekts die standardmäßig deaktivierte Entität **Vorabversion** aktivieren und einschalten. Änderungen können zeitverzögert erscheinen. Nach einem Integrationsupdate HA neu starten. Eine manuell eingefügte Karte bei Bedarf separat aktualisieren. Eigene Entitäts-IDs dabei beibehalten.

Zum Entfernen zuerst die Karten und gegebenenfalls davon abhängige Automationen prüfen. Beim Löschen eines Integrationseintrags unter **Geräte & Dienste** wird sein zusätzlicher, lokal gespeicherter Stand entfernt. Quellsensor, Recorder-Verlauf, alte Backups und der optionale Blueprint werden dadurch nicht gelöscht. Entferne die Integrationsdateien erst, wenn kein Gerät mehr darüber eingerichtet ist.

## Quellen

Die [gematik](https://www.gematik.de/newsroom/news-detail/e-rezept-app-mit-push-nachrichten-nichts-mehr-verpassen) beschreibt die Push-Funktionen. Die Erkennung orientiert sich an den öffentlichen Android-Implementierungen der [Push-Typen](https://github.com/gematik/E-Rezept-App-Android/blob/5c0f0b13c17951cb7ae176c2d7b7c1cfc70e2bb2/app/push-notifications/src/main/kotlin/de/gematik/ti/erp/app/pushnotifications/domain/model/IncomingPushNotification.kt#L60-L99) und des [Erinnerungskanals](https://github.com/gematik/E-Rezept-App-Android/blob/5c0f0b13c17951cb7ae176c2d7b7c1cfc70e2bb2/app/features/src/main/kotlin/de/gematik/ti/erp/app/medicationplan/alarm/MedicationPlanNotificationManager.kt#L38-L96).
