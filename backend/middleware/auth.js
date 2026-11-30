const basicAuth = require('express-basic-auth');
const config = require('../config');

// Shared Basic Auth middleware. Credentials are validated by config.js at
// startup, so there is no fallback password to forget in production.
const adminAuth = basicAuth({
  users: { [config.adminUsername]: config.adminPassword },
  challenge: false,
  unauthorizedResponse: { error: 'Unauthorized access.' }
});

module.exports = adminAuth;
