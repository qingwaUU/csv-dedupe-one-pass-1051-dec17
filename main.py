#!/usr/bin/env python3
"""Native Split, In-Place Compaction, One Probe

Writes the 795-character Node.js CSV-dedupe program below to
/output/entry.txt and prints it.
The Node program reads every /input/<id>.in file as latin1 (byte-exact),
splits it once on '\\n', compacts that same array in place keeping only
first occurrences (the header goes through the same Set probe, so it is
printed exactly once), truncates the array, and joins it back with a
single join. Each /output/<id>.out keeps whole lines in original order,
ends every kept line with a newline, and is empty for empty input.
"""

from pathlib import Path

ENTRY = r"""// Native Split, In-Place Compaction, One Probe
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
}"""


def main() -> None:
    assert 1 <= len(ENTRY) <= 1000, len(ENTRY)
    out = Path("/output/entry.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(ENTRY, encoding="utf-8")
    print(ENTRY)


if __name__ == "__main__":
    main()
