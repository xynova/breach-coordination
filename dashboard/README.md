# Breach coordination dashboard

The page behind the board "December breach coordination test". It reads the CSV files in the folder above.

## Rebuild the data

Follow "Getting the data again" in `../README.md`. Then change the cut-off date in `index.html` and `CUTOFF` in `check.mjs`.

## Check

```sh
npm install --ignore-scripts
node check.mjs                  # runs the page in headless Chrome at 1280px and 400px
node check.mjs --shot /tmp/shot # also saves a screenshot and the page text
```

`check.mjs` stands in for the board's `dash` library, so it proves the page's own code and figures, not how claude.ai draws it.

## Publish

The board keeps the page and data in its database. Upload each changed CSV as an asset, point its dataset at the new address, stamp `index.html` with a version label, and write it to the document `files/index.html`.
