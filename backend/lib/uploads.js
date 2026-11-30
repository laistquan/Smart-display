const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const multer = require('multer');
const config = require('../config');
const { HttpError } = require('../middleware/errors');

const MIME_BY_EXT = {
  '.jpg': ['image/jpeg', 'image/jpg', 'image/pjpeg'],
  '.jpeg': ['image/jpeg', 'image/jpg', 'image/pjpeg'],
  '.png': ['image/png'],
  '.gif': ['image/gif'],
  '.mp4': ['video/mp4', 'application/mp4']
};

const IMAGE_EXTENSIONS = new Set(['.jpg', '.jpeg', '.png', '.gif']);
const CONTENT_EXTENSIONS = new Set([...IMAGE_EXTENSIONS, '.mp4']);

function extensionOf(filename) {
  return path.extname(filename || '').toLowerCase();
}

function normalizeOriginalName(filename) {
  // Accept both POSIX and Windows separators from the multipart client.
  const base = String(filename || 'upload').split(/[\\/]/).pop() || 'upload';
  // Strip control characters and keep the name readable in the admin table.
  const cleaned = base.replace(/[\u0000-\u001f\u007f]/g, '').trim();
  return (cleaned || 'upload').slice(0, 255);
}

function ensureUploadDir() {
  fs.mkdirSync(config.uploadDir, { recursive: true });
}

function createUploader(kind) {
  const allowed = kind === 'ad' ? IMAGE_EXTENSIONS : CONTENT_EXTENSIONS;
  const allowedLabel =
    kind === 'ad' ? 'JPG, PNG or GIF' : 'JPG, PNG, GIF or MP4';

  const storage = multer.diskStorage({
    destination: (req, file, cb) => {
      ensureUploadDir();
      cb(null, config.uploadDir);
    },
    filename: (req, file, cb) => {
      // UUID + canonical extension: no user-controlled characters, no mojibake.
      cb(null, `${crypto.randomUUID()}${extensionOf(file.originalname)}`);
    }
  });

  return multer({
    storage,
    limits: { fileSize: config.maxUploadBytes, files: 1 },
    // Multer/busboy defaults to latin1 for multipart filenames; UTF-8 keeps
    // Chinese/European names readable when we store `original_name`.
    defParamCharset: 'utf8',
    fileFilter: (req, file, cb) => {
      const ext = extensionOf(file.originalname);
      const acceptedMimes = MIME_BY_EXT[ext];
      if (!allowed.has(ext) || !acceptedMimes?.includes(file.mimetype)) {
        return cb(new HttpError(415, `Unsupported file type. Allowed: ${allowedLabel}.`));
      }
      cb(null, true);
    }
  });
}

const SIGNATURES = {
  '.jpg': (buf) => buf.length >= 3 && buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff,
  '.jpeg': (buf) => buf.length >= 3 && buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff,
  '.png': (buf) =>
    buf.length >= 8 &&
    buf.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a])),
  '.gif': (buf) => buf.length >= 4 && buf.subarray(0, 4).toString('ascii') === 'GIF8',
  '.mp4': (buf) => buf.length >= 12 && buf.subarray(4, 8).toString('ascii') === 'ftyp'
};

/**
 * The extension and the client-declared MIME type are both attacker-controlled.
 * Read the first bytes after Multer writes the file and reject anything whose
 * signature does not match its extension.
 */
function assertSignature(file) {
  if (!file?.path) {
    throw new HttpError(400, 'A file is required.');
  }

  const ext = extensionOf(file.originalname);
  const check = SIGNATURES[ext];
  const header = Buffer.alloc(16);
  let bytesRead = 0;
  let fd;

  try {
    fd = fs.openSync(file.path, 'r');
    bytesRead = fs.readSync(fd, header, 0, header.length, 0);
  } finally {
    // Windows cannot unlink a file while a handle is still open.
    if (fd !== undefined) fs.closeSync(fd);
  }

  if (!check || bytesRead === 0 || !check(header.subarray(0, bytesRead))) {
    removeUploadedFile(file.path);
    throw new HttpError(415, 'File content does not match its extension.');
  }
}

function removeUploadedFile(fileOrPath) {
  const target = typeof fileOrPath === 'string' ? fileOrPath : fileOrPath?.path;
  if (!target) return;
  try {
    fs.unlinkSync(target);
  } catch (error) {
    if (error.code !== 'ENOENT') {
      console.error(`[uploads] failed to remove ${target}:`, error.message);
    }
  }
}

function mediaTypeFor(filename) {
  return extensionOf(filename) === '.mp4' ? 'video' : 'image';
}

module.exports = {
  createUploader,
  assertSignature,
  removeUploadedFile,
  normalizeOriginalName,
  mediaTypeFor,
  extensionOf
};
