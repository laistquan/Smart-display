class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.name = 'HttpError';
    this.status = status;
  }
}

function notFound(req, res) {
  res.status(404).json({
    error: 'Not found',
    path: req.originalUrl
  });
}

function errorHandler(err, req, res, next) {
  if (res.headersSent) {
    return next(err);
  }

  let status = err.status || err.statusCode || 500;
  let message = err.message || 'Internal server error.';

  if (err.name === 'MulterError') {
    if (err.code === 'LIMIT_FILE_SIZE') {
      status = 413;
      message = 'File is too large. The maximum upload size is 10 MB.';
    } else if (err.code === 'LIMIT_FILE_COUNT' || err.code === 'LIMIT_UNEXPECTED_FILE') {
      status = 400;
      message = 'Only one file can be uploaded per request.';
    } else {
      status = 400;
      message = `Upload rejected (${err.code}).`;
    }
  }

  if (status >= 500) {
    console.error(`[error] ${req.method} ${req.originalUrl}`, err);
    message = 'Internal server error.';
  } else if (status >= 400) {
    console.warn(`[warn] ${req.method} ${req.originalUrl} -> ${status}: ${message}`);
  }

  res.status(status).json({ error: message });
}

module.exports = { HttpError, notFound, errorHandler };
