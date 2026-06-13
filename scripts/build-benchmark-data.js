#!/usr/bin/env node
/**
 * Generates benchmark-data.json and schools-data.json from the PTIRU baseline.
 * Run from pti-tracker root: node scripts/build-benchmark-data.js
 * Output files are copied to learnlynk/public/website/tools/ after generation.
 */

const fs = require('fs');
const path = require('path');
const { categorize } = require('./cip-categories');

const TUITION_FILE = path.join(__dirname, '../data/baseline-2026-06/bc-pti-tuition-raw.json');
const CONTACTS_FILE = path.join(__dirname, '../data/baseline-2026-06/bc-pti-contacts-raw.json');
const OUT_DIR = path.join(__dirname, '../output');

// CIP → friendly category mapping lives in ./cip-categories.js (shared with the
// competitor-map builder so the two tools categorize identically).

// ─── Stats helpers ───────────────────────────────────────────────────────────
function percentile(sorted, p) {
  if (!sorted.length) return 0;
  const idx = Math.min(Math.floor(sorted.length * p / 100), sorted.length - 1);
  return sorted[idx];
}

function buildStats(values) {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  return {
    count: sorted.length,
    min:   sorted[0],
    p10:   percentile(sorted, 10),
    p25:   percentile(sorted, 25),
    p50:   percentile(sorted, 50),
    p75:   percentile(sorted, 75),
    p90:   percentile(sorted, 90),
    max:   sorted[sorted.length - 1],
    mean:  Math.round(sorted.reduce((a, b) => a + b, 0) / sorted.length),
    histogram: buildHistogram(sorted, 12),
  };
}

function buildHistogram(sorted, buckets) {
  const min = sorted[0];
  const max = sorted[sorted.length - 1];
  if (min === max) return [{ from: min, to: max, count: sorted.length }];
  const width = (max - min) / buckets;
  const hist = Array.from({ length: buckets }, (_, i) => ({
    from:  Math.round(min + i * width),
    to:    Math.round(min + (i + 1) * width),
    count: 0,
  }));
  for (const v of sorted) {
    const idx = Math.min(Math.floor((v - min) / width), buckets - 1);
    hist[idx].count++;
  }
  return hist;
}

function percentileOf(value, sorted) {
  const below = sorted.filter(v => v < value).length;
  return Math.round((below / sorted.length) * 100);
}

// ─── Main ────────────────────────────────────────────────────────────────────
function build() {
  const tuitionData = JSON.parse(fs.readFileSync(TUITION_FILE, 'utf8'));
  const contacts    = JSON.parse(fs.readFileSync(CONTACTS_FILE, 'utf8'));

  // ── Build benchmark-data.json ──────────────────────────────────────────
  const byCategory = {};

  for (const record of tuitionData) {
    const cat = categorize(record.cip);
    if (!cat) continue;

    if (!byCategory[cat.id]) {
      byCategory[cat.id] = { ...cat, domestic: [], international: [], programs: [] };
    }

    if (record.domesticTuition > 0) {
      byCategory[cat.id].domestic.push(record.domesticTuition);
    }
    if (record.intlTuition > 0) {
      byCategory[cat.id].international.push(record.intlTuition);
    }
    byCategory[cat.id].programs.push({
      code:      record.code,
      program:   record.program,
      city:      record.city,
      credential: record.credential,
      domestic:  record.domesticTuition || null,
      intl:      record.intlTuition || null,
    });
  }

  const categories = Object.values(byCategory)
    .map(cat => {
      const domSorted = [...cat.domestic].sort((a, b) => a - b);
      const intlSorted = [...cat.international].sort((a, b) => a - b);
      return {
        id:           cat.id,
        label:        cat.label,
        programCount: cat.programs.length,
        thinData:     cat.domestic.length < 10,
        domestic:     buildStats(cat.domestic),
        international: buildStats(cat.international),
        // city breakdown: median domestic per city
        byCity:       buildCityBreakdown(cat.programs, 'domestic'),
        // closest programs (anonymized) — city + tuition only, no names
        samplePrograms: cat.programs
          .filter(p => p.domestic)
          .sort((a, b) => a.domestic - b.domestic)
          .slice(0, 5)
          .map(p => ({ city: p.city, credential: p.credential, domestic: p.domestic, intl: p.intl })),
      };
    })
    .filter(cat => cat.domestic && cat.domestic.count >= 3)
    .sort((a, b) => b.programCount - a.programCount);

  const benchmarkData = {
    generatedAt:   new Date().toISOString().split('T')[0],
    totalPrograms: tuitionData.filter(d => d.domesticTuition > 0).length,
    categories,
  };

  // ── Build schools-data.json ────────────────────────────────────────────
  const programsBySchool = {};
  for (const record of tuitionData) {
    const cat = categorize(record.cip);
    if (!programsBySchool[record.code]) programsBySchool[record.code] = [];
    programsBySchool[record.code].push({
      name:       record.program,
      categoryId: cat ? cat.id : null,
      categoryLabel: cat ? cat.label : record.cip,
      credential: record.credential,
      hours:      record.hours,
      delivery:   record.delivery,
      domestic:   record.domesticTuition || null,
      intl:       record.intlTuition || null,
    });
  }

  const schools = contacts.map(c => ({
    id:       c.id,
    name:     c.name,
    city:     extractCity(c.address),
    address:  c.address,
    website:  c.website,
    certType: c.certType,
    expiry:   c.expiry,
    programs: (programsBySchool[c.id] || []).filter(p => p.domestic || p.intl),
  })).filter(s => s.programs.length > 0);

  fs.mkdirSync(OUT_DIR, { recursive: true });

  const benchmarkOut = path.join(OUT_DIR, 'benchmark-data.json');
  const schoolsOut   = path.join(OUT_DIR, 'schools-data.json');

  fs.writeFileSync(benchmarkOut, JSON.stringify(benchmarkData, null, 2));
  fs.writeFileSync(schoolsOut, JSON.stringify(schools, null, 2));

  console.log(`✓ benchmark-data.json — ${categories.length} categories, ${benchmarkData.totalPrograms} programs`);
  console.log(`✓ schools-data.json   — ${schools.length} schools with tuition data`);
  console.log(`\nOutput: ${OUT_DIR}`);

  // Print category summary
  console.log('\nCategories built:');
  categories.forEach(c => {
    const flag = c.thinData ? ' ⚠ thin' : '';
    console.log(`  [${String(c.domestic.count).padStart(3)}] ${c.label}${flag}`);
  });
}

function buildCityBreakdown(programs, tuitionKey) {
  const byCity = {};
  for (const p of programs) {
    const val = tuitionKey === 'domestic' ? p.domestic : p.intl;
    if (!val || !p.city) continue;
    if (!byCity[p.city]) byCity[p.city] = [];
    byCity[p.city].push(val);
  }
  return Object.entries(byCity)
    .map(([city, vals]) => {
      const sorted = vals.sort((a, b) => a - b);
      return {
        city,
        count:  sorted.length,
        median: sorted[Math.floor(sorted.length / 2)],
        min:    sorted[0],
        max:    sorted[sorted.length - 1],
      };
    })
    .filter(c => c.count >= 2)
    .sort((a, b) => b.count - a.count);
}

function extractCity(address) {
  if (!address) return null;
  const parts = address.split(',');
  // Format: "street, City, BC, postal"
  return parts.length >= 3 ? parts[parts.length - 3].trim() : null;
}

build();
