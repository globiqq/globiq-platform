#!/usr/bin/env bash
# REAL render test: exits non-zero if dependencies are unavailable. Never silently pass.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${PLANTUML_JAR:?Set PLANTUML_JAR to locally installed PlantUML JAR absolute path}"
command -v mmdc >/dev/null || { echo "MISSING: mermaid-cli mmdc" >&2; exit 2; }
mkdir -p 05_review/rendered_svg/plantuml 05_review/rendered_svg/mermaid
java -jar "$PLANTUML_JAR" -version | head -5
mmdc --version
for f in 03_diagrams/*/*.puml; do
 b="$(basename "$f" .puml)"
 java -jar "$PLANTUML_JAR" -tsvg -o "$(realpath 05_review/rendered_svg/plantuml)" "$f"
 test -s "05_review/rendered_svg/plantuml/$b.svg"
done
for f in 03_diagrams/*/*.mmd; do
 b="$(basename "$f" .mmd)"
 mmdc -i "$f" -o "05_review/rendered_svg/mermaid/$b.svg" -b white
 test -s "05_review/rendered_svg/mermaid/$b.svg"
done
echo "R1 generated $(find 05_review/rendered_svg -type f -name '*.svg' | wc -l) SVG files; visual human inspection NOT automatically passed"
