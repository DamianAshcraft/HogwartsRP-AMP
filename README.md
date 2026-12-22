# Hogwarts RP AMP 0.1.0 – Testentwurf
Nicht produktiv einsetzen. AMP-Import und AutoMap noch nicht live getestet.
Native Linux-Instanz; feste Releases 1.19.3 / 0.13.0. Installation kopiert vorhandene Ressourcen und Konfigurationen nicht über; kein echtes Foundations-Upgrade.
Vor erstem Start server/server.json aus der Referenzinstallation kopieren und Passwort, package-secret, Port sowie maxplayers prüfen. server/data/hmp-mysql.json auf eine separate Testdatenbank konfigurieren; keine produktiven Zugangsdaten übernehmen. Dateirechte 600 für sensible Dateien. Kein Bootstrap-Secret dauerhaft setzen.
Die verschachtelten mod-Einstellungen, CurseForge-Liste und Foundations-Konfigurationen vorerst per Dateimanager bearbeiten. Eigene Ressourcen unter server/resources/ ablegen. Keine automatische Mod-Installation, Datenbank-Backups oder Rollbacks enthalten.
install-reference.sh ist die lesbare Referenz des Inline-Installationsschritts, aus dem AMP-Instanzverzeichnis ausführen, nicht als root. Keine bestehende Instanz überschreiben. Vor erneutem Update Server stoppen und sichern. Repository-Registrierung und Manifest origin/url müssen passend zum tatsächlichen Hosting eingerichtet werden.
