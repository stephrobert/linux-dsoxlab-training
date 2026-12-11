# Transform and aggregate text with cut, sort, uniq, sed and awk

## The situation

Each text tool of the shell does one thing: `cut` slices a column, `sort`
sorts, `uniq` counts, `awk` computes, `tr` and `sed` replace. This lab has you
draw four facts from a sales file by picking the right tool for each
question.

Validation reads the content of the files you produce.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/files-and-text/filter-text/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-text-processing
```

This folder holds `ventes.csv`, eight lines of the form
`date;region;product;amount`, for example `2026-01-05;nord;clavier;45`.
Produce four files:

1. `regions.txt`: the regions, one per line, each one once, sorted.
2. `nb-par-region.txt`: the number of sales of each region, one line per
   region of the form `<count> <region>`, for example `4 ouest`. Spaces at the
   start of the line are accepted.
3. `total.txt`: the sum of the `amount` column, alone in the file.
4. `en-csv.txt`: `ventes.csv` line by line, with every `;` replaced by `,`.

## Constraints

- Do not modify `ventes.csv`: your results go into new files.
- No editor or spreadsheet: text tools and redirections. You may use
  intermediate files.

If you damage `ventes.csv`, `dsoxlab reset l1-text-processing` gives you the
starting file back.

## Validation

```bash
dsoxlab check l1-text-processing
```

Stuck? `dsoxlab hint l1-text-processing` gives a hint, which costs points.
