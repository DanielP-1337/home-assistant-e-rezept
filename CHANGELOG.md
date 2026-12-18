# Versionshinweise

## v0.2.0-alpha

Die neue Integration wird getrennt vom bisherigen Blueprint eingerichtet. Der alte Helfer bleibt erhalten. Der Wechsel ist freiwillig und übernimmt keine früheren Rezeptmeldungen aus diesem Helfer. [Anleitung zum Wechsel](docs/integration.md#vom-blueprint-wechseln)

- Grafische Auswahl eines aktiven Android-Benachrichtigungssensors je Smartphone.
- Vier Sensoren für Rezeptstatus, Rezeptzeit, Empfangszeit und Meldungstyp sowie ein Binärsensor für die Verfügbarkeit des Quellsensors.
- Lokaler Speicher pro Eintrag, Wiederherstellung beim Neustart und Erkennung umbenannter Quellen.
- Deutsche und englische Oberfläche, eigene Symbole und eine [optionale Karte](dashboard/integration.yaml).
- Installation als benutzerdefiniertes Marketplace- oder HACS-Repository. Der Standardkatalog und ein Update zwischen zwei Integrationsversionen sind noch nicht Teil dieses Tests.
- Docker-Tests mit zwei Home-Assistant-Versionen, HACS-Validierung und Hassfest.

Der Test mit einer echten neu ausgestellten Verordnung steht weiterhin aus. Die Integration beobachtet Benachrichtigungen und kann keinen aktuellen Rezeptbestand ermitteln.

## v0.1.0-alpha

Erste öffentliche Testversion für die deutsche E-Rezept-App unter Android.

- Der Blueprint lässt den Android-Benachrichtigungssensor und einen eigenen Text-Helfer auswählen.
- Die Dashboard-Karte zeigt die letzte erkannte Rezeptmeldung und den Empfangszeitpunkt getrennt an.
- Einnahmeerinnerungen und unbekannte App-Meldungen erhalten den letzten Rezeptstatus. Doppelte und ältere Benachrichtigungen werden übersprungen.
- Sechs deutsche Meldungstypen, zwei fiktive Kartenbeispiele und reproduzierbare Offline-Tests sind enthalten.

**Noch offen** ist der durchgängige Praxistest mit einem neu ausgestellten E-Rezept. Der letzte Hinweis kann sich auf ein anderes Rezept oder Profil beziehen. Bitte den tatsächlichen Stand in der gematik-App prüfen.
