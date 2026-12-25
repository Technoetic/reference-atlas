// The words of a quotation, without the Markdown the document was written in.
import assert from 'node:assert/strict';
import test from 'node:test';
import { plainExcerpt } from '../src/core/excerpt.mjs';

const same = cases => {
  for (const [stored, shown] of cases) assert.equal(plainExcerpt(stored), shown);
};

test('marks go and words stay', () => same([
  ['- **Rule:** see [A-MEM](https://arxiv.org/abs/2502.12110 "paper") and `link_notes()`.', 'Rule: see A-MEM and link_notes().'],
  ['| [`tool`](https://example.org) | what *it* does | |', 'tool · what it does'],
  ['> 1. [x] <https://example.org/a_b_c>', 'example.org/a_b_c'],
  ['Read [the [old] name](https://example.org/a_(b)) first', 'Read the [old] name first'],
  ['snake_case_name and 2 * 3 * 4 stay &amp; so does \\|', 'snake_case_name and 2 * 3 * 4 stay & so does |'],
  ['`**not bold** [not](a link)`', '**not bold** [not](a link)'],
  ['', ''],
]));

test('a cut inside a code span does not turn the rest of the quotation inside out', () => same([
  ['… `run` and [the guide](https://example.org) … ends with `half a …', '… run and the guide … ends with half a …'],
  ['… half`, then `whole one` and [the guide](https://example.org)', '… half, then whole one and the guide'],
  ['… half` between `whole` [link](https://example.org) and `half …', '… half between whole link and half …'],
  ['Whole `one` and [link](https://example.org) … `two` …', 'Whole one and link … two …'],
]));

test('a backtick that the document itself left alone stays', () => same([
  ['The ` key stays.', 'The ` key stays.'],
  ['A literal `…` stays, and so does ` … ` here', 'A literal … stays, and so does … here'],
]));
