const config = require('../config');

const OPEN_METEO_URL = 'https://api.open-meteo.com/v1/forecast';
const QWEATHER_URL = 'https://devapi.qweather.com/v7/weather/now';
const FETCH_TIMEOUT_MS = 4000;

const WMO_TEXT = {
  0: 'Clear sky',
  1: 'Mainly clear',
  2: 'Partly cloudy',
  3: 'Overcast',
  45: 'Fog',
  48: 'Rime fog',
  51: 'Light drizzle',
  53: 'Drizzle',
  55: 'Heavy drizzle',
  56: 'Freezing drizzle',
  57: 'Freezing drizzle',
  61: 'Light rain',
  63: 'Rain',
  65: 'Heavy rain',
  66: 'Freezing rain',
  67: 'Freezing rain',
  71: 'Light snow',
  73: 'Snow',
  75: 'Heavy snow',
  77: 'Snow grains',
  80: 'Light showers',
  81: 'Showers',
  82: 'Heavy showers',
  85: 'Snow showers',
  86: 'Heavy snow showers',
  95: 'Thunderstorm',
  96: 'Thunderstorm with hail',
  99: 'Thunderstorm with hail'
};

const cache = new Map();
const inflight = new Map();

function describeWeatherCode(code) {
  return WMO_TEXT[Number(code)] || 'Unknown conditions';
}

function demoWeather(location, source = 'demo', warning) {
  const payload = {
    now: { text: 'Partly cloudy', temp: 16, humidity: 65 },
    location,
    source,
    demo: true,
    updatedAt: new Date().toISOString()
  };
  if (warning) payload.warning = warning;
  return payload;
}

function normalizeOpenMeteo(data, { location }) {
  const current = data?.current;
  const temp = Number(current?.temperature_2m);
  const humidity = Number(current?.relative_humidity_2m);

  if (!current || !Number.isFinite(temp) || !Number.isFinite(humidity)) {
    throw new Error('Open-Meteo response does not contain current temperature and humidity');
  }

  return {
    now: {
      text: describeWeatherCode(current.weather_code),
      temp: Math.round(temp),
      humidity: Math.round(humidity)
    },
    location,
    source: 'open-meteo',
    demo: false,
    observedAt: current.time || null,
    updatedAt: new Date().toISOString()
  };
}

function normalizeQWeather(data, { location }) {
  if (String(data?.code) !== '200' || !data?.now) {
    throw new Error(`QWeather returned code ${data?.code ?? 'unknown'}`);
  }

  const temp = Number(data.now.temp);
  const humidity = Number(data.now.humidity);
  if (!Number.isFinite(temp) || !Number.isFinite(humidity)) {
    throw new Error('QWeather response does not contain numeric temperature and humidity');
  }

  return {
    now: {
      text: data.now.text || 'Unknown conditions',
      temp: Math.round(temp),
      humidity: Math.round(humidity)
    },
    location,
    source: 'qweather',
    demo: false,
    observedAt: data.now.obsTime || null,
    updatedAt: new Date().toISOString()
  };
}

async function fetchOpenMeteo({ latitude, longitude, location, fetchImpl = fetch }) {
  const url = new URL(OPEN_METEO_URL);
  url.searchParams.set('latitude', String(latitude));
  url.searchParams.set('longitude', String(longitude));
  url.searchParams.set('current', 'temperature_2m,relative_humidity_2m,weather_code');
  url.searchParams.set('timezone', 'Europe/Paris');

  const response = await fetchImpl(url, {
    headers: { accept: 'application/json' },
    signal: AbortSignal.timeout(FETCH_TIMEOUT_MS)
  });
  if (!response.ok) {
    throw new Error(`Open-Meteo HTTP ${response.status}`);
  }
  return normalizeOpenMeteo(await response.json(), { location });
}

async function fetchQWeather({ latitude, longitude, location, key, fetchImpl = fetch }) {
  const url = new URL(QWEATHER_URL);
  // QWeather expects "longitude,latitude".
  url.searchParams.set('location', `${longitude},${latitude}`);
  url.searchParams.set('key', key);
  url.searchParams.set('lang', 'en');

  const response = await fetchImpl(url, {
    headers: { accept: 'application/json' },
    signal: AbortSignal.timeout(FETCH_TIMEOUT_MS)
  });
  if (!response.ok) {
    throw new Error(`QWeather HTTP ${response.status}`);
  }
  return normalizeQWeather(await response.json(), { location });
}

async function getWeather({
  provider = config.weatherProvider,
  latitude = config.weatherLat,
  longitude = config.weatherLon,
  location = config.weatherLocation,
  qweatherKey = config.qweatherKey,
  fetchImpl = fetch
} = {}) {
  if (provider === 'demo') return demoWeather(location);

  if (provider === 'qweather' && !qweatherKey) {
    return demoWeather(location, 'demo', 'QWeather is selected but QWEATHER_KEY is not configured.');
  }

  const cacheKey = `${provider}:${latitude.toFixed(4)}:${longitude.toFixed(4)}`;
  const cached = cache.get(cacheKey);
  if (cached && Date.now() - cached.at < config.weatherCacheTtlMs) {
    return { ...cached.data, cached: true };
  }

  const pending = inflight.get(cacheKey);
  if (pending) return pending;

  const request = (async () => {
    try {
      const payload =
        provider === 'qweather'
          ? await fetchQWeather({ latitude, longitude, location, key: qweatherKey, fetchImpl })
          : await fetchOpenMeteo({ latitude, longitude, location, fetchImpl });
      cache.set(cacheKey, { at: Date.now(), data: payload });
      return payload;
    } catch (error) {
      console.warn(`[weather] live weather failed: ${error.message}`);
      return demoWeather(location, 'fallback', 'Live weather is unavailable; showing demo values.');
    } finally {
      inflight.delete(cacheKey);
    }
  })();

  inflight.set(cacheKey, request);
  return request;
}

function clearWeatherCache() {
  cache.clear();
  inflight.clear();
}

module.exports = {
  describeWeatherCode,
  demoWeather,
  normalizeOpenMeteo,
  normalizeQWeather,
  fetchOpenMeteo,
  fetchQWeather,
  getWeather,
  clearWeatherCache
};
