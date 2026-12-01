const config = require('./config');
const express = require('express');
const cors = require('cors');
const path = require('node:path');
const db = require('./db');
const adminAuth = require('./middleware/auth');
const { notFound, errorHandler } = require('./middleware/errors');
const pkg = require('./package.json');

const app = express();
const startedAt = Date.now();

app.disable('x-powered-by');
app.set('trust proxy', 1);

app.use(
  cors({
    origin: config.corsOrigin === '*' ? true : config.corsOrigin.split(',').map((item) => item.trim())
  })
);
app.use(express.json({ limit: '1mb' }));

app.use(
  '/uploads',
  express.static(config.uploadDir, {
    fallthrough: true,
    index: false,
    dotfiles: 'ignore',
    maxAge: '365d',
    immutable: true
  })
);

app.get('/api/health', (req, res) => {
  try {
    db.prepare('SELECT 1 AS ok').get();
    res.json({
      status: 'ok',
      db: 'ok',
      version: pkg.version,
      uptime: Math.floor((Date.now() - startedAt) / 1000),
      time: new Date().toISOString(),
      weather: config.weatherProvider,
      transit: config.primApiKey && config.transitProvider === 'prim' ? 'prim' : 'demo'
    });
  } catch (error) {
    console.error('[health] database check failed:', error);
    res.status(503).json({ status: 'degraded', db: 'error', version: pkg.version });
  }
});

app.get('/api/auth-check', adminAuth, (req, res) => {
  res.json({ success: true, message: 'Authenticated successfully.' });
});

app.use('/api/content', require('./routes/content'));
app.use('/api/ad', require('./routes/ad'));
app.use('/api/data', require('./routes/data'));
app.use('/api/display', require('./routes/display'));
app.use('/api/devices', require('./routes/devices'));
app.use('/api/layouts', require('./routes/layouts'));
app.use('/api/zones', require('./routes/zones'));
app.use('/api/announcements', require('./routes/announcements'));

app.use(notFound);
app.use(errorHandler);

function start() {
  const server = app.listen(config.port, () => {
    console.log(`[server] Smart Screen API listening on http://localhost:${config.port}`);
    console.log(`[server] environment=${config.env} database=${path.basename(config.dbPath)}`);
    if (!config.qweatherKey) {
      console.warn('[server] QWEATHER_KEY is not set; /api/data/weather returns demo data.');
    }
  });

  server.on('error', (error) => {
    console.error('[server] failed to start:', error);
    process.exitCode = 1;
  });

  const shutdown = (signal) => {
    console.log(`[server] ${signal} received, shutting down.`);
    server.close(() => {
      try {
        db.close();
      } finally {
        process.exit(0);
      }
    });
    setTimeout(() => process.exit(1), 5000).unref();
  };

  process.on('SIGINT', () => shutdown('SIGINT'));
  process.on('SIGTERM', () => shutdown('SIGTERM'));

  return server;
}

if (require.main === module) {
  start();
}

module.exports = { app, start };
