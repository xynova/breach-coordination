# Breach coordination dashboard

Owner: Digizoo (band colour `#f79720`, from Digizoo's brand tokens). Board: https://claude.ai/artifact/W3yCEobPbDYq9eadVKHyFn

`index.html` is the page. `README.md` says how to rebuild, check and publish it.

**CONSTRAINT:** MUST run `node check.mjs` after every change to `index.html` or to a CSV in the folder above, and before every publish.

- Enforcement: the last output line ends with `0 problems`.
- Violation: STOP, fix the page or the data, run it again. Publish nothing.

CORRECT: `20 page numbers checked against the data, 16 rule results, 0 problems`

PROHIBITED: publishing after editing one sentence, without running the script.

**CONSTRAINT:** A figure in a sentence MUST be drawn from a dataset or a `dash.calc`, marked with `data-source` and `data-field`. A new headline figure MUST also be added to `expected()` in `check.mjs`.

- Enforcement: `check.mjs` reports each listed number that is missing or differs from the CSV files.
- Violation: STOP, replace the typed number with a drawn one.

CORRECT: `<b data-draw='num' data-source='yotpo' data-field='victims' data-row='0'>...</b>`

PROHIBITED: `<b>53</b>`

**CONSTRAINT:** MUST re-read every heading and sentence that states a finding after the data changes, and rewrite each one the new figures no longer support.

- Enforcement: run `node check.mjs --shot <folder>` and read `1280.txt` from top to bottom against the figures on it.
- Violation: STOP, rewrite the claim or remove it, then tell the user which claims changed.

CORRECT: `Attacks through a supplier more than doubled after the patch.`

PROHIBITED: keeping `How attackers got in barely changed` when the supplier share went from 9% to 25%.

**CONSTRAINT:** A page rule MUST be kept in `checkRules()` in `index.html` and listed here, and the two MUST change together.

Rules checked in the page: owner band in the brand colour; text 14px or larger; no folded table or list; every figure drawn; no spaced em dash in prose; no sideways scroll; an icon on every finding tile; a back to top button.

- Enforcement: the list above matches the `rule(...)` calls in `checkRules()`.
- Violation: STOP, add the missing check or line.

CORRECT: add `rule('every chart has an axis label', ...)` and the words `an axis label on every chart` here in one change.

PROHIBITED: adding the sentence here with no check.

**CONSTRAINT:** MUST NOT list a victim's web domain or DNS settings on the page. The settings comparison MUST stay group totals.

- Enforcement: `hygiene-by-group.csv` is the only settings file the page reads.
- Violation: STOP, remove the rows, keep the totals.

CORRECT: `47% of the quiet victims block fake email.`

PROHIBITED: a table of named companies with `No email protection`.
