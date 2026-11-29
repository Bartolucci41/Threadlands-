// Sharp map portraits for place cards and profile headers.
// Renders each frame in pipeline/portrait_frames.json with MapLibre: OpenStreetMap geography
// (OpenFreeMap vector tiles), relief from AWS Terrain Tiles, and the city's outline. No blur.
// Runs in the "Map portraits" GitHub workflow; writes PNGs to the folder given as argv[2].
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const F = JSON.parse(fs.readFileSync(path.join(__dirname, 'portrait_frames.json'), 'utf8'));
const OUT = process.argv[2] || '/tmp/portraits';
const ONLY = process.argv.slice(3);
fs.mkdirSync(OUT, { recursive: true });

const STYLE = {
  version: 8,
  sources: {
    om: { type: 'vector', url: 'https://tiles.openfreemap.org/planet' },
    dem: { type: 'raster-dem', tiles: ['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'], tileSize: 256, encoding: 'terrarium', maxzoom: 12 },
    outline: { type: 'geojson', data: { type: 'FeatureCollection', features: [] } }
  },
  layers: [
    { id: 'bg', type: 'background', paint: { 'background-color': '#E9E3D3' } },
    { id: 'urban', type: 'fill', source: 'om', 'source-layer': 'landuse', filter: ['in', ['get', 'class'], ['literal', ['residential', 'commercial', 'industrial', 'retail', 'neighbourhood', 'quarter', 'suburb', 'railway']]], paint: { 'fill-color': '#D8D0C2' } },
    { id: 'farmland', type: 'fill', source: 'om', 'source-layer': 'landcover', filter: ['==', ['get', 'class'], 'farmland'], paint: { 'fill-color': '#E4D6A2' } },
    { id: 'grass', type: 'fill', source: 'om', 'source-layer': 'landcover', filter: ['==', ['get', 'class'], 'grass'], paint: { 'fill-color': '#CBD9A6' } },
    { id: 'wood', type: 'fill', source: 'om', 'source-layer': 'landcover', filter: ['==', ['get', 'class'], 'wood'], paint: { 'fill-color': '#94B47E' } },
    { id: 'wetland', type: 'fill', source: 'om', 'source-layer': 'landcover', filter: ['==', ['get', 'class'], 'wetland'], paint: { 'fill-color': '#A6C6B0' } },
    { id: 'sand', type: 'fill', source: 'om', 'source-layer': 'landcover', filter: ['in', ['get', 'class'], ['literal', ['sand', 'rock', 'ice']]], paint: { 'fill-color': '#E6DCC4' } },
    { id: 'park', type: 'fill', source: 'om', 'source-layer': 'park', paint: { 'fill-color': '#ADCB92', 'fill-opacity': 0.9 } },
    { id: 'relief', type: 'hillshade', source: 'dem', paint: { 'hillshade-exaggeration': 0.55, 'hillshade-shadow-color': '#5E5847', 'hillshade-highlight-color': '#FFFDF6', 'hillshade-accent-color': '#7A735F', 'hillshade-illumination-direction': 315 } },
    { id: 'water', type: 'fill', source: 'om', 'source-layer': 'water', paint: { 'fill-color': '#6FA3BB' } },
    { id: 'waterway', type: 'line', source: 'om', 'source-layer': 'waterway', filter: ['in', ['get', 'class'], ['literal', ['river', 'canal']]], paint: { 'line-color': '#6FA3BB', 'line-width': ['interpolate', ['linear'], ['zoom'], 8, 0.8, 13, 2.2] } },
    { id: 'roads', type: 'line', source: 'om', 'source-layer': 'transportation', filter: ['in', ['get', 'class'], ['literal', ['motorway', 'trunk', 'primary']]], layout: { 'line-join': 'round', 'line-cap': 'round' }, paint: { 'line-color': '#FBF7EE', 'line-opacity': 0.85, 'line-width': ['interpolate', ['linear'], ['zoom'], 8, 0.4, 12, 1.2, 14, 2] } },
    { id: 'outline-halo', type: 'line', source: 'outline', layout: { 'line-join': 'round' }, paint: { 'line-color': '#123B38', 'line-opacity': 0.35, 'line-width': 4 } },
    { id: 'outline', type: 'line', source: 'outline', layout: { 'line-join': 'round' }, paint: { 'line-color': '#FFFFFF', 'line-width': 1.6 } }
  ]
};

(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage({ viewport: { width: F.w, height: F.h }, deviceScaleFactor: F.scale });
  await pg.setContent('<!doctype html><html><head><style>html,body{margin:0;width:100%;height:100%}#m{position:absolute;inset:0}</style></head><body><div id="m"></div></body></html>');
  await pg.addStyleTag({ path: require.resolve(process.env.NODE_PATH + '/maplibre-gl/dist/maplibre-gl.css') });
  await pg.addScriptTag({ path: require.resolve(process.env.NODE_PATH + '/maplibre-gl/dist/maplibre-gl.js') });
  await pg.evaluate((style) => {
    window.M = new maplibregl.Map({ container: 'm', style, interactive: false, attributionControl: false, fadeDuration: 0, center: [0, 0], zoom: 2 });
    window.render = (fr) => new Promise((res) => {
      M.getSource('outline').setData({ type: 'FeatureCollection', features: fr.outline.map((r) => ({ type: 'Feature', geometry: { type: 'LineString', coordinates: r } })) });
      M.fitBounds(fr.bounds, { duration: 0, padding: 0 });
      let done = false; const fin = (ok) => { if (!done) { done = true; res(ok); } };
      M.once('idle', () => fin(true)); setTimeout(() => fin(false), 30000);
    });
  }, STYLE);
  await pg.waitForFunction(() => window.M && M.isStyleLoaded(), null, { timeout: 60000 });
  let n = 0, slow = [];
  for (const fr of F.places) {
    if (ONLY.length && !ONLY.includes(fr.slug)) continue;
    const ok = await pg.evaluate((f) => window.render(f), fr);
    if (!ok) slow.push(fr.slug);
    await pg.waitForTimeout(150);
    await pg.screenshot({ path: path.join(OUT, fr.slug + '.png') });
    n++; if (n % 10 === 0) console.log(n, 'rendered');
  }
  console.log('done', n, 'slow:', slow.join(', ') || 'none');
  await b.close();
})();
