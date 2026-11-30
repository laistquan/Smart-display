const { test } = require('node:test');
const assert = require('node:assert/strict');

process.env.ADMIN_PASSWORD = 'test-password';
process.env.WEATHER_PROVIDER = 'open-meteo';
process.env.TRANSIT_PROVIDER = 'prim';
process.env.PRIM_API_KEY = 'test-prim-key';
process.env.TRANSIT_STOP_AREA = 'Gare de Lyon';

const {
  normalizeOpenMeteo,
  normalizeQWeather,
  fetchOpenMeteo,
  clearWeatherCache
} = require('../lib/weather');
const {
  normalizeStopAreaId,
  parseNavitiaDateTime,
  parisNowMs,
  normalizeLineLabel,
  buildLines,
  resolveStopArea,
  getTransit,
  clearTransitCache
} = require('../lib/transit');

function navitiaTime(ms) {
  const date = new Date(ms);
  const pad = (value) => String(value).padStart(2, '0');
  return [
    date.getUTCFullYear(),
    pad(date.getUTCMonth() + 1),
    pad(date.getUTCDate())
  ].join('') + 'T' + [
    pad(date.getUTCHours()),
    pad(date.getUTCMinutes()),
    pad(date.getUTCSeconds())
  ].join('');
}

test('Open-Meteo payload is normalized to the display contract', () => {
  const payload = normalizeOpenMeteo(
    {
      current: {
        time: '2026-11-30T15:00',
        temperature_2m: 12.6,
        relative_humidity_2m: 81,
        weather_code: 61
      }
    },
    { location: 'Paris, France' }
  );

  assert.deepEqual(payload.now, { text: 'Light rain', temp: 13, humidity: 81 });
  assert.equal(payload.source, 'open-meteo');
  assert.equal(payload.demo, false);
  assert.equal(payload.location, 'Paris, France');
});

test('QWeather payload is normalized and rejects bad codes', () => {
  const payload = normalizeQWeather(
    { code: '200', now: { text: 'Cloudy', temp: '16', humidity: '65', obsTime: '2026-11-30T15:00+01:00' } },
    { location: 'Paris' }
  );
  assert.deepEqual(payload.now, { text: 'Cloudy', temp: 16, humidity: 65 });
  assert.equal(payload.source, 'qweather');

  assert.throws(() => normalizeQWeather({ code: '401' }, { location: 'Paris' }), /QWeather returned code 401/);
});

test('Open-Meteo request uses Paris timezone and current fields', async () => {
  let requested;
  const fakeFetch = async (url) => {
    requested = url;
    return {
      ok: true,
      json: async () => ({
        current: {
          temperature_2m: 9.2,
          relative_humidity_2m: 74,
          weather_code: 3,
          time: '2026-11-30T15:00'
        }
      })
    };
  };

  clearWeatherCache();
  const payload = await fetchOpenMeteo({
    latitude: 48.8566,
    longitude: 2.3522,
    location: 'Paris, France',
    fetchImpl: fakeFetch
  });

  assert.equal(payload.now.temp, 9);
  assert.equal(payload.now.text, 'Overcast');
  assert.equal(requested.searchParams.get('timezone'), 'Europe/Paris');
  assert.equal(requested.searchParams.get('current'), 'temperature_2m,relative_humidity_2m,weather_code');
});

test('Paris wall-clock parsing handles Navitia local times', () => {
  assert.equal(parseNavitiaDateTime('20261130T150500'), Date.UTC(2026, 10, 30, 15, 5, 0));
  assert.equal(parseNavitiaDateTime('not-a-date'), null);
  assert.equal(parisNowMs(new Date('2026-11-30T14:00:00Z')), Date.UTC(2026, 10, 30, 15, 0, 0));
});

test('stop area ids and line labels are normalized', () => {
  assert.equal(normalizeStopAreaId('IDFM:70604'), 'stop_area:IDFM:70604');
  assert.equal(normalizeStopAreaId('stop_area:IDFM:70604'), 'stop_area:IDFM:70604');
  assert.equal(normalizeStopAreaId('70604'), 'stop_area:IDFM:70604');
  assert.equal(normalizeStopAreaId('Gare de Lyon'), null);

  assert.equal(normalizeLineLabel({ label: '1', commercial_mode: 'Metro' }), 'Line 1');
  assert.equal(normalizeLineLabel({ label: 'A', commercial_mode: 'RER' }), 'RER A');
  assert.equal(normalizeLineLabel({ label: 'N139', commercial_mode: 'Bus' }), 'N139');
});

test('buildLines keeps the earliest departure per line and honors filters', () => {
  const nowMs = Date.UTC(2026, 10, 30, 15, 0, 0);
  const departures = [
    {
      display_informations: { label: '1', commercial_mode: 'Metro', direction: 'La Défense' },
      stop_date_time: { departure_date_time: '20261130T150500', data_freshness: 'realtime' }
    },
    {
      display_informations: { label: '1', commercial_mode: 'Metro', direction: 'Château de Vincennes' },
      stop_date_time: { departure_date_time: '20261130T150300' }
    },
    {
      display_informations: { label: '14', commercial_mode: 'Metro', direction: 'Olympiades' },
      stop_date_time: { departure_date_time: '20261130T150700' }
    },
    {
      display_informations: { label: 'A', commercial_mode: 'RER', direction: 'Marne-la-Vallée' },
      stop_date_time: { departure_date_time: '20261130T150900' }
    },
    {
      display_informations: { label: 'B', commercial_mode: 'RER', direction: 'Aéroport CDG' },
      stop_date_time: { departure_date_time: '20261130T151000' }
    }
  ];

  const lines = buildLines(departures, { nowMs, filters: [], maxLines: 3 });
  assert.deepEqual(lines.map((line) => [line.line, line.minutes]), [
    ['Line 1', 3],
    ['Line 14', 7],
    ['RER A', 9]
  ]);
  assert.equal(lines[0].realtime, false);

  const rerOnly = buildLines(departures, { nowMs, filters: ['A'], maxLines: 3 });
  assert.deepEqual(rerOnly.map((line) => line.line), ['RER A']);
});

test('resolveStopArea calls PRIM with the apikey header', async () => {
  let request;
  const fakeFetch = async (url, options) => {
    request = { url: String(url), options };
    return {
      ok: true,
      json: async () => ({
        places: [{ name: 'Gare de Lyon', stop_area: { id: 'stop_area:IDFM:71364' } }]
      })
    };
  };

  const result = await resolveStopArea({
    query: 'Gare de Lyon',
    apiKey: 'secret',
    fetchImpl: fakeFetch,
    baseUrl: 'https://example.test/navitia'
  });

  assert.deepEqual(result, { id: 'stop_area:IDFM:71364', name: 'Gare de Lyon' });
  assert.match(request.url, /\/places\?q=Gare\+de\+Lyon/);
  assert.equal(request.options.headers.apikey, 'secret');
});

test('getTransit maps live departures and falls back without a key', async () => {
  clearTransitCache();
  const now = parisNowMs();
  const departures = [
    {
      display_informations: { label: '1', commercial_mode: 'Metro', direction: 'La Défense' },
      stop_date_time: { departure_date_time: navitiaTime(now + 5 * 60_000), data_freshness: 'realtime' }
    }
  ];
  const fakeFetch = async (url) => {
    if (String(url).includes('/places?')) {
      return {
        ok: true,
        json: async () => ({
          places: [{ name: 'Gare de Lyon', stop_area: { id: 'stop_area:IDFM:71364' } }]
        })
      };
    }
    return { ok: true, json: async () => ({ departures }) };
  };

  const live = await getTransit({
    apiKey: 'secret',
    stationQuery: 'Gare de Lyon',
    filters: [],
    maxLines: 3,
    fetchImpl: fakeFetch
  });
  assert.equal(live.source, 'prim');
  assert.equal(live.demo, false);
  assert.equal(live.station, 'Gare de Lyon');
  assert.equal(live.lines[0].line, 'Line 1');
  assert.ok(live.lines[0].minutes >= 4 && live.lines[0].minutes <= 6);

  const demo = await getTransit({ apiKey: '', stationQuery: 'Gare de Lyon', fetchImpl: fakeFetch });
  assert.equal(demo.demo, true);
  assert.equal(demo.source, 'demo');
});
