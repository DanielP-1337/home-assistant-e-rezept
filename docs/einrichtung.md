# Blueprint unter Android einrichten

Diese Anleitung gilt für die eigenständige Blueprint-Variante aus 0.1.0-alpha. Für die ab 0.2.0-alpha verfügbare [Integration mit grafischer Einrichtung](integration.md) sind weder ein Text-Helfer noch diese Automation nötig.

[Zurück zur Übersicht](../README.md) · [Karte öffnen](../dashboard/karte.yaml) · [Tests](../tests/README.md)

Du brauchst Home Assistant ab der im Blueprint gesetzten Mindestversion 2025.1.0, die Android Companion App und **Das E-Rezept** der gematik mit deutschsprachigen Benachrichtigungen. Das Smartphone muss in Home Assistant bereits über die Companion App registriert sein.

## Datenschutz

Lies diesen Abschnitt vor dem Aktivieren des Sensors.

- Android erteilt der Companion App weitreichenden Benachrichtigungszugriff. Begrenze anschließend in der Companion App die Liste der erlaubten Apps auf **E-Rezept**. Wenn du denselben Sensor bereits für andere Apps nutzt, prüfe vor einer Änderung die bestehenden Automationen.
- Der [Benachrichtigungssensor](https://companion.home-assistant.io/docs/core/sensors/#last-notification) kann Originaltexte und Kennungen an Home Assistant übertragen. Sie können im aktuellen Zustand, im Verlauf und in Sicherungen enthalten sein. Ein ausgeblendetes Dashboard allein schützt die zugrunde liegenden Entitäten nicht.
- Der neue Helfer enthält drei Zeitstempel und einen kurzen Statuscode. Auch diese Informationen können Rückschlüsse auf persönliche Vorgänge zulassen. Der Blueprint setzt die Anzahl gespeicherter Automationsspuren auf null.
- Verwende eine vertrauenswürdige HA-Instanz und prüfe, wer dort Zugriff hat. Teile keine Rohdaten, Zugangscodes, Rezept-IDs oder Screenshots echter Sensorattribute.

Wenn die Daten nicht im Verlauf erscheinen sollen, kannst du die beiden Entitäten im [Recorder](https://www.home-assistant.io/integrations/recorder/#configure-filter) ausschließen. Ersetze beide Beispiel-IDs durch deine Entitäten. Führe die Einträge mit einem eventuell vorhandenen `recorder`-Abschnitt in `configuration.yaml` zusammen.

```yaml
recorder:
  exclude:
    entities:
      - sensor.beispiel_last_notification
      - input_text.e_rezept_speicher
```

Prüfe nach einer YAML-Änderung die Konfiguration und starte Home Assistant neu. Der Filter wirkt auf künftige Verlaufseinträge. Bereits gespeicherte Daten, der aktuelle Zustand und die Wiederherstellung des Helfers sind davon getrennt.

## 1. Benachrichtigungen auswählen

1. Öffne in der gematik-App die Einstellungen deines angemeldeten Profils und dort **Push Nachrichten**. Aktiviere die gewünschten Kategorien für neue Rezepte und Statusänderungen. Je nach App-Version unterscheiden sich die Bezeichnungen.
2. Erlaube der E-Rezept-App unter Android, Benachrichtigungen anzuzeigen.
3. Öffne in der **Home Assistant Companion App** auf demselben Gerät **Einstellungen → Companion App → Sensoren verwalten → Letzte Benachrichtigung** (*Last notification*). Aktiviere den Sensor und erteile den gewünschten Benachrichtigungszugriff in Android.
4. Kehre zur Sensorseite zurück. Suche unter **Erlaubte Apps** (*Allow List*) nach **E-Rezept** oder **gematik**. Die passende Paket-ID lautet `de.gematik.ti.erp.app`. Wähle nur diese App. Lasse die Pflicht zur App-Auswahl eingeschaltet.
5. Suche in Home Assistant unter **Einstellungen → Geräte & Dienste → Entitäten** nach `last_notification` oder „Letzte Benachrichtigung“. Prüfe, ob das richtige Smartphone zugeordnet und die Entität aktiviert ist. Bei einer neuen App-Auswahl kann die Entität erst nach der ersten passenden Meldung erscheinen.

## 2. Text-Helfer anlegen

Öffne **Einstellungen → Geräte & Dienste → Helfer → Helfer erstellen → Text**. Vergib den Namen **E-Rezept Speicher**. Lasse die Mindestlänge bei 0 und die Maximallänge bei 100 Zeichen. Verwende keinen festen Startwert, damit der [Helfer den letzten Wert wiederherstellen kann](https://www.home-assistant.io/integrations/input_text/#restore-state).

Notiere die Entitäts-ID. Die Karte verwendet standardmäßig `input_text.e_rezept_speicher`. Verwende für jedes Smartphone einen eigenen Helfer, eine eigene Automation und eine eigene Karte. Die Automation überschreibt den Inhalt des ausgewählten Helfers.

## 3. Blueprint importieren und Automation erstellen

[![Blueprint in Home Assistant importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDanielP-1337%2Fhome-assistant-e-rezept%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fe_rezept.yaml)

1. Öffne den Button und prüfe, ob deine Home-Assistant-Instanz ausgewählt ist. Kontrolliere die Vorschau und wähle **Blueprint importieren**.
2. Alternativ öffne **Einstellungen → Automationen & Szenen → Blueprints → Blueprint importieren** und füge diese Adresse ein.

   ```text
   https://github.com/DanielP-1337/home-assistant-e-rezept/blob/main/blueprints/automation/e_rezept.yaml
   ```

3. Öffne **E-Rezept · Letzte Rezeptmeldung speichern** und erstelle eine Automation daraus.
4. Wähle bei **Letzte Benachrichtigung** den Sensor aus Schritt 1 und bei **E-Rezept-Speicher** den eigens angelegten Text-Helfer. Speichere die Automation und prüfe, ob sie aktiv ist.
5. Optional kannst du bei bereits gefülltem Sensor einmal **Aktionen ausführen** wählen. Dann übernimmt die Automation die derzeit vorliegende App-Meldung. Sie kann frühere Benachrichtigungen nicht nachladen. Das gilt auch für bereits ausgestellte Rezepte.

## 4. Dashboard-Karte einfügen

Öffne ein geeignetes, zugriffsbeschränktes Dashboard und wähle **Bearbeiten → Karte hinzufügen → Nach Karte → Manuell**. Kopiere den gesamten Inhalt von [karte.yaml](../dashboard/karte.yaml) in den Editor. Weicht die Entitäts-ID des Helfers ab, passe nur diese Zeile an.

```jinja
{%- set helfer = 'input_text.e_rezept_speicher' -%}
```

Prüfe die Vorschau und speichere die Karte. Der [App-Link](https://companion.home-assistant.io/docs/integrations/android-webview/#links) ist für die Android Companion App auf dem Gerät mit installierter E-Rezept-App gedacht. Falls der Link auf deinem Gerät nicht reagiert, öffne die App direkt.

## 5. Funktion prüfen

Eine reguläre Einnahmeerinnerung der App genügt für den ersten Übertragungstest. Warte dafür auf eine ohnehin eingerichtete Benachrichtigung. Ändere keinen Einnahmeplan für den Test.

| Ereignis | Letzte Rezeptmeldung | Letzte erfolgreiche Übertragung |
| --- | --- | --- |
| Noch keine gültige App-Meldung | Leer | Noch kein Empfang |
| Erste Einnahmeerinnerung | Bleibt leer | Wird ergänzt |
| Neues E-Rezept | Meldung und Android-Zeit | Wird aktualisiert |
| Weitere Erinnerung, Rechnung oder Apothekenchat | Bleibt erhalten | Wird aktualisiert |
| Nächste erkannte Rezeptmeldung | Ersetzt den vorherigen Eintrag | Wird aktualisiert |
| Andere App, doppelter oder älterer Zeitstempel | Unverändert | Unverändert |

Die Rezeptzeit kommt aus dem Android-Feld `post_time`. Die Empfangszeit stammt aus [`last_updated` des Sensorzustands](https://www.home-assistant.io/docs/configuration/state_object/). Bei der manuellen Erstübernahme ist das der Zeitpunkt der letzten Zustands- oder Attributänderung. Bei einem wiederhergestellten Sensor kann dieser von der ursprünglichen Zustellung abweichen. Die Anzeige ist kein regelmäßiger Verbindungstest.

## Häufige Fragen

**Weshalb ist die Rezeptmeldung leer?**

Nur bekannte deutsche Texte oder Titel lösen den Wechsel des Rezeptstatus aus. Der Blueprint akzeptiert dafür `fcm_push_channel` oder einen fehlenden Kanal. Eine allgemeine Push-Nachricht enthält unter Umständen keinen erkennbaren Status. Ein Status kann später veraltet sein. Details und einlösbare Rezepte siehst du in der gematik-App.

**Warum ändert sich die Empfangszeit nicht?**

Prüfe die App-Auswahl, die Android-Berechtigungen, die ausgewählten Entitäten und die aktivierte Automation. Fehlt der Zeitstempel, ist er älter oder gleich dem letzten Wert oder liegt er mehr als 24 Stunden in der Zukunft, ignoriert die Automation die Meldung. Kontrolliere auch Datum und Uhrzeit beider Geräte.

**Was bedeutet der Helferwert?**

Die vier durch `|` getrennten Felder sind die neueste Android-Zeit in Millisekunden, der HA-Empfang in Sekunden, der Statuscode und die Android-Zeit der Rezeptmeldung in Millisekunden. `leer` und der letzte Wert `0` bedeuten, dass bisher keine Rezeptmeldung erkannt wurde. Die Zeitwerte beziehen sich auf die Unix-Epoche. Die Karte zeigt die lokale HA-Zeit.

**Wie aktualisiere ich die Installation?**

Lies die [Versionshinweise](../CHANGELOG.md). Beim Import von `main` kannst du unter **Blueprints** den [erneuten Import](https://www.home-assistant.io/docs/automation/using_blueprints/#re-importing-a-blueprint) auswählen. Er betrifft alle Automationen dieses Blueprints. Aktualisiere die manuell eingefügte Karte bei Bedarf separat und behalte deine Helfer-ID bei.

**Wie entferne ich das Projekt?**

Entferne die Karte und die zugehörige Automation. Wenn keine weitere Automation den Blueprint verwendet, kannst du ihn entfernen. Lösche den Text-Helfer nur, wenn du den gespeicherten Stand nicht mehr brauchst. Prüfe, ob andere Funktionen den Benachrichtigungssensor benötigen, bevor du den Android-Zugriff widerrufst.

## Technische Quellen

Die [gematik beschreibt die Push-Funktionen](https://www.gematik.de/newsroom/news-detail/e-rezept-app-mit-push-nachrichten-nichts-mehr-verpassen). Der öffentliche Android-Quellcode zeigt die Zuordnung der [Push-Typen](https://github.com/gematik/E-Rezept-App-Android/blob/5c0f0b13c17951cb7ae176c2d7b7c1cfc70e2bb2/app/push-notifications/src/main/kotlin/de/gematik/ti/erp/app/pushnotifications/domain/model/IncomingPushNotification.kt#L60-L99) und den [separaten Erinnerungskanal](https://github.com/gematik/E-Rezept-App-Android/blob/5c0f0b13c17951cb7ae176c2d7b7c1cfc70e2bb2/app/features/src/main/kotlin/de/gematik/ti/erp/app/medicationplan/alarm/MedicationPlanNotificationManager.kt#L38-L96).
