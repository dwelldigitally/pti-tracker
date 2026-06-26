#!/usr/bin/env node
/**
 * Generates competitor-map-data.json for the learnlynk.ca competitor-map tool.
 * Run from pti-tracker root: node scripts/build-competitor-map-data.js
 *
 * Emits ONE MARKER PER COMPETITOR CAMPUS (at its geocoded address), grouped by
 * program category. PTIRU maps programs to cities (not exact campuses), so a
 * school with N campuses in a city it offers the program in gets N markers, each
 * showing that school's programs in that city. Requires bc-campus-coords.json
 * (from geocode-campuses.js) and bc-city-coords.json (centroids + city whitelist).
 */
const fs = require('fs');
const path = require('path');
const { categorize } = require('./cip-categories');

const BASE = path.join(__dirname, '../data/baseline-2026-06');
const CITY_COORDS = path.join(__dirname, '../data/bc-city-coords.json');
const CAMPUS_COORDS = path.join(__dirname, '../data/bc-campus-coords.json');
const OUT_DIR = path.join(__dirname, '../output');

const load = (f) => JSON.parse(fs.readFileSync(path.join(BASE, f), 'utf8'));
function median(values) {
  const v = values.filter((n) => Number.isFinite(n)).sort((a, b) => a - b);
  if (!v.length) return null;
  const m = v.length >> 1;
  return v.length % 2 ? v[m] : Math.round((v[m - 1] + v[m]) / 2);
}
function canonCity(raw, coords) {
  let c = (raw || '').trim();
  if (c === 'Fort St. John') c = 'Fort St John';
  return Object.prototype.hasOwnProperty.call(coords, c) ? c : null;
}

// ── program-name canonicalization ──────────────────────────────────────────
// PTIRU schools name the SAME program differently — "Registered Massage Therapy"
// vs "...Therapist" vs "...Diploma" vs "Competency Based ...". The tools group by
// exact (lowercased) program name, so one real program fragments into several
// buckets: its supply count splits and providers go missing (e.g. WCC's
// "Registered Massage Therapist" never appeared under "Registered Massage
// Therapy"). We collapse trivial credential/qualifier noise, plus a curated alias
// map for synonyms the generic rules can't catch. Conservative on purpose: it only
// trims trailing noise + known aliases — it never merges different program names.
const PROGRAM_ALIASES = {
  'registered massage therapist': 'Registered Massage Therapy',
  'rmt': 'Registered Massage Therapy',
};
function canonProgram(raw) {
  const orig = String(raw == null ? '' : raw).trim();
  const k0 = orig.toLowerCase().replace(/\s+/g, ' ').trim();
  if (PROGRAM_ALIASES[k0]) return PROGRAM_ALIASES[k0];
  const stripped = orig
    .replace(/\s*\((co-?op|combined|online|on[- ]campus|hybrid|distance|evening|part[- ]time|full[- ]time)\)\s*$/i, '')
    .replace(/\s*[-–—]\s*year\s*\d+\s*$/i, '')
    .replace(/\s+with\s+co-?op\s*$/i, '')
    .replace(/\s+(diploma|certificate|programme?|course)\s*$/i, '')
    .replace(/^competency[- ]based\s+/i, '')
    .replace(/\s+/g, ' ')
    .trim();
  return PROGRAM_ALIASES[stripped.toLowerCase()] || stripped || orig;
}

function build() {
  const coords = JSON.parse(fs.readFileSync(CITY_COORDS, 'utf8')); delete coords._note;
  const campusCoords = fs.existsSync(CAMPUS_COORDS) ? JSON.parse(fs.readFileSync(CAMPUS_COORDS, 'utf8')) : {};
  const programLocations = load('bc-pti-program-locations-raw.json');
  const tuition = load('bc-pti-tuition-raw.json');
  const contacts = load('bc-pti-contacts-raw.json');
  const campusesRaw = load('bc-pti-campuses-raw.json');

  const tuitionByPid = {};
  for (const t of tuition) if (t.pid) tuitionByPid[t.pid] = t;
  const nameByCode = {};
  const contactById = {};
  for (const c of contacts) { nameByCode[c.id] = c.name; contactById[c.id] = c; }

  // schools list for the "your institution" selector (+ website/cert for profile pages)
  const schools = campusesRaw.map((inst) => {
    const ct = contactById[inst.id] || {};
    return {
      id: inst.id, name: inst.name,
      cities: [...new Set((inst.campuses || []).map((c) => canonCity(c.city, coords)).filter(Boolean))],
      website: ct.website || null,
      certType: ct.certType || (inst.campuses && inst.campuses[0] && inst.campuses[0].certStatus) || null,
    };
  }).filter((s) => s.name).sort((a, b) => a.name.localeCompare(b.name));

  // campuses per institution code (canonical city + geocoded coord)
  const campusesByCode = {};
  for (const inst of campusesRaw) {
    for (const c of inst.campuses || []) {
      const city = canonCity(c.city, coords);
      if (!city) continue;
      const coord = campusCoords[`${inst.id}|${c.locationId}`] || coords[city];
      (campusesByCode[inst.id] = campusesByCode[inst.id] || []).push({
        locationId: c.locationId, city, street: c.street || null, lat: coord[0], lng: coord[1],
      });
    }
  }

  // accumulate: offered[catId].byCode[code][city] = [{program, domestic, intl, status}]
  const offered = {};
  let matched = 0, noTuition = 0, uncategorized = 0, droppedCity = 0;
  for (const inst of programLocations) {
    for (const p of inst.programs || []) {
      const t = tuitionByPid[p.programID];
      if (!t) { noTuition++; continue; }
      const cat = categorize(t.cip);
      if (!cat) { uncategorized++; continue; }
      matched++;
      const progName = canonProgram(p.program);
      const o = offered[cat.id] || (offered[cat.id] = { label: cat.label, byCode: {} });
      for (const rawCity of p.offeredAt || []) {
        const city = canonCity(rawCity, coords);
        if (!city) { droppedCity++; continue; }
        const byCity = o.byCode[inst.id] || (o.byCode[inst.id] = {});
        const arr = byCity[city] || (byCity[city] = []);
        if (!arr.some((x) => x.program === progName)) {
          arr.push({ program: progName, domestic: t.domesticTuition || null, intl: t.intlTuition || null, status: p.status || null });
        }
      }
    }
  }

  // expand to per-campus markers
  const byCategory = {};
  const categories = [];
  for (const [catId, o] of Object.entries(offered)) {
    const markers = [];
    const progPairs = new Set();
    for (const [code, byCity] of Object.entries(o.byCode)) {
      const school = nameByCode[code] || code;
      for (const [city, programs] of Object.entries(byCity)) {
        programs.forEach((p) => progPairs.add(`${code}|${p.program}`));
        const camps = (campusesByCode[code] || []).filter((c) => c.city === city);
        const targets = camps.length ? camps : [{ city, street: null, lat: coords[city][0], lng: coords[city][1], locationId: null }];
        for (const camp of targets) {
          markers.push({
            school, institutionNum: code, city, street: camp.street,
            lat: camp.lat, lng: camp.lng, programs,
            medianDomestic: median(programs.map((p) => p.domestic)),
          });
        }
      }
    }
    byCategory[catId] = { label: o.label, campuses: markers };
    categories.push({ id: catId, label: o.label, schoolCount: Object.keys(o.byCode).length, programCount: progPairs.size, campusCount: markers.length });
  }
  categories.sort((a, b) => b.programCount - a.programCount);

  const out = { generatedAt: new Date().toISOString().split('T')[0], cities: coords, schools, categories, byCategory };
  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.writeFileSync(path.join(OUT_DIR, 'competitor-map-data.json'), JSON.stringify(out, null, 1));

  const totalMarkers = Object.values(byCategory).reduce((s, c) => s + c.campuses.length, 0);
  console.log(`✓ competitor-map-data.json — ${categories.length} categories, ${schools.length} schools, ${totalMarkers} campus markers`);
  console.log(`  joined ${matched} offerings (no-tuition ${noTuition}, uncategorized ${uncategorized}, non-city dropped ${droppedCity})`);
  categories.slice(0, 6).forEach((c) => console.log(`  [${String(c.programCount).padStart(4)}] ${c.label} — ${c.schoolCount} schools, ${c.campusCount} campus markers`));
}

build();
