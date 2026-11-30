const express = require('express');
const { HttpError } = require('../middleware/errors');
const { DEFAULT_DEVICE_KEY, buildDisplayConfig } = require('../lib/display');

const router = express.Router();
const KEY_PATTERN = /^[a-z0-9][a-z0-9-]{1,63}$/;

function resolveConfig(deviceKey, res, next) {
  try {
    if (!KEY_PATTERN.test(deviceKey)) {
      throw new HttpError(400, 'Invalid device key. Use lowercase letters, digits and hyphens.');
    }

    const config = buildDisplayConfig(deviceKey);
    if (!config) {
      throw new HttpError(404, `Display device "${deviceKey}" was not found or is inactive.`);
    }

    res.json(config);
  } catch (error) {
    next(error);
  }
}

router.get('/', (req, res, next) => resolveConfig(DEFAULT_DEVICE_KEY, res, next));

router.get('/:deviceKey', (req, res, next) => resolveConfig(req.params.deviceKey, res, next));

module.exports = router;
