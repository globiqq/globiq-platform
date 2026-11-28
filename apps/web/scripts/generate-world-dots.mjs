// Regenerates src/data/worldDots.js (dotted world map).
// Usage (one-off, packages are NOT project dependencies):
//   npm i --no-save world-atlas topojson-client d3-geo
//   node scripts/generate-world-dots.mjs
import { readFileSync, writeFileSync } from 'fs';
import { feature } from 'topojson-client';
import { geoContains } from 'd3-geo';

const SCALE = 4;        // SVG units per degree
const STEP = 2;         // degrees between dots
const TOP = 82, BOTTOM = -58;

const topo = JSON.parse(readFileSync('node_modules/world-atlas/land-110m.json'));
const land = feature(topo, topo.objects.land);

let path = '';
for (let lat = TOP; lat >= BOTTOM; lat -= STEP) {
  for (let lon = -180; lon <= 180; lon += STEP) {
    if (geoContains(land, [lon, lat])) path += `M${(lon + 180) * SCALE} ${(TOP - lat) * SCALE}h0`;
  }
}

writeFileSync('src/data/worldDots.js', `// GENERATED FILE — do not edit by hand. Re-create with: node scripts/generate-world-dots.mjs
export const WORLD_VIEWBOX = [${360 * SCALE}, ${(TOP - BOTTOM) * SCALE}]; // [width, height] of the SVG coordinate space
export const WORLD_SCALE = ${SCALE};       // SVG units per degree
export const WORLD_TOP_LAT = ${TOP};    // latitude drawn at y = 0
export const WORLD_DOTS = '${path}';
`);
