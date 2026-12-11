# Environment variables: export, PATH and a sourced env file

## The situation

Many projects ship an environment file that you source to set everything at
once: a few variables, one built from another, and the project's tool folder
put at the head of `PATH` so that its tools come first. Write that file for
the `dsoxlab` project.

Validation sources your file in a fresh shell, without anything from your
terminal, then checks what a program started afterwards receives.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/shell-efficiency/environment-variables/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-env-profiles
```

This folder is empty. Write in it a file `env.sh` that, once sourced from
this folder, leaves the environment in this state:

1. `PROJET` is `dsoxlab`, and a program started afterwards receives it.
2. `EDITOR` is `vim`, and a program started afterwards receives it.
3. `GREETING` is `Bienvenue sur dsoxlab`, built from the value of `PROJET`:
   if `PROJET` changes in the file, `GREETING` follows. A program started
   afterwards receives it.
4. The first folder of `PATH` is the `bin` folder of the directory the file
   is sourced from. The system folders stay in `PATH`, after it.

## Constraints

- Write the file with `echo` and redirections, or with an editor.
- Change neither `~/.bashrc`, nor `~/.profile`, nor `~/.bash_profile`.

`dsoxlab reset l1-env-profiles` gives you the starting folder back.

## Validation

```bash
dsoxlab check l1-env-profiles
```

Stuck? `dsoxlab hint l1-env-profiles` gives a hint, which costs points.
