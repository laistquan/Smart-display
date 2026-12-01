const config = require('../config');

const FETCH_TIMEOUT_MS = 5000;
const DEPARTURE_COUNT = 40;

const cache = new Map();
const inflight = new Map();
const stopAreaCache = new Map();

function normalizeStopAreaId(value) {
  const trimmed = String(value || '').trim();
  if (/^stop_area:IDFM:\d+$/.test(trimmed)) return trimmed;
  if (/^IDFM:\d+$/.test(trimmed)) return `stop_area:${trimmed}`;
  if (/^\d+$/.test(trimmed)) return `stop_area:IDFM:${trimmed}`;
  return null;
}

function parseNavitiaDateTime(value) {
  const match = /^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})$/.exec(String(value || ''));
  if (!match) return null;
  const [, year, month, day, hour, minute, second] = match;
  return Date.UTC(
    Number(year),
    Number(month) - 1,
    Number(day),
    Number(hour),
    Number(minute),
    Number(second)
  );
}

function parisNowMs(now = new Date()) {
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Paris',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hourCycle: 'h23'
  }).formatToParts(now);
  const values = Object.fromEntries(parts.map((part) => [part.type, part.value]));
  return Date.UTC(
    Number(values.year),
    Number(values.month) - 1,
    Number(values.day),
    Number(values.hour),
    Number(values.minute),
    Number(values.second)
  );
}

function formatClock(ms) {
  const date = new Date(ms);
  return `${String(date.getUTCHours()).padStart(2, '0')}:${String(date.getUTCMinutes()).padStart(2, '0')}`;
}

function normalizeLineLabel(display) {
  const raw = String(display?.label || display?.code || '').trim();
  if (!raw) return 'Unknown';
  const mode = String(display?.commercial_mode || '').toLowerCase();

  if (/^\d+[a-z]?$/i.test(raw)) {
    return mode.includes('rer') ? `RER ${raw}` : `Line ${raw}`;
  }
  if (/^[A-E]$/.test(raw)) {
    return mode.includes('rer') ? `RER ${raw}` : raw;
  }
  return raw;
}

function lineMatches(display, label, filters) {
  if (!filters.length) return true;
  const candidates = [
    display?.label,
    display?.code,
    label,
    display?.commercial_mode
  ]
    .filter(Boolean)
    .map((value) => String(value).trim().toLowerCase());
  return filters.some((filter) => candidates.includes(filter.toLowerCase()));
}

function buildLines(departures, { nowMs, filters = [], maxLines = 3 }) {
  const best = new Map();

  for (const departure of departures || []) {
    const display = departure.display_informations || {};
    const label = normalizeLineLabel(display);
    if (!lineMatches(display, label, filters)) continue;

    const time = departure.stop_date_time || {};
    const when =
      parseNavitiaDateTime(time.departure_date_time) ||
      parseNavitiaDateTime(time.base_departure_date_time);
    if (!when || when < nowMs - 60_000) continue;

    const minutes = Math.max(0, Math.ceil((when - nowMs) / 60_000));
    const key = label.toLowerCase();
    const existing = best.get(key);
    if (existing && existing.minutes <= minutes) continue;

    best.set(key, {
      line: label,
      code: String(display.code || display.label || '').trim(),
      mode: String(display.commercial_mode || '').trim(),
      minutes,
      next: `${minutes}m`,
      direction: display.direction || '',
      time: formatClock(when),
      realtime: time.data_freshness === 'realtime'
    });
  }

  return [...best.values()].sort((a, b) => a.minutes - b.minutes).slice(0, maxLines);
}

function demoMetro(station, source = 'demo', warning, { filters = [], maxLines = 3 } = {}) {
  const allLines = [
    { line: 'Line 1', code: '1', mode: 'Metro', next: '2m', minutes: 2 },
    { line: 'Line 14', code: '14', mode: 'Metro', next: '6m', minutes: 6 },
    { line: 'RER A', code: 'A', mode: 'RER', next: '12m', minutes: 12 }
  ];
  const lines = allLines
    .filter((line) => lineMatches({ label: line.line, code: line.code, commercial_mode: line.mode }, line.line, filters))
    .slice(0, maxLines);

  const payload = {
    station,
    source,
    demo: true,
    updatedAt: new Date().toISOString(),
    lines
  };
  if (warning) payload.warning = warning;
  return payload;
}

async function primRequest(path, { apiKey, fetchImpl = fetch, baseUrl = config.primBaseUrl }) {
  const response = await fetchImpl(`${baseUrl}${path}`, {
    headers: { apikey: apiKey, accept: 'application/json' },
    signal: AbortSignal.timeout(FETCH_TIMEOUT_MS)
  });
  if (!response.ok) {
    throw new Error(`PRIM HTTP ${response.status}`);
  }
  return response.json();
}

async function resolveStopArea({
  query,
  apiKey,
  fetchImpl = fetch,
  baseUrl = config.primBaseUrl
}) {
  const direct = normalizeStopAreaId(query);
  const displayName = config.transitStationName || query;
  if (direct) {
    return { id: direct, name: displayName };
  }

  const cached = stopAreaCache.get(query);
  if (cached) return cached;

  const params = new URLSearchParams();
  params.set('q', query);
  params.append('type[]', 'stop_area');
  params.set('count', '1');
  const data = await primRequest(`/places?${params.toString()}`, { apiKey, fetchImpl, baseUrl });
  const place = data?.places?.[0];
  const id = place?.stop_area?.id;
  if (!id) {
    throw new Error(`No stop area found for "${query}"`);
  }

  const resolved = { id, name: config.transitStationName || place.name || query };
  stopAreaCache.set(query, resolved);
  return resolved;
}

async function fetchDepartures({ stopArea, apiKey, fetchImpl = fetch, baseUrl = config.primBaseUrl }) {
  const data = await primRequest(
    `/stop_areas/${encodeURIComponent(stopArea)}/departures?count=${DEPARTURE_COUNT}`,
    { apiKey, fetchImpl, baseUrl }
  );
  if (data?.error) {
    throw new Error(`PRIM error: ${data.error.message || data.error.id || 'unknown'}`);
  }
  return Array.isArray(data?.departures) ? data.departures : [];
}

async function getTransit({
  provider = config.transitProvider,
  apiKey = config.primApiKey,
  stationQuery = config.transitStopArea,
  filters = config.transitLines,
  maxLines = config.transitMaxLines,
  fetchImpl = fetch
} = {}) {
  const fallbackName = config.transitStationName || stationQuery || 'Paris';

  if (provider === 'demo') return demoMetro(fallbackName, 'demo', null, { filters, maxLines });
  if (!apiKey) {
    return demoMetro(fallbackName, 'demo', 'PRIM_API_KEY is not configured; showing demo departures.', {
      filters,
      maxLines
    });
  }

  const cacheKey = [stationQuery, filters.join(','), maxLines].join('|');
  const cached = cache.get(cacheKey);
  if (cached && Date.now() - cached.at < config.transitCacheTtlMs) {
    return { ...cached.data, cached: true };
  }

  const pending = inflight.get(cacheKey);
  if (pending) return pending;

  const request = (async () => {
    try {
      const stop = await resolveStopArea({ query: stationQuery, apiKey, fetchImpl });
      const departures = await fetchDepartures({ stopArea: stop.id, apiKey, fetchImpl });
      const payload = {
        station: stop.name,
        source: 'prim',
        demo: false,
        updatedAt: new Date().toISOString(),
        lines: buildLines(departures, {
          nowMs: parisNowMs(),
          filters,
          maxLines
        })
      };
      cache.set(cacheKey, { at: Date.now(), data: payload });
      return payload;
    } catch (error) {
      console.warn(`[transit] live departures failed: ${error.message}`);
      return demoMetro(fallbackName, 'fallback', 'Live transit data is unavailable; showing demo departures.', {
        filters,
        maxLines
      });
    } finally {
      inflight.delete(cacheKey);
    }
  })();

  inflight.set(cacheKey, request);
  return request;
}

function clearTransitCache() {
  cache.clear();
  inflight.clear();
  stopAreaCache.clear();
}

module.exports = {
  normalizeStopAreaId,
  parseNavitiaDateTime,
  parisNowMs,
  normalizeLineLabel,
  buildLines,
  demoMetro,
  resolveStopArea,
  fetchDepartures,
  getTransit,
  clearTransitCache
};
