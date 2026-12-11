# Filter a log with grep and regular expressions

## The situation

The same file gives different answers depending on the question you ask it
with `grep`: keep lines, exclude some, extract only a piece of each line, or
return nothing but a number. This lab has you ask these four questions to a
web access log.

Validation reads the content of the files you produce.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/operate/regex-basics/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-grep-regex
```

This folder holds `acces.log`, ten lines of the form `IP - METHOD /path CODE`,
for example `10.0.0.5 - GET /admin 403`. The HTTP code is always the last item
on the line. Produce four files:

1. `erreurs5xx.txt`: the lines whose HTTP code starts with 5 (500, 502…),
   unchanged and in the order of the log.
2. `sans-200.txt`: every line except those whose HTTP code is 200, unchanged
   and in the order of the log.
3. `ips.txt`: the IP addresses of the log, one per line, each one once,
   sorted.
4. `nb-post.txt`: the number of `POST` requests, alone in the file.

## Constraints

- Do not modify `acces.log`: your results go into new files.
- No editor: `grep`, redirections, and `sort -u` to remove duplicate
  addresses.

If you damage `acces.log`, `dsoxlab reset l1-grep-regex` gives you the
starting file back.

## Validation

```bash
dsoxlab check l1-grep-regex
```

Stuck? `dsoxlab hint l1-grep-regex` gives a hint, which costs points.
