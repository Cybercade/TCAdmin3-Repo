#!/usr/bin/env python3
"""Baut aus src/theme-bundles/<name>/ die Plugin-Dateien unter manifests/theme-bundles/<Ordner>/<Version>/.

Quelle je Bundle:
  bundle.json   Identifier, Name, Version, Surfaces
  theme.json    Theme-Export aus dem Panel (Palette, Layout, Login, Ladebildschirm)
  base.css      Stylesheet des Layout-Templates
  <Surface>.html  Inhalt je Surface (z. B. LoginPage.html)
  manifest.md   (optional) longDescription

Aufruf:  python3 tools/build.py            # alle Bundles
         python3 tools/build.py --check    # nur prüfen, ob manifests/ aktuell ist
"""
import datetime, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPORT_VERSION = "3.25.46.0"


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)


def build(src):
    meta = json.loads((src / "bundle.json").read_text())
    out = ROOT / "manifests" / "theme-bundles" / meta["folder"] / meta["version"]
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.0000000Z")

    theme = json.loads((src / "theme.json").read_text())
    theme["name"] = meta["name"]
    theme["themeId"] = 0

    template = {
        "__TCA:ExportVersion": EXPORT_VERSION,
        "__TCA:ExportedAt": now,
        "layoutTemplateId": 0,
        "name": meta["templateName"],
        "css": (src / "base.css").read_text(),
        "contents": [
            {"templateKey": key, "content": (src / f"{key}.html").read_text(), "enabled": True}
            for key in meta["surfaces"]
        ],
    }

    theme_file = f'{meta["name"]}.json'
    template_file = f'{meta["name"]} Template.json'
    desc = (src / "manifest.md").read_text() if (src / "manifest.md").exists() else f'# {meta["name"]}\n'
    manifest = "\n".join([
        f'identifier: {yaml_str(meta["identifier"])}',
        f'name: {yaml_str(meta["name"])}',
        f'version: {yaml_str(meta["version"])}',
        f'minimumApplicationVersion: {yaml_str(meta["minimumApplicationVersion"])}',
        f'author: {yaml_str(meta["author"])}',
        f'shortDescription: {yaml_str(meta.get("shortDescription", meta["name"]))}',
        "longDescription: |",
        *["  " + line if line else "" for line in desc.rstrip().splitlines()],
        f'icon: {yaml_str(meta.get("icon", ""))}',
        "tags:",
        *[f"  - {yaml_str(t)}" for t in meta.get("tags", ["Theme", "Bundle"])],
        "files:",
        f"  - path: {yaml_str(theme_file)}",
        '    type: "ThemeConfig"',
        f"  - path: {yaml_str(template_file)}",
        '    type: "LayoutTemplateConfig"',
        "",
    ])

    files = {
        out / theme_file: json.dumps(theme, indent=2, ensure_ascii=False) + "\n",
        out / template_file: json.dumps(template, indent=2, ensure_ascii=False) + "\n",
        out / "manifest.yaml": manifest,
    }
    return files


def main():
    check = "--check" in sys.argv
    stale = []
    for src in sorted((ROOT / "src" / "theme-bundles").iterdir()):
        if not (src / "bundle.json").exists():
            continue
        for path, content in build(src).items():
            old = path.read_text() if path.exists() else None
            same = old is not None and _strip_ts(old) == _strip_ts(content)
            if check:
                if not same:
                    stale.append(path)
                continue
            if not same:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
                print("geschrieben:", path.relative_to(ROOT))
    if check and stale:
        print("veraltet:", *[str(p.relative_to(ROOT)) for p in stale], sep="\n  ")
        sys.exit(1)


def _strip_ts(s):
    return "\n".join(l for l in s.splitlines() if "__TCA:ExportedAt" not in l)


if __name__ == "__main__":
    main()
