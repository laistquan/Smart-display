const express = require('express');
const config = require('../config');

const router = express.Router();

const WEATHER_TTL_MS = 5 * 60 * 1000;
const weatherCache = new Map();

function mockWeather(location, source = 'demo') {
  return {
    now: { text: 'Partly Cloudy', temp: 16, humidity: 65 },
    location,
    source,
    demo: true,
    updatedAt: new Date().toISOString()
  };
}

router.get('/weather', async (req, res) => {
  const location = String(req.query.location || '2.35,48.85').slice(0, 64);

  if (!config.qweatherKey || config.qweatherKey === 'YOUR_QWEATHER_KEY') {
    return res.json(mockWeather(location));
  }

  const cached = weatherCache.get(location);
  if (cached && Date.now() - cached.at < WEATHER_TTL_MS) {
    return res.json({ ...cached.data, cached: true });
  }

  try {
    const url = new URL('https://devapi.qweather.com/v7/weather/now');
    url.searchParams.set('location', location);
    url.searchParams.set('key', config.qweatherKey);
    url.searchParams.set('lang', 'en');

    // Never let a slow upstream hold the display request open.
    const response = await fetch(url, { signal: AbortSignal.timeout(3000) });
    if (!response.ok) {
      throw new Error(`QWeather HTTP ${response.status}`);
    }

    const data = await response.json();
    if (String(data.code) !== '200' || !data.now) {
      throw new Error(`QWeather returned code ${data.code}`);
    }

    const payload = {
      ...data,
      now: {
        ...data.now,
        temp: Number(data.now.temp),
        humidity: Number(data.now.humidity)
      },
      location,
      source: 'qweather',
      updatedAt: new Date().toISOString()
    };
    weatherCache.set(location, { at: Date.now(), data: payload });
    res.json(payload);
  } catch (error) {
    console.error(`[weather] ${error.message}`);
    res.json({
      ...mockWeather(location, 'fallback'),
      warning: 'Live weather is unavailable; showing demo values.'
    });
  }
});

router.get('/metro', (req, res) => {
  res.json({
    station: 'Paris Gare de Lyon',
    source: 'demo',
    demo: true,
    updatedAt: new Date().toISOString(),
    lines: [
      { line: 'Line 1', next: '2m', minutes: 2 },
      { line: 'Line 14', next: '6m', minutes: 6 },
      { line: 'RER A', next: '12m', minutes: 12 }
    ]
  });
});

module.exports = router;
