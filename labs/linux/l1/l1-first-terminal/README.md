# First steps in the terminal

Your prompt already tells you who you are, on which machine and in which
folder. This course teaches you to read it, to check it with a command, to save
time at the keyboard, then to edit a file without leaving the terminal.

Companion page: [Opening a terminal and understanding the prompt](https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/terminal-prompt/).

The structure of a command and finding help come in the next labs,
`l1-read-a-command` and `l1-get-help`.

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-first-terminal
```

Either way, you are in the lab's work folder. `pwd` prints its full path:

```bash
pwd
```

```text
/home/student/.local/share/dsoxlab/catalogs/linux/labs/linux/l1/l1-first-terminal/challenge/work
```

Keep this path in sight: you will come back to it at the end, for the
challenge. The course itself happens in your home directory and in `/tmp`. Go
to your home directory with `cd`, with nothing after it:

```bash
cd
```

In the examples, the account is called `student` and the machine `ubuntu-lab`.
You will see your own name and the name of your machine.

## 📚 1. Read your prompt, then check it

Look at your prompt:

```text
student@ubuntu-lab:~$
```

Spot three things: the word before `@`, the word after `@`, and the last
character.

The word before `@` is your user name. The `whoami` command ("who am I")
confirms it:

```bash
whoami
```

```text
student
```

The `hostname` command prints the machine name. Before running it, predict its
answer by reading your prompt. Then run it.

**Answer:**

```text
ubuntu-lab
```

It is the word after `@`. If your machine has a name with a domain (for
example `server.example.com`), the prompt only shows the first part, and
`hostname` may print the full name.

Does your prompt end with `$` or `#`? `$` means an ordinary account. `#` means
you are `root`, the administrator: the system no longer protects you from your
mistakes. Get into the habit of checking this character before any command
that deletes or changes something.

On AlmaLinux and RHEL, the prompt is in square brackets, with a space instead
of the `:`:

```text
[student@alma-lab ~]$
```

## 📚 2. Watch the prompt follow you around

The part after `:` tells you which folder you are in. `~` means your home
directory, the one you land in when you open the terminal.

`cd` changes folder. Type the following command, but before pressing Enter,
predict what the end of the prompt will become:

```bash
cd /tmp
```

Then `pwd` prints the full path of the folder you are in:

```bash
pwd
```

```text
student@ubuntu-lab:~$ cd /tmp
student@ubuntu-lab:/tmp$ pwd
/tmp
```

`~` was replaced by `/tmp`. On AlmaLinux and RHEL, the prompt only shows the
last name of the path: `[student@alma-lab tmp]$`.

Now, with no command given: go back to your home directory with `cd` and
nothing after it, and look at the prompt. Then find the full path hidden
behind `~`.

**Answer:**

```text
student@ubuntu-lab:/tmp$ cd
student@ubuntu-lab:~$ pwd
/home/student
```

`~` comes back, and `pwd` shows what it means: `/home/student`.

## 📚 3. Read a variable

The shell, the program that reads what you type, keeps information under
names. These are **variables**. `echo` prints text, and a `$` before a name
prints the value of the variable.

The `SHELL` variable holds the shell set for your account:

```bash
echo $SHELL
```

```text
/bin/bash
```

Your turn: the `USER` variable holds your user name. Print it, and compare
with the output of `whoami` from exercise 1.

**Answer:**

```text
student@ubuntu-lab:~$ echo $USER
student
```

Same name, reached in two different ways.

## 📚 4. Run a command again with the Up arrow

The shell keeps the list of what you typed. You do not need to type a command
again.

Run `date`. Wait a few seconds, press the **Up** arrow: the command comes back
on the line. Press Enter.

```text
student@ubuntu-lab:~$ date
Fri Dec 11 09:31:39 AM UTC 2026
student@ubuntu-lab:~$ date
Fri Dec 11 09:31:43 AM UTC 2026
```

The seconds changed: `date` reads the clock each time. The format may differ
on your machine, in your language for example.

Question: why does the challenge refuse a date copied from an example?

**Answer:**

Validation compares the date with the machine's clock. It needs at least the
current year. A date taken from an example can be wrong.

To find an older command, press Up several times. **Ctrl+R** also lets you
search this list by typing part of the command. It is optional here.

## 📚 5. Complete with Tab, get control back with Ctrl+C

Tab completes a name for you and avoids typos.

Type `hostn`, without Enter, then press **Tab**. The line becomes:

```text
student@ubuntu-lab:~$ hostname
```

Clear the line with **Ctrl+C**. Now type `who` then Tab. Nothing happens.
Press Tab a second time:

```text
student@ubuntu-lab:~$ who
who     whoami
student@ubuntu-lab:~$ who
```

Question: why did `hostn` complete on its own, and not `who`?

**Answer:**

Only one command starts with `hostn`, so Tab completes it. Several commands
start with `who` (`who` and `whoami`). Tab cannot tell which one you want. On
the second press, it shows the list.

Clear the line with Ctrl+C. Ctrl+C also stops a running command. `sleep 30`
waits 30 seconds doing nothing. Run it, then press Ctrl+C without waiting for
the end:

```text
student@ubuntu-lab:~$ sleep 30
^C
student@ubuntu-lab:~$
```

The prompt comes back at once.

| Key | Effect |
|---|---|
| Tab | completes a name; twice, lists the choices |
| Up arrow | brings back the previous command |
| Ctrl+C | stops the running command, or clears the line |
| Ctrl+D on an empty line | signals the end of input: the shell has nothing left to read and closes, as with `exit` |

Do not try Ctrl+D now: the shell would close, and your terminal with it.

## 📚 6. Create a file with nano

A server often has no graphical interface. To edit a file, you use an editor
that runs in the terminal. `nano` is the simplest one.

Open a new file, the course notebook:

```bash
nano /tmp/carnet.txt
```

```text
  GNU nano 7.2                     /tmp/carnet.txt




                                  [ New File ]
^G Help      ^O Write Out ^W Where Is  ^K Cut       ^T Execute   ^C Location
^X Exit      ^R Read File ^\ Replace   ^U Paste     ^J Justify   ^/ Go To Line
```

The bar at the bottom lists the shortcuts. `^` means **Ctrl**: `^O` reads
Ctrl+O. Your system may show these labels in another language. The keys stay
the same.

Type these three lines:

```text
# Do not erase this line
SHELL: <to fill in>
TERMINAL: <to fill in>
```

Save with **Ctrl+O**. nano suggests the file name at the bottom: confirm with
**Enter**. The message `[ Wrote 3 lines ]` appears. Quit with **Ctrl+X**.

`cat` prints the content of a file. Check your notebook:

```bash
cat /tmp/carnet.txt
```

```text
# Do not erase this line
SHELL: <to fill in>
TERMINAL: <to fill in>
```

If the terminal answers `nano: command not found`, nano is not installed.
Minimal images do not have it. Install it with `sudo apt install nano` on
Debian or Ubuntu, `sudo dnf install nano` on AlmaLinux or RHEL. Or move on to
vi, in exercise 8.

## 📚 7. Edit a file without breaking its structure

This is the challenge's move, learned here on the notebook.

You need two values. The first one comes from a command you have already
seen: your account's shell. The second one is new: `tty` prints the name of
the terminal you are typing in.

```bash
tty
```

```text
/dev/pts/1
```

The terminal and the shell are two different things. The terminal displays
the text. The shell reads your commands.

Your turn, with no command given: open the notebook again with the same
editor. Replace each `<to fill in>` with the real value. Do not touch the line
that starts with `#`. Save, quit, then print the notebook.

To reuse a value, select it in the terminal and copy it with Ctrl+Shift+C,
then paste it into nano with Ctrl+Shift+V, as in the lesson. If pasting does
not work in your terminal, type the value again: it is short.

**Answer:**

```text
student@ubuntu-lab:~$ cat /tmp/carnet.txt
# Do not erase this line
SHELL: /bin/bash
TERMINAL: /dev/pts/1
```

The `#` line is still there, no `<to fill in>` is left, and `TERMINAL` is a
`/dev/pts/` followed by a number. Yours may be different.

If `cat` still shows `<to fill in>`, what happened?

**Answer:**

The changes were not saved. When you quit with Ctrl+X without Ctrl+O, nano
asks:

```text
Save modified buffer?
 Y Yes
 N No           ^C Cancel
```

With `N`, it quits without writing anything. Open the notebook again, redo the
changes, then save with Ctrl+O and Enter before Ctrl+X. You can also answer
`Y` to this question, then Enter to keep the name.

## 📚 8. Get out of vi without damaging anything

`vi` is installed almost everywhere, even when nano is missing. Some commands
also open it on their own. So you need to know how to get out.

vi starts in **command mode**: the letters you type are orders, not text. The
four moves to know:

| You want to | Type |
|---|---|
| write text | `i`, then your text (`-- INSERT --` appears at the bottom) |
| go back to command mode | Esc |
| save and quit | Esc, then `:wq` and Enter |
| quit without saving | Esc, then `:q!` and Enter |

Open the notebook with vi:

```bash
vi /tmp/carnet.txt
```

Type the word `bonjour`, and nothing else. Look at the screen:

```text
# Do not erase this line
njour
SHELL: /bin/bash
TERMINAL: /dev/pts/1
~
-- INSERT --                                                  2,6           All
```

The word is not written in full. `b` moved the cursor, `o` opened a new line
and switched vi to insert mode. Only `njour` was written.

Your turn: get out of vi without saving what just happened. Then check that
the notebook is intact.

**Answer:**

Esc, then `:q!` and Enter. The notebook has not changed:

```text
student@ubuntu-lab:~$ cat /tmp/carnet.txt
# Do not erase this line
SHELL: /bin/bash
TERMINAL: /dev/pts/1
```

Commands that open an editor on their own read the `EDITOR` variable. When it
is empty, they often pick vi.

## 🧹 Cleanup

Delete the notebook. `rm` deletes a file without asking for confirmation, and
nothing goes to a trash can.

```bash
rm /tmp/carnet.txt
```

```text
student@ubuntu-lab:~$ cat /tmp/carnet.txt
cat: /tmp/carnet.txt: No such file or directory
```

## 🎯 The challenge

Go back to the lab's work folder: type `cd`, a space, then the path you
noted at the start with `pwd`. Paste it with Ctrl+Shift+V, or type it with Tab
on each folder name. The prompt changes: the folder shown now ends with
`work`.

Print the challenge file, without changing it for now:

```bash
cat premiers-pas.txt
```

You see header lines starting with `#`, then four lines `USER`, `MACHINE`,
`HOME` and `DATE` waiting for their value. Now follow the challenge statement
(`dsoxlab challenge`). If you damage the file,
`dsoxlab reset l1-first-terminal` gives you the starting file back.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| the prompt ends with `#` | you are `root` | if you became root with `sudo -i`, type `exit` to go back to your account |
| Tab completes nothing | no command starts that way, or several do | press Tab a second time to see the list |
| `nano: command not found` | nano is not installed | install it (exercise 6), or use vi |
| cannot get out of vi | vi is waiting for a command | Esc, then `:q!` and Enter |
| in vi, letters trigger strange actions | vi is in command mode | Esc, then `i` to write |
| `cat` shows the old content | the file was not saved | open it again, then Ctrl+O and Enter in nano |
