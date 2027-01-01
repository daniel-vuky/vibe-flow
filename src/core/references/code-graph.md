# Using the code graph

Only when `code_graph` in the flow settings is `codegraph`. With `none`, `unset` or no such setting, do not read on, do not look for it and do not ask: only `{{command:setup}}` asks.

[CodeGraph](https://github.com/colbymchenry/codegraph) keeps an index of the code in `.codegraph/`: each function and type, and who calls or uses it. It finds the places to read. **The code itself is the proof:** before you build on an answer or report a finding, look at the line it names.

## Which command

Run them from the top folder of the repository.

| You want to know | Command |
|---|---|
| Where something happens, in code you do not know yet | `codegraph explore "<question with names from the code>"` |
| Who calls or uses this function | `codegraph callers <name> --limit 100`, with `--file <path>` when the name exists more than once |
| One function with what it calls and who calls it | `codegraph node <name>` |
| What a change to it reaches | `codegraph impact <name>` |

- `explore` answers with up to 25,000 characters. Use it to get to know an area, and the others for one name.
- For a text, a configuration key or a file name, search the text as usual. Also do that for names that are built while the program runs, which the graph cannot see.
- "Nobody calls it" is not proof. Search the text for the name before you delete something or change what it takes or returns.
- Do not choose the tests to run with `codegraph affected`: in a large project it names most of them.

## Keep it current

A command answers from the last index **without saying that it is old**. Run `codegraph sync` before the first question, and again when the code changed since: after a switch of branch, a merge or an edit.

Give each command a limit of 60 seconds, and `sync` one of 5 minutes, with the time limit of the tool you run commands with. When `codegraph` is missing, there is no index here, or a command fails or runs out of time, go on with the usual search for the rest of this work. Do not install it, build the index, or ask the owner.

## Who does what in a build

- **The lead** runs `codegraph sync` once in step 1 of `start-ticket`, and before each review. If that fails, write in the run file that this run goes without the graph, name this file in no brief, and say it in the final report.
- **Briefs** of implementers and reviewers name the full path of this file while the graph works.
<!-- only: claude -->
- **A reviewer** has no command line. It asks the tool `mcp__codegraph__codegraph_explore`, if it has it, with the names of the functions it wants to know about. Without that tool it searches as usual.
<!-- only: codex -->
- **A reviewer** runs only the commands of the table, never `codegraph sync`, which writes.
<!-- end only -->
