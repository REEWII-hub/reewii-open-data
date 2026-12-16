'use strict';

const data = require('./index.js');

let failures = 0;

function check(label, condition, extra) {
  if (condition) {
    console.log('  ok   ' + label);
  } else {
    failures++;
    console.log('  FAIL ' + label + (extra ? ' -> ' + extra : ''));
  }
}

const names = data.list();
console.log('datasets: ' + names.length);

check('24 tables present', names.length === 24, 'got ' + names.length);

let totalRows = 0;
let totalCols = 0;

for (const n of names) {
  const t = data.table(n);
  totalRows += t.count;
  totalCols += t.columns.length;
  if (t.count === 0) check('table ' + n + ' has rows', false);
  if (!t.columns.includes('source_type')) check('table ' + n + ' has source_type column', false);
  if (!t.columns.includes('id')) check('table ' + n + ' has id column', false);
}

check('275 rows across all tables', totalRows === 275, 'got ' + totalRows);

const sofa = data.table('sofa-seat-room');
check('sofa-seat-room parses', sofa.count > 0, 'rows ' + sofa.count);
check('numeric coercion works', typeof sofa.rows[0].width_in === 'number', typeof sofa.rows[0].width_in);

const filtered = data.load('sofa-seat-room', (r) => r.seats === 2);
check('predicate filter works', filtered.length > 0, filtered.length);
check('exact match filter works', Array.isArray(data.load('rug-size-room', { furniture: 'Loveseat' })));

let threw = false;
try {
  data.table('does-not-exist');
} catch (e) {
  threw = true;
}
check('unknown table throws', threw);

let rejected = false;
try {
  data.table('../../etc/passwd');
} catch (e) {
  rejected = true;
}
check('path traversal rejected', rejected);

console.log('rows ' + totalRows + ', columns ' + totalCols);
console.log(failures === 0 ? 'ALL PASS' : failures + ' FAILURES');
process.exit(failures === 0 ? 0 : 1);
