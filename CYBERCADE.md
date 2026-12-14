# Cybercade – Arbeitsweise in diesem Repo

- `src/` enthält die Quellen, die wir bearbeiten (HTML, CSS, Theme-JSON …).
- `manifests/` ist das, was TCAdmin liest. Diese Dateien werden **erzeugt**, nicht von Hand bearbeitet.
- `python3 tools/build.py` erzeugt `manifests/` aus `src/`; `--check` prüft, ob alles aktuell ist.

## Neue Version veröffentlichen
1. Quellen in `src/…` ändern.
2. In `bundle.json` die `version` erhöhen (z. B. 1.0.0 → 1.0.1); TCAdmin erkennt Updates nur so.
3. `python3 tools/build.py`, committen, pushen.
4. Im Panel: Settings → Plugin Repositories → Sync, danach das Plugin aktualisieren.

## Bundles
| Quelle | Plugin |
|---|---|
| `src/theme-bundles/cybercade-glass` | `Cybercade.ThemeBundles.CybercadeGlass` |
