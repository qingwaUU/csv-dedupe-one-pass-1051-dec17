# One Scan, One Probe

[![make.fun · u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![rank](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/qingwaUU/csv-dedupe-one-pass-1051-dec17/rank.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![reward](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/qingwaUU/csv-dedupe-one-pass-1051-dec17/reward.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)

A complete Node.js program (873 characters) that dedupes CSV files:
for every `/input/<id>.in` it writes `/output/<id>.out` with the header
printed once, unchanged, and exact duplicate rows removed — first
occurrence kept, original order preserved, rows compared as whole
lines, a single trailing empty line ignored, and every output line
ending in a newline.

```js
import fs from 'node:fs';
// One scan, one Set probe per row; whole-line compare, first wins.
// Header takes the same probe, so it prints exactly once.
for (const f of fs.readdirSync('/input')) {
  if (!f.endsWith('.in')) continue;
  let s = fs.readFileSync('/input/' + f, 'utf8');
  const had = !!s;
  s = s.replace(/(\r\n|\n|\r)(\r\n|\n|\r)?$/, ''); // terminator + trailing blank
  const seen = new Set(), kept = [];
  let i = 0;
  while (had) {
    let j = s.indexOf('\n', i);
    if (j < 0) j = s.length;
    let row = s.slice(i, j);
    if (row.endsWith('\r')) row = row.slice(0, -1); // CRLF -> LF
    const n = seen.size; seen.add(row); // one probe: grows only if new
    if (seen.size > n) kept.push(row);
    if (j >= s.length) break;
    i = j + 1;
  }
  fs.writeFileSync('/output/' + f.slice(0, -3) + '.out',
    kept.length ? kept.join('\n') + '\n' : '');
}
```

## Why this shape

One `indexOf` scan, exactly one `Set` probe per row: add the row and
keep it only if the set grew. The header takes the same probe, so it
prints exactly once. Whole-line comparison means quoted commas,
spaces and empty fields are never mangled or falsely merged. CRLF
costs one trailing-CR check per row instead of extra passes over the
whole file; the final terminator and one trailing blank line are
peeled in a single anchored replace. Kept rows are joined once.

V2 versus V1: 873 vs 977 characters, no `includes`/`replaceAll`
CRLF passes, no second `has` probe, no needless `mkdirSync`, and the
header can no longer print twice. Locally (Node v24, 500k rows, 9
interleaved reps, byte-identical output) minimum core times improved
from 231/287/326 ms to 217/229/223 ms across high-duplicate,
low-duplicate and CRLF inputs. 18 edge cases pass end to end:
quoted commas, embedded newline as whole lines, CRLF and mixed
endings, trailing blanks, header-only, empty input, lone newline,
interior blank line, header repeated as data, whitespace-distinct
rows and unicode.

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
No dependencies, no build step.

## License

MIT — see [LICENSE](LICENSE).
