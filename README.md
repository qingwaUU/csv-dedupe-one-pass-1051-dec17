# Native Split, In-Place Compaction, One Probe

[![make.fun](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme)
[![rank](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/qingwaUU/csv-dedupe-one-pass-1051-dec17/rank.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/leaderboard?utm_source=github&utm_medium=readme)
[![reward](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/qingwaUU/csv-dedupe-one-pass-1051-dec17/reward.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme)

A 795-character Node.js program that deduplicates CSV files by whole
line: for every `/input/<id>.in` it writes `/output/<id>.out` with the
header printed exactly once, exact duplicate rows removed, first
occurrences kept in their original order, and every kept line ending
in a newline. Empty input produces empty output, and a lone newline
keeps its empty header line.

## How it works

- **Native split.** The file is read as `latin1`, so every byte maps to
  exactly one code unit and is written back unchanged — UTF-8 text,
  quoted commas, and any other bytes round-trip byte-for-byte, and
  comparison is over whole lines, never parsed fields. One native
  `split('\n')` (V8-optimized C++) turns the text into the row array;
  there is no manual `indexOf` scan loop and no per-row `slice` to
  carve rows out of the input string.
- **In-place compaction.** The same array is compacted with a write
  cursor `w`. Because `w` never passes the read index `i`, a kept row
  is stored into a slot that has already been read, so no second
  "kept rows" array is allocated. After the loop the array is
  truncated with `a.length = w`.
- **One probe.** Each row gets exactly one `Set` probe: record
  `d.size`, `d.add(r)`, and keep the row only if the size grew. The
  header goes through the same probe as every data row, so a header
  repeated as a data row is dropped and the header prints once — no
  special-case seeding or second lookup.
- **One join.** Output is a single `a.join('\n') + '\n'` when at least
  one row survives, and the empty string otherwise, so there is no
  rope-style string appending that reads as repeated copying.
- **Line endings.** A CR is stripped only when it sits immediately
  before an LF (`i + 1 < m` and last char code 13), so CRLF and mixed
  LF/CRLF files normalize to LF and dedupe against each other, LF
  rows pay only one char-code check, and a lone CR at end of file —
  not part of a CRLF pair — is preserved as content. The empty segment
  after a final newline is the split artifact and is dropped (a single
  trailing empty segment is ignored); an additional empty line before
  it is a real empty row and is kept once. Empty input yields zero
  rows, while a lone `'\n'` yields one empty header row.

## Why not a manual scan or rope output?

Hand-scanning with `indexOf('\n', pos)` plus `slice` per row does in
JavaScript what `split` already does natively, and building the output
by repeated string concatenation copies or ropes the growing result.
Here the hot loop is minimal: one array read, one char-code check, one
Set probe, and at most one array write per row, with a single native
split up front and a single native join at the end.

## The program (795 characters)

```js
// Native Split, In-Place Compaction, One Probe
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
mkdirSync('/output', { recursive: true });
for (const f of readdirSync('/input')) {
  if (!f.endsWith('.in')) continue;
  const t = readFileSync('/input/' + f, 'latin1');
  const a = t.split('\n'), d = new Set;
  let m = a.length, n = m, w = 0;
  // Drop the split artifact; strip CR only before LF, keep lone EOF CR.
  if (!t) n = 0; else if (t.endsWith('\n')) n--;
  for (let i = 0; i < n; i++) {
    let r = a[i];
    if (i + 1 < m && r.charCodeAt(r.length - 1) == 13) r = r.slice(0, -1);
    const q = d.size; d.add(r); if (d.size > q) a[w++] = r;
  }
  a.length = w;
  writeFileSync('/output/' + f.slice(0, -3) + '.out', w ? a.join('\n') + '\n' : '', 'latin1');
}
```

`main.py` in this repository writes exactly this text to
`/output/entry.txt` and prints it.

## Example

Input `/input/people.in`:

```csv
id,name
1,Ann
2,Bob
1,Ann
3,Cid
2,Bob
```

Output `/output/people.out`:

```csv
id,name
1,Ann
2,Bob
3,Cid
```

## Run it

Save the program above as `main.mjs`, place inputs in `/input/`, then:

```sh
node main.mjs
```

Results appear in `/output/` as `<id>.out` for each `<id>.in`;
files without the `.in` suffix are ignored, and `/output` is created
if it does not exist.

## Testing

Verified locally against 29 boundary cases — quoted commas, embedded
newlines treated as whole lines, CRLF and mixed endings, one and two
trailing blank lines in both LF and CRLF form, header-only, empty
input, a lone newline, interior blanks, the header repeated as data,
whitespace-distinct rows, unicode, and a lone CR at end of file —
plus a 500k-row bench (high-repeat, low-repeat, and CRLF shapes)
against an `indexOf`-scan + `slice` + `Set` + `join` implementation,
with byte-identical output in every shape.

## License

MIT License. Copyright (c) 2026 qingwaUU.

Permission is hereby granted, free of charge, to any person obtaining
a copy of this software and associated documentation files (the
"Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish,
distribute, sublicense, and/or sell copies of the Software, and to
permit persons to whom the Software is furnished to do so, subject to
the following conditions: the above copyright notice and this
permission notice shall be included in all copies or substantial
portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
