"""Build the Threadlands website: shared styles, menu and footer, plus five pages.

  python3 src/build_site.py

Writes index.html, explore/, library/, how-it-works/, about/ and assets/site.css at the repository root.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")


def read(*p):
    return open(os.path.join(*p), encoding="utf-8").read()


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)
    return path


# ---- Shared styles come from the tool's template, plus a few site-wide additions
explore = read(SRC, "explore.html")
css = explore[explore.index("<style>") + len("<style>"):explore.index("</style>")]
css = ":root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%;height:auto}\n" + css
css += """
  .pf-efforts { margin: 30px 0 22px; } .pf-ef { display: grid; gap: 4px; padding: 14px 16px; border: 1px solid var(--line); border-radius: 14px; background: var(--surface); color: var(--ink); text-decoration: none; max-width: 40rem; }
  .pf-ef:hover b { text-decoration: underline; } .pf-ef > span { font-size: 0.86rem; color: var(--ink2); } .pf-ef-ex { display: inline-block; padding: 1px 8px; border-radius: 999px; background: #FFF4D6; color: #5a4300; font-weight: 600; font-size: 0.78rem; }
  .tl-mt { margin: 0; padding: 6px 16px; text-align: center; font-size: 0.8rem; color: var(--ink2); background: var(--surface); border-bottom: 1px solid var(--line); }
  .here-efkey { display: grid; grid-template-columns: auto auto; align-items: center; gap: 4px 7px; padding: 6px 9px; border-radius: 8px; background: rgba(255,255,255,0.92); font-size: 0.75rem; line-height: 1.3; color: var(--ink); box-shadow: 0 1px 4px rgba(0,0,0,0.15); }
  .efk-sw { display: inline-block; width: 16px; height: 11px; border-radius: 2px; border: 2.5px dashed #0E5A52; } .efk-solid { border-style: solid; }
  .ef-pin { overflow: visible; }
  .ef-lead line { stroke: #0E5A52; stroke-width: 1.5; } .ef-lead circle { fill: #0E5A52; }
  .ef-pill { position: absolute; display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; padding: 3px 9px; border-radius: 999px; background: #fff; color: #0E5A52; border: 2px dashed #0E5A52; font: 700 0.75rem var(--font-body); box-shadow: 0 1px 4px rgba(0,0,0,0.2); cursor: pointer; }
  .ef-pill.taken { border-style: solid; }
  .ef-steps, .efk-steps { display: inline-flex; gap: 2px; font-style: normal; } .ef-steps b, .efk-steps b { width: 6px; height: 6px; border-radius: 50%; border: 1.5px solid #0E5A52; } .ef-steps b.on, .efk-steps b.on { background: #0E5A52; }
  .efk-steps { justify-self: center; }
  .ef-tip b { font-weight: 700; }
  /* Map workspace */
  .here-ws { margin: 10px 0 12px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; } .here-ws a { color: var(--ink); text-decoration: none; padding: 10px 14px; border-radius: 12px; border: 1.5px solid #123B38; background: var(--surface); display: inline-flex; flex-wrap: wrap; gap: 4px 8px; align-items: baseline; } .here-ws a:hover b { text-decoration: underline; } .here-ws a span { color: var(--ink2); font-size: 0.9rem; } .here-ws[hidden] { display: none; }
  .mw { display: grid; grid-template-columns: minmax(0, 1fr); grid-template-areas: "top" "map" "tabs" "panel"; }
  .mw-top { grid-area: top; padding: 12px 16px 10px; background: var(--bg); }
  .mw-mapwrap { grid-area: map; position: relative; height: 52vh; height: 52svh; min-height: 300px; max-height: 560px; overflow: hidden; }
  .mw.mw-exp .mw-mapwrap { height: 86vh; height: 86svh; max-height: none; }
  .mw-tabs { grid-area: tabs; display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; padding: 6px; background: #123B38; }
  .mw-tabs button { min-height: 44px; border: 0; border-radius: 10px; background: transparent; color: #E6EFEC; font: 600 0.95rem var(--font-body); cursor: pointer; }
  .mw-tabs button[aria-selected="true"] { background: #F2F0E9; color: #123B38; }
  .mw-tabs button:focus-visible { outline: 2px solid #F2D7A0; outline-offset: 1px; }
  .mw-panel { grid-area: panel; padding: 14px 16px 28px; background: var(--bg); }
  @media (min-width: 900px) {
    .mw { grid-template-columns: 390px minmax(0, 1fr); grid-template-rows: auto minmax(0, 1fr); grid-template-rows: auto auto minmax(0, 1fr); grid-template-areas: "top map" "tabs map" "panel map"; height: calc(100vh - 72px); }
    .mw-top { padding: 20px 22px 14px; border-right: 1px solid var(--line); }
    .mw-tabs { border-right: 1px solid var(--line); }
    .mw-panel { overflow-y: auto; border-right: 1px solid var(--line); padding: 20px 22px 32px; }
    .mw-mapwrap { height: 100%; min-height: 0; max-height: none; }
  }
  .mw-map { position: absolute !important; inset: 0; width: 100%; height: 100%; } .mw-map2 { pointer-events: none; }
  .mw-mapctl { position: absolute; top: 10px; left: 10px; display: flex; gap: 6px; z-index: 3; } .mw-mapctl[hidden] { display: none; }
  .mw-mc { min-height: 38px; padding: 0 14px; border-radius: 999px; border: 1.5px solid #123B38; background: rgba(255,255,255,0.96); color: #123B38; font: 600 0.85rem var(--font-body); box-shadow: 0 1px 5px rgba(0,0,0,0.18); cursor: pointer; }
  .mw-mc[aria-pressed="true"] { background: #123B38; color: #fff; }
  .mw-moving { box-shadow: inset 0 0 0 3px #123B38; }
  .mw-hint { position: absolute; left: 50%; bottom: 14px; transform: translateX(-50%); width: max-content; max-width: calc(100% - 24px); margin: 0; padding: 7px 14px; border-radius: 999px; background: #123B38; color: #fff; font: 600 0.84rem/1.3 var(--font-body); text-align: center; z-index: 3; box-shadow: 0 1px 6px rgba(0,0,0,0.25); pointer-events: none; } .mw-hint[hidden] { display: none; }
  .mw-lede { margin: 0; color: var(--ink2); font-size: 0.95rem; line-height: 1.45; }
  .mw-lab { display: block; font-weight: 600; font-size: 0.92rem; }
  .mw-pane[hidden] { display: none; } .mw-res.mw-off { display: none; }
  .mw-seg { display: flex; flex-wrap: wrap; gap: 6px; } .mw-seg button { min-height: 40px; padding: 0 14px; border-radius: 999px; border: 1.5px solid var(--line); background: var(--surface); color: var(--ink); font: 600 0.9rem var(--font-body); cursor: pointer; display: inline-flex; align-items: center; gap: 6px; }
  .mw-seg button[aria-pressed="true"] { background: #123B38; border-color: #123B38; color: #fff; }
  .mw-fs { display: grid; gap: 4px; }
  .mw-f { padding: 8px 10px; border-radius: 10px; background: var(--surface); border: 1px solid var(--line); }
  .mw-fl { display: flex; gap: 8px; align-items: center; min-height: 32px; cursor: pointer; font-size: 0.93rem; } .mw-fl input, .mw-ov input { width: 20px; height: 20px; accent-color: #123B38; flex: none; }
  .mw-rg { display: block; width: 100%; height: 32px; margin: 2px 0 0; accent-color: #123B38; }
  .mw-sm { min-height: 38px; font-size: 0.9rem; } #mw-fclear { margin-top: 8px; }
  .mw-ov { display: grid; gap: 2px; } .mw-ov label { display: flex; align-items: center; gap: 8px; min-height: 38px; cursor: pointer; font-size: 0.93rem; }
  .mw-kef { display: inline-block; width: 13px; height: 11px; border: 2px dashed #0E5A52; border-radius: 2px; } .mw-kdr { display: inline-block; width: 12px; height: 12px; border-radius: 3px; background: linear-gradient(135deg, #2E6B3F 0 33%, #3D7FA6 33% 66%, #B07D2B 66%); }
  .mw-dt { display: inline-block; width: 12px; height: 12px; flex: none; } .mw-dt.t { border-radius: 50%; background: #2E6B3F; } .mw-dt.p { border-radius: 3px; background: #3D7FA6; } .mw-dt.f { border-radius: 3px; background: #B07D2B; }
  .mw-dlist { list-style: none; margin: 12px 0 0; padding: 0; display: grid; gap: 6px; } .mw-dlist li { display: flex; align-items: flex-start; gap: 8px; padding: 8px 10px; border: 1px solid var(--line); border-radius: 10px; background: var(--surface); font-size: 0.9rem; }
  .mw-dlist li .mw-dt { margin-top: 4px; } .mw-dlist small { color: var(--ink2); font-size: 0.8rem; } .mw-dlist li > span:nth-child(2) { flex: 1; }
  .mw-dlist .mw-dsum { border: 0; background: transparent; padding: 0 2px; }
  .mw-dx { width: 32px; height: 32px; flex: none; border: 0; border-radius: 50%; background: transparent; color: var(--ink2); font-size: 1.2rem; cursor: pointer; } .mw-dx:hover { background: var(--line); }
  @media (max-width: 899px) { .mw-drawing .mw-key, .mw-drawing .mw-count { display: none; } .mw-cx { display: none; } .mw-count { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-size: 0.78rem; } .mw-top .mw-h { font-size: 1.35rem; margin: 0; } .mw-top .mw-lede { display: none; } .mw-top .mw-kick { margin-bottom: 2px; font-size: 0.7rem; } }
  .mw-sel { width: 100%; min-height: 44px; padding: 0 12px; border: 1.5px solid var(--line); border-radius: 10px; background: var(--surface); color: var(--ink); font: 600 0.95rem var(--font-body); }
  .mw-kbo { display: inline-block; width: 14px; height: 10px; border: 1.5px solid #123B38; border-radius: 2px; opacity: 0.7; }
  .mw-in { width: 100%; min-height: 44px; padding: 0 12px; border: 1.5px solid var(--line); border-radius: 10px; background: var(--surface); color: var(--ink); font: 500 0.95rem var(--font-body); }
  .mw-cmp { display: grid; grid-template-columns: minmax(0, 1fr); gap: 8px; } .mw-cmp > * { min-width: 0; } .mw-cmp .mw-lab { margin-top: 6px; }
  .mw-cvals { display: grid; gap: 6px; } .mw-cvals label { display: flex; align-items: center; gap: 8px; } .mw-cvals .mw-in { width: 110px; } .mw-cvals .mw-sel { flex: 1; }
  .mw-ol { display: inline-grid; place-items: center; width: 22px; height: 22px; flex: none; border-radius: 6px; background: #123B38; color: #fff; font: 700 0.75rem var(--font-body); }
  .mw-ctab-wrap { overflow-x: auto; margin: 8px 0; border: 1px solid var(--line); border-radius: 10px; background: var(--surface); }
  .mw-ctab { width: 100%; border-collapse: collapse; font-size: 0.88rem; } .mw-ctab th, .mw-ctab td { font-family: var(--font-body); text-transform: none; letter-spacing: normal; padding: 8px; text-align: right; vertical-align: top; border-bottom: 1px solid var(--line); font-variant-numeric: tabular-nums; }
  .mw-ctab thead th { font-size: 0.72rem; letter-spacing: 0.04em; text-transform: uppercase; color: var(--ink2); font-weight: 700; line-height: 1.2; } .mw-ctab tbody th { text-align: left; font-weight: 500; font-size: 0.9rem; min-width: 120px; } .mw-oh { display: flex; gap: 6px; align-items: flex-start; } .mw-ctab tbody th small, .mw-chosen { margin-left: 28px; display: block; }
  .mw-ctab tr:last-child > * { border-bottom: 0; } .mw-ctab small { display: block; color: var(--ink2); font-size: 0.75rem; font-weight: 400; } .mw-ctab tr.pick > * { background: #EAF2EE; }
  .mw-chosen { font-style: normal; font-size: 0.72rem; font-weight: 700; color: #0E5A52; text-transform: uppercase; letter-spacing: 0.04em; }
  .mw-cact { display: flex; gap: 6px; align-items: center; margin: 6px 0 0 28px; white-space: nowrap; } .mw-pick { display: inline-flex; align-items: center; gap: 4px; min-height: 32px; cursor: pointer; } .mw-pick input { width: 18px; height: 18px; accent-color: #123B38; }
  .mw-show { min-height: 32px; padding: 0 10px; border: 1.5px solid var(--line); border-radius: 999px; background: transparent; color: var(--ink); font: 600 0.8rem var(--font-body); cursor: pointer; }
  .mw-cmp textarea { width: 100%; padding: 10px 12px; border: 1.5px solid var(--line); border-radius: 10px; background: var(--surface); font: 0.95rem/1.4 var(--font-body); color: var(--ink); }
  .mw-saved { list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; } .mw-saved li { display: flex; flex-wrap: wrap; align-items: center; gap: 2px 8px; padding: 8px 10px; border: 1px solid var(--line); border-radius: 10px; background: var(--surface); }
  .mw-saved li a { flex: 1 1 60%; color: var(--ink); } .mw-saved small { order: 3; flex-basis: 100%; color: var(--ink2); font-size: 0.8rem; } .mw-saved .mw-empty { color: var(--ink2); background: transparent; border-style: dashed; }
  .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
  body.mw-briefing .mw { display: none; }
  .mw-brief { max-width: 760px; margin: 0 auto; padding: 16px 16px 48px; } .mw-brief[hidden] { display: none; }
  .mw-brief .br-bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; padding: 8px 0 16px; border-bottom: 1px solid var(--line); margin-bottom: 20px; }
  .mw-brief h1 { font-size: clamp(1.5rem, 4vw, 2.1rem); line-height: 1.15; margin: 4px 0 6px; } .mw-brief .br-kick { margin: 0; font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink2); }
  .mw-brief .br-meta { margin: 0 0 14px; color: var(--ink2); font-size: 0.9rem; } .mw-brief section { margin: 22px 0; } .mw-brief h2 { font-size: 0.78rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink2); margin: 0 0 8px; }
  .mw-brief .br-q { font-size: 1.2rem; font-weight: 600; margin: 0; line-height: 1.35; } .mw-brief .br-pick { font-size: 1.05rem; line-height: 1.45; margin: 0 0 6px; } .mw-brief .br-pick .mw-ol { vertical-align: 2px; margin-right: 4px; }
  .mw-brief .br-map { margin: 0; } .mw-brief .br-map svg { width: 100%; height: auto; border: 1px solid var(--line); border-radius: 10px; display: block; } .mw-brief figcaption { font-size: 0.8rem; color: var(--ink2); margin-top: 6px; }
  .mw-brief .br-link { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--ink); font: 0.8rem/1.4 ui-monospace, monospace; padding: 10px; background: var(--surface); border: 1px solid var(--line); border-radius: 8px; }
  .mw-brief footer { margin-top: 32px; padding-top: 12px; border-top: 1px solid var(--line); font-size: 0.8rem; color: var(--ink2); }
  @media print { body.mw-briefing .site-head, body.mw-briefing .site-foot2, body.mw-briefing .tl-mt, .mw-brief .br-bar { display: none !important; } .mw-brief { max-width: none; padding: 0; } .mw-brief section { break-inside: avoid; } }
  .mw-kn { margin: 0 0 4px !important; display: block !important; }
  .mw-kick { margin: 0 0 6px; font: 600 0.78rem var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink2); }
  .mw-kick a { color: var(--accent); }
  .mw-proto { display: inline-block; margin-left: 4px; padding: 1px 8px; border-radius: 999px; background: #FFF4D6; color: #5a4300; letter-spacing: 0.02em; }
  .mw-h { margin: 0 0 12px; font-size: clamp(1.7rem, 4vw, 2.2rem); letter-spacing: -0.02em; line-height: 1.05; }
  .mw-ask { display: grid; gap: 8px; }
  .mw-ask textarea { width: 100%; min-height: 64px; padding: 10px 12px; border-radius: 12px; border: 1.5px solid var(--ink); background: var(--surface); color: var(--ink); font: 1rem/1.4 var(--font-body); resize: vertical; }
  .mw-ask .btn { justify-self: start; }
  .mw-chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 12px 0 0; }
  .mw-chip { min-height: 34px; padding: 4px 12px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font: 500 0.85rem var(--font-body); cursor: pointer; text-align: left; }
  .mw-chip:hover { border-color: var(--ink); }
  .mw-res { margin-top: 20px; padding-top: 16px; border-top: 1px solid var(--line); }
  .mw-understood { margin: 0 0 10px; font-size: 0.9rem; color: var(--ink2); } .mw-understood b { color: var(--ink); } .mw-missed { color: #8a5a00; }
  .mw-sum p { margin: 0 0 4px; } .mw-big { font-size: 1.15rem; } .mw-big b { font-size: 1.9rem; letter-spacing: -0.02em; }
  .mw-sh { margin: 18px 0 8px; font: 600 0.74rem var(--font-mono, 'IBM Plex Mono', monospace); letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink2); }
  .mw-steps { margin: 0; padding-left: 1.2em; display: grid; gap: 10px; } .mw-steps label { display: flex; gap: 6px; align-items: flex-start; cursor: pointer; } .mw-steps input { margin-top: 4px; accent-color: #123B38; }
  .mw-steps small { display: block; margin: 2px 0 0 22px; color: var(--ink2); font-size: 0.8rem; line-height: 1.35; }
  .mw-cant { margin: 0; padding-left: 1.1em; display: grid; gap: 6px; font-size: 0.88rem; color: var(--ink2); }
  .mw-acts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; } .mw-acts .btn { min-height: 38px; font-size: 0.9rem; }
  .mw-msg { min-height: 1em; margin: 8px 0 0; font-size: 0.85rem; color: var(--ink2); word-break: break-all; }
  .mw-draft { margin-top: 10px; padding: 14px; border: 1.5px dashed #0E5A52; border-radius: 12px; } .mw-draft p { margin: 0 0 6px; } .mw-dk { font: 600 0.74rem var(--font-mono, monospace); text-transform: uppercase; letter-spacing: 0.06em; color: #0E5A52; }
  .mw-change { margin-top: 22px; padding-top: 16px; border-top: 1px solid var(--line); }
  .mw-tools { display: flex; flex-wrap: wrap; gap: 8px; } .mw-tools .btn { min-height: 38px; font-size: 0.88rem; } .mw-tools .btn[aria-pressed="true"] { background: #123B38; color: #fff; border-color: #123B38; }
  .mw-note { font-size: 0.85rem; color: var(--ink2); margin: 8px 0 0; } .mw-foot { margin: 22px 0 0; font-size: 0.8rem; color: var(--ink2); }
  .mw-key { position: absolute; left: 10px; bottom: 26px; width: min(300px, calc(100% - 20px)); padding: 10px 12px; border-radius: 12px; background: rgba(255,255,255,0.95); box-shadow: 0 1px 5px rgba(0,0,0,0.18); font-size: 0.76rem; color: #1f2a27; z-index: 2; }
  .mw-key p { margin: 6px 0 0; line-height: 1.35; } .mw-kbar { height: 9px; border-radius: 5px; } .mw-kl { display: flex; justify-content: space-between; margin-top: 3px; }
  .mw-krow { display: flex; flex-wrap: wrap; align-items: center; gap: 5px; } .mw-ksch, .mw-kpj, .mw-kmatch { display: inline-block; width: 11px; height: 11px; border-radius: 50%; } .mw-ksch { background: #fff; border: 1.5px solid #2B4FA0; } .mw-kpj { background: #C0603A; margin-left: 8px; } .mw-kmatch { border: 1.5px solid #123B38; background: #E07B4A; } .mw-ksw { display: inline-block; width: 12px; height: 12px; border-radius: 3px; }
  @media (max-width: 899px) { .mw-key p { display: none; } .mw-key { bottom: 30px; width: min(200px, calc(100% - 70px)); padding: 7px 10px; } }
  .mw-count { position: absolute; top: 56px; left: 10px; max-width: calc(100% - 64px); padding: 6px 12px; border-radius: 999px; background: #123B38; color: #fff; font: 600 0.82rem var(--font-body); text-decoration: none; z-index: 2; box-shadow: 0 1px 5px rgba(0,0,0,0.2); } .mw-count[hidden] { display: none; } .mw-count b { font-weight: 800; }
  @media (min-width: 900px) { .mw-count { pointer-events: none; } }
  .mw-count.warn { background: #FFF4D6; color: #5a4300; border: 1.5px solid #d9b85c; }
  .mw-scope { margin: 0 0 8px; font-size: 0.88rem; color: var(--ink2); } .mw-scope.warn { padding: 8px 10px; border-radius: 10px; background: #FFF4D6; color: #5a4300; } .mw-scope.warn b { display: block; color: #3d2e00; }
  .mw-key .mw-scenk { display: block !important; margin: 0 0 6px; padding-bottom: 6px; border-bottom: 1px solid #e4e0d6; } .mw-scenk b { display: block; color: #8a4b00; }
  .mw-loading { position: absolute; inset: 0; display: grid; place-items: center; background: rgba(242,240,233,0.8); font-weight: 600; z-index: 3; } .mw-loading[hidden] { display: none; }
  .mw-slider { position: absolute; top: 0; bottom: 0; width: 0; z-index: 2; } .mw-slider[hidden] { display: none; }
  .mw-slider::before { content: ""; position: absolute; top: 0; bottom: 0; left: -1.5px; width: 3px; background: #fff; box-shadow: 0 0 4px rgba(0,0,0,0.35); }
  .mw-handle { position: absolute; top: 50%; left: -20px; width: 40px; height: 40px; margin-top: -20px; border-radius: 50%; border: 0; background: #fff; box-shadow: 0 1px 6px rgba(0,0,0,0.35); cursor: ew-resize; touch-action: none; }
  .mw-handle span { display: block; font: 700 1rem/1 var(--font-body); color: #123B38; letter-spacing: -0.05em; }
  .mw-sl-l, .mw-sl-r { position: absolute; top: 56px; padding: 3px 9px; border-radius: 999px; background: rgba(18,59,56,0.9); color: #fff; font: 600 0.75rem var(--font-body); white-space: nowrap; }
  .mw-sl-l { right: 10px; } .mw-sl-r { left: 10px; }
  @media (max-width: 899px) { .mw-sl-l, .mw-sl-r { white-space: normal; max-width: 110px; line-height: 1.25; text-align: center; } }
  .mw-pop p { margin: 0 0 4px; font-size: 0.82rem; } .mw-pk { font: 600 0.72rem var(--font-mono, monospace); text-transform: uppercase; letter-spacing: 0.05em; color: #5b6460; } .mw-pm { font-weight: 700; color: #123B38; } .mw-pn { color: #5b6460; font-size: 0.76rem !important; }
  .vh { position: absolute !important; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  /* Effort page: one shared local effort, read-only */
  .ef-sample { background: #FFF4D6; color: #5a4300; border-bottom: 1px solid #ecd9a0; font-size: 0.9rem; padding: 10px 0; }
  .ef-sample b { font-weight: 700; }
  .ef-head { background: var(--deep, #123B38); color: #fff; padding: 34px 0 30px; }
  .ef-kick { margin: 0 0 10px; font: 600 0.8rem var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; color: #8fd3bf; }
  .ef-kick a { color: #8fd3bf; text-underline-offset: 3px; }
  .ef-title { margin: 0 0 12px; font-size: clamp(2rem, 5.4vw, 3.3rem); font-weight: 800; letter-spacing: -0.03em; line-height: 1.04; max-width: 22ch; text-wrap: balance; }
  .ef-ask { margin: 0 0 18px; font-size: 1.15rem; max-width: 46rem; color: rgba(255,255,255,0.88); text-wrap: pretty; }
  .ef-status-row { display: flex; flex-wrap: wrap; gap: 8px 14px; align-items: center; }
  .ef-pill { display: inline-flex; align-items: center; min-height: 30px; padding: 0 14px; border-radius: 999px; font-weight: 700; font-size: 0.85rem; letter-spacing: 0.02em; }
  .ef-pill.prop { background: transparent; color: #fff; border: 1.5px dashed rgba(255,255,255,0.7); }
  .ef-pill.on { background: #8fd3bf; color: #0b2624; } .ef-pill.ex { background: #FFF4D6; color: #5a4300; }
  .ef-status-note { font-size: 0.92rem; color: rgba(255,255,255,0.8); }
  .ef-top { display: grid; grid-template-columns: minmax(0, 1fr); gap: 22px; padding-top: 26px; }
  @media (min-width: 900px) { .ef-top { grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); align-items: start; } }
  .ef-glance { display: grid; gap: 12px; }
  .ef-g { background: var(--surface); border: 1px solid var(--line); border-radius: 14px; padding: 14px 16px; }
  .ef-g p { margin: 4px 0 0; } .ef-g b { font-weight: 700; }
  .ef-k { display: block; font: 600 0.74rem var(--font-mono, 'IBM Plex Mono', monospace); letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink2); }
  .ef-g-who b { font-size: 1.05rem; } .ef-g-next p:first-of-type { font-weight: 600; }
  .ef-by { display: block; margin-top: 4px; font-size: 0.85rem; color: var(--ink2); }
  .ef-g-path .pfi-path { margin-top: 8px; }
  .ef-map { height: clamp(320px, 52vh, 520px); border-radius: 14px; overflow: hidden; border: 1px solid var(--line); }
  .ef-key { margin-top: 10px; font-size: 0.82rem; color: var(--ink2); } .ef-key p { margin: 6px 0 0; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
  .ef-key-bar { height: 10px; border-radius: 5px; background: linear-gradient(90deg, hsl(48,70%,82%), hsl(26,80%,65%), hsl(4,90%,48%)); }
  .ef-key-l { display: flex; justify-content: space-between; margin-top: 4px; }
  .ef-sw { display: inline-block; width: 14px; height: 14px; border-radius: 3px; } .ef-sw-area { border: 3px solid #123B38; } .ef-sw-pj { border-radius: 50%; background: #C0603A; margin-left: 10px; }
  .ef-lbl { font-weight: 700; } .ef-key [hidden] { display: none; }
  .ef-sec { padding-top: 44px; }
  .ef-sec h2 { margin: 0 0 8px; font-size: clamp(1.5rem, 3.6vw, 2.1rem); letter-spacing: -0.02em; line-height: 1.1; }
  .ef-sec h3 { margin: 26px 0 6px; font-size: 1.12rem; }
  .ef-sub { margin: 0 0 14px; color: var(--ink2); max-width: 60ch; text-wrap: pretty; }
  .ef-two { display: grid; gap: 34px; } @media (min-width: 900px) { .ef-two { grid-template-columns: 1fr 1fr; gap: 56px; } }
  .ef-facts { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; max-width: 56rem; } .ef-facts li { padding-left: 14px; border-left: 3px solid var(--line); }
  .ef-src { margin: 14px 0 0; font-size: 0.82rem; color: var(--ink2); max-width: 60rem; }
  .ef-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; }
  .ef-list li { display: grid; gap: 2px; padding: 12px 14px; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); }
  .ef-list li span { font-size: 0.88rem; color: var(--ink2); } .ef-list a { color: var(--ink); text-underline-offset: 3px; }
  .ef-none { color: var(--ink2); }
  .ef-record { list-style: none; margin: 0; padding: 0; display: grid; gap: 14px; }
  .ef-record li { display: grid; gap: 2px; } .ef-record time { font: 600 0.8rem var(--font-mono, 'IBM Plex Mono', monospace); color: var(--ink2); } .ef-record p { margin: 0; }
  .ef-join { display: flex; flex-wrap: wrap; gap: 18px 40px; align-items: center; justify-content: space-between; padding: 22px 24px; border: 1.5px dashed var(--line); border-radius: 16px; margin-bottom: 64px; }
  .ef-join > div { max-width: 46rem; } .ef-join p { margin: 0 0 8px; } .ef-join .btn[disabled] { opacity: 0.45; cursor: not-allowed; }
  .ef-missing { padding: 60px 0; font-size: 1.1rem; }
  /* Site pages */
  .site-head .topnav a[aria-current="page"] { color: var(--ink); text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 6px; }
  .page-h { font-size: clamp(2.2rem, 6vw, 3.6rem); font-weight: 800; letter-spacing: -0.03em; line-height: 1.02; margin: 26px 0 12px; }
  .page-lede { margin: 0 0 26px; max-width: 44rem; font-size: 1.125rem; color: var(--ink2); text-wrap: pretty; }
  .page-lede a, .hint a, .lib-empty a { color: var(--accent); text-underline-offset: 3px; }
  .site-foot { display: grid; gap: 8px; }
  .site-foot nav { display: flex; flex-wrap: wrap; gap: 4px 16px; }
  .site-foot a { color: var(--ink2); }
  .three { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 22px 28px; margin-top: 18px; }
  .three > div { border-top: 2px solid var(--ink); padding-top: 12px; display: grid; gap: 6px; align-content: start; }
  .three .n { font: 800 2rem/1 var(--font-display); color: var(--ink); }
  .three p { margin: 0; color: var(--ink2); font-size: 0.9375rem; }
  .three a { justify-self: start; }
  .hero-copy { grid-template-columns: minmax(0, 1fr); }
  .city-card img { display: block; width: 100%; height: auto; }
  .hero-fig img { display: block; width: 100%; height: auto; border-radius: 14px; }
  .live { margin: 0; display: grid; gap: 10px; min-width: 0; }
  .live-top { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; }
  .live-top .chip { min-height: 34px; font-size: 0.8125rem; padding: 0 12px; }
  .live-cities, .live-layers { display: flex; flex-wrap: wrap; gap: 6px; }
  .live-map { position: relative; background: var(--surface); border-radius: 14px; overflow: hidden; min-height: 320px; }
  .live-map canvas { display: block; width: 100%; }
  .live-badge { position: absolute; left: 10px; top: 10px; display: grid; padding: 8px 12px; border-radius: 10px; background: var(--surface); border: 1px solid var(--line); }
  .live-score { font: 800 2rem/1 var(--font-display); color: var(--ink); }
  .live-delta { font: 500 0.8125rem var(--font-mono); color: var(--pos); min-height: 1em; }
  .live-loading { position: absolute; inset: 0; display: grid; place-items: center; margin: 0; color: var(--ink2); }
  .live-ctl { display: grid; gap: 6px; font-size: 0.9375rem; color: var(--ink2); }
  .live-ctl b { color: var(--ink); }
  .live-ctl input[type=range] { width: 100%; accent-color: var(--accent); min-height: 32px; }
  .live figcaption { font-size: 0.875rem; color: var(--ink2); }
  .live figcaption a { color: var(--accent); font-weight: 600; white-space: nowrap; }
  .studio-cta { margin-top: 26px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px 24px; padding: 18px 20px; border-radius: 14px; background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--accent); }
  .studio-cta h3 { margin: 2px 0 4px; font-size: 1.25rem; }
  .studio-cta p { margin: 0; max-width: 44rem; color: var(--ink2); font-size: 0.9375rem; }
  /* Studio */
  .studio-wrap { max-width: 1400px; }
  .st-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: end; gap: 12px 24px; }
  .st-place { display: grid; gap: 4px; margin-bottom: 14px; }
  .st-select { min-height: 42px; padding: 0 12px; border-radius: 10px; border: 1.5px solid var(--ink); background: var(--surface); color: var(--ink); font: 500 0.9375rem var(--font-body); max-width: 20rem; }
  .st-select.small { min-height: 34px; font-size: 0.875rem; }
  .st-app { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 20px; align-items: start; }
  @media (max-width: 900px) { .st-app { grid-template-columns: minmax(0, 1fr); } }
  .st-left { display: grid; gap: 10px; min-width: 0; }
  .st-bar { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; }
  .st-layers, .st-actions { display: flex; flex-wrap: wrap; gap: 6px; }
  .st-bar .chip { min-height: 36px; }
  .st-bar .chip:disabled { opacity: 0.45; cursor: default; }
  .st-divider { align-self: center; width: 1px; height: 22px; background: var(--line); margin: 0 2px; }
  .chip-accent { background: var(--accent); color: var(--accent-ink, #fff); border-color: var(--accent); font-weight: 700; }
  .chip-accent:hover { filter: brightness(1.08); }
  .st-savestatus { align-self: center; font-size: 0.8125rem; font-weight: 600; padding: 0 2px; }
  .st-savestatus.is-unsaved { color: var(--accent); }
  .st-savestatus.is-saved { color: var(--ink2, var(--ink)); opacity: 0.7; }
  .st-map { position: relative; background: var(--surface); border-radius: 14px; overflow: hidden; min-height: 380px; }
  .st-map canvas { display: block; width: 100%; touch-action: none; cursor: crosshair; }
  .st-shape:not([hidden]) { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .st-shape .chip[aria-pressed="true"] { background: var(--ink); color: var(--bg); }
  .st-opts:not([hidden]) { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: -4px 0 12px; }
  .st-opts input { width: 5rem; min-height: 36px; padding: 0 8px; border-radius: 8px; border: 1.5px solid var(--ink); background: var(--surface); color: var(--ink); font: 500 0.9375rem var(--font-body); }
  .st-opts [hidden] { display: none; }
  .st-zoom .chip.st-3d { width: auto; min-width: 40px; padding: 4px 8px; font-size: 0.7rem; font-weight: 700; line-height: 1.1; justify-self: end; border-radius: 14px; }
  .st-zoom .st-3d[aria-pressed="true"] { background: var(--ink); color: var(--bg); }
  .st-guide3d { position: absolute; left: 10px; top: 46px; z-index: 3; width: min(340px, calc(100% - 80px)); padding: 12px 14px; border-radius: 12px; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 6px 20px rgba(0,0,0,0.18); font-size: 0.875rem; color: var(--ink); }
  .st-guide3d p { margin: 0 0 6px; } .st-guide3d ul { margin: 0 0 8px; padding-left: 1.1rem; display: grid; gap: 4px; color: var(--ink2); } .st-guide3d ul b { color: var(--ink); }
  .st-g3-row { display: flex; gap: 6px; flex-wrap: wrap; margin: 0 !important; }
  .st-legend3d:not([hidden]) { position: absolute; left: 10px; bottom: 26px; z-index: 2; max-width: calc(100% - 20px); padding: 5px 10px; border-radius: 10px; background: var(--surface); opacity: 0.95; font-size: 0.75rem; color: var(--ink); }
  .st-legend3d summary { cursor: pointer; font-weight: 700; } .st-legend3d[open] { display: flex; flex-wrap: wrap; gap: 4px 10px; } .st-legend3d[open] summary { flex-basis: 100%; }
  .st-legend3d span { display: inline-flex; align-items: center; gap: 5px; } .st-legend3d i { width: 11px; height: 11px; border-radius: 3px; border: 1px solid rgba(0,0,0,0.3); }
  .st-banner:not([hidden]) { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: 0; padding: 10px 12px; border-radius: 12px; background: var(--surface); border: 1px solid var(--accent); font-size: 0.9375rem; }
  .st-linkbox { flex: 1 1 260px; min-height: 34px; padding: 0 8px; border-radius: 8px; border: 1px solid var(--line); background: var(--bg); color: var(--ink); font: 0.8125rem var(--font-mono); }
  .st-wsbar:not([hidden]) { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; padding: 8px; border-radius: 14px; background: var(--ink); color: var(--bg); }
  .st-wsbar .chip { background: transparent; color: var(--bg); border-color: rgba(255,255,255,0.35); }
  .st-teams { display: flex; flex-wrap: wrap; gap: 6px; }
  .st-teamchip { min-height: 38px; padding: 0 14px; border-radius: 999px; border: 2px solid var(--tc); background: transparent; color: var(--bg); font: 600 0.875rem var(--font-body); cursor: pointer; }
  .st-teamchip[aria-checked="true"] { background: var(--tc); }
  .st-timer { font: 600 0.9375rem var(--font-mono); margin-left: auto; }
  .st-dialog { border: 0; border-radius: 16px; padding: 22px; max-width: 460px; width: calc(100% - 32px); background: var(--surface); color: var(--ink); box-shadow: 0 20px 60px rgba(0,0,0,0.3); }
  .st-dialog::backdrop { background: rgba(10,20,16,0.45); }
  .st-dialog h2 { margin: 0 0 6px; font-size: 1.35rem; } .st-dialog p { color: var(--ink2); }
  .st-dialog input { min-height: 38px; padding: 0 10px; border-radius: 8px; border: 1.5px solid var(--ink); background: var(--bg); color: var(--ink); font: 500 0.9375rem var(--font-body); }
  .st-wsrow { display: flex; gap: 8px; align-items: center; margin: 6px 0; } .st-wsrow label { min-width: 4.5rem; color: var(--ink); }
  .st-tdot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; }
  .studio-wrap:fullscreen { background: var(--bg); overflow: auto; padding: 16px; max-width: none; }
  .do-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-top: 12px; }
  @media (max-width: 800px) { .do-grid { grid-template-columns: minmax(0, 1fr); } }
  .do-card { display: grid; gap: 8px; align-content: start; padding: 20px; border-radius: 16px; background: var(--surface); border: 1px solid var(--line); color: var(--ink); text-decoration: none; transition: border-color .15s, transform .15s; }
  .do-card:hover, .do-card:focus-visible { border-color: var(--ink); transform: translateY(-2px); }
  .do-card b { font: 700 1.25rem/1.2 var(--font-display); } .do-card > span { color: var(--ink2); }
  .do-card .do-go { color: var(--accent); font-weight: 600; margin-top: 4px; }
  .do-ico { width: 48px; height: 48px; border-radius: 12px; display: grid; place-items: center; background: var(--bg); color: var(--accent); }
  .short-list { display: grid; gap: 8px; max-width: 46rem; padding-left: 1.2rem; color: var(--ink2); } .short-list b { color: var(--ink); }
  section.story:has(> .how-sec) { margin-top: 0; padding-top: 0; border-top: 0; }
  .how-sec { border-top: 1px solid var(--line); padding: 6px 0; }
  .how-sec[open] { padding-bottom: 28px; }
  #do-h { max-width: none; }
  .how-sec > summary { cursor: pointer; list-style: none; display: grid; gap: 2px; padding: 10px 0; }
  .how-sec > summary::-webkit-details-marker { display: none; }
  .how-sec > summary h2 { display: inline; margin: 0; } .how-sec > summary h2::after { content: " +"; color: var(--accent); }
  .how-sec[open] > summary h2::after { content: " −"; }
  .how-sec > summary span { color: var(--ink2); }
  .st-zoom { position: absolute; top: 10px; right: 10px; display: grid; gap: 6px; z-index: 2; }
  .st-zoom .chip { width: 40px; min-height: 40px; padding: 0; font-size: 1.25rem; background: var(--surface); box-shadow: 0 1px 4px rgba(0,0,0,0.15); }
  .st-retry { position: absolute; left: 10px; top: 48px; z-index: 3; background: var(--surface); font-weight: 700; box-shadow: 0 1px 4px rgba(0,0,0,0.15); }
  .st-mode { position: absolute; left: 10px; top: 10px; z-index: 2; max-width: calc(100% - 82px); padding: 5px 10px; border-radius: 14px; background: var(--ink); color: var(--bg); font-size: 0.8125rem; font-weight: 600; line-height: 1.3; pointer-events: none; }   /* never covers the zoom buttons on a phone */
  .st-attr { position: absolute; right: 0; bottom: 0; z-index: 2; padding: 2px 6px; background: var(--surface); opacity: 0.9; font-size: 0.6875rem; color: var(--ink2); border-top-left-radius: 6px; }
  .st-attr a { color: inherit; }
  .st-steps { margin: 0 0 14px; padding-left: 1.3rem; display: grid; gap: 4px; color: var(--ink2); max-width: 46rem; }
  .st-steps b { color: var(--ink); }
  .st-search { min-height: 42px; padding: 0 12px; border-radius: 10px; border: 1.5px solid var(--ink); background: var(--surface); color: var(--ink); font: 500 0.9375rem var(--font-body); width: 20rem; max-width: 100%; box-sizing: border-box; }
  .st-loading { position: absolute; inset: 0; display: grid; place-items: center; margin: 0; color: var(--ink2); }
  .st-tip { position: absolute; pointer-events: none; padding: 6px 9px; border-radius: 8px; background: var(--ink); color: var(--bg); font-size: 0.8125rem; max-width: 260px; z-index: 2; }
  .st-time { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; gap: 12px; align-items: center; }
  .st-time input { width: 100%; accent-color: var(--accent); min-height: 32px; }
  .st-time .btn { min-height: 40px; }
  .st-yr { font: 800 1.6rem/1 var(--font-display); color: var(--ink); min-width: 3.2em; text-align: right; }
  .st-panel { display: grid; gap: 8px; background: var(--surface); border: 1px solid var(--line); border-radius: 14px; padding: 16px; }
  .st-h { font: 600 1rem var(--font-body); margin: 10px 0 2px; }
  .st-h:first-child { margin-top: 0; }
  .st-catwrap { position: relative; }
  .st-cats { display: grid; grid-template-columns: repeat(9, minmax(0, 1fr)); gap: 6px; }
  @media (max-width: 760px) { .st-cats { grid-template-columns: repeat(5, minmax(0, 1fr)); } }
  .st-cat { display: grid; justify-items: center; gap: 4px; padding: 8px 4px; min-height: 64px; border-radius: 12px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font: 600 0.75rem/1.15 var(--font-body); cursor: pointer; text-align: center; }
  .st-cat:hover { border-color: var(--ink2); }
  .st-cat.on { border-color: var(--ink); box-shadow: inset 0 0 0 1.5px var(--ink); }
  .st-cat[aria-expanded="true"] { background: var(--ink); color: var(--bg); }
  .st-menu { position: absolute; top: calc(100% + 6px); z-index: 5; width: min(380px, 100%); padding: 8px; border-radius: 14px; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 10px 30px rgba(0,0,0,0.18); display: grid; gap: 4px; }
  .st-menu-h { margin: 2px 6px 4px; font: 600 0.75rem var(--font-mono); letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink2); }
  .st-item { display: grid; grid-template-columns: 14px minmax(0, 1fr) auto; gap: 10px; align-items: center; text-align: left; padding: 10px; border-radius: 10px; border: 1px solid transparent; background: none; color: var(--ink); cursor: pointer; font: 400 0.875rem var(--font-body); }
  .st-item:hover, .st-item:focus-visible { background: var(--bg); border-color: var(--line); }
  .st-item[aria-checked="true"] { border-color: var(--ink); }
  .st-item i, .st-current i { width: 14px; height: 14px; border-radius: 4px; border: 1px solid var(--ink); }
  .st-current i.erase { background: repeating-linear-gradient(45deg, var(--surface), var(--surface) 2px, var(--ink2) 2px, var(--ink2) 3px); }
  .st-item-t { display: grid; gap: 2px; } .st-item-t span { color: var(--ink2); font-size: 0.8125rem; }
  .st-carb { font-size: 0.75rem !important; color: var(--accent) !important; }
  .st-bom { margin: 10px 0 4px; border: 1px solid var(--line); border-radius: 12px; padding: 8px 12px; background: var(--surface); }
.topright { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 18px; }
.lang-sel { font: 500 0.8125rem var(--font-body); color: var(--ink); background: var(--surface); border: 1px solid var(--line); border-radius: 999px; padding: 6px 10px; min-height: 34px; cursor: pointer; }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
html[data-lang="zh"] { --font-body: 'Noto Sans SC', system-ui, sans-serif; --font-display: 'Noto Sans SC', system-ui, sans-serif; }
html[data-lang="hi"] { --font-body: 'Noto Sans Devanagari', system-ui, sans-serif; --font-display: 'Noto Sans Devanagari', system-ui, sans-serif; }
html[data-lang="ar"] { --font-body: 'Noto Sans Arabic', system-ui, sans-serif; --font-display: 'Noto Sans Arabic', system-ui, sans-serif; }
html[data-lang="ja"] { --font-body: 'Noto Sans JP', system-ui, sans-serif; --font-display: 'Noto Sans JP', system-ui, sans-serif; }
html[data-lang="th"] { --font-body: 'Noto Sans Thai', system-ui, sans-serif; --font-display: 'Noto Sans Thai', system-ui, sans-serif; }
html[data-lang="zh-hant"] { --font-body: 'Noto Sans TC', system-ui, sans-serif; --font-display: 'Noto Sans TC', system-ui, sans-serif; }
html[dir="rtl"] .st-bom th, html[dir="rtl"] .st-bom td, html[dir="rtl"] .st-sp-o { text-align: right; }
html[dir="rtl"] .st-bom th:nth-child(n+2), html[dir="rtl"] .st-bom td:nth-child(n+2) { text-align: left; }
.st-bom { min-width: 0; max-width: 100%; box-sizing: border-box; overflow-wrap: anywhere; }
.st-bom table { table-layout: auto; }
.st-bom-tbl { overflow-x: auto; max-width: 100%; }
.st-bom td:nth-child(2) { white-space: normal !important; }
.st-sp-o { width: 100%; box-sizing: border-box; white-space: normal; }
.st-sp [role="radiogroup"] { display: grid; gap: 4px; max-height: 260px; overflow-y: auto; }
.st-sp-o { text-align: left; padding: 6px 8px; border-radius: 10px; border: 1px solid var(--line); background: var(--bg); color: var(--ink); font: inherit; font-size: 0.85rem; cursor: pointer; }
.st-sp-o i { color: var(--ink2); font-size: 0.75rem; }
.st-sp-o span { display: block; color: var(--ink2); font-size: 0.75rem; font-family: var(--font-mono); }
.st-sp-o[aria-checked="true"] { border: 1.5px solid var(--ink); background: var(--surface2); }
.st-optrow { min-height: 44px; display: flex; align-items: center; margin: 2px 0 6px; }
.st-dims, .st-selbar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; font-size: 0.9rem; }
.st-dims[hidden], .st-selbar[hidden] { display: none; }
.st-dims input, .st-selbar input { width: 76px; padding: 5px 8px; border: 1px solid var(--line); border-radius: 8px; background: var(--bg); color: var(--ink); font: inherit; }
.st-dims-note { color: var(--ink2); font-size: 0.8rem; }
.st-tool { display: inline-flex; align-items: center; gap: 6px; }
.st-tool svg { flex: none; }
.st-bom summary { cursor: pointer; font-weight: 600; font-size: 0.95rem; }
.st-bom-opts { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 4px; }
.st-bom-opts [aria-checked="true"] { background: var(--ink); color: var(--bg); border-color: var(--ink); }
.st-bom-note { font-size: 0.85rem; color: var(--ink2); margin: 6px 0; }
.st-bom table { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
.st-bom th, .st-bom td { text-align: left; padding: 3px 4px; border-bottom: 1px solid var(--line); vertical-align: top; }
.st-bom th:nth-child(n+2), .st-bom td:nth-child(n+2) { text-align: right; white-space: nowrap; }
.st-bom tfoot td { font-weight: 700; border-bottom: 0; }
.st-carbon { display: block; padding: 8px 10px; border-radius: 10px; background: var(--bg); }
  .st-price { font: 500 0.75rem var(--font-mono); color: var(--ink2); white-space: nowrap; }
  .st-current { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 6px; }
  .st-current b { font-size: 1.0625rem; }
  .st-palette { display: grid; gap: 8px; }
  .st-group { display: grid; gap: 4px; }
  .st-tools { display: flex; flex-wrap: wrap; gap: 6px; }
  .st-tool { display: inline-flex; align-items: center; gap: 6px; min-height: 34px; padding: 0 10px; border-radius: 999px; border: 1px solid var(--line); background: var(--bg); color: var(--ink); font: 500 0.8125rem var(--font-body); cursor: pointer; }
  .st-tool i { width: 12px; height: 12px; border-radius: 3px; border: 1px solid var(--ink); }
  .st-tool i.erase { background: repeating-linear-gradient(45deg, var(--surface), var(--surface) 2px, var(--ink2) 2px, var(--ink2) 3px); }
  .st-tool[aria-checked="true"] { border-color: var(--ink); box-shadow: inset 0 0 0 1.5px var(--ink); font-weight: 700; }
  .st-tooldesc { margin: 4px 0 0; font-size: 0.8125rem; color: var(--ink2); min-height: 3.2em; }
  .st-budget { display: grid; gap: 6px; }
  .st-bud-row { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 0.875rem; color: var(--ink2); }
  .st-bud-row b { font: 800 1.3rem var(--font-display); color: var(--ink); }
  .st-bud-row.small { font-size: 0.8125rem; }
  .st-bud-bar { height: 8px; background: var(--surface2); border-radius: 99px; overflow: hidden; }
  .st-bud-bar i { display: block; height: 100%; background: var(--accent); border-radius: 99px; transition: width .2s; }
  .st-bud-bar i.over { background: var(--neg); }
  .st-bud-bar i.done { background: var(--pos); }
  .st-score { display: grid; }
  .st-big { font: 800 2.4rem/1 var(--font-display); color: var(--ink); }
  .st-delta { font-size: 0.8125rem; color: var(--ink2); }
  .st-metrics { display: grid; gap: 6px; }
  .st-met { display: grid; grid-template-columns: 7.5em minmax(0, 1fr) 3.4em; gap: 8px; align-items: center; font-size: 0.8125rem; color: var(--ink2); }
  .st-met .st-bar { position: relative; height: 8px; background: var(--surface2); border-radius: 99px; display: block; }
  .st-met .st-bar i { position: absolute; left: 0; top: 0; bottom: 0; background: var(--ink); border-radius: 99px; }
  .st-met .st-bar b { position: absolute; top: -3px; bottom: -3px; width: 2px; background: var(--accent); }
  .st-num { text-align: right; color: var(--ink); font-family: var(--font-mono); }
  .st-num em { font-style: normal; font-size: 0.75rem; }
  .st-num em.up { color: var(--pos); } .st-num em.down { color: var(--neg); }
  .st-extra p { margin: 4px 0 0; font-size: 0.8125rem; color: var(--ink2); }
  .st-chal-t { margin: 0 0 6px; font-size: 0.875rem; color: var(--ink); font-weight: 600; }
  .now { margin: 0 0 40px; }
  .now-sub { margin: -6px 0 16px; max-width: 44rem; color: var(--ink2); font-size: 0.9375rem; }
  .now-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; }
  .now-card { display: grid; gap: 4px; padding: 14px; border-radius: 12px; background: var(--surface); border: 1px solid var(--line); text-decoration: none; color: var(--ink); border-top: 4px solid var(--h2); }
  .now-card.cool { border-top-color: var(--f1); }
  .now-card:hover { border-color: var(--ink2); }
  .now-v { font: 800 1.9rem/1.05 var(--font-display); }
  .now-t { font-size: 0.8125rem; color: var(--ink2); }
  .lib-tools { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 0 0 16px; }
  .lib-tools input { flex: 1 1 260px; max-width: 26rem; min-height: 44px; padding: 0 16px; border-radius: 999px; border: 1.5px solid var(--ink); background: var(--surface); color: var(--ink); font: 500 1rem var(--font-body); }
  .lib-map { background: var(--surface); border-radius: 14px; overflow: hidden; margin: 0 0 24px; position: relative; }
  .lib-map canvas { display: block; width: 100%; }
  .lib-zoom { position: absolute; top: 10px; right: 10px; display: grid; gap: 6px; }
  .lib-zoom .chip { width: 40px; min-height: 40px; padding: 0; font-size: 1.15rem; box-shadow: 0 1px 4px rgba(0,0,0,0.15); }
  .lib-zoom .chip:disabled { opacity: 1; background: var(--surface); color: color-mix(in srgb, var(--ink) 30%, var(--surface)); cursor: default; }
  .lib-tip a { display: block; color: inherit; font-weight: 700; font-size: 0.95rem; padding: 6px 4px; text-decoration: none; } .lib-tip { z-index: 4; }
  .lib-tip { position: absolute; pointer-events: none; padding: 4px 8px; border-radius: 6px; background: var(--ink); color: var(--bg); font: 500 0.8125rem var(--font-body); transform: translate(-50%, -130%); white-space: nowrap; }
  .hero-eyebrow { margin: 0 0 14px; font: 600 0.8rem var(--font-body, system-ui); letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); }
  .hero-h.hero-h2 { font-size: clamp(2.2rem, 4.6vw, 3.7rem); line-height: 1.04; letter-spacing: -0.03em; max-width: 15ch; }
  .live-goals { display: flex; flex-wrap: wrap; gap: 6px; }
  .live-goals .chip[aria-pressed="true"] { background: var(--accent); color: var(--accent-ink, #fff); border-color: var(--accent); }
  .rank { margin: 56px 0 8px; }
  .rank-head { display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: end; justify-content: space-between; margin-bottom: 18px; }
  .rank-sub { margin: 6px 0 0; color: var(--ink2); max-width: 62ch; }
  .rank-find input { min-height: 44px; padding: 8px 16px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font: inherit; width: 220px; }
  .rank-cols { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px 40px; }
  .rank-cols h3 { margin: 0 0 6px; font-size: 0.8rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink2); }
  .rank-list { list-style: none; margin: 0; padding: 0; }
  .rank-list a { display: grid; grid-template-columns: 2.2em minmax(0, 1fr) 90px 2.2em; gap: 10px; align-items: center; padding: 9px 2px; border-bottom: 1px solid var(--line); color: var(--ink); text-decoration: none; }
  .rank-list a:hover { background: var(--surface); }
  .rk-n { font: 500 0.8rem var(--font-mono); color: var(--ink2); text-align: right; }
  .rk-c { display: grid; min-width: 0; } .rk-c b { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .rk-c span { font-size: 0.8rem; color: var(--ink2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .rk-bar { height: 6px; border-radius: 3px; background: var(--line); overflow: hidden; } .rk-bar i { display: block; height: 100%; background: var(--accent); border-radius: 3px; }
  .rk-v { font-weight: 700; text-align: right; font-variant-numeric: tabular-nums; }
  .rank-all { margin-top: 14px; } .rank-all summary { cursor: pointer; font-weight: 600; color: var(--accent); padding: 8px 0; }
  .rank-all .rank-list { columns: 2 320px; column-gap: 40px; } .rank-all .rank-list li { break-inside: avoid; }
  .rk-none { padding: 10px 0; color: var(--ink2); }
  .rank-note a { color: var(--accent); }
  .rank-note { margin: 14px 0 0; font-size: 0.82rem; color: var(--ink2); max-width: 80ch; line-height: 1.5; }
  .feed { margin: 56px 0 48px; }
  .feed-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; margin-top: 16px; }
  .feed-card { display: grid; gap: 6px; align-content: start; padding: 14px 16px; border-radius: 12px; background: var(--surface); border-top: 3px solid var(--pc); color: var(--ink); text-decoration: none; }
  .feed-card:hover { box-shadow: 0 2px 12px rgba(0,0,0,0.08); }
  .feed-top { display: flex; justify-content: space-between; gap: 8px; font-size: 0.78rem; }
  .feed-st { font-weight: 600; color: var(--pc); } .feed-city { color: var(--ink2); }
  .feed-card b { font-size: 1.02rem; line-height: 1.3; } .feed-sum { font-size: 0.86rem; color: var(--ink2); line-height: 1.45; }
  .who-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px 32px; margin-top: 8px; }
  .who h3 { margin: 0 0 6px; font-size: 1.05rem; } .who p { margin: 0; color: var(--ink2); line-height: 1.5; }
  /* ---- Site-wide revamp: full-width bands, dark footer, page headers */
  html { overflow-x: clip; }
  .bleed { margin-inline: calc(50% - 50vw); padding-inline: max(16px, calc(50vw - 50% + 0px)); }
  .band-deep { background: var(--deep, #123B38); color: var(--deep-ink, #EAF2EE); }
  .band-deep a { color: #fff; }
  .band-white { background: var(--surface); }
  .site-foot2 { background: var(--deep, #123B38); color: #cfe0da; margin: 64px calc(50% - 50vw) -56px; padding: 48px max(16px, calc(50vw - 50%)) 40px; }
  .foot-grid { display: grid; grid-template-columns: 2fr repeat(3, 1fr); gap: 28px 40px; }
  .foot-brand p { margin: 10px 0 0; max-width: 32ch; color: #b9cfc8; line-height: 1.5; }
  .site-foot2 .foot-wm { color: #fff; font-size: 1.4rem; }
  .site-foot2 nav { display: grid; gap: 6px; align-content: start; }
  .site-foot2 nav h2 { margin: 0 0 6px; font: 600 0.75rem var(--font-body); letter-spacing: 0.1em; text-transform: uppercase; color: #8fb3a8; }
  .site-foot2 nav a { color: #eaf2ee; text-decoration: none; } .site-foot2 nav a:hover { text-decoration: underline; }
  .foot-small { margin-top: 36px; padding-top: 18px; border-top: 1px solid rgba(255,255,255,0.12); display: grid; gap: 4px; font-size: 0.8rem; color: #8fb3a8; }
  .foot-small p { margin: 0; }
  @media (max-width: 720px) { .foot-grid { grid-template-columns: 1fr 1fr; } .foot-brand { grid-column: 1 / -1; } }
  .page-head { padding: 28px 0 8px; display: grid; gap: 10px; }
  .page-kicker { margin: 0; font: 600 0.8rem var(--font-body); letter-spacing: 0.1em; text-transform: uppercase; color: var(--accent); }
  .page-head h1 { font-size: clamp(2.4rem, 6vw, 4.2rem); line-height: 1; letter-spacing: -0.035em; max-width: 18ch; }
  .page-lead { margin: 0; font-size: 1.15rem; color: var(--ink2); max-width: 60ch; line-height: 1.5; }
  .bigstats { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 18px 28px; padding: 36px 0; }
  .bigstat b { display: block; font: 800 clamp(2.2rem, 5vw, 3.4rem)/1 var(--font-display); letter-spacing: -0.03em; }
  .bigstat span { display: block; margin-top: 6px; font-size: 0.92rem; opacity: 0.85; }
  .sect { padding-block: 64px; }
  .mp-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 330px), 1fr)); gap: 18px; }
  .dsp { display: flex; flex-direction: column; background: var(--surface); border-radius: 18px; overflow: hidden; border: 1px solid var(--line); box-shadow: 0 1px 2px rgba(18,59,56,0.05), 0 10px 28px -16px rgba(18,59,56,0.28); }
  .dsp.dsp-new { animation: dsp-in .7s ease; } @keyframes dsp-in { from { box-shadow: 0 0 0 4px #8fd3bf; } }
  .dsp-hero { position: relative; display: block; aspect-ratio: 2 / 1; background: #DCD6C8; overflow: hidden; color: #fff; text-decoration: none; }
  .dsp-hero img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transition: transform .8s ease; }
  .dsp-hero:hover img { transform: scale(1.035); }
  .dsp-hero::after { content: ""; position: absolute; inset: 0; background: linear-gradient(to top, rgba(10,32,30,0.78) 0%, rgba(10,32,30,0.18) 34%, rgba(10,32,30,0) 50%); }
  .dsp-id { position: absolute; left: 16px; right: 16px; bottom: 12px; z-index: 1; display: grid; gap: 2px; }
  .dsp-name { font: 700 1.65rem/1.05 var(--font-display); letter-spacing: -0.02em; text-shadow: 0 1px 10px rgba(0,0,0,0.35); }
  .dsp-where { display: flex; align-items: center; gap: 6px; font-size: 0.8rem; opacity: 0.92; }
  .dsp-wx { position: absolute; top: 10px; right: 10px; z-index: 1; display: none; align-items: center; gap: 6px; padding: 5px 11px 5px 8px; border-radius: 999px; background: rgba(250,248,242,0.9); color: #123B38; font-size: 0.78rem; line-height: 1; -webkit-backdrop-filter: blur(6px); backdrop-filter: blur(6px); }
  .dsp-wx.on { display: inline-flex; } .dsp-wx b { font: 800 0.98rem/1 var(--font-display); font-variant-numeric: tabular-nums; } .dsp-wx small { color: #4E5F5C; font-size: 0.72rem; }
  .dsp-body { display: grid; gap: 12px; padding: 14px 16px 14px; }
  .dsp-k { margin: 0 0 4px; font: 600 0.66rem/1.2 var(--font-body); letter-spacing: 0.09em; text-transform: uppercase; color: var(--ink2); }
  .dsp-head { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; margin: 0; font: 600 1.02rem/1.36 var(--font-body); color: var(--ink); text-decoration: none; }
  a.dsp-head:hover { text-decoration: underline; text-underline-offset: 3px; }
  .dsp-quiet .dsp-head { font-weight: 500; color: var(--ink2); font-size: 0.92rem; }
  .dsp-find { display: block; padding: 10px 12px; border-radius: 12px; background: #EEF2EC; color: var(--ink); text-decoration: none; }
  .dsp-find:hover { background: #E4ECE5; }
  .dsp-what { margin: 0; font-size: 0.9rem; line-height: 1.42; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
  .dsp-linked .dsp-body { gap: 0; }
  .dsp-linked .dsp-story { padding: 0 0 14px 12px; border-left: 2px solid #C8693A; }
  .dsp-linked .dsp-find { border-left: 2px solid #C8693A; border-radius: 0 12px 12px 0; }
  .dsp-linked .dsp-alert { margin-bottom: 12px; }
  .dsp-alert { justify-self: start; font: 600 0.76rem var(--font-body); padding: 4px 10px; border-radius: 999px; background: #F3E3C4; color: #6B4510; }
  .dsp-alert[hidden] { display: none; } .dsp-alert.al-rain, .dsp-alert.al-storm { background: #D7E7F3; color: #17457E; } .dsp-alert.al-heat { background: #F7D9CB; color: #8A2E0E; }
  .dsp-acts { display: flex; align-items: center; gap: 8px; margin-top: auto; padding: 10px 10px 10px 16px; border-top: 1px solid var(--line); }
  .dsp-open { margin-right: auto; flex: none; white-space: nowrap; font: 600 0.88rem var(--font-body); color: #0E5A52; text-decoration: none; }
  .dsp-open:hover { text-decoration: underline; text-underline-offset: 3px; }
  .dsp-tie { min-width: 0; flex: 0 1 auto; } .dsp-tie select { -webkit-appearance: none; appearance: none; min-height: 34px; width: 100%; max-width: 190px; padding: 0 28px 0 12px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface2) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23123B38' stroke-width='1.6'/%3E%3C/svg%3E") no-repeat right 11px center; font: 600 0.8rem var(--font-body); color: var(--ink); text-overflow: ellipsis; cursor: pointer; }
  .dsp-tie.on select { background-color: #123B38; border-color: #123B38; color: #fff; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23fff' stroke-width='1.6'/%3E%3C/svg%3E"); }
  .dsp-x { display: grid; place-items: center; width: 34px; height: 34px; flex: none; border: 0; border-radius: 50%; background: transparent; color: var(--ink2); cursor: pointer; } .dsp-x:hover { background: var(--surface2); color: var(--ink); }
  @media (prefers-reduced-motion: reduce) { .dsp-hero img { transition: none; } .dsp.dsp-new { animation: none; } }
  .sect-top { display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: end; justify-content: space-between; margin-bottom: 22px; }
  .sect-top h2 { font-size: clamp(1.9rem, 4.6vw, 2.9rem); letter-spacing: -0.03em; line-height: 1.05; max-width: 20ch; }
  .sect-top p { margin: 8px 0 0; color: var(--ink2); max-width: 56ch; }
  .band-deep .sect-top p { color: #b9cfc8; }
  .more { font-weight: 600; color: var(--accent); text-decoration: none; white-space: nowrap; } .more:hover { text-decoration: underline; }
  .band-deep .more { color: #fff; }
  .filters { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin: 0 0 16px; }
  .filters .chip[aria-pressed="true"] { background: var(--accent); color: var(--accent-ink, #fff); border-color: var(--accent); }
  .filters input[type=search] { min-height: 40px; padding: 6px 16px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font: inherit; min-width: 200px; }
  .rk-count { font-size: 0.85rem; color: var(--ink2); margin-left: 8px; }
  .rk-table { list-style: none; margin: 8px 0 0; padding: 0; border-top: 2px solid var(--ink); }
  .rk-table a { display: grid; grid-template-columns: 3rem minmax(0, 2.2fr) minmax(0, 1fr) minmax(0, 1.2fr) minmax(80px, 1fr) 3rem; gap: 14px; align-items: center; padding: 14px 4px; border-bottom: 1px solid var(--line); color: var(--ink); text-decoration: none; }
  .rk-table a:hover { background: var(--surface); }
  .rt-n { font: 700 1.1rem var(--font-display); color: var(--ink2); text-align: right; font-variant-numeric: tabular-nums; }
  .rt-c { display: grid; min-width: 0; } .rt-c b { font: 700 1.15rem var(--font-display); letter-spacing: -0.01em; } .rt-c span { font-size: 0.82rem; color: var(--ink2); }
  .rt-p { font-size: 0.85rem; color: var(--ink2); }
  .rk-pj { display: inline-block; font-size: 0.75rem; font-weight: 600; padding: 2px 8px; border-radius: 99px; background: var(--accent); color: var(--accent-ink, #fff); }
  .rk-pj0n { font-size: 0.8rem; color: var(--ink2); opacity: 0.7; }
  .rk-pj0 { background: transparent; color: var(--ink2); border: 1px solid var(--line); font-weight: 500; }
  .rt-bar { height: 8px; border-radius: 4px; background: var(--surface2); overflow: hidden; } .rt-bar i { display: block; height: 100%; background: var(--accent); border-radius: 4px; }
  .rt-v { font: 800 1.35rem var(--font-display); text-align: right; font-variant-numeric: tabular-nums; }
  @media (max-width: 760px) { .rk-table a { grid-template-columns: 2.2rem minmax(0, 1fr) 64px 2.4rem; } .rt-p, .rt-j { display: none; } }
  .rk-head { display: grid; grid-template-columns: 1rem minmax(0, 2.2fr) minmax(0, 1.6fr) minmax(0, 1fr); gap: 14px; padding: 18px 4px 8px; font: 600 0.72rem var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink2); }
  .rk-head.cmp, .rk-table.cmp a { grid-template-columns: 3rem minmax(0, 2.2fr) minmax(0, 1fr) minmax(0, 1fr) minmax(80px, 1fr) 4.6rem; }
  .rt-v small { font-size: 0.6em; font-weight: 700; margin-left: 1px; }
  .rk-table:not(.cmp) a { grid-template-columns: 1rem minmax(0, 2.2fr) minmax(0, 1.6fr) minmax(0, 1fr); }
  .rk-cmp-note { margin: 4px 0 0; padding: 12px 16px; border-radius: 12px; background: var(--surface); color: var(--ink2); font-size: 0.9rem; line-height: 1.5; max-width: 60rem; }
  .c-heat { --c: #D9822B; } .c-nature { --c: #4F8A4B; } .c-food { --c: #C9A227; } .c-water { --c: #3A7CA5; } .c-travel { --c: #8A6FB0; } .c-pj { --c: #9AA0A6; }
  .rt-bar.stack { display: flex; gap: 1px; } .rt-bar.stack i { background: var(--c); border-radius: 0; flex: none; } .rt-bar.stack i:first-child { border-radius: 4px 0 0 4px; }
  .rt-cell { display: block; font-size: 0.75rem; color: var(--ink2); margin-top: 2px; }
  .rk-cmp-note p { margin: 0; } .rk-how { margin-top: 8px; } .rk-how summary { cursor: pointer; font-weight: 700; color: var(--accent); } .rk-how dl { display: grid; grid-template-columns: 7.5rem 1fr; gap: 6px 14px; margin: 10px 0 6px; } .rk-how dt { font-weight: 700; color: var(--ink); } .rk-how dd { margin: 0; } .rk-how a { color: var(--accent); font-weight: 600; }
  @media (max-width: 560px) { .rk-how dl { grid-template-columns: 1fr; gap: 2px; } .rk-how dd { margin-bottom: 8px; } }
  .rk-pri { margin: 14px 0 0; padding: 18px 20px; border: 1px solid var(--line); border-radius: 14px; max-width: 60rem; }
  .rk-pri-top { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; flex-wrap: wrap; } .rk-pri h2 { font: 800 1.15rem var(--font-display); margin: 0; } .rk-pri-top .linkbtn { color: var(--accent); font-weight: 600; font-size: 0.88rem; }
  .rk-pri-lead, .rk-pri-fixed { margin: 6px 0 0; color: var(--ink2); font-size: 0.9rem; line-height: 1.5; } .rk-pri-fixed { margin-top: 14px; font-size: 0.85rem; } .rk-pri-fixed a { color: var(--accent); }
  .rk-pri-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px 22px; margin-top: 14px; }
  .rk-pri-k { display: grid; gap: 4px; } .rk-pri-n { font-weight: 700; display: flex; align-items: center; gap: 8px; } .rk-pri-n i, .sd-parts li > span:first-child i { width: 10px; height: 10px; border-radius: 3px; background: var(--c); display: inline-block; flex: none; }
  .rk-pri-k input { width: 100%; accent-color: var(--accent); } .rk-pri-k output { font-size: 0.82rem; color: var(--ink2); }
  @media (max-width: 640px) { .rk-pri-grid { grid-template-columns: 1fr; } }
  .rk-side { margin: 22px 0 6px; } .rk-side-top { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; } .rk-side h2 { font: 800 1.15rem var(--font-display); margin: 0; } .rk-side-add input { min-height: 40px; padding: 6px 16px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font: inherit; min-width: min(320px, 80vw); }
  .rk-side-empty { margin: 8px 0 0; color: var(--ink2); font-size: 0.9rem; }
  .rk-side-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; margin-top: 12px; }
  .sd-card { position: relative; border: 1px solid var(--line); border-radius: 14px; padding: 16px 16px 12px; background: var(--bg); }
  .sd-card h3 { margin: 0 28px 2px 0; font: 800 1.1rem var(--font-display); } .sd-card h3 a { color: var(--ink); text-decoration: none; } .sd-card h3 a:hover { text-decoration: underline; }
  .sd-x { position: absolute; top: 8px; right: 10px; border: 0; background: none; font-size: 1.4rem; line-height: 1; color: var(--ink2); cursor: pointer; }
  .sd-sub, .sd-grid { margin: 0; font-size: 0.8rem; color: var(--ink2); } .sd-find { margin: 8px 0 0; font-size: 0.88rem; }
  .sd-ix { display: flex; align-items: baseline; gap: 10px; margin: 12px 0 6px; padding-top: 10px; border-top: 1px solid var(--line); } .sd-ixv { font: 800 1.8rem var(--font-display); font-variant-numeric: tabular-nums; } .sd-ixl { font-size: 0.8rem; font-weight: 700; } .sd-ixl i { display: block; font-style: normal; font-weight: 500; color: var(--ink2); }
  .sd-parts { list-style: none; margin: 0 0 10px; padding: 0; display: grid; gap: 5px; } .sd-parts li { display: grid; grid-template-columns: 8.2rem 1fr 2rem; gap: 8px; align-items: center; font-size: 0.82rem; } .sd-parts span:first-child { display: flex; align-items: center; gap: 6px; } .sd-parts b { text-align: right; font-variant-numeric: tabular-nums; }
  .sd-pb { display: block; height: 6px; border-radius: 3px; background: var(--surface2); overflow: hidden; } .sd-pb i { display: block; height: 100%; background: var(--c); }
  .sd-m { margin: 0 0 10px; padding-top: 8px; border-top: 1px solid var(--line); display: grid; gap: 4px; } .sd-m div { display: flex; justify-content: space-between; gap: 10px; font-size: 0.82rem; } .sd-m dt { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .sd-m dt { color: var(--ink2); } .sd-m dd { margin: 0; font-weight: 800; font-variant-numeric: tabular-nums; } .sd-m small { font-weight: 600; color: var(--ink2); margin-left: 1px; }
  .sd-warn { margin: 12px 0 0; padding: 10px 14px; border-radius: 10px; background: #F3E3C455; font-size: 0.85rem; } .sd-warn a { color: var(--accent); font-weight: 600; }
  .pf-time { display: inline-block; margin: 2px 0 10px; color: #fff; font-weight: 700; text-decoration: underline; text-underline-offset: 3px; }
  .pf-shared { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; } @media (max-width: 900px) { .pf-shared { grid-template-columns: 1fr; } }
  .sh-card { border: 1px solid var(--line); border-radius: 14px; padding: 16px; background: var(--surface); align-self: start; } .sh-card h3 { font: 800 1.08rem/1.25 var(--font-display); margin: 4px 0 10px; }
  .sh-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 9px; } .sh-list li { display: grid; gap: 2px; font-size: 0.9rem; } .sh-list a { font-weight: 700; color: var(--ink); } .sh-list span { color: var(--ink2); font-size: 0.85rem; line-height: 1.4; }
  .sh-gov { list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; } .sh-gov li { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr) 3.6rem; gap: 8px; align-items: center; font-size: 0.86rem; }
  .sh-n i { font-style: normal; color: var(--ink2); font-size: 0.78rem; } .sh-b { height: 6px; border-radius: 3px; background: var(--surface2); overflow: hidden; } .sh-b i { display: block; height: 100%; background: var(--accent); } .sh-p { text-align: right; font-weight: 700; font-variant-numeric: tabular-nums; }
  .sh-note { margin: 10px 0 0; font-size: 0.86rem; line-height: 1.45; } .sh-src { margin: 10px 0 0; font-size: 0.78rem; color: var(--ink2); } .sh-src .linkbtn, .sh-more { color: var(--accent); font-weight: 600; } .sh-more { display: inline-block; margin-top: 10px; font-size: 0.88rem; }
  .pjc-idea { display: flex; flex-wrap: wrap; gap: 4px 10px; align-items: center; font-size: 0.8rem; color: var(--ink2); margin-top: 6px; } .pjc-stage { font-weight: 700; padding: 2px 8px; border-radius: 999px; background: var(--surface2); color: var(--ink); } .pjc-stage.s-spreading { background: #F3E3C4; } .pjc-stage.s-program { background: #DCEBE5; }
.sh-step { display: inline-grid; place-items: center; width: 1.35rem; height: 1.35rem; border-radius: 50%; background: var(--accent); color: #fff; font-size: 0.72rem; margin-right: 7px; letter-spacing: 0; }
  .sh-pl { font-weight: 700; } .sh-ctx { font-style: normal; font-size: 0.75rem; padding: 1px 6px; border-radius: 999px; background: var(--surface2); color: var(--ink2); white-space: nowrap; } .sh-list span a { color: var(--accent); font-weight: 600; }
  .sh-g { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr) 3.6rem; gap: 8px; align-items: center; width: 100%; border: 0; background: none; padding: 4px 6px; margin: 0 -6px; border-radius: 8px; font: inherit; color: inherit; text-align: left; cursor: pointer; } .sh-g:hover, .sh-g[aria-pressed="true"] { background: var(--surface2); }
  .sh-gov li { display: block; } .sh-hint { margin: 6px 0 0; font-size: 0.78rem; color: var(--ink2); }
  .sh-opps { display: grid; gap: 12px; } .sh-opp { padding: 10px 12px; border-radius: 10px; background: var(--bg); border-left: 3px solid var(--warm, #C0603A); } .sh-opp b { display: block; font-size: 0.95rem; } .sh-opp p { margin: 4px 0 6px; font-size: 0.86rem; line-height: 1.45; color: var(--ink2); }
  .sh-acts { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 0.84rem; } .sh-acts a, .sh-acts .linkbtn { color: var(--accent); font-weight: 600; } .sh-hl { box-shadow: 0 0 0 2px var(--accent); }
  .mp-start { margin: 4px 0 22px; font: 800 clamp(1.35rem, 2.6vw, 1.75rem)/1.2 var(--font-display); letter-spacing: -0.01em; color: #fff; }
  .pjc-also a { color: var(--accent); font-weight: 600; }
  .tm { --tm-a: #1F4E6B; --tm-b: #5B93B8; }
  .tm[data-stop="1"] { --tm-a: #5E4A2C; --tm-b: #A98953; } .tm[data-stop="2"] { --tm-a: #3B3D42; --tm-b: #7D7F84; } .tm[data-stop="3"] { --tm-a: #22323B; --tm-b: #4E6A76; } .tm[data-stop="4"] { --tm-a: #164A41; --tm-b: #3E9A86; } .tm.season { --tm-a: #3A2F4F; --tm-b: #8A6FB0; }
  .tm-hero { background: linear-gradient(160deg, var(--tm-a), var(--tm-b)); color: #fff; transition: background 0.6s; padding: 26px 0 30px; }
  .tm-hero-top { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
  .tm-kick { margin: 0; font: 600 0.8rem var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; opacity: 0.9; } .tm-kick a { color: #fff; }
  .tm-mode { display: inline-flex; background: rgba(255,255,255,0.14); border-radius: 999px; padding: 3px; }
  .tm-mode button { border: 0; background: none; color: #fff; font: 600 0.9rem var(--font-body); padding: 7px 14px; border-radius: 999px; cursor: pointer; } .tm-mode button[aria-selected="true"] { background: #fff; color: var(--tm-a); }
  .tm-era { margin: 22px 0 0; font: 600 1rem var(--font-body); opacity: 0.9; }
  .tm-big { margin: 4px 0 0; font: 800 clamp(2rem, 5.4vw, 3.6rem)/1.05 var(--font-display); letter-spacing: -0.01em; max-width: 20ch; }
  .tm-sub { margin: 12px 0 0; max-width: 44rem; font-size: 1.05rem; line-height: 1.5; opacity: 0.95; }
  .tm-time, .tm-season { padding-top: 18px; }
  .tm-line { display: grid; grid-template-columns: 11rem 1fr; gap: 16px; align-items: center; margin: 4px 0 14px; }
  .tm-q { margin: 0; font: 800 1.1rem var(--font-display); color: var(--ink); }
  .tm-track input { width: 100%; accent-color: var(--tm-a); margin: 0; }
  .tm-stops { display: flex; justify-content: space-between; margin: 4px 0 0; }
  .tm-stop { border: 0; background: none; padding: 4px 2px; font: 600 0.85rem var(--font-body); color: var(--ink2); cursor: pointer; min-width: 3rem; } .tm-stop:first-child { text-align: left; } .tm-stop:last-child { text-align: right; }
  .tm-stop[aria-current="true"] { color: var(--ink); } .tm-stop[aria-current="true"] b { border-bottom: 2px solid var(--tm-a); }
  @media (max-width: 640px) { .tm-line { grid-template-columns: 1fr; gap: 6px; } }
  .tm-mapcard { border-radius: 16px; overflow: hidden; border: 1px solid var(--line); background: #EFEBDF; }
  .tm-mapcard canvas { display: block; width: 100%; }
  .tm-legend { display: flex; flex-wrap: wrap; gap: 6px 16px; padding: 10px 14px 0; font-size: 0.82rem; color: #2B3236; }
  .tm-legend span { display: inline-flex; align-items: center; gap: 6px; } .tm-legend i { width: 12px; height: 12px; border-radius: 3px; display: inline-block; } .tm-legend i.tm-dash { width: 18px; height: 0; border-top: 3px dotted #184A78; border-radius: 0; }
  .tm-lake { display: flex; align-items: center; gap: 8px; padding: 8px 14px 0; font-size: 0.85rem; font-weight: 600; color: #2B3236; cursor: pointer; } .tm-lake input { accent-color: #2F6FA8; width: 16px; height: 16px; }
  .tm-cap { margin: 0; padding: 6px 14px 12px; font-size: 0.82rem; color: #4A5257; }
  .tm-cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 18px 0 8px; }
  @media (max-width: 900px) { .tm-cards { grid-template-columns: repeat(2, minmax(0, 1fr)); } } @media (max-width: 560px) { .tm-cards { grid-template-columns: 1fr; } }
  .tm-card { border: 1px solid var(--line); border-radius: 16px; background: var(--surface); overflow: hidden; align-self: start; }
  .tm-ch { display: grid; gap: 4px; width: 100%; text-align: left; border: 0; background: none; padding: 16px 16px 14px; color: var(--ink); font: inherit; cursor: pointer; position: relative; } .tm-ch-s { cursor: default; }
  .tm-ck { font: 600 0.75rem var(--font-body); letter-spacing: 0.07em; text-transform: uppercase; color: var(--ink2); display: flex; align-items: center; gap: 7px; } .tm-ck i { font-style: normal; font-size: 0.95rem; color: var(--tm-a); width: 1.1em; text-align: center; }
  .tm-cv { font: 800 1.45rem/1.15 var(--font-display); margin-top: 4px; } .tm-cl { font-size: 0.9rem; color: var(--ink2); line-height: 1.4; }
  .tm-cm { position: absolute; top: 14px; right: 16px; font-size: 0.8rem; font-weight: 700; color: var(--accent); }
  .tm-more { padding: 0 16px 14px; font-size: 0.92rem; line-height: 1.55; border-top: 1px solid var(--line); } .tm-more p { margin: 10px 0 0; } .tm-more a:not(.btn) { color: var(--accent); font-weight: 600; } .tm-note { padding: 10px 12px; border-radius: 10px; background: var(--bg); font-size: 0.86rem; }
  @media (min-width: 1000px) { .tm-split { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); gap: 18px; align-items: start; } .tm-split .tm-mapcard { position: sticky; top: 12px; } .tm-split .tm-cards { grid-template-columns: repeat(2, minmax(0, 1fr)); margin-top: 0; } }
  .tm-season-lead { margin: 4px 0 0; font-size: 1.05rem; max-width: 44rem; }
  .tm-src { padding: 10px 0 40px; } .tm-src summary { cursor: pointer; font-weight: 700; color: var(--accent); } .tm-src p, .tm-src li { font-size: 0.9rem; line-height: 1.55; max-width: 50rem; color: var(--ink2); } .tm-src a { color: var(--accent); } .tm-refs { padding-left: 18px; } .tm-fb .linkbtn { color: var(--accent); font-weight: 600; }
  .rk-head i { font-style: normal; text-transform: none; letter-spacing: 0; font-weight: 500; display: block; }
  .rk-head + .rk-table { margin-top: 0; }
  .rt-p b { color: var(--ink); font-weight: 600; }
  @media (max-width: 760px) { .rk-head.cmp, .rk-table.cmp a { grid-template-columns: 2.2rem minmax(0, 1fr) 56px 3.6rem; } .rk-head.cmp span:nth-child(3), .rk-head.cmp span:nth-child(4), .rk-table.cmp .rt-p, .rk-table.cmp .rt-j { display: none; } .rk-head:not(.cmp), .rk-table:not(.cmp) a { grid-template-columns: 0 minmax(0, 1fr); } .rk-head:not(.cmp) span:nth-child(n+3), .rk-table:not(.cmp) .rt-j { display: none; } .rk-table:not(.cmp) .rt-p { display: block; grid-column: 2; } }
  .pfp-f { margin: -4px 0 8px; font-weight: 600; color: var(--warm, #C0603A); }
  .pfr-note { flex-basis: 100%; margin: 6px 0 0; color: var(--ink2); font-size: 0.85rem; line-height: 1.5; max-width: 44ch; }
  /* ---- Feedback form */
  .fb-btn { display: inline-flex; align-items: center; gap: 8px; margin-top: 14px; padding: 9px 16px; border-radius: 999px; border: 1.5px solid #8fd3bf; background: transparent; color: #fff; font: 600 0.92rem var(--font-body); cursor: pointer; }
  .fb-btn:hover { background: #8fd3bf; color: #0b2624; }
  .fb-link { font: inherit; color: inherit; background: none; border: 0; padding: 0; margin-left: 10px; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; opacity: .85; }
  .fb-link:hover { opacity: 1; }
  .fb-mini { font: 600 0.82rem var(--font-body); color: var(--ink2); background: none; border: 0; padding: 4px 0; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
  .fb-mini:hover { color: var(--accent); }
  .here-card-top { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; flex-wrap: wrap; }
  .fb-dlg { width: min(560px, calc(100vw - 24px)); max-height: calc(100dvh - 24px); padding: 0; border: 0; border-radius: 18px; background: var(--card, #fff); color: var(--ink); box-shadow: 0 20px 60px rgba(0,0,0,.25); }
  .fb-dlg::backdrop { background: rgba(10, 30, 28, .45); }
  .fb-form, .fb-done { display: flex; flex-direction: column; max-height: calc(100dvh - 24px); }
  .fb-form[hidden], .fb-done[hidden] { display: none; }
  .fb-top { display: flex; justify-content: space-between; align-items: center; padding: 18px 22px 6px; }
  .fb-top h2, .fb-done h2 { font-size: 1.35rem; margin: 0; }
  .fb-x { font-size: 1.6rem; line-height: 1; background: none; border: 0; color: var(--ink2); cursor: pointer; padding: 4px 8px; }
  .fb-body { padding: 6px 22px 8px; overflow: auto; }
  .fb-kinds { border: 0; padding: 0; margin: 0 0 12px; display: grid; gap: 6px; }
  .fb-kinds legend { font-weight: 600; margin-bottom: 8px; }
  .fb-k { display: flex; gap: 10px; align-items: center; padding: 10px 12px; border: 1px solid var(--line); border-radius: 12px; cursor: pointer; }
  .fb-k:has(input:checked) { border-color: var(--accent); box-shadow: inset 0 0 0 1px var(--accent); }
  .fb-l { display: block; font-weight: 600; margin: 12px 0 6px; } .fb-l span { font-weight: 400; color: var(--ink2); }
  .fb-body textarea, .fb-body input[type=email] { width: 100%; font: inherit; padding: 10px 12px; border: 1px solid var(--line); border-radius: 10px; background: var(--bg, #fff); color: inherit; }
  .fb-local { margin: 0 0 6px; padding: 10px 12px; border-radius: 10px; background: var(--surface); font-size: .9rem; }
  .fb-ctx { margin-top: 12px; padding: 10px 12px; border-radius: 10px; background: var(--surface); font-size: .85rem; }
  .fb-ctx-h { margin: 0 0 6px; font-weight: 600; }
  .fb-ctx dl { display: grid; grid-template-columns: auto 1fr; gap: 3px 12px; margin: 0; } .fb-ctx dt { color: var(--ink2); } .fb-ctx dd { margin: 0; word-break: break-word; }
  .fb-shot, .fb-priv { font-size: .85rem; color: var(--ink2); margin: 6px 0 0; }
  .fb-err { color: #b3261e; font-weight: 600; margin: 10px 0 0; }
  .fb-foot { display: flex; justify-content: flex-end; gap: 10px; padding: 12px 22px 18px; border-top: 1px solid var(--line); }
  .fb-done { padding: 22px 0 0; } .fb-done h2 { padding: 0 22px; } .fb-next { padding: 8px 22px 6px; margin: 0; }
  .inbox .ib-filters { display: flex; gap: 8px; margin: 8px 0 16px; }
  .ib-list { list-style: none; padding: 0; margin: 0 0 40px; display: grid; gap: 12px; }
  .ib-item { border: 1px solid var(--line); border-radius: 14px; padding: 16px 18px; background: var(--card, #fff); }
  .ib-item.st-new { border-left: 4px solid var(--warm, #C0603A); }
  .ib-top { display: flex; justify-content: space-between; gap: 10px; font-size: .85rem; color: var(--ink2); } .ib-kind { font-weight: 700; color: var(--ink); }
  .ib-text { margin: 8px 0; white-space: pre-wrap; }
  .ib-ctx { display: grid; grid-template-columns: auto 1fr; gap: 2px 12px; font-size: .85rem; margin: 0 0 10px; } .ib-ctx dt { color: var(--ink2); } .ib-ctx dd { margin: 0; word-break: break-word; }
  .ib-act { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; font-size: .9rem; } .ib-noreply { color: var(--ink2); }
  .ib-reply { margin-top: 12px; display: grid; gap: 6px; } .ib-reply label { font-weight: 600; font-size: .9rem; } .ib-reply textarea { font: inherit; padding: 8px 10px; border: 1px solid var(--line); border-radius: 10px; width: 100%; } .ib-reply .btn { justify-self: start; }
  .ib-img img { max-width: 100%; margin-top: 10px; border-radius: 8px; border: 1px solid var(--line); }
  .here-addnote { margin: 0 0 10px; padding: 12px 16px; border-radius: 12px; background: var(--accent); color: var(--accent-ink, #fff); font-size: 0.95rem; scroll-margin-top: 12px; }
  .how-lims h3 { font-size: 1.05rem; margin: 18px 0 6px; } .how-lims p { max-width: 70ch; }
  .pjc-hl { outline: 3px solid var(--accent); outline-offset: 3px; }
  .pfp-sep { border: 0; border-top: 1px solid var(--line); margin: 12px 0; } .here-why .hw-f { font: inherit; font-weight: 600; }
  .pfp-map { margin: 10px 0 0; font-size: 0.92rem; } .pfp-map a { font-weight: 600; color: var(--accent); }
  .here-why { display: grid; gap: 6px; padding: 0 0 14px; margin: 0 0 12px; border-bottom: 1px solid var(--line); }
  .here-why b { font: 700 1.1rem var(--font-display); } .here-why p { margin: 0; line-height: 1.5; } .here-why .hw-n { color: var(--ink2); font-size: 0.88rem; }
  .rk-table li.vis a { background: linear-gradient(90deg, #F3E3C433, transparent 40%); }
  .rt-c .lib-vis { justify-self: start; margin-top: 4px; }
  .rt-v small { font: 500 0.72rem var(--font-body); color: var(--ink2); }
  .page-lead a { color: var(--accent); text-underline-offset: 3px; }
  .rk-method { margin-top: 56px; padding: 32px; border-radius: 18px; background: var(--surface); }
  .rk-method h2 { font-size: 1.6rem; margin-bottom: 16px; }
  .rk-m-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px 32px; }
  .rk-m-grid h3 { font-size: 1rem; margin-bottom: 6px; } .rk-m-grid p { margin: 0; color: var(--ink2); line-height: 1.55; font-size: 0.95rem; }
  .pj-layout { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 18px; align-items: start; }
  .pj-map { height: 620px; border-radius: 18px; overflow: hidden; background: var(--surface2); position: sticky; top: 12px; }
  .pj-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; max-height: 620px; overflow-y: auto; }
  .pjc { background: var(--surface); border-radius: 14px; border-left: 4px solid var(--pc); padding: 2px 0 12px; }
  .pjc.hl { outline: 2px solid var(--accent); }
  .pjc-go { display: grid; gap: 4px; width: 100%; text-align: left; background: none; border: 0; padding: 12px 16px 6px; font: inherit; color: var(--ink); cursor: pointer; }
  .pjc-top { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 6px; font-size: 0.78rem; color: var(--ink2); } .pjc-st { font-weight: 700; color: var(--pc); }
  .pjc-go b { font: 700 1.08rem/1.3 var(--font-display); } .pjc-sum { font-size: 0.88rem; color: var(--ink2); line-height: 1.45; }
  .pjc-links { display: flex; flex-wrap: wrap; gap: 14px; padding: 0 16px; font-size: 0.85rem; } .pjc-links a { color: var(--accent); font-weight: 600; }
  .pj-add { margin-top: 40px; padding: 28px 32px; border-radius: 18px; background: var(--deep, #123B38); color: #eaf2ee; display: flex; flex-wrap: wrap; gap: 18px 32px; align-items: center; justify-content: space-between; }
  .pj-add h2 { font-size: 1.6rem; color: #fff; } .pj-add p { margin: 6px 0 0; color: #b9cfc8; max-width: 52ch; }
  .pj-add-f { display: flex; flex-wrap: wrap; gap: 8px; } .pj-add-f select { min-height: 44px; border-radius: 10px; border: 0; padding: 0 12px; font: inherit; min-width: 0; width: min(100%, 300px); } .pj-add-f label { min-width: 0; max-width: 100%; }
  .pj-add .btn { background: #fff; color: var(--deep, #123B38); border-color: #fff; }
  @media (max-width: 900px) { .pj-layout { grid-template-columns: 1fr; } .pj-map { height: 380px; position: static; } .pj-list { max-height: none; } }
  .hero3 { padding-top: 56px; padding-bottom: 8px; margin-top: 8px; }
  .hero3-in { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr); gap: 32px 48px; align-items: center; }
  .hero3-kick { margin: 0 0 16px; font: 600 0.8rem var(--font-body); letter-spacing: 0.12em; text-transform: uppercase; color: #8fd3bf; }
  .hero3-h { color: #fff; font-size: clamp(2.4rem, 5vw, 4.1rem); line-height: 1.02; letter-spacing: -0.035em; max-width: 14ch; }
  .hero3-sub { margin: 20px 0 24px; font-size: 1.15rem; line-height: 1.55; color: #cfe0da; max-width: 44ch; }
  .hero3-in > * { min-width: 0; }
  .hero3 .search { display: flex; gap: 8px; max-width: 100%; }
  .hero3 .search input { background: #fff; border-color: #fff; min-width: 0; flex: 1 1 auto; }
  .hero3 .search .btn { background: #8fd3bf; color: #0b2624; border-color: #8fd3bf; }
  .hero3 .search-note, .hero3 .byline { color: #a9c6bd; } .hero3 .byline b { color: #fff; }
  .hero3 .live { background: var(--surface); color: var(--ink); border-radius: 20px; padding: 16px; box-shadow: 0 20px 60px rgba(0,0,0,0.35); }
  .hero3 .live a { color: var(--accent); }
  .hero3-stats { border-top: 1px solid rgba(255,255,255,0.14); margin-top: 48px; color: #fff; }
  .rank-cols h3 { font-size: 0.85rem; }
  .who-grid { gap: 28px 48px; }
  .band-deep .who h3 { color: #fff; font-size: 1.35rem; margin: 8px 0 8px; } .band-deep .who p { color: #cfe0da; font-size: 1.02rem; }
  .who-n { font: 800 2.6rem/1 var(--font-display); color: #8fd3bf; }
  .band-deep h2 { color: #fff; }
  .lib-line { margin: 18px 0 0; color: var(--ink2); }
  @media (max-width: 900px) { .hero3-in { grid-template-columns: 1fr; } .hero3 { padding-top: 32px; } }
  .news-list { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 0 32px; border-top: 2px solid var(--ink); }
  .nw { display: grid; gap: 4px; padding: 16px 0; border-bottom: 1px solid var(--line); align-content: start; }
  .nw-t { font: 700 0.72rem var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; color: var(--warm, #C0603A); }
  .nw-flood .nw-t { color: #1f5f9e; } .nw-greening .nw-t { color: #2f7a4a; } .nw-drought .nw-t { color: #a16207; }
  .nw-h { font: 700 1.08rem/1.3 var(--font-display); color: var(--ink); text-decoration: none; } .nw-h:hover { text-decoration: underline; }
  .nw-m { font-size: 0.8rem; color: var(--ink2); } .nw-m a { color: var(--accent); font-weight: 600; }
  .news-note { margin: 14px 0 0; font-size: 0.8rem; color: var(--ink2); } .news-note a { color: var(--accent); }
  .viewsw { display: flex; align-items: center; justify-content: flex-end; gap: 6px; font-size: 0.8rem; color: var(--ink2); margin: 0 0 4px; }
  .viewsw .chip { min-height: 32px; padding: 4px 12px; font-size: 0.8rem; }
  body.simple .adv { display: none !important; }
  .lib-chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 24px; }
  .lib-chips .chip span { opacity: 0.6; margin-left: 4px; font-size: 0.8em; }
  .lib-chips .chip.on { background: #123B38; color: #fff; border-color: #123B38; }
  .lib-region { margin: 0 0 32px; }
  .lib-region h2 { font: 700 1.5rem/1.1 var(--font-display); color: #123B38; margin: 0 0 12px; display: flex; align-items: baseline; gap: 10px; }
  .lib-region h2 span { font: 500 0.8rem var(--font-mono); color: var(--ink2); }
  .lib-cards { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 10px; }
  .lib-cards a { display: flex; flex-direction: column; gap: 3px; height: 100%; box-sizing: border-box; padding: 12px 14px; border-radius: 12px; background: var(--surface); color: var(--ink); text-decoration: none; border: 1px solid transparent; transition: border-color .15s, transform .15s; }
  .lib-cards a:hover { border-color: #123B38; transform: translateY(-1px); }
  .lib-cards strong { font: 650 1.05rem/1.2 var(--font-display); }
  .lib-cty { font: 600 0.68rem var(--font-mono); letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink2); }
  .lib-pop { font: 400 0.78rem var(--font-body); color: var(--ink2); margin-top: 4px; }
  .lib-cards li.vis a { background: transparent; border: 1.5px dashed #123B38; }
  .lib-vis { align-self: flex-start; margin-top: 6px; font: 600 0.68rem var(--font-body); padding: 2px 8px; border-radius: 999px; background: #F3E3C4; color: #6B4510; }
  .lib-chips .chip-vis { border-style: dashed; }
  .lib-empty { color: var(--ink2); }
  .bio { display: grid; grid-template-columns: 200px minmax(0, 1fr); gap: 22px; align-items: start; }
  .bio-photo { width: 200px; height: 250px; border-radius: 14px; object-fit: cover; }
  @media (max-width: 560px) {   /* phones: portrait beside the name, bio full width below */
    .bio { grid-template-columns: minmax(0, 46%) minmax(0, 1fr); grid-template-rows: 1fr auto auto 1fr auto; gap: 0 16px; }
    .bio > div { display: contents; }
    .bio-photo { grid-column: 1; grid-row: 1 / 5; width: 100%; height: auto; aspect-ratio: 4 / 5; }
    .bio .eyebrow { grid-column: 2; grid-row: 2; margin: 0 0 6px; } .bio h2 { grid-column: 2; grid-row: 3; margin: 0; font-size: 1.6rem; line-height: 1.15; }
    .bio > div > p:not(.eyebrow) { grid-column: 1 / -1; grid-row: 5; margin-top: 18px; }
  }
  .about-grid { display: grid; gap: 28px; max-width: 46rem; }
  .about-grid h2 { font-size: 1.5rem; margin: 0 0 8px; }
  .about-grid p { margin: 0 0 10px; color: var(--ink2); }
  .about-grid .page-h { margin: 4px 0 14px; }
  .about-list { margin: 0; padding-left: 1.2rem; display: grid; gap: 8px; color: var(--ink2); }
  .about-list b { color: var(--ink); }
  .about-grid a:not(.btn) { color: var(--accent); text-underline-offset: 2px; }
  .ab-status { margin: 4px 0 30px; padding: 18px 22px; border-radius: 14px; background: var(--surface); border: 1px solid var(--line); }
  .ab-status-tag { margin: 0 0 8px; font: 700 0.8rem var(--font-body); letter-spacing: 0.04em; color: var(--accent); }
  .ab-status > p:not(.ab-status-tag) { margin: 0 0 12px; color: var(--ink2); }
  .ab-status .about-list { margin: 0; }
  .ab-pair, .ab-feature { display: grid; gap: 28px; }
  /* About, wide screens: text at reading width with the threads diagram beside it; lists side by side; founder + contact as one full-width feature */
  @media (min-width: 980px) {
    .about-grid { max-width: none; }
    .ab-intro { display: grid; grid-template-columns: minmax(0, 40rem) minmax(0, 1fr); column-gap: 56px; align-items: start; }
    .ab-intro > * { grid-column: 1; } .ab-intro > .ab-more.side { grid-column: 2; grid-row: 1 / span 7; position: sticky; top: 20px; margin: 0; }
    .ab-more.side > summary { display: none; } .ab-more.side .ab-svg { margin-top: 0; } .ab-more.side .ab-fig img { max-height: 300px; }
    .ab-pair { display: grid; grid-template-columns: 1fr 1fr; gap: 56px; } .ab-pair > section { max-width: 40rem; }
    .ab-feature { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 28px; align-items: stretch; padding: 28px; border-radius: 18px; background: var(--surface2); }
    .ab-feature .bio { grid-template-columns: 240px minmax(0, 1fr); gap: 28px; align-items: center; } .ab-feature .bio-photo { width: 240px; height: 300px; }
    .ab-feature .bio h2 { font-size: 2rem; } .ab-feature .bio p:not(.eyebrow) { font-size: 1.08rem; line-height: 1.55; }
    .ab-feature .contact-box { align-self: center; }
  }
  .contact-box { padding: 20px 22px; border-radius: 14px; background: var(--surface); border: 1px solid var(--line); scroll-margin-top: 20px; }

  /* ---- Two faces: the side switch in the top bar */
  .topnav .nav-home { margin-right: 5px; vertical-align: -2px; }
  .tl-flag { display: inline-block; width: 1.2em; height: 0.9em; margin-right: 0.4em; border-radius: 2px; vertical-align: -0.06em; box-shadow: 0 0 0 1px rgba(0,0,0,0.08); background-size: cover; flex: none; }
  /* ThreadLab: easy to spot, but flat and quiet, so Places stays the usual starting point */
  .topnav a.nav-lab { display: inline-flex; align-items: center; gap: 6px; padding: 4px 12px; border-radius: 999px; color: #fff; background: #165049; font-weight: 600; text-decoration: none; transition: background .12s ease; }
  .topnav a.nav-lab::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: #8fd3bf; }
  .topnav a.nav-lab:hover { color: #fff; background: #0f3b36; }
  .site-head .topnav a.nav-lab[aria-current="page"] { color: #fff; text-decoration: none; outline: 2px solid #8fd3bf; outline-offset: 2px; }
  .topnav a.nav-lab:focus-visible { outline: 3px solid #8fd3bf; outline-offset: 3px; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .topnav a.nav-lab, :root:not([data-theme="light"]) .site-head .topnav a.nav-lab[aria-current="page"] { color: #0b2624; background: #8fd3bf; } :root:not([data-theme="light"]) .topnav a.nav-lab::before { background: #123B38; } }
  .topnav a.nav-events { display: inline-flex; align-items: center; gap: 5px; padding: 2px 10px; border-radius: 999px; color: #fff; background: #C0603A; font-weight: 600; font-size: 0.86em; text-decoration: none; transition: background .12s ease; }
  .topnav a.nav-events::before { content: ""; width: 5px; height: 5px; border-radius: 50%; background: #ffd9c7; }
  .topnav a.nav-events:hover { color: #fff; background: #9c4b2d; }
  .topnav a.nav-events:focus-visible { outline: 3px solid #ffd9c7; outline-offset: 3px; }
  .c4-events { font-size: 0.92rem; margin-top: 8px; }
  .c4-events a { color: #C0603A; font-weight: 600; text-decoration: none; }
  .c4-events a:hover { text-decoration: underline; }
  @media (max-width: 560px) {
    .site-head { position: relative; }
    .site-head .lang-l { position: absolute; top: 14px; right: 0; }
    .lang-sel { font-size: 0.78rem; padding-left: 8px; }
    .topright { width: 100%; }
    .topnav { gap: 6px 14px; font-size: 0.92rem; }
    .topnav a.nav-lab { padding: 3px 10px; }
    .lab-tabs { gap: 4px 16px; } .lab-tabs-k { display: none; }
  }
  /* Get involved */
  .inv-now { margin: 28px 0 0; }
  .inv-now-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 12px; }
  .now-c { display: grid; gap: 6px; align-content: start; padding: 18px; border-radius: 16px; background: var(--surface); border: 1px solid var(--line); }
  .now-c:first-child { border: 2px solid var(--accent); }
  .now-k { font: 600 0.7rem var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); }
  .now-c b { font: 700 1.1rem/1.3 var(--font-display); } .now-m { font-size: 0.85rem; color: var(--ink2); line-height: 1.45; }
  .now-c a { font-weight: 600; color: var(--accent); font-size: 0.9rem; } .now-c .pjc-back { padding: 4px 0 0; }
  .chg { margin: 0 0 20px; padding: 18px 20px; border-radius: 16px; background: var(--surface); border: 1px solid var(--line); }
  .chg h3 { margin: 0 0 8px; font-size: 1.15rem; }
  .chg-list { list-style: none; margin: 0; padding: 0; }
  .chg-list li { display: grid; gap: 3px; padding: 10px 0; border-top: 1px solid var(--line); } .chg-list li:first-child { border-top: 0; }
  .chg-m { font-size: 0.78rem; color: var(--ink2); } .chg-t { font-weight: 600; color: var(--ink); text-decoration: none; line-height: 1.35; } a.chg-t:hover { text-decoration: underline; }
  .chg-s { font-size: 0.78rem; color: var(--ink2); } .chg-a { font-size: 0.85rem; font-weight: 600; color: var(--accent); }
  .chg-none { color: var(--ink2); font-size: 0.92rem; }
  .ladder { list-style: none; margin: 22px 0 0; padding: 0; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; counter-reset: lad; max-width: 60rem; }
  @media (max-width: 760px) { .ladder { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  .ladder li { counter-increment: lad; display: grid; gap: 2px; padding: 12px 14px; border-radius: 14px; background: var(--surface); border: 1px solid var(--line); font-size: 0.88rem; color: var(--ink2); line-height: 1.4; }
  .ladder li b { font: 700 1.05rem var(--font-display); color: var(--ink); } .ladder li b::before { content: counter(lad) " "; color: var(--accent); }
  .pf-tie { margin-top: 14px; padding: 14px 16px; border-radius: 14px; background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.18); max-width: 34rem; }
  .pf-tie p { margin: 0 0 10px; color: #fff; font-weight: 600; }
  .pf-tie-opts { display: flex; flex-wrap: wrap; gap: 8px; }
  .pf-tie .chip { background: transparent; color: #fff; border-color: rgba(255,255,255,0.45); } .pf-tie .chip[aria-pressed="true"] { background: #8fd3bf; color: #0b2624; border-color: #8fd3bf; }
  .pf-tie-off { margin-top: 12px; color: #cfe0da; font-size: 0.85rem; }
  .pf-standers { margin: 12px 0 0; color: #cfe0da; font-size: 0.92rem; } .pf-standers b { color: #fff; }
  .inv-head h1 { max-width: 22ch; }
  .inv-search { max-width: 36rem; margin-top: 18px; }
  .inv-search input { font-size: 1.05rem; min-height: 50px; }
  .inv-here { margin: 8px 0 28px; padding: 22px; border-radius: 20px; background: var(--surface); border: 2px solid var(--accent); scroll-margin-top: 16px; }
  .inv-here .sect-top { margin-bottom: 14px; align-items: center; } .inv-here h2 { font-size: 1.6rem; } .inv-here h2:focus { outline: none; }
  .inv-here .now-c { background: var(--bg, #fff); }
  .inv-here-map { grid-column: 1 / -1; margin: 4px 0 0; } .inv-here-map a { font-weight: 600; color: var(--accent); }
  .now-empty { border-style: dashed !important; border-width: 1px !important; } .now-empty b { color: var(--ink2); }
  .inv-tie-note { margin: 6px 0 0; font-size: 0.88rem; color: var(--ink2); max-width: 60ch; }
  .inv-how { margin: 6px 0 0; font-size: 0.88rem; color: var(--ink2); max-width: 60ch; } .inv-how summary { cursor: pointer; color: var(--accent); font-weight: 600; } .inv-how p { margin: 6px 0 0; } .inv-how[hidden], .mp-units[hidden] { display: none; }
  .chg-sub { margin: -4px 0 6px; font-size: 0.85rem; color: var(--ink2); }
  .chg-g { margin: 14px 0 2px; font: 700 0.8rem var(--font-body); letter-spacing: 0.04em; text-transform: uppercase; color: var(--ink); } .chg-g span { margin-left: 6px; font-weight: 400; letter-spacing: 0; text-transform: none; color: var(--ink2); }
  .mp-empty-h { margin: 0 0 4px !important; font: 700 1.15rem var(--font-display); color: var(--ink); }
  .inv-else { padding-top: 8px; }
  .inv-first { padding-top: 24px; }
  .inv-activity { padding-top: 24px; scroll-margin-top: 16px; }
  .act-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 12px; }
  .act-item { display: grid; gap: 4px; padding: 16px 18px; border-radius: 14px; background: var(--surface); border: 1px solid var(--line); position: relative; }
  .act-kind { font: 600 0.78rem var(--font-body); color: var(--ink2); }
  .act-text { margin: 0; font-weight: 600; max-width: 56ch; }
  .act-m { margin: 0; font-size: 0.85rem; color: var(--ink2); } .act-m a { color: var(--accent); font-weight: 600; }
  .act-status { justify-self: start; font: 600 0.78rem var(--font-body); padding: 3px 10px; border-radius: 999px; background: var(--surface2); color: var(--ink2); }
  .act-item.act-published .act-status { background: #DCEAE5; color: #0B6B5B; }
  .act-empty { padding: 22px; border-radius: 18px; border: 1.5px dashed var(--line); color: var(--ink2); }
  .act-empty p { margin: 0 0 6px; } .act-empty p:last-child { margin-bottom: 0; }
  .inv-ways { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
  .inv-way { display: grid; gap: 6px; align-content: start; padding: 20px; border-radius: 18px; background: var(--surface); border: 1px solid var(--line); color: var(--ink); text-decoration: none; }
  a.inv-way:hover { border-color: var(--deep, #123B38); }
  .inv-way b { font: 700 1.2rem var(--font-display); } .inv-way span { color: var(--ink2); line-height: 1.5; }
  a.inv-way b::after { content: " \2192"; color: var(--accent); }
  .inv-soon { background: transparent; border-style: dashed; }
  .lab-tabs { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 20px; padding: 8px 0 10px; border-top: 1px solid var(--line); font-size: 0.9rem; }
  .lab-tabs-k { font: 600 0.7rem var(--font-body); letter-spacing: 0.1em; text-transform: uppercase; color: var(--ink2); margin-right: 4px; }
  .lab-tabs a { color: var(--ink2); text-decoration: none; font-weight: 600; min-height: 32px; display: inline-flex; align-items: center; }
  .lab-tabs a:hover { color: var(--ink); }
  .lab-tabs a[aria-current="page"] { color: var(--ink); text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 6px; }
  .side-sw { display: inline-flex; align-items: center; min-height: 34px; padding: 0 14px; border-radius: 999px; border: 1.5px solid var(--deep, #123B38); color: var(--deep, #123B38); font: 600 0.82rem var(--font-body); text-decoration: none; white-space: nowrap; }
  .side-sw:hover { background: var(--deep, #123B38); color: #fff; }
  .side-sw .sw-s { display: none; }
  .wm-pro { margin-left: 8px; padding: 2px 8px; border-radius: 6px; background: var(--deep, #123B38); color: #fff; font: 600 0.72rem var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; vertical-align: middle; }
  @media (max-width: 560px) { .side-sw .sw-l { display: none; } .side-sw .sw-s { display: inline; } .side-sw { min-height: 30px; padding: 0 10px; } .topright { gap: 4px 14px; } }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .side-sw { border-color: var(--accent); color: var(--accent); } }
  .linkbtn { background: none; border: 0; padding: 0; font: inherit; color: inherit; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
  .btn.ghost-inv { background: transparent; color: #fff; border-color: rgba(255,255,255,0.5); }
  .btn.ghost-inv:hover { border-color: #fff; }
  /* ---- My places */
  .mp-hero { padding-block: 44px 48px; }
  .mp-hero-in { max-width: 72rem; }
  .mp-h { max-width: 18ch; }
  .mp-h { color: #fff; font-size: clamp(2.1rem, 5vw, 3.4rem); line-height: 1.04; letter-spacing: -0.03em; margin: 0; }
  .mp-hero-in { display: grid; gap: 28px; }
  @media (min-width: 980px) { .mp-hero-in { grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); align-items: center; gap: 44px; } }
  .hm { margin: 0; border-radius: 20px; overflow: hidden; background: #F4F1EA; box-shadow: 0 18px 50px rgba(0,0,0,0.32); }
  .hm-map { position: relative; height: 250px; background: #E9E3D3; }
  @media (min-width: 980px) { .hm-map { height: 340px; } }
  .hm-still, .hm-map .hm-live { position: absolute; inset: 0; width: 100%; height: 100%; }
  .hm-still img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center; }
  .hm-live { opacity: 0; transition: opacity .4s ease; } .hm-map.is-live .hm-live { opacity: 1; } .hm-map.is-live .hm-still { visibility: hidden; transition: visibility 0s .4s; }
  .hm-key { position: absolute; left: 10px; top: 10px; z-index: 2; display: flex; align-items: center; gap: 8px; margin: 0; padding: 5px 10px; border-radius: 999px; background: rgba(255,255,255,0.94); font-size: 0.75rem; color: #24302D; box-shadow: 0 1px 5px rgba(0,0,0,0.2); pointer-events: none; }
  .hm-map .maplibregl-ctrl-attrib { font-size: 0.68rem; }
  .hm-cap { padding: 14px 18px 16px; color: #24302D; }
  .hm-kick { margin: 0 0 4px; font: 700 0.72rem var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; color: #3C6B62; }
  .hm-h { margin: 0 0 10px; font: 700 1.05rem/1.35 var(--font-display); color: #123B38; }
  .hm-go { font-weight: 600; font-size: 0.95rem; color: #1F6B5C !important; }
  .mp-sub { margin: 16px 0 8px; font-size: 1.08rem; line-height: 1.55; color: #cfe0da; max-width: 52ch; }
  .mp-status { margin: 2px 0 20px; font-size: 0.92rem; line-height: 1.5; color: #a9c7bf; max-width: 50ch; }
  .mp-status-tag { font-weight: 700; color: #8fd3bf; }
  .mp-status a { color: #cfe0da; text-decoration: underline; text-underline-offset: 2px; }
  .mp-status a:hover { color: #fff; }
  .mp-mine { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; margin: 40px 0 0; padding: 12px 18px; border-radius: 12px; background: var(--surface2); font-size: 0.95rem; color: var(--ink2); }
  .mp-mine-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--accent); flex: 0 0 auto; }
  .mp-mine a { color: var(--accent); font-weight: 600; text-decoration: none; } .mp-mine a:hover { text-decoration: underline; }
  .doors { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin-top: 30px; }
  @media (max-width: 720px) { .doors { grid-template-columns: 1fr; gap: 12px; } }
  .door { display: grid; gap: 8px; align-content: start; padding: 26px 28px 24px; border-radius: 22px; text-decoration: none; min-height: 210px; box-sizing: border-box; transition: transform .15s, box-shadow .15s; }
  .door:hover { transform: translateY(-2px); box-shadow: 0 14px 40px rgba(0,0,0,0.28); }
  .door:focus-visible { outline: 3px solid #fff; outline-offset: 3px; }
  @media (prefers-reduced-motion: reduce) { .door, .door:hover { transition: none; transform: none; } }
  .band-deep a.door-places { background: #8fd3bf; color: #0b2624; }
  .band-deep a.door-lab { background: #F3F4EF; color: #12231E; }
  .door-k { font: 600 0.75rem var(--font-body); letter-spacing: 0.12em; text-transform: uppercase; opacity: 0.75; }
  .door-t { font: 800 clamp(1.7rem, 3.6vw, 2.4rem)/1.05 var(--font-display); letter-spacing: -0.025em; }
  .door-d { font-size: 1rem; line-height: 1.5; opacity: 0.85; max-width: 40ch; }
  .door-go { margin-top: auto; padding-top: 10px; font: 700 1rem var(--font-body); }
  .home-search { max-width: 40rem; margin-top: 4px; } .home-search input { font-size: 1.05rem; min-height: 54px; }
  .restored { margin: 8px 0; padding: 8px 12px; border-radius: 10px; background: var(--surface2); font-size: 0.88rem; } .restored .linkbtn { color: var(--accent); font-weight: 600; }
  .lib-bg { position: absolute; left: 10px; top: 10px; display: flex; gap: 6px; padding: 6px 8px; border-radius: 999px; background: rgba(255,255,255,0.85); box-shadow: 0 1px 4px rgba(0,0,0,0.12); z-index: 2; }
  .lib-sw { width: 20px; height: 20px; border-radius: 50%; border: 2px solid rgba(0,0,0,0.15); background: var(--sw); padding: 0; cursor: pointer; } .lib-sw[aria-pressed="true"] { outline: 2px solid var(--accent); outline-offset: 2px; }
  @media (max-width: 600px) {   /* phones: the controls sit in a strip under the map instead of covering it */
    .lib-map { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; }
    .lib-map canvas { flex: 0 0 100%; } .lib-map .lib-key { order: 5; flex: 0 0 100%; }
    .lib-map .lib-bg, .lib-map .lib-zoom { position: static; margin: 8px 10px; box-shadow: none; }
    .lib-map .lib-bg { background: none; padding: 0; gap: 8px; } .lib-map .lib-sw { width: 22px; height: 22px; }
    .lib-map .lib-zoom { position: absolute; top: 8px; right: 8px; display: flex; flex-direction: row; gap: 6px; margin: 0; } .lib-map .lib-zoom .chip { width: 36px; min-height: 36px; font-size: 1rem; box-shadow: 0 1px 4px rgba(0,0,0,.2); }
  }
  .lib-find { margin: 4px 0 12px; } .lib-find label { flex: 1 1 280px; max-width: 34rem; } .lib-find input { width: 100%; min-height: 48px; font-size: 1rem; }
  .lib-bg { align-items: center; } .lib-bg-h { font: 700 0.72rem var(--font-body); letter-spacing: .08em; text-transform: uppercase; color: var(--ink); margin-right: 4px; white-space: nowrap; }
  .lib-key { display: flex; flex-wrap: wrap; gap: 6px 22px; margin: 0; padding: 10px 14px; font-size: 0.85rem; color: var(--ink2); border-top: 1px solid var(--line); background: var(--surface); }
  .lib-key span { display: inline-flex; align-items: center; gap: 8px; } .lib-key i { display: inline-grid; place-items: center; font-style: normal; background: var(--mapdot, var(--accent)); border: 1.5px solid #fff; border-radius: 50%; }
  .lib-key .k-dot { width: 11px; height: 11px; } .lib-key .k-grp { width: 22px; height: 22px; font: 700 0.7rem var(--font-body); color: var(--mapnum, #fff); }
  .lib-hint { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); background: rgba(20,24,22,.78); color: #fff; padding: 10px 16px; border-radius: 10px; font-weight: 600; pointer-events: none; z-index: 3; }
  .lib-map.dark .lib-tip { background: #111; color: #fff; }
  /* The news, editorial: a big head the eye lands on, the rest of the same words as a quieter deck */
  .gazette { padding: 0; }
  .gz-head { border-bottom: 2px solid var(--ink); padding-bottom: 10px; margin-bottom: 0; }
  .gz-mast { font: 800 clamp(1.9rem, 4.4vw, 2.9rem)/1.02 var(--font-display); letter-spacing: -0.015em; margin: 0 0 8px; }
  .gz-date { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 12px; margin: 0; font: 400 0.92rem/1.45 var(--font-body); color: var(--ink2); } .gz-date span:first-child { color: var(--ink); font-weight: 600; }
  .gz-date .hl-orig { display: none; } html:not([lang="en"]) .gz-date .hl-orig { display: inline; }
  .gazette .nw2-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 22px; border-top: 0; max-width: none; }
  .gazette .nw2-list { border-top: 0; max-width: none; gap: 0; display: block; }
  /* Three editorial lanes below the lead story: full-width bands, stacked, so a short lane just ends and the next
     band starts clean below it -- no fixed three-column grid where an uneven lane leaves a blank column beside
     others still running. Each lane's own rows stack full-width too, so a one-story lane is one full-width row,
     never a ragged column reflow that leaves blank space beside a longer lane. */
  .nw2-lanes { display: block; margin-top: 28px; }
  .nw2-lane { margin-top: 36px; }
  .nw2-lane:first-child { margin-top: 0; }
  .nw2-lane-top { display: flex; flex-direction: column; align-items: flex-start; gap: 8px; }
  /* Color as navigation: each lane is a solid, labeled button, not a thin accent rule -- the color carries the
     category, and the pill reads as something you could click to filter, not as decoration. */
  .nw2-lane-btn { display: inline-flex; align-items: center; gap: 10px; border: 0; border-radius: 999px; padding: 10px 20px; font: 700 1.05rem var(--font-display); color: #fff; cursor: pointer; }
  .nw2-lane-n { font: 600 0.86rem var(--font-body); background: rgba(255,255,255,.22); padding: 2px 10px; border-radius: 999px; }
  .nw2-lane-sub { font: 400 0.92rem var(--font-body); color: var(--ink2); margin: 0 2px; }
  .nw2-lane-more { font: 700 0.95rem var(--font-body); color: var(--ink); background: none; border: 0; cursor: pointer; padding: 0; margin-top: 14px; }
  .nw2-lane.lb-now .nw2-lane-btn, .nw2-lane.lb-now .nw2-lane-more { color-scheme: light; }
  .nw2-lane.lb-now .nw2-lane-btn { background: #A04A28; } .nw2-lane.lb-now .nw2-lane-more { color: #A04A28; }
  .nw2-lane.lb-decide .nw2-lane-btn { background: #5B4B8A; } .nw2-lane.lb-decide .nw2-lane-more { color: #5B4B8A; }
  .nw2-lane.lb-progress .nw2-lane-btn { background: var(--accent); } .nw2-lane.lb-progress .nw2-lane-more { color: var(--accent); }
  /* Open rows, not cards: a rule between stories and one small color accent per lane, instead of a white box each.
     flex: 0 0 auto overrides the base .nw2 rule's flex-basis below -- without it, a column flex list stretches
     every short row to fill the lane's height, leaving a tall blank field under a one-line headline. */
  .nw2-lane .nw2-list { margin-top: 16px; display: flex; flex-direction: column; }
  .nw2-lane .nw2 { flex: 0 0 auto; padding: 15px 0 15px 16px; margin: 0; border: 0; border-bottom: 1px solid var(--line); border-left: 4px solid transparent; border-radius: 0; background: none; gap: 4px 20px; }
  .nw2-lane.lb-now .nw2 { border-left-color: #A04A28; } .nw2-lane.lb-decide .nw2 { border-left-color: #5B4B8A; } .nw2-lane.lb-progress .nw2 { border-left-color: var(--accent); }
  .nw2.nw2-compact { gap: 4px; }
  .nw2-compact .nw2-tag { font-size: 0.8rem; }
  .nw2-compact .nw2-hd { font-size: 1.12rem; line-height: 1.3; }
  .nw2-compact .nw2-dk { font-size: 0.86rem; margin-top: 1px; }
  .nw2-compact .nw2-m { font-size: 0.86rem; }
  /* Full width, not a tall card: the headline (and its deck, when the headline has one) sits on the left, the
     place/source/date on the right -- so a short, one-line story takes a short row instead of being stretched
     to match a longer one next to it. */
  @media (min-width: 640px) {
    .nw2-lane .nw2 { grid-template-columns: minmax(0, 1fr) auto; column-gap: 20px; align-items: start; }
    .nw2-lane .nw2 .nw2-tag, .nw2-lane .nw2 .nw2-h { grid-column: 1; }
    .nw2-lane .nw2 .nw2-m { grid-column: 2; grid-row: 1 / -1; align-self: center; text-align: right; white-space: nowrap; padding-left: 12px; }
  }
  /* The lead story stays the one distinct panel -- tinted by its own status color instead of a plain white card,
     so it reads as part of the page rather than a dropped-in UI component. The panel itself always runs full
     width (no max-width here) so it never leaves a blank gap beside the full-width rows below it; only the text
     within it is capped to a readable line length. */
  .gazette .nw2-grid .nw2 { padding: 22px; margin: 0; border: 0; border-radius: 14px; gap: 10px; }
  .gazette .nw2-grid .nw2.lb-now { background: #F2E2D9; } .gazette .nw2-grid .nw2.lb-decide { background: #E6E1F0; } .gazette .nw2-grid .nw2.lb-progress { background: #DCEAE5; }
  .gazette .nw2-h { display: grid; gap: 8px; color: var(--ink); text-decoration: none; max-width: 42rem; } .gazette .nw2-h:hover .nw2-hd { text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px; }
  .nw2-kick { font: 600 0.78rem var(--font-body); color: var(--accent); }
  .nw2-hd { font: 750 1.22rem/1.18 var(--font-display); letter-spacing: -0.008em; }
  .nw2-dk { font: 400 0.9rem/1.42 var(--font-body); color: var(--ink2); }
  /* Inside the tinted lead panel, "why it matters" reads as the panel's own text, not a card dropped on top of it:
     no fill or radius of its own, just a hairline rule to separate it from the headline above. */
  .gazette .nw2-grid .nw2 .nw2-why { background: none; padding: 10px 0 0; margin-top: 10px; border-radius: 0; border-top: 1px solid rgba(0,0,0,.1); max-width: 42rem; }
  .gazette .nw2-grid .nw2:first-child .nw2-hd { font-size: 1.7rem; line-height: 1.16; }
  .gazette .nw2-grid .nw2:first-child .nw2-dk { font-size: 1rem; }
  @media (max-width: 560px) { .gazette .nw2-grid .nw2:first-child .nw2-hd { font-size: 1.4rem; } }
  /* When the lead has its picture (most places do; a few quietly fall back to the plain panel above), it fills
     the space beside the text instead of leaving it blank -- the same locator map used for the "Four cities"
     cards and a place's own page, so it's a real image, not decoration standing in for this story's own data.
     The script groups the existing text nodes into one .nw2-body so a simple two-item flex row (text, picture)
     can stretch the picture to match the text's own height -- a flex row does this in one step; a grid item
     spanning several auto-sized rows won't reliably stretch to their combined height. */
  .gazette .nw2-grid .nw2 .nw2-pic { display: block; margin: 0; text-decoration: none; }
  .gazette .nw2-grid .nw2 .nw2-pic .nw2-frame { aspect-ratio: 16 / 9; border: 0; }
  @media (min-width: 760px) {
    .gazette .nw2-grid .nw2:has(.nw2-pic) { display: flex; align-items: stretch; gap: 28px; }
    .gazette .nw2-grid .nw2:has(.nw2-pic) .nw2-body { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; justify-content: center; gap: 10px; }
    .gazette .nw2-grid .nw2:has(.nw2-pic) .nw2-pic { flex: 0 0 42%; }
    .gazette .nw2-grid .nw2:has(.nw2-pic) .nw2-pic .nw2-frame { height: 100%; aspect-ratio: auto; }
  }
  .nw2-filters { display: flex; flex-wrap: wrap; gap: 8px; margin: 18px 0 20px; }
  .nw2-filters button { font: 600 0.82rem var(--font-body); padding: 7px 14px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink2); cursor: pointer; }
  .nw2-filters button:hover { border-color: var(--ink2); color: var(--ink); }
  .nw2-filters button[aria-pressed="true"] { background: var(--ink); color: #fff; border-color: var(--ink); }
  .nw2-empty { padding: 20px 0; color: var(--ink2); }
  .hs-try .chip { font-size: 1.02rem; padding: 8px 16px; min-height: 42px; gap: 8px; } .hs-try .chip .fi, .hs-try .tl-flag { width: 1.5em; height: 1.1em; } .hs-tl { font-weight: 700; color: #fff; }
  .news.gazette { margin-top: 72px; }
  .mth-head { max-width: 46rem; } .mth-head .page-lede a { color: var(--accent); font-weight: 600; }
  .mth-steps { list-style: none; counter-reset: s; margin: 28px 0 22px; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; } .mth-steps li { counter-increment: s; display: grid; gap: 6px; padding-top: 12px; border-top: 2px solid var(--ink); }
  .mth-steps li::before { content: counter(s); font: 800 1.6rem var(--font-display); color: var(--accent); } .mth-steps b { font: 750 1.08rem/1.3 var(--font-display); } .mth-steps span { color: var(--ink2); font-size: 0.95rem; line-height: 1.5; }
  @media (max-width: 760px) { .mth-steps { grid-template-columns: 1fr; } }
  .mth-ex { margin: 8px 0 40px; } .mth-ex img { width: 100%; max-width: 900px; height: auto; display: block; } .mth-ex figcaption { max-width: 46rem; margin-top: 8px; font-size: 0.92rem; line-height: 1.55; color: var(--ink2); } .mth-ex b { color: var(--ink); }
  .mth-body { display: grid; grid-template-columns: 200px minmax(0, 1fr); gap: 40px; align-items: start; }
  .mth-nav { position: sticky; top: 80px; display: grid; gap: 2px; } .mth-nav p { margin: 0 0 6px; font: 600 0.74rem var(--font-body); text-transform: uppercase; letter-spacing: 0.06em; color: var(--ink2); }
  .mth-nav a { padding: 6px 10px; border-left: 2px solid var(--line); color: var(--ink2); text-decoration: none; font-size: 0.92rem; } .mth-nav a:hover, .mth-nav a.on { color: var(--ink); border-left-color: var(--accent); font-weight: 600; }
  @media (max-width: 860px) { .mth-body { grid-template-columns: 1fr; gap: 10px; } .mth-nav { position: static; display: flex; flex-wrap: wrap; gap: 6px; } .mth-nav p { width: 100%; } .mth-nav a { border: 1px solid var(--line); border-radius: 999px; padding: 6px 12px; } }
  .mth-main, .mth-nav { min-width: 0; } .mth-main .tablewrap { overflow-x: auto; } @media (max-width: 560px) { .mth-main .mth-tbl { min-width: 0; width: 100%; } .mth-tbl th, .mth-tbl td { display: block; width: auto; padding: 8px 0 2px; } .mth-tbl td { padding-top: 0; } }
  .mth-main { display: grid; grid-template-columns: minmax(0, 1fr); gap: 52px; max-width: 50rem; } .mth-sec { min-width: 0; overflow-wrap: anywhere; } .mth-sec h2 { font: 800 1.7rem var(--font-display); margin: 0 0 8px; scroll-margin-top: 80px; } .mth-sec { scroll-margin-top: 80px; }
  .mth-sum { font-size: 1.06rem; line-height: 1.6; margin: 0 0 14px; } .mth-sum a { color: var(--accent); font-weight: 600; } .mth-note { font-size: 0.86rem; color: var(--ink2); }
  .mth-tbl th { text-align: left; vertical-align: top; width: 11rem; font-weight: 700; padding: 10px 14px 10px 0; } .mth-tbl td { padding: 10px 0; line-height: 1.5; font-size: 0.93rem; } .mth-tbl tr { border-bottom: 1px solid var(--line); }
  .mth-more { margin-top: 10px; border-top: 1px solid var(--line); } .mth-more > summary { cursor: pointer; padding: 12px 0; font-weight: 700; color: var(--accent); list-style: none; } .mth-more > summary::before { content: '+ '; } .mth-more[open] > summary::before { content: '\2212  '; }
  .mx-def { margin: 4px 0 18px; } .mx-def h4 { font: 700 1rem var(--font-display); margin: 0 0 4px; } .mx-def p, .mth-p p { margin: 0; font-size: 0.93rem; line-height: 1.6; } .mth-p { margin-bottom: 18px; }
  .mth .prose p, .mth .prose li { font-size: 0.95rem; line-height: 1.6; }
  .hl-about { position: relative; } .hl-about summary { display: inline; cursor: pointer; font-size: 0.78rem; color: var(--accent); text-decoration: underline; text-underline-offset: 2px; list-style: none; text-transform: none; letter-spacing: 0; } .hl-about p { position: absolute; z-index: 5; margin: 6px 0 0; width: min(320px, 80vw); padding: 10px 12px; border-radius: 10px; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 4px 14px rgba(0,0,0,.1); font: 400 0.85rem/1.45 var(--font-body); color: var(--ink); text-transform: none; letter-spacing: 0; }
  #mp-loc-msg:not(:empty) { display: block; margin-top: 6px; font-size: 0.92rem; color: var(--ink2); }
  .loc-help { display: inline; } .loc-help summary { display: inline; cursor: pointer; color: var(--accent); text-decoration: underline; list-style: none; } .loc-help p { margin: 6px 0 0; font-size: 0.88rem; max-width: 34rem; }
  .sa { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; margin: 8px 0; } .sa-svg { width: 260px; height: 170px; background: var(--surface2); border-radius: 10px; }
  .sa-pl { fill: rgba(18,59,56,.18); stroke: #123B38; stroke-width: 2; stroke-linejoin: round; } .sa-buf { fill: none; stroke: rgba(192,96,58,.18); stroke-linejoin: round; } .sa-buf2 { fill: rgba(192,96,58,.14); }
  .sa figcaption { display: grid; gap: 6px; font-size: 0.86rem; color: var(--ink2); max-width: 22rem; } .sa figcaption span { display: flex; gap: 8px; align-items: center; } .sa-k1, .sa-k2 { width: 14px; height: 14px; border-radius: 3px; flex: none; } .sa-k1 { background: rgba(18,59,56,.3); border: 2px solid #123B38; } .sa-k2 { background: rgba(192,96,58,.3); }
  .home-search.mp-search { max-width: 46rem; gap: 10px; } .home-search input { min-height: 62px; font-size: 1.15rem; padding: 0 24px; } .home-search .btn { min-height: 62px; padding: 0 28px; font-size: 1.05rem; }
  @media (max-width: 560px) { .home-search.mp-search { flex-wrap: wrap; } .home-search input { flex: 1 1 100%; min-height: 56px; font-size: 1.05rem; } .home-search .btn { min-height: 50px; } }
  .topnav a { white-space: nowrap; }
  @media (max-width: 430px) { .topnav { gap: 6px 11px; font-size: 0.88rem; } .topnav .nav-home { display: none; } .topnav a.nav-lab { padding: 3px 9px; } .topnav a.nav-events { padding: 2px 8px; } }
  @media (max-width: 380px) { .topnav { gap: 6px 8px; font-size: 0.82rem; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; max-width: 100%; -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 28px), transparent); mask-image: linear-gradient(to right, #000 calc(100% - 28px), transparent); padding-right: 18px; } .topnav.at-end { -webkit-mask-image: none; mask-image: none; } .topnav a.nav-lab { padding: 3px 7px; gap: 4px; } .topnav a.nav-lab::before { display: none; } .topnav a.nav-events { padding: 2px 6px; gap: 3px; } .topnav a.nav-events::before { display: none; } }
  .ab-more, .ab-li { margin: 10px 0 0; } .ab-more > summary, .ab-li > summary { cursor: pointer; list-style: none; } .ab-more > summary { display: inline-flex; gap: 8px; align-items: center; font-weight: 700; color: var(--accent); padding: 6px 0; }
  .ab-more > summary::after, .ab-li > summary::after { content: '+'; font-weight: 700; color: var(--accent); margin-left: 6px; } .ab-more[open] > summary::after, .ab-li[open] > summary::after { content: '–'; }
  .ab-svg { display: block; width: 100%; max-width: 720px; height: auto; margin: 10px 0 14px; } .ab-bg { fill: var(--surface2); } .ab-river { fill: none; stroke: #4F8DB5; stroke-width: 9; stroke-linecap: round; } .ab-aq { stroke: #4F8DB5; stroke-width: 4; stroke-dasharray: 2 7; stroke-linecap: round; opacity: .7; }
  .ab-f { stroke: #9C8A3C; stroke-width: 1.5; } .ab-tree path { fill: #4F8A4B; } .ab-wet ellipse { fill: #79A9C4; opacity: .7; } .ab-wet path { stroke: #4F8A4B; stroke-width: 3; stroke-linecap: round; }
  .ab-lim { fill: none; stroke: var(--ink2); stroke-width: 2; stroke-dasharray: 6 6; } .ab-city rect { fill: #123B38; } .ab-th { fill: none; stroke: #C0603A; stroke-width: 2.5; stroke-linecap: round; }
  .ab-t { font: 600 15px var(--font-body); fill: var(--ink); } .ab-c { text-anchor: middle; } .ab-b { font-weight: 800; } .ab-s { font: italic 500 13px var(--font-body); fill: #A04A28; }
  .ab-fig { margin: 8px 0 6px; } .ab-fig img { display: block; width: auto; max-width: min(720px, 100%); max-height: 460px; height: auto; border-radius: 12px; border: 1px solid var(--line); } .ab-fig figcaption { font-size: 0.86rem; color: var(--ink2); margin-top: 6px; max-width: 720px; } .ab-fig a { color: var(--accent); font-weight: 600; }
  .ab-li > summary { display: block; } .about-list .ab-li > summary::after { font-size: 1.05rem; }
  .mp-kick strong { display: inline-block; margin-left: 2px; font: 800 1.3rem var(--font-display); letter-spacing: 0.02em; text-transform: none; color: #fff; }
  .pjc-area { font-size: 0.82rem; font-weight: 600; color: var(--ink); } .pjc-area::before { content: '●'; color: var(--accent); margin-right: 6px; font-size: 0.6rem; vertical-align: 2px; }
  .pjc-next { display: block; margin-top: 8px; padding: 8px 10px; border-radius: 8px; background: #E4F1EC; font-size: 0.85rem; line-height: 1.45; color: var(--ink); } .pf-proj .pjc .pjc-next b, .pjc .pjc-next b { display: inline; font: 700 0.85rem var(--font-body); color: var(--accent); margin-right: 2px; }
  .pjc-next.closed { background: var(--surface2); } .pjc-next.old { opacity: 0.75; } .pjc-asof { display: block; margin-top: 3px; font-size: 0.75rem; color: var(--ink2); } .pjc-asof a { color: var(--accent); }
  /* Studio on phones: the map is the screen; place and year on top; Add · Layers · Compare in a drawer */
  body.stm .studio-wrap { padding-bottom: 72px; }
  body.stm .site-foot, body.stm footer.site-foot2 { display: none; }
  .stm-top { display: grid; gap: 8px; padding: 6px 0 8px; }
  .stm-row { display: flex; gap: 8px; } .stm-row .st-select { flex: 1; min-width: 0; min-height: 42px; font-weight: 700; }
  .stm-ib { flex: none; width: 42px; height: 42px; display: grid; place-items: center; border-radius: 12px; border: 1.5px solid var(--line); background: var(--surface); color: var(--ink); cursor: pointer; }
  .stm-find { width: 100%; min-height: 42px; }
  .stm-top .st-time { gap: 10px; } .stm-top .st-time .btn { min-height: 38px; padding: 0 14px; }
  body.stm .st-app { display: block; } body.stm .st-left { display: block; }
  body.stm .st-map { min-height: 0; border-radius: 14px; margin: 0 -4px; }
  .stm-ov { position: absolute; top: 50px; left: 10px; z-index: 6; display: flex; gap: 6px; }
  .stm-ov .chip { min-height: 36px; background: rgba(255,255,255,0.95); box-shadow: 0 1px 5px rgba(0,0,0,0.2); }
  .stm-ov .chip[aria-pressed="true"] { background: #123B38; color: #fff; }
  .stm-cur { position: absolute; left: 10px; bottom: 30px; z-index: 6; display: inline-flex; align-items: center; gap: 6px; max-width: calc(100% - 20px); padding: 7px 12px; border-radius: 999px; border: 0; background: #123B38; color: #fff; font: 600 0.82rem var(--font-body); box-shadow: 0 2px 8px rgba(0,0,0,0.3); cursor: pointer; }
  .stm-cur[hidden] { display: none; } .stm-cur i { width: 10px; height: 10px; border-radius: 3px; flex: none; } .stm-cur b { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .stm-ch { margin-left: 4px; color: #8fd3bf; text-decoration: underline; }
  body.stm .st-selbar { position: absolute; left: 8px; right: 8px; bottom: 30px; z-index: 7; margin: 0; padding: 8px 10px; border-radius: 14px; background: var(--bg); box-shadow: 0 6px 20px rgba(0,0,0,0.3); }
  .stm-tip { position: absolute; left: 50%; bottom: 30px; transform: translateX(-50%); z-index: 8; width: min(320px, calc(100% - 24px)); padding: 12px 14px; border-radius: 14px; background: rgba(18,59,56,0.96); color: #fff; box-shadow: 0 8px 24px rgba(0,0,0,0.35); }
  .stm-tip p { margin: 0 0 8px; font-size: 0.9rem; line-height: 1.45; } .stm-tip .chip { background: #8fd3bf; color: #0b2624; border-color: #8fd3bf; min-height: 34px; }
  .stm-drawer { position: fixed; left: 0; right: 0; bottom: 0; z-index: 1000; background: var(--bg); border-top: 1px solid var(--line); box-shadow: 0 -8px 24px -12px rgba(0,0,0,0.3); padding-bottom: env(safe-area-inset-bottom); }
  .stm-sheet { display: none; max-height: 54svh; overflow-y: auto; padding: 14px 16px 6px; overscroll-behavior: contain; }
  .stm-drawer.open .stm-sheet { display: block; } .stm-drawer.open { border-radius: 18px 18px 0 0; }
  .stm-p[hidden] { display: none; } .stm-p { display: grid; gap: 10px; }
  .stm-h { margin: 0; font: 700 0.72rem var(--font-body); letter-spacing: 0.09em; text-transform: uppercase; color: var(--ink2); }
  .stm-tabs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; padding: 8px 12px; }
  .stm-tabs button { min-height: 44px; border: 0; border-radius: 12px; background: var(--surface2); color: var(--ink); font: 700 0.95rem var(--font-body); cursor: pointer; }
  .stm-tabs button[aria-selected="true"] { background: #123B38; color: #fff; }
  .stm-p .st-catwrap, .stm-p .st-shape, .stm-p .st-layers { margin: 0; } .stm-p .st-shape { display: flex; flex-wrap: wrap; gap: 6px; } .stm-p .st-shape[hidden] { display: none; }
  .stm-p .st-cats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; } .stm-p .st-cat { min-height: 64px; }
  .stm-placing { padding: 10px 12px; border-radius: 12px; background: var(--surface); border: 1px solid var(--line); } .stm-placing:not(:has(b:not(:empty))) { display: none; }
  .stm-placing .st-tooldesc { margin: 4px 0 0; font-size: 0.85rem; }
  .stm-ud { display: flex; gap: 8px; flex-wrap: wrap; } .stm-p .st-panel { position: static; max-height: none; padding: 0; border: 0; background: none; box-shadow: none; }
  .stm-p .st-panel > .st-h:first-of-type { display: none; } .stm-p .viewsw { margin: 0; }
  .stm-p .hint:empty { display: none; }
  /* Places: compact key and colors on the map, a tap preview, compare from the list, swipeable comparison */
  .lz-col { display: none; }
  .lib-pv { position: absolute; left: 10px; right: 60px; bottom: 44px; z-index: 5; max-width: 380px; padding: 12px 14px; border-radius: 14px; background: var(--bg); color: var(--ink); box-shadow: 0 10px 30px -8px rgba(0,0,0,0.45); }
  .lib-pv[hidden] { display: none; }
  .pv-x { position: absolute; top: 4px; right: 6px; width: 32px; height: 32px; border: 0; background: none; font-size: 1.3rem; color: var(--ink2); cursor: pointer; }
  .pv-h { margin: 0 30px 6px 0; display: grid; } .pv-h b { font: 800 1.2rem/1.15 var(--font-display); } .pv-h span { font-size: 0.8rem; color: var(--ink2); }
  .pv-f { margin: 0 0 4px; font-size: 0.88rem; line-height: 1.35; } .pv-k { display: block; font: 700 0.64rem var(--font-body); letter-spacing: 0.09em; text-transform: uppercase; color: var(--ink2); }
  .pv-j { margin: 0 0 10px; font-size: 0.78rem; color: var(--ink2); }
  .pv-acts { display: flex; gap: 8px; flex-wrap: wrap; } .pv-acts .btn { min-height: 38px; padding: 0 14px; font-size: 0.88rem; }
  .pv-acts [aria-pressed="true"] { background: #123B38; color: #fff; border-color: #123B38; }
  .rk-cmp-hint { margin: 14px 0 0; font-size: 0.88rem; color: var(--ink2); } .rk-cmp-hint[hidden] { display: none; }
  .rk-table li { display: flex; align-items: stretch; border-bottom: 1px solid var(--line); } .rk-table li > a { flex: 1; min-width: 0; border-bottom: 0; }
  .rk-add { flex: none; align-self: center; margin: 0 2px 0 6px; min-height: 34px; padding: 0 12px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font: 600 0.8rem var(--font-body); white-space: nowrap; cursor: pointer; }
  .rk-add[aria-pressed="true"] { background: #123B38; border-color: #123B38; color: #fff; }
  .rk-tray { position: fixed; left: 12px; right: 12px; bottom: max(12px, env(safe-area-inset-bottom)); max-width: 560px; margin: 0 auto; z-index: 950; display: flex; align-items: center; gap: 10px; padding: 8px 8px 8px 16px; border-radius: 999px; background: #123B38; color: #fff; box-shadow: 0 10px 28px -10px rgba(0,0,0,0.5); }
  .rk-tray[hidden], .rk-tray.away { display: none; }
  .rk-tray { transition: opacity .18s ease, transform .18s ease; } .rk-tray.moving { opacity: 0; transform: translateY(14px); pointer-events: none; }
  .tm-s { display: none; }
  @media (max-width: 600px) { .rk-tray { right: 62px; margin: 0; } .tm-l { display: none; } .tm-s { display: inline; } .rk-tray:has(.tr-more) { padding-right: 8px; } .rk-tray:has(.tr-more) .tr-n { flex: 0 1 auto; } .rk-tray:has(.tr-more) .tr-more { flex: 1; color: #cfe0da; font-size: 0.86rem; } } .tr-n { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 0.88rem; } .tr-more { font-size: 0.8rem; color: #cfe0da; white-space: nowrap; }
  .rk-tray .btn { min-height: 36px; padding: 0 14px; background: #8fd3bf; border-color: #8fd3bf; color: #0b2624; font-size: 0.88rem; white-space: nowrap; }
  .tr-x { width: 34px; height: 34px; border: 0; border-radius: 50%; background: rgba(255,255,255,0.12); color: #fff; font-size: 1.1rem; cursor: pointer; flex: none; }
  .rk-side[hidden] { display: none; } .rk-side-key { margin: 6px 0 0; font-size: 0.8rem; color: var(--ink2); } .rk-side-key[hidden] { display: none; }
  .sd-pos { display: none; margin: 0 0 2px; font: 700 0.68rem var(--font-body); letter-spacing: 0.08em; color: var(--ink2); }
  .sd-b { font-style: normal; color: #0E7A55; font-size: 0.72em; }
  .sd-m div { display: grid !important; grid-template-columns: minmax(0, 1fr) auto; gap: 2px 10px !important; } .sd-m .sd-rb { grid-column: 1 / -1; display: block; height: 4px; border-radius: 2px; background: var(--surface2); overflow: hidden; } .sd-m .sd-rb i { display: block; height: 100%; background: #9FB7AE; }
  .sd-m div.is-best dd { color: #0E5A52; } .sd-m div.is-best .sd-rb i { background: #0E7A55; } .sd-ix.is-best .sd-ixv { color: #0E5A52; }
  .sd-m { align-content: start; } .sd-find { height: 3.15em; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; } .sd-sub { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .sd-ix { min-height: 58px; align-items: center !important; } .sd-m div { height: 44px; align-content: center; } .sd-m dd, .sd-m dt { line-height: 1.25; } .sd-b { line-height: 1; vertical-align: 1px; } .sd-card h3 { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .sd-open { display: inline-block; margin-top: 8px; font-weight: 700; font-size: 0.88rem; color: #0E5A52; }
  @media (max-width: 600px) {
    .lz-col { display: inline-grid; place-items: center; }
    .lib-map .lib-bg { display: none; } .lib-map.show-bg .lib-bg { display: flex; position: absolute; top: 10px; left: 10px; margin: 0; padding: 6px 10px; border-radius: 999px; background: rgba(255,255,255,0.92); box-shadow: 0 1px 6px rgba(0,0,0,0.2); z-index: 4; }
    .lib-map .lib-key { position: absolute; left: 8px; bottom: 8px; order: 0; flex: none; width: auto; max-width: calc(100% - 16px); gap: 4px 12px; padding: 5px 10px; border: 0; border-radius: 999px; background: rgba(255,255,255,0.92); font-size: 0.72rem; color: #24302D; box-shadow: 0 1px 5px rgba(0,0,0,0.2); }
    .lib-map .lib-key .k-dot { width: 9px; height: 9px; } .lib-map .lib-key .k-grp { width: 18px; height: 18px; font-size: 0.62rem; }
    .lib-map { margin-bottom: 14px; }
    .filters[role="group"] { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; margin-inline: calc(-1 * var(--gut, 16px)); padding-inline: var(--gut, 16px); } .filters[role="group"]::-webkit-scrollbar { display: none; } .filters[role="group"] .chip, .filters[role="group"] .eyebrow { flex: none; }
    .rk-add span { display: none; } .rk-add { min-width: 36px; padding: 0 10px; font-size: 0.95rem; }
    .rk-side-cards { display: flex !important; gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory; scroll-padding-inline: var(--gut, 16px); margin-inline: calc(-1 * var(--gut, 16px)); padding: 4px var(--gut, 16px) 10px; scrollbar-width: none; }
    .rk-side-cards::-webkit-scrollbar { display: none; }
    .sd-card { flex: 0 0 84%; scroll-snap-align: start; } .sd-pos { display: block; }
    .rk-side-top { gap: 8px; } .rk-side-add input { min-width: 0; width: 100%; }
  }
  /* Place profile: identity and map first, the finding to start with, the next action, depth in tabs */
  .pf-head { position: relative; overflow: hidden; isolation: isolate; }
  .pf-head:has(> .pf-port) { background-image: none !important; background-color: var(--deep, #123B38); }
  .pf-port { position: absolute; inset: 0; z-index: -1; width: 100%; height: 100%; object-fit: cover; object-position: center; opacity: 0.62; -webkit-mask-image: linear-gradient(90deg, transparent 0%, rgba(0,0,0,0.35) 30%, #000 70%); mask-image: linear-gradient(90deg, transparent 0%, rgba(0,0,0,0.35) 30%, #000 70%); }
  @media (min-width: 761px) { .pf-port { left: auto; width: 62%; } }
  .pf-head::after { content: ""; position: absolute; inset: 0; z-index: -1; pointer-events: none; background: linear-gradient(90deg, rgba(18,59,56,0.94) 0%, rgba(18,59,56,0.7) 45%, rgba(18,59,56,0.15) 100%); }
  .pf-head .pf-now { min-width: 0; display: grid; grid-template-columns: auto 1fr; align-items: center; gap: 0 12px; padding: 10px 14px; border-radius: 16px; background: rgba(8,30,28,0.45); -webkit-backdrop-filter: blur(6px); backdrop-filter: blur(6px); }
  .pf-head .pf-now-main { grid-row: span 2; } .pf-head .pf-temp { font-size: 2.4rem; } .pf-head .pf-sky { margin: 0; font-size: 0.92rem; } .pf-head .pf-meta { margin: 2px 0 0; font-size: 0.78rem; }
  .pf-head .pf-now .mp-units { grid-column: 1 / -1; margin-top: 8px; } .pf-head .pf-now .mp-units .chip { min-height: 28px; padding: 0 10px; font-size: 0.78rem; }
  .pf-actions .btn { min-height: 40px; }
  .pf-weekw { margin: 24px 0 8px; } .pf-weekh { font-size: 1rem; margin: 0 0 8px; }
  .pf-weekw .pf-week { margin: 0; padding: 12px; border: 1px solid var(--line); border-radius: 14px; background: var(--surface); } .pf-weekw .pf-week li, .pf-weekw .pf-week .pw-d, .pf-weekw .pf-week b { color: var(--ink); } .pf-weekw .pf-week .pw-r { color: #1d5fa6; }
  .pf-lead { margin: 28px 0 0; padding: 22px 22px 20px; border-radius: 20px; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 12px 32px -22px rgba(18,59,56,0.4); position: relative; }
  .pf-lead::before { content: ""; position: absolute; left: 0; top: 22px; bottom: 22px; width: 4px; border-radius: 0 4px 4px 0; background: #C8693A; }
  .pfl-k { margin: 0 0 6px; font: 700 0.7rem var(--font-body); letter-spacing: 0.09em; text-transform: uppercase; color: #A4502A; }
  .pf-lead h2 { margin: 0 0 10px; font-size: clamp(1.35rem, 3.6vw, 1.85rem); line-height: 1.15; letter-spacing: -0.02em; } 
  .pfl-who { margin: 0 0 8px; font: 600 clamp(1.05rem, 2.6vw, 1.2rem)/1.4 var(--font-body); color: var(--ink); }
  .pfl-what { margin: 0 0 12px; color: var(--ink2); line-height: 1.5; font-size: 0.95rem; max-width: 70ch; }
  .pfl-news { margin: 0 0 14px; font-size: 0.9rem; } .pfl-news a { color: var(--ink); }
  .pfl-gap { margin: -4px 0 12px; color: var(--ink2); font-size: 0.82rem; line-height: 1.4; } .pfl-gap a { color: var(--ink); }
  .pfl-acts { display: flex; flex-wrap: wrap; gap: 10px; }
  .pf-next { margin: 28px 0 0; } .pf-next h2 { font-size: clamp(1.3rem, 3.4vw, 1.7rem); margin: 0 0 12px; }
  .pfn-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 250px), 1fr)); gap: 12px; }
  .pfn-c { display: grid; align-content: start; gap: 6px; padding: 16px; border-radius: 16px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); text-decoration: none; text-align: left; font: inherit; cursor: pointer; transition: border-color .15s, transform .15s; }
  .pfn-c:hover { border-color: #0E5A52; transform: translateY(-1px); }
  .pfn-c b { font-size: 1.05rem; line-height: 1.3; } .pfn-d { color: var(--ink2); font-size: 0.88rem; line-height: 1.45; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
  .pfn-k { font: 700 0.68rem var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink2); } .pfn-k em { font-style: normal; color: #8A5A12; }
  .pfn-go { margin-top: 4px; font-weight: 700; font-size: 0.88rem; color: #0E5A52; }
  .pfn-lead { background: #123B38; border-color: #123B38; color: #fff; } .pfn-lead .pfn-d { color: #cfe0da; } .pfn-lead .pfn-k { color: #8fd3bf; } .pfn-lead .pfn-k em { color: #F2D7A0; } .pfn-lead .pfn-go { color: #8fd3bf; }
  .pfn-more { margin: 12px 0 0; font-size: 0.9rem; color: var(--ink2); } .pfn-more a { color: var(--ink); }
  .pf-tabs { position: sticky; top: 0; z-index: 900; display: flex; gap: 4px; margin: 36px calc(-1 * var(--gut, 16px)) 0; padding: 8px var(--gut, 16px); overflow-x: auto; scrollbar-width: none; background: color-mix(in srgb, var(--bg) 94%, transparent); -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px); border-bottom: 1px solid var(--line); }
  .pf-tabs::-webkit-scrollbar { display: none; }
  .pf-tabs button { flex: none; min-height: 40px; padding: 0 14px; border: 0; border-radius: 999px; background: transparent; color: var(--ink2); font: 600 0.92rem var(--font-body); cursor: pointer; white-space: nowrap; }
  .pf-tabs button[aria-selected="true"] { background: #123B38; color: #fff; } .pf-tabs button[hidden] { display: none; }
  .pf-tp[hidden] { display: none; } .pf-tp > .sect:first-child, .pf-tp > section:first-child { margin-top: 18px; }
  @media (max-width: 760px) {
    #here .qs-or { display: none; } #here .qs { margin-bottom: 8px; } #here .here-layers { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; margin-bottom: 10px; } #here .here-layers .chip { flex: none; }
    #here .sect-top p { font-size: 0.92rem; } .here-card { padding: 12px 14px !important; } .here-hint { font-size: 0.88rem; margin: 0; }
    .pf-head { padding-block: 18px 16px; } .pf-head-in { gap: 14px; } .pf-h { margin: 4px 0 4px; font-size: 2.3rem; } .pf-where { margin: 0 0 10px; font-size: 0.9rem; }
    .pf-head:has(> .pf-port) { padding-top: 0; } .pf-port { position: relative; z-index: 0; display: block; inset: auto; width: 100vw; max-width: none; height: auto; aspect-ratio: 2 / 1; margin: 0 0 14px 50%; transform: translateX(-50%); opacity: 1; -webkit-mask-image: linear-gradient(180deg, #000 72%, transparent); mask-image: linear-gradient(180deg, #000 72%, transparent); }
    .pf-head::after { display: none; }
    .pf-head .pf-now { width: 100%; } .pf-head .pf-temp { font-size: 2rem; }
    .pf-actions { gap: 8px; } .pf-actions .btn { min-height: 38px; padding: 0 14px; font-size: 0.9rem; }
    .pf-lead { padding: 18px 16px 16px 20px; margin-top: 20px; }
  }
  .pf-head.local { background-image: var(--mark), linear-gradient(var(--deep, #123B38), var(--deep, #123B38)); background-repeat: no-repeat; background-position: right 3% center, 0 0; background-size: auto 92%, cover; }
  @media (max-width: 760px) { .pf-head.local { background-image: linear-gradient(rgba(18,59,56,.82), rgba(18,59,56,.82)), var(--mark), linear-gradient(var(--deep, #123B38), var(--deep, #123B38)); background-position: 0 0, right -70px bottom 10px, 0 0; background-size: cover, auto 70%, cover; } }
  .pf-kick { margin: 0 0 4px; font: 600 0.82rem var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; color: var(--city, #8fd3bf); }
  .pf-local { margin: 26px 0 8px; padding-bottom: 18px; border-bottom: 1px solid var(--line); } .pf-local h2 { font: 800 1.45rem var(--font-display); margin: 0 0 12px; }
  .pfl-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; } @media (max-width: 760px) { .pfl-grid { grid-template-columns: 1fr; } }
  .pfl-c { padding-top: 10px; border-top: 3px solid #4F8DB5; } .pfl-c.k-food { border-top-color: #C9A227; } .pfl-c.k-nature { border-top-color: #4F8A4B; }
  .pfl-c b { display: flex; gap: 8px; align-items: baseline; font: 750 1.02rem/1.3 var(--font-display); } .pfl-c b i { font-style: normal; color: var(--ink2); } .pfl-c p { margin: 6px 0; font-size: 0.92rem; line-height: 1.5; color: var(--ink2); }
  .pfl-src { font-size: 0.76rem; color: var(--ink2); } .pfl-src a { color: var(--accent); }
  .pfl-areas { margin: 16px 0 0; font-size: 0.88rem; line-height: 1.7; color: var(--ink); } .pfl-areas span { font-weight: 700; margin-right: 6px; } .pfl-areas i { color: var(--ink2); font-style: normal; }
  .nw2-tag b { font-weight: 700; } .lb-now .nw2-tag b { color: #A04A28 !important; } .lb-decide .nw2-tag b { color: #5B4B8A !important; } .lb-progress .nw2-tag b { color: var(--accent) !important; }
  .nw2-why { display: block; font-size: 0.84rem; line-height: 1.5; color: var(--ink2); margin-top: 2px; padding: 9px 11px; border-radius: 8px; background: var(--surface2); } .nw2-why b { color: var(--ink); font-weight: 700; } .nw2-why a { color: var(--accent); font-weight: 600; white-space: nowrap; }
  .nw2-pic { display: block; margin: 0 0 6px; text-decoration: none; } .nw2-frame { position: relative; display: block; aspect-ratio: 16 / 8; border-radius: 10px; overflow: hidden; border: 1px solid var(--line); background: #E9E3D3; }
  .nw2-frame img { position: absolute; inset: 0; display: block; width: 100%; height: 100%; object-fit: cover; }
  .nw2-chip { position: absolute; left: 10px; top: 10px; display: inline-flex; align-items: center; gap: 8px; padding: 4px 10px; border-radius: 999px; background: rgba(255,255,255,0.94); color: #24302D; font: 600 0.75rem var(--font-body); box-shadow: 0 1px 5px rgba(0,0,0,0.18); }
  .nw2-ramp { width: 40px; height: 8px; border-radius: 4px; } .nw2-ramp-flood { background: linear-gradient(90deg, #96CDE8, #4A96D2, #2468B8); } .nw2-ramp-heat { background: linear-gradient(90deg, #FFDE80, #F28C28, #C4341E, #801028); }
  .nw2-cap { display: block; margin-top: 6px; font-size: 0.8rem; line-height: 1.4; color: var(--ink2); }
  .c4-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; } .c4-grid .c4-card .nw2-cap { min-height: 3.2em; } .c4-grid .c4-card .c4-now { display: block; margin-top: 4px; font-style: italic; }
  @media (max-width: 980px) { .c4-grid { grid-template-columns: 1fr 1fr; } }
  @media (max-width: 560px) { .c4-grid { grid-template-columns: 1fr; } }
  .pf-allpj { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 18px; margin: 16px 0 6px; } .pf-allpj-w { color: var(--accent); font-weight: 600; }
  .pj-only { margin: 0 0 12px; padding: 10px 14px; border-radius: 10px; background: var(--surface2); } .pj-only a { color: var(--accent); font-weight: 600; margin-left: 6px; }
  .gi-ways { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin: 0 0 18px; } @media (max-width: 860px) { .gi-ways { grid-template-columns: 1fr 1fr; } } @media (max-width: 480px) { .gi-ways { grid-template-columns: 1fr; } }
  .gi-w { display: grid; gap: 3px; text-align: left; padding: 12px 14px; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); color: var(--ink); text-decoration: none; font: inherit; cursor: pointer; } .gi-w:hover { border-color: var(--accent); } .gi-w b { color: var(--accent); } .gi-w span { font-size: 0.85rem; color: var(--ink2); line-height: 1.4; }
  .pjc-who { font-size: 0.82rem; color: var(--ink2); margin-top: 4px; } .pjc-who i { font-style: normal; font-weight: 700; color: var(--ink); } .pjc-links .linkbtn { color: var(--accent); font-weight: 600; font-size: inherit; }
  .story-go { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 18px; } .story-alt { color: var(--accent); font-weight: 700; }
  .hs-all { align-self: center; margin-left: 4px; color: #fff; font-weight: 700; text-decoration: underline; text-underline-offset: 3px; white-space: nowrap; }
  .story { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: 34px; align-items: center; }
  .story-img img { display: block; width: 100%; max-height: 600px; object-fit: contain; }
  .story-txt h2 { font: 800 clamp(1.8rem, 3.6vw, 2.6rem)/1.08 var(--font-display); margin: 6px 0 12px; } .story-txt > p { font-size: 1.05rem; line-height: 1.55; color: var(--ink2); max-width: 36rem; } .story-txt .hero3-kick { color: var(--accent); }
  .story-pj { list-style: none; margin: 18px 0 22px; padding: 0; display: grid; gap: 10px; } .story-pj li { display: grid; gap: 2px; padding-left: 12px; border-left: 3px solid var(--accent); } .story-pj a { font-weight: 700; color: var(--ink); } .story-pj span { font-size: 0.88rem; color: var(--ink2); }
  @media (max-width: 820px) { .story { grid-template-columns: 1fr; gap: 18px; } }
  .hs-try { margin: 14px 0 0; color: #a9c6bd; font-size: 1rem; display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; }
  .hs-tl { color: #fff; font-weight: 600; }
  .hs-chip { display: inline-flex; align-items: center; padding: 4px 12px; border-radius: 999px; border: 1px solid rgba(255,255,255,0.35); color: #fff !important; text-decoration: none; margin-right: 6px; }
  .hs-chip:hover { background: rgba(255,255,255,0.12); }
  @media (max-width: 560px) { .band-deep .doors a.door-places { display: none; } .door { min-height: 0; } }
  .q-lead { font-size: 1.05rem; padding: 14px 20px; box-shadow: 0 2px 0 rgba(15,47,87,0.18); }
  .qs-or { color: var(--ink2); font-size: 0.9rem; }
  .doors-link { margin: 16px 0 0; color: #cfe0da; font-size: 0.95rem; max-width: 60rem; } .doors-link span { color: #8fd3bf; font-size: 1.1rem; margin-right: 6px; }
  .mp-add { margin: 0 0 20px; } .mp-search { max-width: 34rem; }
  .mp-near { margin: 10px 0 0; font-size: 0.9rem; color: var(--ink2); } .mp-near .linkbtn { color: var(--accent); font-weight: 600; } .mp-near a { color: var(--accent); }
  #mine-h:focus { outline: none; }
  .mp { padding-top: 40px; }
  .mp-units { display: inline-flex; gap: 6px; } .mp-units .chip { min-height: 32px; padding: 0 12px; font-size: 0.85rem; }
  .mp-empty { padding: 22px; border-radius: 18px; border: 1.5px dashed var(--line); color: var(--ink2); } .mp-empty p { margin: 0 0 14px; }
  .mp-pop { display: flex; flex-wrap: wrap; gap: 8px; }
  .mp-err { color: var(--ink2); }
  /* ---- Headlines with a tone: risk, progress or update */
  .nw2-grid { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 0 28px; border-top: 2px solid var(--ink); }
  .nw2-list { list-style: none; margin: 0; padding: 0; border-top: 2px solid var(--ink); max-width: 52rem; }
  .nw2 { display: grid; gap: 5px; padding: 16px 0; border-bottom: 1px solid var(--line); align-content: start; flex: 1 1 250px; }
  .nw2-tag { font: 500 0.72rem var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink2); }
  .nw2-tag b { font-weight: 700; color: #6b7280; }
  .tone-concern .nw2-tag b { color: var(--warm, #C0603A); } .tone-gain .nw2-tag b { color: #2f7a4a; } .tone-update .nw2-tag b { color: #2E6E8E; }
  .nw2-h { font: 700 1.05rem/1.32 var(--font-display); color: var(--ink); text-decoration: none; } .nw2-h:hover { text-decoration: underline; }
  .nw2-m { font-size: 0.8rem; color: var(--ink2); } .nw2-m a { color: var(--accent); font-weight: 600; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .tone-gain .nw2-tag b { color: #7fd39b; } :root:not([data-theme="light"]) .tone-update .nw2-tag b { color: #8cc3e6; } }
  /* ---- The Lab band */
  .pro-band-in { display: flex; flex-wrap: wrap; gap: 20px 40px; align-items: end; justify-content: space-between; }
  .pro-band-in > div:first-child { max-width: 44rem; } .pro-band h2 { font-size: clamp(1.7rem, 4vw, 2.4rem); margin: 0 0 10px; }
  .pro-band p { color: #cfe0da; margin: 0; line-height: 1.55; }
  .pro-band .btn:not(.ghost-inv) { background: #8fd3bf; color: #0b2624; border-color: #8fd3bf; }
  .pro-band-go { display: flex; flex-wrap: wrap; gap: 10px; }
  /* ---- City profile */
  .pf-head { padding-block: 28px 22px; }
  .pf-head-in { display: flex; flex-wrap: wrap; gap: 24px 48px; justify-content: space-between; align-items: end; }
  .pf-back { font-size: 0.85rem; color: #a9c6bd !important; text-decoration: none; } .pf-back:hover { color: #fff !important; }
  .pf-h { color: #fff; font-size: clamp(2.4rem, 6vw, 4rem); line-height: 1; letter-spacing: -0.035em; margin: 10px 0 8px; }
  .pf-where { margin: 0 0 18px; color: #b9cfc8; }
  .pf-actions { display: flex; flex-wrap: wrap; gap: 10px; }
  .pf-actions .btn:not(.ghost-inv) { background: #8fd3bf; color: #0b2624; border-color: #8fd3bf; }
  .pf-actions .btn[aria-pressed="true"] { background: #fff; border-color: #fff; }
  .pf-now { min-width: 240px; }
  .pf-now-main { display: flex; align-items: center; gap: 10px; color: #fff; }
  .pf-temp { font: 800 clamp(3rem, 8vw, 4.4rem)/1 var(--font-display); letter-spacing: -0.03em; font-variant-numeric: tabular-nums; }
  .pf-sky { margin: 6px 0 2px; color: #fff; font-weight: 600; } .pf-meta { margin: 0 0 10px; font-size: 0.85rem; color: #b9cfc8; }
  .pf-now .mp-units .chip { background: transparent; color: #fff; border-color: rgba(255,255,255,0.4); } .pf-now .mp-units .chip[aria-pressed="true"] { background: #fff; color: #0b2624; border-color: #fff; }
  .pf-wait { color: #b9cfc8; }
  .pf-week { list-style: none; margin: 22px 0 0; padding: 14px 0 0; border-top: 1px solid rgba(255,255,255,0.18); display: grid; grid-template-columns: repeat(7, minmax(64px, 1fr)); gap: 8px; overflow-x: auto; }
  .pf-week li { display: grid; justify-items: center; gap: 4px; font-size: 0.82rem; color: #cfe0da; }
  .pf-week .pw-d { font-weight: 600; color: #fff; } .pf-week b { color: #fff; } .pf-week .pw-r { font-size: 0.72rem; color: #9cc8ec; min-height: 1em; }
  .pf-alerts { display: grid; gap: 8px; margin-top: 18px; }
  .pf-alert { margin: 0; padding: 12px 16px; border-radius: 12px; background: #F3E3C4; color: #4a3008; line-height: 1.45; }
  .pf-alert.al-rain, .pf-alert.al-storm { background: #D7E7F3; color: #0f2f57; } .pf-alert.al-heat { background: #F7D9CB; color: #5e1f08; }
  .pf-alert b { margin-right: 6px; }
  .pf-jump { display: flex; flex-wrap: wrap; gap: 6px 20px; padding: 18px 0 0; font-size: 0.88rem; }
  .pf-jump a { color: var(--ink2); text-decoration: none; font-weight: 600; } .pf-jump a:hover { color: var(--ink); text-decoration: underline; }
  .pf-sec { padding-block: 48px 8px; scroll-margin-top: 12px; }
  .pf-press, .pf-tied { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 14px; }
  .pfp { background: var(--surface); border-radius: 16px; padding: 18px 20px; border-top: 4px solid var(--warm, #C0603A); }
  .pfp-k { font: 600 0.72rem var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; color: var(--warm, #C0603A); }
  .pfp h3 { font-size: 1.35rem; margin: 6px 0 8px; } .pfp-what { margin: 0 0 8px; font-weight: 500; line-height: 1.5; } .pfp-who { margin: 0; color: var(--ink2); font-size: 0.92rem; line-height: 1.5; }
  .pft { background: var(--surface); border-radius: 16px; padding: 18px 20px; }
  .pft-n { display: block; font: 800 2.1rem/1.05 var(--font-display); letter-spacing: -0.02em; margin: 6px 0 8px; color: var(--deep, #123B38); }
  .pft p { margin: 0; color: var(--ink2); line-height: 1.5; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .pft-n { color: var(--accent); } }
  .pf-ready { display: grid; grid-template-columns: minmax(180px, 240px) minmax(0, 1fr); gap: 20px 40px; align-items: start; background: var(--surface); border-radius: 18px; padding: 22px; }
  @media (max-width: 640px) { .pf-ready { grid-template-columns: 1fr; } }
  .pfr-score { display: grid; gap: 4px; justify-items: start; } .pfr-score b { font: 800 4rem/1 var(--font-display); letter-spacing: -0.03em; } .pfr-score > span:not(.eyebrow):not(.rk-pj) { color: var(--ink2); }
  .pfr-bars { display: grid; gap: 12px; }
  .pf-bar { display: grid; grid-template-columns: minmax(120px, 11rem) minmax(0, 1fr) 2.5rem; gap: 12px; align-items: center; }
  .pf-bar-l { font-size: 0.92rem; } .pf-bar b { text-align: right; font-variant-numeric: tabular-nums; }
  .pf-bar-t { height: 8px; border-radius: 4px; background: var(--surface2); overflow: hidden; } .pf-bar-t i { display: block; height: 100%; background: var(--accent); border-radius: 4px; }
  .pf-proj { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }
  .pf-proj .pjc { display: grid; gap: 6px; padding: 14px 16px; } .pf-proj .pjc b { font: 700 1.08rem/1.3 var(--font-display); } .pf-proj .pjc-links { padding: 4px 0 0; }
  .pf-add { display: flex; flex-wrap: wrap; gap: 14px 28px; align-items: center; justify-content: space-between; margin-top: 16px; padding: 18px 20px; border-radius: 16px; border: 1.5px dashed var(--line); }
  .pf-add p { margin: 0; max-width: 46rem; color: var(--ink2); line-height: 1.5; } .pf-add b { color: var(--ink); }
  .pf-proj .pjc { padding: 0 0 14px; overflow: hidden; align-content: start; } .pf-proj .pjc > :not(.pjc-pic) { margin-left: 16px; margin-right: 16px; } .pf-proj .pjc > .pjc-st { margin-top: 14px; }
  .pjc-pic { position: relative; margin: 0 0 6px; aspect-ratio: 16 / 8.5; background: var(--surface2); } .pjc-pic img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .pjc-pic figcaption { position: absolute; right: 8px; top: 12px; font-size: 0.7rem; color: #fff; background: rgba(20,24,22,.62); padding: 2px 7px; border-radius: 6px; } .pjc-pic .pjc-st { position: absolute; left: 10px; top: 10px; background: #fff; color: var(--pc); padding: 3px 9px; border-radius: 999px; font-size: 0.78rem; }
  .pf-proj .pjc .pjc-who { font-size: 0.88rem; margin-top: 0; } .pf-proj .pjc .pjc-area { font-size: 0.9rem; }
  .pjc-act { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 14px; margin-top: 4px; } .pjc-act .back-btn { order: -2; } .pjc-act .back-n { order: -1; font-size: 0.82rem; color: var(--ink2); } .pjc-act .back-n { display: none; } .pjc-act .pjc-q { color: var(--ink2); font-weight: 600; font-size: 0.86rem; text-decoration: underline; text-underline-offset: 3px; text-decoration-color: var(--line); } .pjc-act .pjc-q:hover { color: var(--accent); }
  .pjc-more { font-size: 0.88rem; color: var(--ink2); line-height: 1.5; border-top: 1px solid var(--line); padding-top: 8px; margin-top: 4px; } .pjc-more summary { cursor: pointer; font-weight: 700; color: var(--ink); padding: 4px 0; } .pjc-more > div { display: grid; gap: 8px; padding-top: 6px; } .pjc-more .pjc-links { padding: 0; }
  .pjc-act .back-n:empty, .pjc-act [hidden] { display: none; }
  .pjc-next .linkbtn { color: var(--accent); font-weight: 600; font-size: inherit; }
  #pj-list .pjc { display: grid; grid-template-columns: minmax(0,1fr) auto; } #pj-list .pjc > :not(.pjc-thumb) { grid-column: 1 / -1; } #pj-list .pjc > .pjc-go { grid-column: 1; grid-row: 1; min-width: 0; } #pj-list .pjc-thumb { grid-column: 2; grid-row: 1; width: 112px; height: 84px; object-fit: cover; border-radius: 10px; margin: 12px 14px 0 0; }
  #pj-list .pjc-more { margin: 4px 16px 0; } #pj-list .pjc-next { font-size: 0.84rem; } @media (max-width: 420px) { #pj-list .pjc-thumb { width: 84px; height: 70px; } }
  /* "What would make this place better?" */
  .pp-cta { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px 20px; padding: 16px 18px; margin: 0 0 14px; border-radius: 14px; background: var(--deep, #123B38); color: #fff; }
  .pp-cta b { display: block; font: 700 1.2rem/1.3 var(--font-display); margin-bottom: 4px; } .pp-cta > div > span { font-size: 0.92rem; opacity: .9; line-height: 1.45; } .pp-cta b span { font: inherit; opacity: 1; } .pp-cta > div { flex: 1 1 320px; }
  .pp-cta .btn { background: #8fd3bf; color: #0b2624; border-color: #8fd3bf; white-space: nowrap; }
  .pp-steps { display: flex; gap: 6px; list-style: none; margin: 0; padding: 4px 22px 8px; counter-reset: s; }
  .pp-steps li { flex: 1; counter-increment: s; font-size: 0.78rem; font-weight: 600; color: var(--ink2); padding-top: 8px; border-top: 3px solid var(--line); } .pp-steps li::before { content: counter(s) " · "; }
  .pp-steps li.on { color: var(--ink); border-color: var(--accent); } .pp-steps li.done { border-color: color-mix(in srgb, var(--accent) 45%, var(--line)); }
  .pp-in { width: 100%; font: inherit; font-size: 1.05rem; padding: 12px 14px; border: 1px solid var(--line); border-radius: 10px; background: var(--bg, #fff); color: inherit; margin-bottom: 8px; }
  .pp-dlg textarea { width: 100%; font: inherit; padding: 10px 12px; border: 1px solid var(--line); border-radius: 10px; background: var(--bg, #fff); color: inherit; }
  .pp-ex { font-size: 0.85rem; color: var(--ink2); line-height: 2; margin: 6px 0 0; } .pp-ex button { font: inherit; font-size: 0.85rem; padding: 3px 10px; margin: 0 2px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); cursor: pointer; }
  .pp-where { display: grid; gap: 6px; margin-bottom: 10px; } .pp-where label { display: flex; gap: 10px; align-items: center; padding: 11px 12px; border: 1px solid var(--line); border-radius: 12px; cursor: pointer; font-weight: 600; } .pp-where label:has(input:checked) { border-color: var(--accent); box-shadow: inset 0 0 0 1px var(--accent); }
  .pp-map { height: 260px; border-radius: 12px; overflow: hidden; border: 1px solid var(--line); }
  .pp-note { font-size: 0.85rem; color: var(--ink2); margin: 8px 0 0; line-height: 1.45; } .pp-note .linkbtn { color: var(--accent); font-weight: 700; font-size: inherit; }
  .pp-none { padding: 12px 14px; border-radius: 10px; background: var(--surface); margin: 0; }
  .pp-rel { display: grid; gap: 3px; padding: 12px 14px; border: 1px solid var(--line); border-radius: 12px; margin-top: 8px; } .pp-rel.on { border-color: var(--accent); box-shadow: inset 0 0 0 1px var(--accent); }
  .pp-k { font-size: 0.72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--ink2); } .pp-rel b { font-size: 1rem; } .pp-m { font-size: 0.85rem; color: var(--ink2); }
  .pp-acts { display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: center; margin-top: 6px; } .pp-acts a { font-size: 0.85rem; font-weight: 600; color: var(--accent); }
  .pp-act { font: 600 0.85rem var(--font-body); padding: 6px 12px; border-radius: 999px; border: 1.5px solid var(--accent); background: none; color: var(--accent); cursor: pointer; } .pp-act.on { background: var(--accent); color: #fff; }
  .pf-ideas { margin-top: 22px; } .pfi-h { font-size: 1.15rem; margin: 0 0 10px; } .pfi-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }
  .pfi { display: grid; gap: 6px; align-content: start; padding: 14px 16px; background: var(--surface); border-radius: 14px; border-left: 4px solid #C0542C; } .pfi b { font: 700 1.05rem/1.3 var(--font-display); }
  .pfi-m { font-size: 0.85rem; color: var(--ink2); } .pfi-m .linkbtn { color: var(--accent); font-weight: 600; font-size: inherit; } .pfi-why { margin: 0; font-size: 0.92rem; line-height: 1.45; }
  .pfi-j { font-size: 0.85rem; } .pfi-j summary { cursor: pointer; font-weight: 600; } .pfi-j ul { margin: 6px 0 0; padding-left: 18px; color: var(--ink2); }
  .pfi-l { font-size: 0.85rem; color: var(--ink2); } .pfi-l a { color: var(--accent); font-weight: 600; } .pfi-n { font-size: 0.85rem; color: var(--ink2); }
  .ib-note { font-size: .9rem; color: var(--ink2); max-width: 60rem; } .ib-l { display: grid; gap: 4px; font-weight: 600; font-size: .85rem; margin: 8px 0; } .ib-in { font: inherit; font-weight: 400; padding: 8px 10px; border: 1px solid var(--line); border-radius: 8px; width: 100%; } .ib-meta { font-size: .85rem; color: var(--ink2); } .ib-ok { display: flex; gap: 8px; font-size: .85rem; align-items: center; }
  .ib-steps { margin: 6px 0; padding-left: 18px; font-size: .9rem; } .ib-stepform { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 8px; align-items: center; margin-top: 8px; }
  .pfi-by { font-size: 0.85rem; color: var(--ink); } .pp-ok { display: flex; gap: 10px; align-items: flex-start; margin-top: 10px; font-size: 0.9rem; line-height: 1.45; cursor: pointer; } .pp-ok input { margin-top: 3px; width: 18px; height: 18px; flex: none; accent-color: var(--accent); }
  .vx-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px 22px; align-items: start; }
  .vx-sec h3 { font-size: 0.8rem; letter-spacing: .08em; text-transform: uppercase; color: var(--ink2); margin: 0 0 8px; } .vx-sec ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; }
  .vx-sec li { display: grid; gap: 4px; padding: 12px 14px; background: var(--surface); border-radius: 12px; font-size: 0.92rem; line-height: 1.45; } .vx-sec li b { font: 700 1.02rem/1.3 var(--font-display); }
  .vx-how { color: var(--ink2); font-size: 0.86rem; } .vx-src { font-size: 0.82rem; color: var(--ink2); } .vx-src a { color: var(--accent); font-weight: 600; }
  .vx-none { font-size: 0.9rem; color: var(--ink2); margin: 0; padding: 12px 14px; border: 1px dashed var(--line); border-radius: 12px; } .vx-policy { font-size: 0.84rem; color: var(--ink2); margin: 14px 0 0; max-width: 46rem; }
  /* Jump to section: a slim bar that stays at the top while you scroll; a small menu on phones */
  .jump { position: sticky; top: 0; z-index: 1000; margin: 0 calc(-1 * var(--gut, 16px)); padding: 6px var(--gut, 16px); background: color-mix(in srgb, var(--bg) 92%, transparent); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); border-bottom: 1px solid var(--line); }
  .jump-row { display: flex; gap: 4px 2px; flex-wrap: wrap; } .jump a { padding: 6px 10px; border-radius: 999px; color: var(--ink2); text-decoration: none; font-size: 0.88rem; font-weight: 600; white-space: nowrap; } .jump a:hover, .jump a.on { color: var(--ink); background: var(--surface2); }
  .jump-m { display: none; } .jump-m summary { cursor: pointer; font-weight: 700; font-size: 0.92rem; padding: 6px 2px; list-style: none; } .jump-m summary::after { content: ' ▾'; color: var(--accent); }
  .jump-list { display: grid; padding: 4px 0 8px; } .jump-list a { padding: 10px 8px; border-radius: 10px; font-size: 1rem; }
  [id] { scroll-margin-top: 58px; }
  @media (max-width: 760px) { .jump-row { display: none; } .jump-m { display: block; } }
  .pfi-cols { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; align-items: start; } .pfi-col { display: grid; gap: 10px; } .pp-tg { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; } .pp-tg label { display: inline-flex; align-items: center; gap: 6px; padding: 8px 14px; border: 1.5px solid var(--line); border-radius: 999px; cursor: pointer; font-weight: 600; font-size: 0.92rem; } .pp-tg label:has(input:checked) { border-color: var(--accent); background: var(--accent); color: #fff; } .pp-tg input { position: absolute; opacity: 0; pointer-events: none; }
  .pfi-col h4 { margin: 0; font-size: 0.8rem; letter-spacing: .08em; text-transform: uppercase; color: var(--ink2); }
  .pfi-orgs { display: grid; gap: 6px; margin-top: 6px; } .pfi-ok { font-size: 0.72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--ink2); } .pfi-orgs a { display: grid; gap: 2px; padding: 8px 12px; border: 1px solid var(--line); border-radius: 10px; text-decoration: none; color: var(--ink); font-size: 0.85rem; line-height: 1.4; } .pfi-orgs a span { color: var(--ink2); } .pfi-orgs a:hover b { color: var(--accent); }
  .pfi-add { justify-self: start; color: var(--accent); font-weight: 700; font-size: 0.9rem; }
  .pfi-n { font-size: 0.9rem; font-weight: 700; color: var(--ink); } .pfi-have { font-weight: 700; color: var(--accent); font-size: 0.92rem; }
  .pfi-rule { font-size: 0.85rem; color: var(--ink2); line-height: 1.5; margin: 14px 0 0; max-width: 46rem; } .pfi-rule b { color: var(--ink); }
  .pfi-path { list-style: none; margin: 4px 0 2px; padding: 0; display: grid; gap: 0; }
  .pfi-path li { position: relative; padding: 0 0 8px 20px; font-size: 0.84rem; color: var(--ink2); } .pfi-path li::before { content: ""; position: absolute; left: 3px; top: 4px; width: 9px; height: 9px; border-radius: 50%; border: 2px solid var(--line); background: var(--surface); }
  .pfi-path li:not(:last-child)::after { content: ""; position: absolute; left: 8px; top: 15px; bottom: 0; width: 2px; background: var(--line); }
  .pfi-path li.done::before { background: var(--accent); border-color: var(--accent); } .pfi-path li.done:not(:last-child)::after { background: var(--accent); } .pfi-path li.done > span { color: var(--ink); font-weight: 600; } .pfi-path li.cur > span { font-weight: 800; }
  .pfi-path i { display: block; font-style: normal; } .pfi-path i a { color: var(--accent); } .pfi-path em { display: block; font-style: normal; color: var(--ink); }
  .pfi.wait { border-left-color: var(--line); opacity: .85; } .pfi-w { font-size: 0.8rem; font-weight: 600; color: var(--ink2); }
  .pjc-back { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; padding: 8px 16px 0; } .pf-proj .pjc-back { padding: 6px 0 0; }
  .back-btn { min-height: 36px; padding: 0 16px; font-size: 0.88rem; }
  .back-btn[aria-pressed="true"] { background: transparent; color: var(--accent); border-color: var(--accent); }
  .back-n { font-size: 0.82rem; color: var(--ink2); }
  .nx { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 14px; margin: 14px 0 0; padding-top: 12px; border-top: 1px solid var(--line); font-size: 0.88rem; }
  .nx-k { font: 600 0.68rem var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink2); width: 100%; }
  .nx a { color: var(--accent); font-weight: 600; text-underline-offset: 3px; }
  .pf-tie-how { margin: 12px 0 0 !important; font-weight: 400 !important; font-size: 0.85rem; color: #cfe0da !important; line-height: 1.5; } .pf-tie-how b { color: #fff; }
  .pf-actions .btn.ghost-inv[aria-pressed="true"] { background: #8fd3bf; color: #0b2624; border-color: #8fd3bf; }
  .pfs { grid-column: 1 / -1; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px 32px; margin-top: 8px; padding-top: 20px; border-top: 1px solid var(--line); }
  @media (max-width: 760px) { .pfs { grid-template-columns: 1fr; } }
  .pfs h3 { font-size: 1rem; margin: 0 0 8px; }
  .pfs-map { display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start; } .pfs-map svg { flex: none; } .pfs-key { flex: 1 1 220px; }
  .btn .pf-nm { margin-left: -4px; }
  .pfs-r { fill: var(--surface2); stroke: var(--ink2); stroke-width: 1.2; } .pfs-c { fill: var(--accent); fill-opacity: 0.28; stroke: var(--accent); stroke-width: 1.5; }
  .pfs-key p { margin: 0 0 6px; font-size: 0.88rem; color: var(--ink2); line-height: 1.45; } .pfs-key b { color: var(--ink); }
  .pfs-key i { display: inline-block; width: 12px; height: 12px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; } .k-r { background: var(--surface2); border: 1.2px solid var(--ink2); } .k-c { background: rgba(14,124,102,0.3); border: 1.5px solid var(--accent); }
  .pfs-n { font-size: 0.82rem !important; }
  .pfs-ev ul { margin: 0 0 8px; padding-left: 1.1rem; font-size: 0.88rem; color: var(--ink2); line-height: 1.5; } .pfs-ev li { margin-bottom: 4px; } .pfs-ev b { color: var(--ink); }
  .pfs-ev a { font-size: 0.88rem; font-weight: 600; color: var(--accent); }
  /* Today card and What's here? */
  .today { margin-top: 24px; padding: 20px; border-radius: 18px; background: var(--surface); border: 1px solid var(--line); }
  .today h2 { font-size: 1.4rem; margin: 0 0 12px; }
  .today-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px 24px; }
  @media (max-width: 860px) { .today-grid { grid-template-columns: 1fr; } }
  .td-k { display: block; font: 600 0.7rem var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink2); margin-bottom: 6px; }
  .td-big { margin: 0 0 8px; font-weight: 600; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .td-none { margin: 0 0 6px; color: var(--ink2); font-size: 0.9rem; }
  .td-al { margin: 0 0 8px; padding: 10px 12px; border-radius: 10px; background: #F3E3C4; color: #4a3008; font-size: 0.88rem; line-height: 1.45; }
  .td-al.al-rain, .td-al.al-storm { background: #D7E7F3; color: #0f2f57; } .td-al.al-heat { background: #F7D9CB; color: #5e1f08; }
  .td-al .linkbtn { font-weight: 700; color: inherit; }
  .td-n { margin: 0 0 10px; display: grid; gap: 2px; font-size: 0.9rem; line-height: 1.35; } .td-n a { font-weight: 600; color: var(--ink); }
  .td-t { font-size: 0.72rem; color: var(--ink2); text-transform: uppercase; letter-spacing: 0.05em; }
  .td-n .linkbtn, .td-add { justify-self: start; color: var(--accent); font-weight: 600; font-size: 0.85rem; }
  .here-layers { margin-bottom: 12px; }
  .qs { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; margin: 0 0 12px; }
  .qs-k { font: 600 0.7rem var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink2); }
  .q-btn { font: 600 0.95rem var(--font-body); padding: 10px 16px; border-radius: 999px; border: 0; background: #D7E7F3; color: #0f2f57; cursor: pointer; }
  .q-btn:hover, .q-btn.on { background: #2E6E8E; color: #fff; }
  .q-kick { display: flex; justify-content: space-between; gap: 8px; margin: 0 0 6px; font: 600 0.72rem var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; color: #2E6E8E; }
  .q-dots { display: inline-flex; gap: 4px; } .q-dots i { width: 7px; height: 7px; border-radius: 50%; background: var(--line); } .q-dots i.on { background: #2E6E8E; }
  .here-card p { line-height: 1.5; } .q-note { font-size: 0.8rem; color: var(--ink2); }
  .q-linelabel { background: #123B38; color: #fff; border: 0; border-radius: 8px; padding: 6px 10px; font: 500 12px/1.35 var(--font-body); max-width: 230px; white-space: normal; box-shadow: 0 2px 8px rgba(0,0,0,0.2); }
  .q-linelabel::before { border-top-color: #123B38 !important; }
  .q-primary { margin-top: 14px; padding: 14px; border-radius: 14px; background: #D7E7F3; color: #0f2f57; } .q-primary p { margin: 0 0 10px; }
  .q-primary .btn { background: #2E6E8E; border-color: #2E6E8E; color: #fff; }
  .q-tapnow { margin: 0; font-size: 0.95rem; }
  .q-more { gap: 6px 16px; } .q-more .linkbtn { color: var(--accent); font-weight: 600; font-size: 0.88rem; }
  .here-map.marking { outline: 3px solid #2E6E8E; outline-offset: -3px; cursor: crosshair; }
  .q-nav { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 14px; margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--line); }
  .q-nav .linkbtn { color: var(--ink2); font-size: 0.85rem; }
  .here-grid { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(280px, 1fr); gap: 16px; align-items: start; }
  @media (max-width: 860px) { .here-grid { grid-template-columns: 1fr; } }
  .here-map { position: relative; height: 520px; border-radius: 18px; overflow: hidden; border: 1px solid var(--line); background: var(--surface2); }
  @media (max-width: 860px) { .here-map { height: 380px; } }
  .here-err { position: absolute; left: 12px; top: 12px; z-index: 500; background: var(--surface); padding: 8px 12px; border-radius: 10px; }
  .here-card { padding: 18px 20px; border-radius: 18px; background: var(--surface); border: 1px solid var(--line); }
  .here-card h3 { margin: 0 0 4px; font-size: 1.2rem; } .here-card h4 { margin: 14px 0 6px; font-size: 0.95rem; }
  .here-hint { margin: 0 0 12px; color: var(--ink2); line-height: 1.5; }
  .here-scale { margin: 0 0 10px; font-size: 0.82rem; color: var(--ink2); line-height: 1.45; }
  .here-facts { margin: 0; padding-left: 1.1rem; display: grid; gap: 6px; font-size: 0.92rem; line-height: 1.45; }
  .here-pj { list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; font-size: 0.9rem; } .here-pj li { display: grid; gap: 1px; } .here-pj a { font-weight: 600; color: var(--accent); } .here-pj span { font-size: 0.8rem; color: var(--ink2); }
  .ob-k { font-weight: 600; color: var(--ink) !important; font-size: 0.85rem !important; } .ob-r { font-size: 0.75rem !important; color: #2f7a4a !important; }
  .here-none { margin: 0; color: var(--ink2); font-size: 0.9rem; }
  .here-acts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; } .here-acts .btn { font-size: 0.88rem; }
  .here-form { margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--line); display: grid; gap: 10px; }
  .here-fq { margin: 0; font-weight: 600; }
  .here-kinds { display: grid; gap: 4px; font-size: 0.9rem; } .here-kinds label { display: flex; gap: 8px; align-items: center; }
  .here-l { display: grid; gap: 4px; font-size: 0.85rem; color: var(--ink2); } .here-l textarea, .here-l input { font: inherit; font-size: 0.95rem; color: var(--ink); padding: 8px 10px; border-radius: 10px; border: 1px solid var(--line); background: var(--bg); }
  .here-fn { margin: 0; font-size: 0.8rem; color: var(--ink2); line-height: 1.45; }
  .here-msg { margin: 0; font-size: 0.85rem; color: var(--warm, #C0603A); } .here-ok { margin: 0 0 8px; line-height: 1.5; }
  .here-ok-fine { margin: 6px 0 0; font-size: 0.78rem; color: var(--ink2); line-height: 1.4; }
  .here-key { margin-top: 8px; } .hk-bar { height: 10px; border-radius: 5px; }
  .hk-heat { background: linear-gradient(90deg, hsl(48,70%,82%), hsl(4,90%,48%)); } .hk-flood { background: linear-gradient(90deg, hsl(205,40%,86%), hsl(215,85%,42%)); } .hk-green { background: linear-gradient(90deg, hsl(90,25%,86%), hsl(130,65%,40%)); }
  .hk-l { display: flex; justify-content: space-between; font-size: 0.75rem; color: var(--ink2); margin-top: 4px; } .hk-n { margin: 6px 0 0; font-size: 0.78rem; color: var(--ink2); line-height: 1.4; }
  .hk-meta { margin: 6px 0 0; padding-top: 6px; border-top: 1px solid var(--line); font-size: 0.74rem; color: var(--ink2); display: flex; flex-wrap: wrap; gap: 4px 10px; } .hk-meta a { color: var(--ink2); text-decoration: underline; }
  .hk-take { margin: 0 0 8px; font-size: 0.85rem; line-height: 1.4; color: var(--ink); } .hk-take span:first-child { font-weight: 600; color: var(--ink2); }
  .pf-none { color: var(--ink2); grid-column: 1 / -1; margin: 0; }
  #pf-scope { margin-bottom: 4px; }
  .pf-missing { padding: 48px 0; }
  .pf + .site-foot2, .pf .pro-band { margin-top: 56px; }

  /* ---- The Lab overview */
  /* ThreadLab: the map first, then the three doors */
  .ld { margin: 20px 0 0; border-radius: 20px; overflow: hidden; border: 1px solid var(--line); background: var(--surface); }
  .ld-map { position: relative; aspect-ratio: 20 / 9; background: #DCD6C8; }
  .ld-img { position: absolute; inset: 0; display: block; }
  .ld-img img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center; }
  .ld-heat { transition: opacity .35s ease; } .ld-heat.off { opacity: 0; }
  .ld-seg { position: absolute; top: 10px; left: 10px; display: flex; gap: 4px; padding: 4px; border-radius: 999px; background: rgba(255,255,255,0.94); box-shadow: 0 1px 6px rgba(0,0,0,0.2); }
  .ld-seg button { min-height: 34px; padding: 0 14px; border: 0; border-radius: 999px; background: transparent; color: #123B38; font: 600 0.85rem var(--font-body); cursor: pointer; }
  .ld-seg button[aria-pressed="true"] { background: #123B38; color: #fff; }
  .ld-key { position: absolute; left: 10px; bottom: 10px; display: flex; align-items: center; gap: 8px; margin: 0; padding: 5px 10px; border-radius: 999px; background: rgba(255,255,255,0.94); font-size: 0.75rem; color: #24302D; box-shadow: 0 1px 5px rgba(0,0,0,0.2); }
  .ld-tag { position: absolute; top: 12px; right: 10px; margin: 0; padding: 5px 10px; border-radius: 999px; background: rgba(18,59,56,0.9); color: #fff; font: 600 0.75rem var(--font-body); }
  .ld-more { margin: -4px 0 12px; font-size: 0.85rem; color: var(--ink2); } .ld-more summary { cursor: pointer; font-weight: 600; color: var(--ink); } .ld-more p { margin: 6px 0 0 !important; font-size: 0.85rem !important; } .ld-more[hidden] { display: none; }
  @media (max-width: 420px) { .ld-tag { top: auto; bottom: 46px; left: 10px; right: auto; } }
  .ld-key[hidden] { display: none; } .ld-ramp { width: 60px; height: 8px; border-radius: 4px; background: linear-gradient(90deg, #FFDE80, #F28C28, #C4341E, #801028); }
  .ld-foot { padding: 16px 18px 18px; } .ld-foot h2 { margin: 0 0 6px; font-size: 1.15rem; } .ld-foot p { margin: 0 0 12px; color: var(--ink2); font-size: 0.92rem; line-height: 1.45; max-width: 62ch; }
  .ld-acts { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 16px; } .ld-alt { color: var(--ink); font-weight: 600; font-size: 0.92rem; }
  .lab-tool { --lp: 24px; padding: var(--lp) !important; } .lt-vis { position: relative; display: block; aspect-ratio: 20 / 9; margin: calc(-1 * var(--lp)) calc(-1 * var(--lp)) 6px; border-radius: 20px 20px 0 0; overflow: hidden; background: #E9E3D3; }
  .lt-vis img, .lt-vis svg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
  .lt-ex img { transform: scale(2.6); transform-origin: 60% 52%; } .lt-st img { transform: scale(1.5); transform-origin: 55% 60%; }
  .lt-me { background: linear-gradient(180deg, #F2F0E9, #E6E2D6); }
  .lab-tool b { margin-top: 2px !important; }
  @media (max-width: 760px) {
    .lab-head .page-lead { margin-bottom: 0; } .lab-head h1 { font-size: clamp(1.9rem, 8.5vw, 2.4rem); }
    .ld { margin-inline: calc(-1 * var(--gut, 16px)); border-radius: 0; border-inline: 0; } .ld-map { aspect-ratio: 4 / 3.4; }
    .ld-img img { object-position: 52% 50%; }
    .lab-tools { gap: 12px; margin-top: 22px; } .lab-tool { --lp: 18px; } .lt-vis { aspect-ratio: 5 / 2; } .lab-tool b { font-size: 1.6rem !important; } .lab-d { font-size: 0.92rem; }
  }
  .lab-head { min-width: 0; } .lab-head h1 { max-width: 18ch; }
  .lab-search { width: 100%; box-sizing: border-box; }
  .lab-search { margin-top: 22px; max-width: 34rem; } .lab-search input { min-width: 0; flex: 1 1 auto; width: 0; }
  .lab-tools { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin: 36px 0 0; }
  @media (max-width: 860px) { .lab-tools { grid-template-columns: 1fr; } }
  .lab-tool { display: grid; gap: 8px; align-content: start; padding: 24px; border-radius: 20px; background: var(--surface); border: 1px solid var(--line); color: var(--ink); text-decoration: none; transition: border-color .15s, transform .15s; }
  .lab-tool:hover { border-color: var(--deep, #123B38); transform: translateY(-2px); }
  @media (prefers-reduced-motion: reduce) { .lab-tool, .lab-tool:hover { transition: none; transform: none; } }
  .lab-n { width: 30px; height: 30px; border-radius: 50%; display: grid; place-items: center; background: var(--deep, #123B38); color: #fff; font: 700 0.9rem var(--font-body); }
  .lab-tool b { font: 800 2rem/1.05 var(--font-display); letter-spacing: -0.02em; margin-top: 6px; }
  .lab-what { font-weight: 600; font-size: 1.05rem; }
  .lab-d { color: var(--ink2); line-height: 1.55; }
  .lab-go { margin-top: 8px; font-weight: 700; color: var(--accent); }
  .lab-path { margin: 56px 0 24px; padding: 28px; border-radius: 20px; background: var(--surface2); }
  .lab-path h2 { font-size: 1.6rem; margin: 0 0 14px; }
  .lab-path ol { margin: 0; padding-left: 1.3rem; display: grid; gap: 10px; color: var(--ink2); line-height: 1.5; max-width: 52rem; } .lab-path b { color: var(--ink); }
"""
write("assets/site.css", css.strip() + "\n")
write("assets/model.js", read(SRC, "model2.js"))

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Nunito:wght@700&family=IBM+Plex+Mono:wght@400;500&family=Public+Sans:wght@400;500;600&display=swap">\n')
# Cloudflare Web Analytics: private visit counts for Robert, no cookies and no personal data
ANALYTICS = ("<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
             "data-cf-beacon='{\"token\": \"a92b6704e81e4aaba11a9f8a11832ae1\"}'></script><!-- End Cloudflare Web Analytics -->\n")
PAGES = [("", "Home"), ("involved/", "Get involved"), ("place/", "Place"), ("places/", "Places"), ("projects/", "Projects"), ("about/", "About"),
         ("lab/", "ThreadLab"), ("explore/", "Explore"), ("studio/", "Studio"), ("how-it-works/", "Method")]
# Two faces: everyone's side, and the professional side with the tools
NAV = [("", "Home"), ("places/", "Places"), ("involved/", "Get involved"), ("about/", "About"), ("lab/", "ThreadLab")]
NAV_LAB = [("lab/", "Overview"), ("explore/", "Explore"), ("studio/", "Studio"), ("guide/", "How to use"), ("how-it-works/", "Method")]
PRO_PAGES = ("lab/", "explore/", "studio/", "how-it-works/", "guide/")


def APP(base):
    # Installable app: icon, manifest and offline support
    return (f'<script src="{base}assets/i18n.js?v=5" defer></script>\n<script src="{base}assets/feedback.js?v=1" defer></script>\n'
            f'<link rel="manifest" href="{base}manifest.webmanifest">\n'
            '<meta name="theme-color" content="#E8EDE6" media="(prefers-color-scheme: light)">\n'
            '<meta name="theme-color" content="#0D1613" media="(prefers-color-scheme: dark)">\n'
            f'<link rel="icon" type="image/png" sizes="32x32" href="{base}assets/icons/favicon-32.png">\n'
            f'<link rel="apple-touch-icon" href="{base}assets/icons/apple-touch-icon.png?v=2">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n'
            '<meta name="apple-mobile-web-app-title" content="Threadlands">\n<meta name="apple-mobile-web-app-status-bar-style" content="default">\n'
            "<script>if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) addEventListener('load', function () { navigator.serviceWorker.register('/sw.js').catch(function () {}); });</script>\n")


# Where the heavy map data lives (Cloudflare R2). Empty: served from this site's own data/ folder.
# Data store for map data, including block-level detail. Usage is far inside R2's free allowance (Dec 2026).
# Set to "" to serve everything from this site instead (loses detail for places not kept in the repo).
DATA_URL = "https://pub-5cc2f5116c6c462596fbf16596585b83.r2.dev"


def head(base, title, desc):
    return ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            f'<title>{title}</title>\n<meta name="description" content="{desc}">\n'
            f'<meta property="og:title" content="{title}">\n<meta property="og:description" content="{desc}">\n'
            + FONTS + f'<link rel="stylesheet" href="{base}assets/site.css?v=117">\n<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/flag-icons@7.2.3/css/flag-icons.min.css">\n' + APP(base) + (f'<script>window.TL_DATA = "{DATA_URL}";</script>\n' if DATA_URL else '') + ANALYTICS + '</head>\n<body>\n')


def nav(base, here):
    # One top bar on every page; ThreadLab's pages add a row of tabs underneath
    lab = here in PRO_PAGES
    house = '<svg class="nav-home" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/></svg>'
    cur = "lab/" if lab else ("places/" if here == "place/" else "involved/" if here == "projects/" else here)
    links = "".join(f'<a href="{base}{p}"' + (' class="nav-lab"' if p == "lab/" else "") + (' aria-current="page"' if p == cur else "") + '>' + (house if p == "" else "") + f'{n}</a>' for p, n in NAV)
    links += '<a class="nav-events" href="https://luma.com/beyondcitylimits" target="_blank" rel="noopener">Beyond City Limits</a>'
    tabs = ""
    if lab:
        tabs = ('  <nav class="lab-tabs" aria-label="ThreadLab"><span class="lab-tabs-k">ThreadLab</span>' +
                "".join(f'<a href="{base}{p}"' + (' aria-current="page"' if p == here else "") + f'>{n}</a>' for p, n in NAV_LAB) + '</nav>\n')
    return (f'<header class="wrap site-head" id="top">\n  <div class="topbar">\n    <a class="wordmark" href="{base}" translate="no"><svg class="wm-sym" viewBox="0 0 48 48" width="28" height="28" fill="none" stroke-width="4" stroke-linecap="round" aria-hidden="true"><path d="M4 8C14 8 18 24 28 24H35" stroke="#2E6E8E"/><path d="M4 24H28" stroke="#4C9A5B"/><path d="M4 40C14 40 18 24 28 24" stroke="#C0603A"/><circle cx="40" cy="24" r="5" fill="#123B38" stroke="none"/></svg><span>Threadlands</span></a>\n'
            f'    <div class="topright"><nav class="topnav" aria-label="Site">{links}</nav>'
            '<label class="lang-l"><span class="sr-only">Language</span><select id="lang" class="lang-sel" translate="no" aria-label="Language"><option value="en">English</option></select></label></div>\n  </div>\n' + tabs + '</header>\n')


def footer(base):
    col = lambda items: "".join(f'<a href="{base}{p}">{n}</a>' for p, n in items)
    return (f'<footer class="site-foot2">\n  <div class="wrap foot-grid">\n'
            f'    <div class="foot-brand"><a class="wordmark foot-wm" href="{base}" translate="no">Threadlands</a>'
            '<p>A civic climate map. See what&rsquo;s happening where you live, pin what you notice, and explore what could change.</p>'
            '<button type="button" class="fb-btn" data-feedback=""><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>Send feedback</button></div>\n'
            f'    <nav aria-label="Get involved"><h2>Get involved</h2>{col([("involved/", "Places you stand with"), ("projects/", "Projects"), ("places/", "All places")])}</nav>\n'
            f'    <nav aria-label="ThreadLab"><h2>ThreadLab</h2>{col([("lab/", "Overview"), ("explore/", "Explore"), ("studio/", "Studio"), ("guide/", "How to use"), ("how-it-works/", "Method")])}</nav>\n'
            f'    <nav aria-label="About"><h2>About</h2>{col([("about/", "About Threadlands")])}<a href="https://luma.com/beyondcitylimits" target="_blank" rel="noopener">Beyond City Limits</a><a href="#" data-feedback="">Send feedback</a></nav>\n'
            '  </div>\n  <div class="wrap foot-small">\n'
            '    <p>&copy; 2026 Robert Bartolucci. All rights reserved. Threadlands is created by Robert Bartolucci.</p>\n'
            '    <p>Data from OpenStreetMap, ESA WorldCover, Copernicus DEM, WorldPop, HydroBASINS, Natural Earth, Landsat (USGS and NASA), Open-Meteo and GBIF.</p>\n'
            '  </div>\n</footer>\n')


def page(rel, base, here, title, desc, body, script=""):
    navfade = ("<script>(function(){var n=document.querySelector('.topnav');if(!n)return;function f(){n.classList.toggle('at-end',n.scrollLeft+n.clientWidth>=n.scrollWidth-4);}"
               "n.addEventListener('scroll',f,{passive:true});window.addEventListener('resize',f);f();})();</script>\n")
    doc = head(base, title, desc) + nav(base, here) + navfade + body + footer(base) + (f"<script>\n{script}\n</script>\n" if script else "") + "</body>\n</html>\n"
    return write(rel, doc)


# ---- Explore: the tool
m = read(SRC, "model2.js")
demo = read(SRC, "demo-place.json")
examples = json.dumps([{"id": "san-francisco", "label": "San Francisco"}, {"id": "mexico-city", "label": "Mexico City"},
                       {"id": "montreal", "label": "Montreal"}, {"id": "bologna", "label": "Bologna"}, {"id": "bangkok", "label": "Bangkok"}])
for s in (m, demo):
    assert "</script" not in s.lower()
body = explore.replace("/*MODEL*/", m).replace("/*DEMO*/", demo).replace("/*EXAMPLES*/", examples)
start = body.index("<!--NAV-->")
body = body[start:].replace("<!--NAV-->", nav("../", "explore/")).replace("<!--FOOTER-->", footer("../"))
doc = head("../", "Explore a place | Threadlands",
           "Pull the threads that tie a city to its water, farms and wild places, and see where to act first.") + body + "</body>\n</html>\n"
write("explore/index.html", doc)
for i, sc in enumerate(re.findall(r"<script>(.*?)</script>", doc, re.S)):
    write(f"src/.check/explore{i}.js", sc)

# ---- The other pages
for name in ("home", "involved", "place", "lab", "studio", "places", "projects", "how-it-works", "about", "inbox", "time", "guide", "effort", "map"):
    spec = read(SRC, "pages", name + ".html")
    meta = dict(re.findall(r"<!--\s*(\w+):\s*(.*?)\s*-->", spec.split("\n\n", 1)[0]))
    content = spec.split("\n\n", 1)[1]
    parts = content.split("<!--SCRIPT-->")
    rel = "index.html" if name == "home" else f"{name}/index.html"
    base = "" if name == "home" else "../"
    here = "" if name == "home" else f"{name}/"
    if name in ("inbox", "effort"):   # private, or (effort) only examples so far: kept out of search engines
        parts[0] = '<meta name="robots" content="noindex, nofollow">\n' + parts[0]
    page(rel, base, here, meta["title"], meta["description"], parts[0].replace("{B}", base),
         parts[1].replace("{B}", base) if len(parts) > 1 else "")
    if len(parts) > 1:
        write(f"src/.check/{name}.js", parts[1])
# Old addresses: Library, Rankings and Cities became Places
for old, new in (("library", "places"), ("rankings", "places"), ("cities", "places"), ("pro", "lab")):
    write(f"{old}/index.html", '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>Threadlands</title>'
          f'<link rel="canonical" href="../{new}/"><meta http-equiv="refresh" content="0; url=../{new}/">'
          f"<script>location.replace('../{new}/' + location.search + location.hash);</script></head>"
          f'<body><p><a href="../{new}/">Threadlands</a></p></body></html>\n')
print("built: index.html, explore/, library/, how-it-works/, about/, assets/site.css")
