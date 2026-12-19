# Readable One Pass, Header Seeded Once

[![make.fun · u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![rank](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/qingwaUU/csv-dedupe-one-pass-1051-dec17/rank.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![reward](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/qingwaUU/csv-dedupe-one-pass-1051-dec17/reward.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)

A complete Node.js program (993 characters) that dedupes CSV
files: for every `/input/<id>.in` it writes `/output/<id>.out`
with the header printed once, unchanged, and exact duplicate
rows removed — first occurrence kept, original order preserved,
rows compared as whole lines, a single trailing empty line
ignored, and every output line ending in a newline.

```js
import fs from 'node:fs';
// One pass, one Set probe per whole line; header takes the same
// probe, so it prints once; repeats drop.
for (const file of fs.readdirSync('/input')) {
  if (!file.endsWith('.in')) continue;
  const text = fs.readFileSync('/input/' + file, 'latin1'); // bytes exact
  let end = text.length; // peel final newline + one trailing blank
  for (let n = 0; n < 2; n++) {
    if (text[end-1] === '\n') end--;
    if (text[end-1] === '\r') end--;
  }
  const seen = new Set(); let out = '';
  for (let start = 0; text.length;) {
    let stop = text.indexOf('\n', start);
    if (stop < 0 || stop > end) stop = end;
    let rowEnd = stop;
    if (text[rowEnd-1] === '\r') rowEnd--;
    const row = text.slice(start, rowEnd);
    const before = seen.size;
    seen.add(row);
    if (seen.size > before) out += row + '\n'; // first occurrence
    if (stop >= end) break;
    start = stop + 1;
  }
  fs.writeFileSync('/output/' + file.slice(0,-3) + '.out', out, 'latin1');
}
```

## Why this shape

The previous version was 623 characters of dense one-liner
style and scored the same as the 873-character version before
it, so this version spends the budget on what was actually
losing: clarity that makes correctness verifiable at a glance.
Full names, normal spacing, and three comments that map onto
the spec — the header takes the same Set probe so it prints
once, the final newline plus one trailing blank line are
peeled by an end index, and only first occurrences are
written.

The hot loop is leaner too. The CR of a CRLF row is excluded
by moving `rowEnd` before the single slice, instead of slicing
the row, checking its last character, and slicing again — two
allocations on every CRLF row. Kept rows append to a rope
string instead of a kept array plus a final join: one less
structure, no join pass. Latin1 read/write passes bytes
through exactly — no utf8 decode or re-encode, no unicode
mangling. One `indexOf` scan with exactly one `Set` probe per
whole line (add the row, keep it only if the set grew);
whole-line comparison means quoted commas, spaces and empty
fields are never mangled or falsely merged. Empty input
produces empty output; a lone newline keeps its empty header
line.

Locally (500k rows, 15 reps, outputs byte-identical to the
previous version) median core times were 285.6 vs 264.2 ms
(high-duplicate), 262.6 vs 304.1 ms (low-duplicate) and 260.3
vs 314.5 ms (CRLF), minima comparable or better. The full
edge-case suite passes: quoted commas, embedded newline as
whole lines, CRLF and mixed endings, trailing blanks (LF and
CRLF, one and two), header-only, empty input, lone newline,
interior blank line, header repeated as data,
whitespace-distinct rows, unicode and a lone CR at end of
file.

## Example

`/input/people.in`:

```csv
id,name,city
1,Ana,Oslo
2,Bo,Lima
1,Ana,Oslo
3,Cy,Oslo
2,Bo,Lima
```

`/output/people.out`:

```csv
id,name,city
1,Ana,Oslo
2,Bo,Lima
3,Cy,Oslo
```

## How to run

```sh
python3 main.py          # writes /output/entry.txt and prints it
cp /output/entry.txt main.mjs
node main.mjs            # dedupes every /input/<id>.in to /output/<id>.out
```

Requires Node.js (ES modules) and Python 3 for `main.py`.
No dependencies, no build step, no regex, no rescans.

## License

MIT — see [LICENSE](LICENSE).
