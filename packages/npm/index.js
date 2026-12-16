'use strict';

const fs = require('fs');
const path = require('path');

const DATA_DIR = path.join(__dirname, 'data');
const VERSION = '2.2.0';

/**
 * Minimal RFC 4180 style CSV parser. Handles quoted fields, escaped quotes
 * and CRLF line endings. No dependencies on purpose.
 */
function parseCsv(text) {
  const rows = [];
  let row = [];
  let field = '';
  let inQuotes = false;

  const src = text.replace(/^\uFEFF/, '');

  for (let i = 0; i < src.length; i++) {
    const ch = src[i];

    if (inQuotes) {
      if (ch === '"') {
        if (src[i + 1] === '"') {
          field += '"';
          i++;
        } else {
          inQuotes = false;
        }
      } else {
        field += ch;
      }
      continue;
    }

    if (ch === '"') {
      inQuotes = true;
    } else if (ch === ',') {
      row.push(field);
      field = '';
    } else if (ch === '\n') {
      row.push(field);
      field = '';
      if (row.length > 1 || row[0] !== '') rows.push(row);
      row = [];
    } else if (ch === '\r') {
      // skip, handled by \n
    } else {
      field += ch;
    }
  }

  if (field !== '' || row.length > 0) {
    row.push(field);
    if (row.length > 1 || row[0] !== '') rows.push(row);
  }

  return rows;
}

function toValue(raw) {
  if (raw === '') return null;
  if (/^-?\d+(\.\d+)?$/.test(raw)) return Number(raw);
  return raw;
}

function csvPath(name) {
  const safe = String(name).replace(/\.csv$/i, '');
  if (!/^[a-z0-9-]+$/i.test(safe)) {
    throw new Error('Invalid dataset name: ' + name);
  }
  const file = path.join(DATA_DIR, safe + '.csv');
  if (!fs.existsSync(file)) {
    throw new Error(
      'Unknown dataset: ' + name + '. Run list() to see all ' + list().length + ' tables.'
    );
  }
  return file;
}

/**
 * All dataset names available in this package, sorted.
 * @returns {string[]}
 */
function list() {
  return fs
    .readdirSync(DATA_DIR)
    .filter((f) => f.toLowerCase().endsWith('.csv'))
    .map((f) => f.replace(/\.csv$/i, ''))
    .sort();
}

/**
 * Raw table: column names plus rows as objects, values coerced to numbers
 * where the cell is numeric.
 * @param {string} name
 * @returns {{name: string, columns: string[], rows: object[], count: number}}
 */
function table(name) {
  const rows = parseCsv(fs.readFileSync(csvPath(name), 'utf8'));
  if (rows.length === 0) return { name: name, columns: [], rows: [], count: 0 };

  const columns = rows[0];
  const out = [];

  for (let r = 1; r < rows.length; r++) {
    const cells = rows[r];
    const obj = {};
    for (let c = 0; c < columns.length; c++) {
      obj[columns[c]] = toValue(cells[c] === undefined ? '' : cells[c]);
    }
    out.push(obj);
  }

  return { name: String(name).replace(/\.csv$/i, ''), columns: columns, rows: out, count: out.length };
}

/**
 * Rows of one table, optionally filtered.
 * @param {string} name
 * @param {function|object} [filter] predicate function or {column: value} exact match
 * @returns {object[]}
 */
function load(name, filter) {
  const rows = table(name).rows;
  if (!filter) return rows;

  if (typeof filter === 'function') return rows.filter(filter);

  const keys = Object.keys(filter);
  return rows.filter((row) => keys.every((k) => row[k] === filter[k]));
}

module.exports = { list: list, table: table, load: load, version: VERSION };
