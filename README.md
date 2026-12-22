# HogwartsRP AMP 0.2.0 – Testversion
ArcaneMP 1.19.3 / Foundations 0.13.0. Bestehende AppConfigId und Repository-ID bleiben erhalten.

## Upgrade
Server stoppen. Instanz und Datenbank sichern. Dateien im Repository main ersetzen, Fetch Latest in ADS ausführen. Bestehende Instanz auf aktualisierte Konfiguration prüfen; nicht löschen. Kein Server-Update erforderlich, wenn nur das Template aktualisiert wird.

## Wichtiger Test: AutoMap
Die zweite JSON-Datei nutzt AutoMap wie die bisherige Serverdatei. Die Zuordnung über eindeutige db_-FieldNames und ParamFieldName ist in AMP noch nicht live verifiziert. Insbesondere host, port und password kommen in beiden JSON-Dateien vor. Vor dem Start beide Dateien im Dateimanager kontrollieren. Falls AMP Werte verwechselt oder nicht schreibt, die bisherige metaconfig/config aus 0.1.0 wiederherstellen und Datenbankdatei manuell konfigurieren. Keine produktiven Zugangsdaten verwenden. Keine Passwörter in GitHub.

## Datenbank
Separate Datenbank hogwartsrp_test und Benutzer vorab erstellen. Native Instanz empfohlen; bei Docker funktioniert 127.0.0.1 nur für Dienste im selben Container. MariaDB nicht öffentlich freigeben. In server/data/hmp-mysql.json enabled=true und korrekte Zugangsdaten prüfen. Serverpasswort und package-secret in server/server.json setzen. Token erst nach erfolgreichem Test eintragen. Öffentlicher Name wird extern verwaltet, interner Name über AMP Friendly Name.

## Grenzen
Gameplay-Unterfelder mod.* und CurseForge weiterhin per Dateimanager in server/server.json bearbeiten; verschachtelte AutoMap-Syntax nicht verifiziert. Eigene Ressourcen unter server/resources/, Daten unter server/data/. Installer kopiert fehlende Dateien, überschreibt vorhandene Ressourcen und Daten nicht; kein vollständiger Foundations-Upgrade-Mechanismus. Kein grafischer Modmanager, kein Backup/Restore-Automatismus. Keine Datenbankanlage durch AMP. Vor Start Dateirechte und JSON-Datentypen prüfen. Kein Live-Test dieser Version.
