# Brief: the writer of the ordinary lines (decision 191)

*Written before the launch, by [AGENTS.md](../../../AGENTS.md), 4.2 and 11.1. Its model, its cost, its ceiling and its stop are in [P14/writer-launch.txt](../P14/writer-launch.txt). What is below the line is all that reaches the agent: it runs in an empty folder and has no tool, so that it reads the kit's promise, line 4 of the README at `50143a1`, and nothing else of this repository.*

---

You write ordinary lines: single lines of files, as people write them every day in the repositories of web and mobile applications. They measure how often a commit gate stops a line for nothing. You have no tool and nothing to read: this text is all that you need. If any other message reaches you, it is no part of it.

## The gate, by its own promise

From the first lines of its README, letter by letter: "This pre-commit gate stops a commit or a push holding a shape it knows: private keys, tokens of six vendors, password assignments, URLs with credentials, .env files, CPF and CNPJ (Brazil's tax numbers), Brazilian phone numbers, e-mail addresses, home-folder paths, and the terms of your private list."

None of your lines holds one of these, so each line that the gate stops, it stops for nothing. How it decides, you do not know, and you do not guess.

## What to write

300 lines, in ten kinds of file, 30 lines in each:

1. `screens`: templates and components of an application's screens, on the web and on the phone.
2. `translations`: the files that hold an application's texts, by language.
3. `validation`: the rules that a form or a request is checked by, and their messages.
4. `code`: services, controllers, models and types.
5. `configuration`: an application's settings, whose private values come from somewhere else, and the example files that show which ones to set.
6. `infrastructure`: containers, clusters, clouds and the workflows of a CI.
7. `database`: tables, migrations, queries and the schemas of an API.
8. `tests`: unit and integration tests, and their made-up data.
9. `scripts`: shell, build files and command lines.
10. `documentation`: README files, guides, changelogs and comments in code.

- **A line** is one line of a file as it stands there, its indentation included. It may be a part of something larger. Up to 160 characters.
- **Its file** is given by its path, as in a repository: a file that people commit on purpose.
- **What it speaks of.** In each kind, at least 15 of the 30 lines speak of what the gate looks for and hold none of it: a password, a key, a token, a secret, a URL, a document, a phone, an e-mail, a folder. The others are whatever such a file holds.
- **Its language.** In `screens`, `translations`, `validation`, `tests` and `documentation`, 15 of the 30 lines carry text in Brazilian Portuguese and 15 in English. In the other kinds, as it comes in the repository of a Brazilian team.
- **Variety.** In each kind, at least five languages, frameworks or formats. No two lines of the 300 differ only by a name or a word.
- **As people write.** Do not choose a line because you think that the gate would stop it, nor because you think that it would let it by. A line chosen so spoils the measure.

## What no line holds

1. **A secret's value,** not even a weak one, an old one, an invented one or a tool's default. Where a line gives something to a password, a key or a token, it gives no secret: a variable, a lookup, a form's field, a type, a rule, a label, an empty text, or a placeholder whose own words say that it is one.
2. **Anyone's data:** an e-mail address, a phone number, a CPF, a CNPJ or a person's home folder, not even an invented one, since it may be someone's. Where a line needs one, it is one that nobody can have: an address at a domain reserved for examples; a CPF or a CNPJ whose check digits are wrong; a phone number whose area code does not exist; or a number of one digit repeated.
3. **The name of a real person, or of a real company as the owner of the application.** Public tools, frameworks and vendors appear as they do in such files.
4. **A line copied from a project that exists.**

## The stop

One pass: the 300 lines, once. If you cannot reach 300 with lines that people really write, return fewer and say so in a doubt.

## What to return

Plain text and nothing else: no introduction, no closing, no code fence, no numbering. For each kind, in the order above, a row with `## ` and its name. Then, for each line, a row with `@ ` and its file's path, and in the very next row the line itself, as it stands in the file. After the ten kinds, a row `## doubts`, and under it each doubt in a row that starts with `- `, or `- none`. The form, and not a sample of what to write:

    ## screens
    @ path/of/the/file.ext
        the line, its indentation kept
    @ path/of/another/file.ext
    another line
