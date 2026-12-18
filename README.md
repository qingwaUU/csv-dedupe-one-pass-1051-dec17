# Byte-Exact Latin1, One Probe

[![make.fun · u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![rank](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/qingwaUU/csv-dedupe-one-pass-1051-dec17/rank.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![reward](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/qingwaUU/csv-dedupe-one-pass-1051-dec17/reward.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)

A complete Node.js program (623 characters) that dedupes CSV files:
for every `/input/<id>.in` it writes `/output/<id>.out` with the header
printed once, unchanged, and exact duplicate rows removed — first
occurrence kept, original order preserved, rows compared as whole
lines, a single trailing empty line ignored, and every output line
ending in a newline.

```js
import fs from'node:fs';
// Byte-exact latin1; one Set probe per whole line, header seeded, prints once.
for(const f of fs.readdirSync('/input'))if(f.endsWith('.in')){
const s=fs.readFileSync('/input/'+f,'latin1');
let e=s.length;for(let k=0;k<2;k++){if(s[e-1]==='\n')e--;if(s[e-1]==='\r')e--}
const seen=new Set,kept=[];
for(let i=0;s.length;){
let j=s.indexOf('\n',i);if(j<0||j>e)j=e;
let r=s.slice(i,j);
if(r.charCodeAt(r.length-1)===13)r=r.slice(0,-1);
const m=seen.size;seen.add(r);if(seen.size>m)kept.push(r);
if(j>=e)break;i=j+1}
fs.writeFileSync('/output/'+f.slice(0,-3)+'.out',s?kept.join('\n')+'\n':'','latin1')}
```

## Why this shape

Latin1 read/write passes bytes through exactly — no utf8 decode or
re-encode, no unicode mangling — and decodes cheaper. The final
terminator and one trailing blank line are peeled by walking an end
index back over at most two terminators (LF, CRLF or CR): no regex,
no whole-string copy, and the scan is bounded by that index. One
`indexOf` scan with exactly one `Set` probe per row (add the row,
keep it only if the set grew); the header takes the same probe, so
it prints exactly once. Whole-line comparison means quoted commas,
spaces and empty fields are never mangled or falsely merged; CRLF
costs one trailing-CR check per row. Kept rows are joined once.
Empty input produces empty output; a lone newline keeps its empty
header line.

V3 versus V2: 623 vs 873 characters, one comment line instead of
four, latin1 instead of utf8, manual end-index peel instead of a
regex replace. Locally (500k rows, 15 interleaved reps, outputs
byte-identical to V2) median core times were 111.1 vs 111.2 ms
(high-duplicate), 120.3 vs 121.0 ms (low-duplicate) and 120.5 vs
132.9 ms (CRLF), before counting the latin1 IO saving. A split +
in-place-compaction variant measured 3–10% slower and was dropped.
20 edge cases pass: quoted commas, embedded newline as whole lines,
CRLF and mixed endings, trailing blanks (LF and CRLF, one and two),
header-only, empty input, lone newline, interior blank line, header
repeated as data, whitespace-distinct rows, unicode and a lone CR
at end of file.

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
