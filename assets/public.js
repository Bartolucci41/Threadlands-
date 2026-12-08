/* Threadlands for everyone: followed places, live weather and alerts, and the shared data files.
   Used by the home page (My places) and the city profile page. Plain JavaScript, no build step. */
(function () {
  var KEY = 'threadlands:follows', UNITS = 'threadlands:units', ACT = 'threadlands:activity';
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } return null; }
  function follows() { try { var a = JSON.parse(store(KEY) || '[]'); return Array.isArray(a) ? a.filter(function (s) { return typeof s === 'string'; }) : []; } catch (e) { return []; } }
  function setFollows(a) { store(KEY, JSON.stringify(a)); }
  function follow(slug) { var a = follows(); if (a.indexOf(slug) < 0) { a.push(slug); setFollows(a); } }
  function unfollow(slug) { setFollows(follows().filter(function (s) { return s !== slug; })); }
  function isFollowed(slug) { return follows().indexOf(slug) >= 0; }
  // What this device has submitted (so far, just map notes): saved only here, no account. "id" is the relay's own
  // queue id for the note, returned when it was sent -- the one thing that can later match it to a published record
  // without guessing from text and a timestamp.
  function activity() { try { var a = JSON.parse(store(ACT) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; } }
  function addActivity(item) { var a = activity(); a.push(item); store(ACT, JSON.stringify(a.slice(-50))); }
  // Published only when a submission's own id shows up as a public record's source_id -- an exact match, never a
  // guess from similar text and a nearby time, so the status shown is never confidently wrong.
  function activityStatus(item, published) {
    var hit = (published || []).filter(function (p) { return p.source_id && item.id && p.source_id === item.id; })[0];
    return hit ? { state: 'published', pub: hit } : { state: 'pending' };
  }
  function units() { var u = store(UNITS); if (u === 'c' || u === 'f') return u; return /^en-US/.test(navigator.language || '') ? 'f' : 'c'; }
  function setUnits(u) { store(UNITS, u); }
  function temp(c) { if (c == null || !isFinite(c)) return '–'; return Math.round(units() === 'f' ? c * 9 / 5 + 32 : c) + '°'; }
  function rain(mm) { if (units() === 'f') { var i = mm / 25.4; return (i >= 1 ? i.toFixed(1) : i.toFixed(2)) + ' in'; } return Math.round(mm) + ' mm'; }

  // The shared data files, fetched once per page
  var BASE = '', cache = {};
  function setBase(b) { BASE = b; }
  function data(name) {
    if (!cache[name]) cache[name] = fetch(BASE + 'data/' + name + '.json').then(function (r) { if (!r.ok) throw new Error(name); return r.json(); });
    return cache[name];
  }
  function soft(name, fallback) { return data(name).catch(function () { return fallback; }); }
  function all() {
    return Promise.all([data('index'), soft('ranking', { places: [] }), soft('summary', { places: {} }), soft('news', { places: {}, top: [] }), soft('projects', { projects: [] })]).then(function (x) {
      var rk = {}; (x[1].places || []).forEach(function (p, k) { if (p && p.slug) { rk[p.slug] = p; if (!p.rank) p.rank = k + 1; } });
      var lib = {}; (x[0].places || []).forEach(function (e) { if (e && e.slug) lib[e.slug] = e; });
      CTX = { rank: rk, summary: x[2].places || {}, projects: x[4].projects || [] };
      return { lib: lib, list: x[0].places || [], rank: rk, rankN: (x[1].places || []).length, rankUpdated: x[1].updated, summary: x[2].places || {}, news: x[3], projects: x[4].projects || [], ideas: x[4].ideas || {}, stages: x[4].stages || {} };
    });
  }

  // Weather codes from the World Meteorological Organization, in plain words, with a small icon
  var WMO = { 0: ['Clear sky', 'sun'], 1: ['Mostly clear', 'sun'], 2: ['Partly cloudy', 'part'], 3: ['Cloudy', 'cloud'], 45: ['Fog', 'fog'], 48: ['Fog', 'fog'],
    51: ['Light drizzle', 'rain'], 53: ['Drizzle', 'rain'], 55: ['Heavy drizzle', 'rain'], 56: ['Freezing drizzle', 'rain'], 57: ['Freezing drizzle', 'rain'],
    61: ['Light rain', 'rain'], 63: ['Rain', 'rain'], 65: ['Heavy rain', 'rain'], 66: ['Freezing rain', 'rain'], 67: ['Freezing rain', 'rain'],
    71: ['Light snow', 'snow'], 73: ['Snow', 'snow'], 75: ['Heavy snow', 'snow'], 77: ['Snow grains', 'snow'], 80: ['Showers', 'rain'], 81: ['Showers', 'rain'], 82: ['Violent showers', 'rain'],
    85: ['Snow showers', 'snow'], 86: ['Snow showers', 'snow'], 95: ['Thunderstorm', 'storm'], 96: ['Thunderstorm with hail', 'storm'], 99: ['Thunderstorm with hail', 'storm'] };
  var ICON = {
    sun: '<circle cx="12" cy="12" r="4.5"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
    part: '<path d="M8 4.5v1.5M3.5 9H5M4.8 5.8l1 1M13 7.5a4 4 0 0 0-7.6 2"/><path d="M7 19h10a3.5 3.5 0 0 0 .3-7 5 5 0 0 0-9.6 1.3A3 3 0 0 0 7 19z"/>',
    cloud: '<path d="M6.5 19h11a4 4 0 0 0 .4-8 5.5 5.5 0 0 0-10.6 1.5A3.3 3.3 0 0 0 6.5 19z"/>',
    fog: '<path d="M4 9h16M3 13h18M5 17h14"/>',
    rain: '<path d="M6.5 15h11a4 4 0 0 0 .4-8 5.5 5.5 0 0 0-10.6 1.5A3.3 3.3 0 0 0 6.5 15z"/><path d="M8 18l-1 3M12 18l-1 3M16 18l-1 3"/>',
    snow: '<path d="M6.5 15h11a4 4 0 0 0 .4-8 5.5 5.5 0 0 0-10.6 1.5A3.3 3.3 0 0 0 6.5 15z"/><path d="M8 19h.01M12 20h.01M16 19h.01"/>',
    storm: '<path d="M6.5 15h11a4 4 0 0 0 .4-8 5.5 5.5 0 0 0-10.6 1.5A3.3 3.3 0 0 0 6.5 15z"/><path d="M12.5 15l-2 3.5h3l-2 3.5"/>' };
  function sky(code) { return WMO[code] || ['', 'cloud']; }
  function icon(code, size) { var k = sky(code)[1]; return '<svg class="wx-ico wx-' + k + '" viewBox="0 0 24 24" width="' + (size || 24) + '" height="' + (size || 24) + '" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICON[k] + '</svg>'; }

  var wxCache = {};
  function weather(lat, lng) {
    var k = lat.toFixed(2) + ',' + lng.toFixed(2);
    if (!wxCache[k]) wxCache[k] = fetch('https://api.open-meteo.com/v1/forecast?latitude=' + lat.toFixed(3) + '&longitude=' + lng.toFixed(3) +
      '&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m,relative_humidity_2m' +
      '&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,uv_index_max&timezone=auto&forecast_days=7')
      .then(function (r) { if (!r.ok) throw new Error('weather'); return r.json(); });
    return wxCache[k];
  }
  function air(lat, lng) {
    return fetch('https://air-quality-api.open-meteo.com/v1/air-quality?latitude=' + lat.toFixed(3) + '&longitude=' + lng.toFixed(3) + '&current=us_aqi,pm2_5')
      .then(function (r) { if (!r.ok) throw new Error('air'); return r.json(); }).then(function (j) { return j.current || {}; });
  }
  function aqiWord(v) { return v == null ? '' : v <= 50 ? 'Good' : v <= 100 ? 'Moderate' : v <= 150 ? 'Unhealthy for some' : v <= 200 ? 'Unhealthy' : v <= 300 ? 'Very unhealthy' : 'Hazardous'; }

  // Warnings worth a glance, from the 7-day forecast: heavy rain, extreme heat, storms
  function alerts(w) {
    var d = w && w.daily, out = [];
    if (!d || !d.time) return out;
    var rain3 = 0; for (var i = 0; i < Math.min(3, d.time.length); i++) rain3 += d.precipitation_sum[i] || 0;
    if (rain3 >= 20) out.push({ kind: 'rain', text: 'Heavy rain ahead: ' + rain(rain3) + ' over the next 3 days. Low streets and drains may flood.' });
    var hot = -1; for (var j = 0; j < d.time.length; j++) if (d.temperature_2m_max[j] >= 35) { hot = j; break; }
    if (hot >= 0) out.push({ kind: 'heat', text: 'Extreme heat ' + (hot === 0 ? 'today' : 'on ' + day(d.time[hot], true)) + ': up to ' + temp(d.temperature_2m_max[hot]) + '. Check on older neighbours and anyone working outside.' });
    var st = -1; for (var s = 0; s < Math.min(3, d.time.length); s++) if (d.weather_code[s] >= 95) { st = s; break; }
    if (st >= 0) out.push({ kind: 'storm', text: 'Thunderstorms ' + (st === 0 ? 'today' : 'on ' + day(d.time[st], true)) + '.' });
    return out;
  }
  function day(iso, long, loc) { var dt = new Date(iso + 'T12:00:00'); try { return dt.toLocaleDateString(loc || 'en-US', { weekday: long ? 'long' : 'short' }); } catch (e) { return dt.toLocaleDateString('en-US', { weekday: long ? 'long' : 'short' }); } }

  // Plain words
  var PRESS = { heat: 'Heat', flood: 'Flooding', grey: 'Trees & green space', trees: 'Trees & green space', food: 'Food' };
  var PRESS_F = { heat: 'Residents in local heat hot spots', flood: 'High modeled exposure', grey: 'Residents in low-green-cover cells', trees: 'Tree cover in residents\u2019 cells', food: 'Limited nearby farmland capacity' };
  var TOPIC = { flood: 'Flooding', heat: 'Heat', drought: 'Drought', fire: 'Fire', water: 'Rain and storms', greening: 'Green space', infrastructure: 'Infrastructure', policy: 'Policy', climate: 'Climate' };
  var LANGNAME = { es: 'Spanish', pt: 'Portuguese', it: 'Italian', fr: 'French', de: 'German' };
  // What someone can say they noticed on a place's map -- shared with the submission form, so the label shown
  // under "Your activity" always matches the one they picked.
  var KIND_OBS = { heat: 'Too hot here', water: 'Water collects here', shade: 'Needs shade or trees', green: 'Green space matters here', change: 'Something is changing here', idea: 'An idea for this spot', other: 'Something else' };
  var TONE = { concern: 'Risk', gain: 'Progress', update: 'Update' };
  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function norm(t) { return String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim(); }
  function ndate(d) { if (!d || d.length < 8) return ''; var dt = new Date(d.slice(0, 4) + '-' + d.slice(4, 6) + '-' + d.slice(6, 8) + 'T12:00:00'); return dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }); }
  function fmtN(n) { return n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 0 : 1) + 'M' : n >= 1e3 ? Math.round(n / 1e3) + 'K' : String(Math.round(n)); }
  function flag(cc) { return /^[A-Za-z]{2}$/.test(cc || '') ? '<span class="fi fi-' + String(cc).toLowerCase() + ' tl-flag" aria-hidden="true"></span>' : ''; }
  function where(e) {
    var ps = String(e.display || '').split(', '), st = ps.length >= 3 ? ps[ps.length - 2] : '';
    if (/region|región/i.test(st) || st === e.name) st = '';
    return (st ? st + ', ' : '') + e.country;
  }
  // A newspaper headline: a short head the eye lands on, the rest of the same words as a smaller deck below
  function splitHead(t) {
    t = String(t || '').trim(); var kick = '', m = t.match(/^([^:]{2,160}):\s+(.+)$/);
    if (m) {
      if (m[1].split(/\s+/).length <= 4) { kick = m[1]; t = m[2]; }
      else if (m[1].split(/\s+/).length <= 12) return ['', m[1], cap(m[2])];   // a phrase before a colon is the headline itself
    }
    var w = t.split(/\s+/);
    if (w.length <= 9) return [kick, t, ''];
    // Break only where the sentence breaks: a comma, semicolon or dash, or a clause word such as "as" or "after"
    var cut = -1;
    for (var k = 3; k <= w.length - 2 && cut < 0; k++) if (/[,;]$/.test(w[k - 1]) || /^[–—-]$/.test(w[k])) cut = k;
    if (cut < 0) for (k = 4; k <= w.length - 2 && cut < 0; k++) if (/^(as|after|amid|while|despite|because|ahead|following|until|para|tras|mientras|ante|dopo|mentre|pour|apr\u00e8s)$/i.test(w[k])) cut = k;
    if (cut < 0) return w.length <= 16 ? [kick, t, ''] : [kick, w.slice(0, 8).join(' ') + '…', '…' + w.slice(8).join(' ')];
    var deck = w.slice(cut).join(' ').replace(/^[–—-]\s*/, '');
    return [kick, w.slice(0, cut).join(' ').replace(/[,;]$/, ''), cap(deck)];
  }
  // A publisher given as a bare URL shows as its domain: https://www.example.co.za/ -> example.co.za
  function pub(s) { s = String(s || ''); return /^https?:\/\//.test(s) ? s.replace(/^https?:\/\/(www\.)?/, '').split('/')[0] : s; }
  function cap(x) { return x.charAt(0).toUpperCase() + x.slice(1); }
  var CTX = null;
  // Three plain labels. "Being decided" only when the headline names a formal decision.
  var DECIDE = /\b(vot(e|es|ed|ing)|approv(e|es|ed|al)|pass(es|ed)|reject(s|ed)?|rul(es|ed|ing)|adopt(s|ed)|bill|ordinance|referendum|permit(s|ted)?|budget (passed|approved)|aprueb\w*|aprob\w*|vot(a|an|ó|ación)|rechaz\w*|dictamen|consulta pública|approv(a|ato|ata)|delibera|beschlie(ß|ss)\w*|genehmig\w*|adopt(e|é|ée)|vote(nt)?)\b/i;
  function label(it) { if (DECIDE.test(it.title || '')) return ['decide', 'Being decided']; if (it.tone === 'gain') return ['progress', 'Responses underway']; return ['now', 'Happening now']; }
  // The three lanes, in a fixed editorial order, with the heading and one-line sense of each
  var LANES = [['now', 'Happening now', 'Risks and events as they unfold'], ['decide', 'Being decided', 'Votes, permits and policy in motion'], ['progress', 'Responses underway', 'Projects and fixes already moving']];
  function laneGroups(items) {
    var by = { now: [], decide: [], progress: [] };
    items.forEach(function (it) { by[label(it)[0]].push(it); });
    return LANES.map(function (l) { return { key: l[0], title: l[1], sub: l[2], items: by[l[0]] }; }).filter(function (g) { return g.items.length; });
  }
  // A lane's header: a solid, status-colored button (name + count) so color reads as navigation, not decoration,
  // plus the one-line sense of the lane underneath it. Shared by the global feed and a single place's news.
  function laneHead(g) {
    return '<div class="nw2-lane-top"><button type="button" class="nw2-lane-btn">' + g.title + ' <span class="nw2-lane-n">' + g.items.length + '</span></button><p class="nw2-lane-sub">' + g.sub + '</p></div>';
  }
  // Why it matters here: a measured finding about the same place on the same topic, or a project there on it
  var TKEY = { flood: ['flood'], water: ['flood'], heat: ['heat'], greening: ['grey', 'trees'], drought: ['food'], fire: [] };
  var PKIND = { flood: ['wetland', 'rain', 'drain'], water: ['rain', 'wetland'], heat: ['trees', 'park', 'corridor'], greening: ['trees', 'park', 'corridor'], drought: ['rain', 'farm'] };
  function why(it, slug) {
    if (!CTX || !slug) return '';
    var keys = TKEY[it.topic] || [], sm = (CTX.summary[slug] || {}).pressures || [], f = null;
    for (var k = 0; k < sm.length && !f; k++) if (keys.indexOf(sm[k].key) >= 0) f = sm[k];
    var rk = CTX.rank[slug], v = rk && rk.vals || {}, line = '';
    if (f) line = f.what;
    else if (it.topic === 'flood' || it.topic === 'water') { if (v.flood != null) line = Math.round(v.flood) + '% of residents in this region live in grid cells Threadlands screens as flood-prone.'; }
    else if (it.topic === 'heat') { if (v.heat != null) line = Math.round(v.heat) + '% of residents live in local heat hot spots, ground at least 2°C hotter than the region’s typical.'; }
    else if (it.topic === 'greening') { if (v.tree != null) line = 'Tree cover where people live averages ' + Math.round(v.tree) + '%.'; }
    var pj = (CTX.projects || []).filter(function (p) { return p.place === slug && (PKIND[it.topic] || []).indexOf(p.kind) >= 0; })[0];
    if (!line && !pj) return '';
    return '<span class="nw2-why"><b>Why it matters here</b> ' + esc(line) + (pj ? (line ? ' ' : '') + 'Related project: <a href="' + BASE + 'place/?pj=' + esc(pj.id) + '#' + esc(slug) + '" translate="no">' + esc(pj.name) + '</a>.' : '') + ' <a href="' + BASE + 'place/#' + esc(slug) + '">See it on the map</a></span>';
  }
  // A non-English headline that the news pipeline could machine-translate carries title_en alongside its own
  // title (the outlet's own wording, kept as written). The reader sees title_en, with a small, closed-by-default
  // note that names the source language and reveals the original on request -- real local coverage stays in the
  // feed and stays legible, without quietly rewriting what the outlet actually said.
  function dispTitle(it) { return (it.lang && it.lang !== 'en' && it.title_en) ? it.title_en : it.title; }
  function trNote(it) {
    if (!it.lang || it.lang === 'en' || !it.title_en) return '';
    return '<details class="nw2-tr"><summary>Translated from ' + esc(LANGNAME[it.lang] || it.lang) + '</summary><p class="nw2-tr-orig" lang="' + esc(it.lang) + '" translate="no">' + esc(it.title) + '</p></details>';
  }
  // opts.compact drops the status word (a lane heading already says it) and the why-it-matters box, so supporting
  // cards in a lane read tight and don't repeat the same explanatory module story after story. opts.tag=false drops
  // the tag line entirely (topic included) for the tightest, most compact presentation.
  function headline(it, names, ccs, slug, opts) {
    opts = opts || {}; var L = label(it), h = splitHead(dispTitle(it)), sl = it.place || slug;
    var tag = opts.tag === false ? '' : '<span class="nw2-tag">' + (opts.compact ? '' : '<b>' + L[1] + '</b>') + (TOPIC[it.topic] ? (opts.compact ? '' : ' · ') + TOPIC[it.topic] : '') + '</span>';
    return '<li class="nw2 lb-' + L[0] + (opts.compact ? ' nw2-compact' : '') + '">' + tag +
      // The deck shows whenever the headline naturally splits into one: a lane row should never be just a bare
      // title with nothing under it but the source line.
      '<a class="nw2-h" translate="no" href="' + esc(it.url) + '" target="_blank" rel="noopener">' + (h[0] ? '<span class="nw2-kick">' + esc(h[0]) + '</span>' : '') + '<span class="nw2-hd">' + esc(h[1]) + '</span>' + (h[2] ? '<span class="nw2-dk">' + esc(h[2]) + '</span>' : '') + '</a>' +
      trNote(it) +
      (opts.compact ? '' : why(it, sl)) +
      '<span class="nw2-m">' + (names && it.place ? '<a href="' + BASE + 'place/#' + esc(it.place) + '">' + flag(ccs && ccs[it.place]) + esc(names[it.place] || it.place) + '</a> · ' : '') + esc(pub(it.source)) + (it.date ? ' · ' + ndate(it.date) : '') + '</span></li>';
  }

  // Library search: names first, then anything in the address
  function matches(list, q, n) {
    var k = norm(q), a = [], b = [];
    if (!k) return [];
    list.forEach(function (e) { if (norm(e.name).indexOf(k) === 0) a.push(e); else if (norm(e.name + ' ' + e.country + ' ' + (e.display || '')).indexOf(k) >= 0) b.push(e); });
    return a.concat(b).slice(0, n || 8);
  }
  function nearest(list, lat, lng) {
    var best = null, bd = Infinity;
    list.forEach(function (e) { var dx = (e.lng - lng) * Math.cos(lat * Math.PI / 180), dy = e.lat - lat, d = dx * dx + dy * dy; if (d < bd) { bd = d; best = e; } });
    return best ? { place: best, km: Math.sqrt(bd) * 111 } : null;
  }

  // "Back this project": counts come from the Threadlands relay; this device remembers what it backed
  // Map backgrounds, the same three everywhere: Streets (default), Satellite, Terrain. They change the backdrop only;
  // Threadlands' heat, water, land and project layers draw on top and the scores don't change.
  function mapBackgrounds(L, map) {
    var OSMA = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors';
    var B = {
      Streets: L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: OSMA }),
      // The classic, free, no-key Esri World Imagery service: the token-gated "static-basemap-tiles-service" API this
      // used before expires its keys periodically, which is also a paid-service dependency the project's own rule
      // against paid services (see the roadmap) rules out anyway.
      Satellite: L.tileLayer('https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { maxZoom: 19, attribution: 'Imagery: <a href="https://www.esri.com">Esri</a>, Maxar, Earthstar Geographics' }),
      Terrain: L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', { maxZoom: 17, subdomains: 'abc', attribution: 'Map data ' + OSMA + ', SRTM &middot; style &copy; <a href="https://opentopomap.org">OpenTopoMap</a> (CC-BY-SA)' })
    };
    var keyOf = { Streets: 'streets', Satellite: 'satellite', Terrain: 'terrain' }, saved = null;
    try { saved = localStorage.getItem('threadlands:basemap'); } catch (e) { /* ignore */ }
    var start = saved === 'satellite' ? 'Satellite' : saved === 'terrain' ? 'Terrain' : 'Streets';
    B[start].addTo(map);
    L.control.layers(B, null, { position: 'topright', collapsed: true }).addTo(map);
    map.on('baselayerchange', function (e) { try { localStorage.setItem('threadlands:basemap', keyOf[e.name] || 'streets'); } catch (err) { /* ignore */ } });
    return B;
  }
  var RELAY = 'https://threadlands-relay.rob41pitt.workers.dev/', BACKED = 'threadlands:backed', countsP = null;
  function backed() { try { var a = JSON.parse(store(BACKED) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; } }
  function relayData() {
    if (!countsP) countsP = fetch(RELAY + '?counts=1').then(function (r) { if (!r.ok) throw new Error('off'); return r.json(); });
    return countsP;
  }
  function support() { return relayData().then(function (j) { return j.counts || {}; }); }

  // "Stand with" a place: the places you stand with, and how you are connected to each
  var TIES_KEY = 'threadlands:ties';
  var TIES = { live: 'I live here', work: 'I work or study here', from: 'I grew up here', care: 'I care about this place' };   // key 'from' kept for saved choices
  var TIE_SHORT = { live: 'You live here', work: 'You work or study here', from: 'You grew up here', care: 'You care about this place' };
  function ties() { try { var o = JSON.parse(store(TIES_KEY) || '{}'); return o && typeof o === 'object' ? o : {}; } catch (e) { return {}; } }
  function tieOf(slug) { return ties()[slug] || null; }
  // Restore a whole ties object at once (used by the "Open a code" restore on the Your places page); never calls the
  // relay, so it does not touch anyone's stand-with counts, only this browser's own labels.
  function setTies(o) { store(TIES_KEY, JSON.stringify(o && typeof o === 'object' ? o : {})); }
  function post(body) { return fetch(RELAY, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(function (r) { return r.json(); }).catch(function () { return null; }); }

  // ---- One save code for everything: the places you follow, how you stand with each, and any Studio designs
  // you've made (one per place), all under a single short code kept on the server (Workers KV, free tier), so it
  // all comes back on any device. No account: the code itself is both how you read it back and how you keep saving
  // to it (see the relay's own note on that trade-off), so share it like a password, not like a link.
  var CODE_KEY = 'threadlands:code';
  function myCode() { return store(CODE_KEY) || ''; }
  function emptyBundle() { return { follows: [], ties: {}, studios: {} }; }
  function readBundle(j) { try { var o = JSON.parse(j.data); return { follows: Array.isArray(o.follows) ? o.follows : [], ties: o.ties && typeof o.ties === 'object' ? o.ties : {}, studios: o.studios && typeof o.studios === 'object' ? o.studios : {} }; } catch (e) { return emptyBundle(); } }
  function fetchBundle(code) {
    if (!code) return Promise.resolve(emptyBundle());
    return fetch(RELAY + '?save=' + encodeURIComponent(code)).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { return j && j.data ? readBundle(j) : emptyBundle(); }).catch(function () { return emptyBundle(); });
  }
  // Merge a patch into whatever is already saved under this browser's code (making a code the first time), and save
  // the result. patch.follows / patch.ties, if given, replace those parts whole; patch.studios is merged key by key,
  // so saving a design for one place never touches a design saved for another place. Resolves to { code, bundle }.
  function saveCode(patch) {
    var code = myCode();
    return fetchBundle(code).then(function (cur) {
      var merged = { follows: patch.follows !== undefined ? patch.follows : cur.follows, ties: patch.ties !== undefined ? patch.ties : cur.ties, studios: Object.assign({}, cur.studios, patch.studios || {}) };
      var body = { type: 'save', data: JSON.stringify(merged) }; if (code) body.code = code;
      return fetch(RELAY, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || 'failed'); return j; }); })
        .then(function (j) { store(CODE_KEY, j.code); return { code: j.code, bundle: merged }; });
    });
  }
  // Open someone's code (maybe this browser's own, maybe one typed in from elsewhere) and return its bundle. Also
  // adopts it as this browser's own code, so a Save right after an Open updates the same code rather than forking
  // a new one -- the normal case of picking up your own save on a new device.
  function openCode(code) {
    code = String(code || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
    if (!code) return Promise.reject(new Error('empty'));
    return fetch(RELAY + '?save=' + encodeURIComponent(code)).then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || 'not found'); return j; }); })
      .then(function (j) { var bundle = readBundle(j); store(CODE_KEY, code); return bundle; });
  }
  function standWith(slug, tie) {
    tie = TIES[tie] ? tie : 'care';
    var o = ties(); o[slug] = tie; store(TIES_KEY, JSON.stringify(o)); follow(slug);
    return post({ type: 'stand', place: slug, tie: tie });
  }
  function stepBack(slug) {
    var o = ties(); delete o[slug]; store(TIES_KEY, JSON.stringify(o));
    return post({ type: 'stand', place: slug, on: false });
  }
  function standers(slug) {
    return relayData().then(function (j) { var c = (j.stands || {})[slug] || {}, n = 0; Object.keys(c).forEach(function (k) { n += c[k] || 0; }); return { total: n, live: c.live || 0, from: c.from || 0, work: c.work || 0, care: c.care || 0 }; });
  }
  function backProject(id) {
    return fetch(RELAY, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ type: 'back', id: id }) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || 'failed'); return j; }); })
      .then(function (j) { var a = backed(); if (a.indexOf(id) < 0) { a.push(id); store(BACKED, JSON.stringify(a)); } return j; });
  }
  function backLabel(n, mine) { return (mine ? 'Backed \u2713' : 'Back this') + (n ? ' \u00b7 ' + n : ''); }
  // Wire every [data-back] button inside root: show counts, and back on click
  function wireBacking(root) {
    var btns = root.querySelectorAll('[data-back]'); if (!btns.length) return;
    support().then(function (c) {
      var mine = backed();
      btns.forEach(function (b) {
        var id = b.dataset.back, on = mine.indexOf(id) >= 0;
        b.hidden = false; b.textContent = backLabel(c[id] || 0, on); b.setAttribute('aria-pressed', on ? 'true' : 'false');
        var note = root.querySelector('[data-backn="' + id + '"]'); if (note) note.textContent = c[id] ? c[id] + (c[id] === 1 ? ' person backs this' : ' people back this') : '';
        b.onclick = function () {
          if (b.getAttribute('aria-pressed') === 'true') return;
          b.disabled = true;
          backProject(id).then(function (j) { c[id] = j.n; b.textContent = backLabel(j.n, true); b.setAttribute('aria-pressed', 'true'); if (note) note.textContent = j.n + (j.n === 1 ? ' person backs this' : ' people back this'); })
            .catch(function () { b.textContent = 'Try again'; }).then(function () { b.disabled = false; });
        };
      });
    }).catch(function () { /* backing not switched on yet: buttons stay hidden */ });
  }

  window.TLP = { follows: follows, follow: follow, unfollow: unfollow, isFollowed: isFollowed, setFollows: setFollows, units: units, setUnits: setUnits, temp: temp, rain: rain,
    setBase: setBase, data: data, all: all, weather: weather, air: air, aqiWord: aqiWord, alerts: alerts, sky: sky, icon: icon, day: day,
    activity: activity, addActivity: addActivity, activityStatus: activityStatus,
    PRESS: PRESS, PRESS_F: PRESS_F, TOPIC: TOPIC, TONE: TONE, KIND_OBS: KIND_OBS, esc: esc, norm: norm, ndate: ndate, fmtN: fmtN, where: where, headline: headline, trNote: trNote, dispTitle: dispTitle, label: label, laneGroups: laneGroups, laneHead: laneHead, flag: flag, matches: matches, nearest: nearest, support: support, relayData: relayData, TIES: TIES, TIE_SHORT: TIE_SHORT, ties: ties, tieOf: tieOf, setTies: setTies, myCode: myCode, saveCode: saveCode, openCode: openCode, standWith: standWith, stepBack: stepBack, standers: standers, backProject: backProject, wireBacking: wireBacking, backed: backed, mapBackgrounds: mapBackgrounds };
})();
