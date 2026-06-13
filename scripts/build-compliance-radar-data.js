#!/usr/bin/env node
/**
 * Generates compliance-radar-data.json for the learnlynk.ca compliance-radar tool.
 * Run from pti-tracker root: node scripts/build-compliance-radar-data.js
 *
 * Combines the PTIRU enforcement homepage feed (all actions incl. closures) with
 * the per-institution enforcement detail + program categories + city, into one
 * dated, filterable feed. All facts are verifiable PTIRU registry data.
 */
const fs = require('fs');
const path = require('path');
const { categorize } = require('./cip-categories');

const BASE = path.join(__dirname, '../data/baseline-2026-06');
const OUT_DIR = path.join(__dirname, '../output');
const load = (f) => JSON.parse(fs.readFileSync(path.join(BASE, f), 'utf8'));

function extractCity(address) {
  if (!address) return null;
  const parts = address.split(',');
  return parts.length >= 3 ? parts[parts.length - 3].trim() : null;
}
function isoDate(raw) {
  const t = Date.parse(raw);
  return isNaN(t) ? '0000-00-00' : new Date(t).toISOString().slice(0, 10);
}

function build() {
  const extras = load('bc-pti-extras-raw.json');
  const feed = extras.enforcementFeed || [];
  const progEnf = load('bc-pti-programs-enforcement-raw.json');
  const contacts = load('bc-pti-contacts-raw.json');

  const detailById = {}; // id -> [{type,date,details}]
  const segsById = {};   // id -> [category labels]
  for (const p of progEnf) {
    if (p.enforcement && p.enforcement.length) detailById[p.id] = p.enforcement;
    const labels = new Set();
    for (const cip of p.cips || []) { const c = categorize(cip); if (c) labels.add(c.label); }
    segsById[p.id] = [...labels];
  }
  const cityById = {};
  for (const c of contacts) cityById[c.id] = extractCity(c.address);

  const actions = feed.map((e) => {
    const id = e.institutionNum;
    const type = e.enforcement;
    // match a detailed record by same type (closest) for the details string
    const det = (detailById[id] || []).find((d) => d.type === type) || (detailById[id] || [])[0];
    return {
      date: isoDate(e.date),
      dateRaw: e.date,
      school: e.institutionName,
      institutionNum: id,
      actionType: type,
      isClosure: /cancellation/i.test(type || ''),
      city: cityById[id] || null,
      segments: segsById[id] || [],
      details: det ? det.details : null,
    };
  }).sort((a, b) => b.date.localeCompare(a.date));

  const byType = {};
  for (const a of actions) byType[a.actionType] = (byType[a.actionType] || 0) + 1;

  // certificate expiries (active schools) for the "your renewal" angle
  const expiries = contacts
    .filter((c) => c.expiry)
    .map((c) => ({ institutionNum: c.id, school: c.name, city: extractCity(c.address), expiry: c.expiry }));

  const out = { generatedAt: new Date().toISOString().slice(0, 10), totalActions: actions.length, byType, actions, expiries };
  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.writeFileSync(path.join(OUT_DIR, 'compliance-radar-data.json'), JSON.stringify(out, null, 1));

  console.log(`✓ compliance-radar-data.json — ${actions.length} actions, ${expiries.length} cert expiries`);
  Object.entries(byType).sort((a, b) => b[1] - a[1]).forEach(([t, n]) => console.log(`  ${String(n).padStart(3)}  ${t}`));
}

build();
