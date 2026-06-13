#!/usr/bin/env node
/**
 * Geocodes each PTIRU campus address → lat/lng so the competitor map can plot
 * one marker PER CAMPUS (not per city). Uses free OSM Nominatim (no key),
 * politely (1 req/sec, descriptive UA). Resumable: caches to
 * data/bc-campus-coords.json keyed by "<id>|<locationId>" and skips cached ones.
 * Falls back to the city centroid (bc-city-coords.json) when geocoding misses.
 *
 *   node scripts/geocode-campuses.js
 */
const fs = require('fs');
const path = require('path');
const https = require('https');

const DATA = path.join(__dirname, '../data');
const CAMPUSES = path.join(DATA, 'baseline-2026-06/bc-pti-campuses-raw.json');
const CITY_COORDS = path.join(DATA, 'bc-city-coords.json');
const CACHE = path.join(DATA, 'bc-campus-coords.json');
const UA = 'PTI-Tracker/1.0 (BC private college market map; contact tushar@summitviewtech.ca)';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function get(url) {
  return new Promise((resolve, reject) => {
    https.get(url, { headers: { 'User-Agent': UA, 'Accept': 'application/json' } }, (res) => {
      let body = '';
      res.on('data', (c) => (body += c));
      res.on('end', () => { try { resolve(JSON.parse(body)); } catch (e) { reject(e); } });
    }).on('error', reject);
  });
}

function cleanStreet(s) {
  if (!s) return '';
  // strip floor/unit noise that throws geocoders off
  return s.replace(/\b(\d+(st|nd|rd|th)?\s*floor|unit\s*\d+|suite\s*\d+|#\s*\d+|hanger\s*\w+)\b/gi, '')
    .replace(/\s{2,}/g, ' ').replace(/^[\s,\-]+|[\s,\-]+$/g, '').trim();
}

async function main() {
  const campuses = JSON.parse(fs.readFileSync(CAMPUSES, 'utf8'));
  const cityCoords = JSON.parse(fs.readFileSync(CITY_COORDS, 'utf8')); delete cityCoords._note;
  const cache = fs.existsSync(CACHE) ? JSON.parse(fs.readFileSync(CACHE, 'utf8')) : {};

  const jobs = [];
  for (const inst of campuses) {
    for (const c of inst.campuses || []) {
      const city = c.city === 'Fort St. John' ? 'Fort St John' : c.city;
      if (!cityCoords[city]) continue; // not a mappable BC city
      const key = `${inst.id}|${c.locationId}`;
      jobs.push({ key, name: inst.name, street: cleanStreet(c.street), city });
    }
  }
  const todo = jobs.filter((j) => !cache[j.key]);
  console.log(`campuses: ${jobs.length} mappable, ${Object.keys(cache).length} cached, ${todo.length} to geocode`);

  let ok = 0, fallback = 0, done = 0;
  for (const j of todo) {
    let coord = null;
    if (j.street) {
      const q = encodeURIComponent(`${j.street}, ${j.city}, British Columbia, Canada`);
      try {
        const r = await get(`https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=ca&q=${q}`);
        if (Array.isArray(r) && r[0]) { coord = [+(+r[0].lat).toFixed(5), +(+r[0].lon).toFixed(5)]; ok++; }
      } catch { /* fall through */ }
      await sleep(1100); // Nominatim politeness
    }
    if (!coord) { coord = cityCoords[j.city]; fallback++; }   // city centroid fallback
    cache[j.key] = coord;
    if (++done % 25 === 0) { fs.writeFileSync(CACHE, JSON.stringify(cache)); console.log(`  ${done}/${todo.length} (geocoded ${ok}, fallback ${fallback})`); }
  }
  fs.writeFileSync(CACHE, JSON.stringify(cache, null, 0));
  console.log(`✓ done. ${Object.keys(cache).length} campus coords cached → ${path.relative(process.cwd(), CACHE)}`);
  console.log(`  precise geocode: ${ok}, city-centroid fallback: ${fallback}`);
}

main();
