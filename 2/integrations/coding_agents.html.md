<a id="integrations-coding-agents"></a>

# Coding agents

The [Conan skill](https://github.com/conan-io/skills) tells coding agents such as Claude Code, Codex, GitHub
Copilot, Cursor or Gemini CLI how to use Conan 2. A skill is a folder with a `SKILL.md` file that the agent loads
when a task needs it. The Conan skill covers the Conan 2 workflow with CMake and other build systems, common errors,
Conan 1 migration, creating packages and cross-building. It works with Conan 2.5 or later.

To install it, ask your agent:

```text
Install the Conan skill from https://github.com/conan-io/skills
```

The agent follows the installation steps in the README of the repository. You can also install it yourself with
either of these commands. You only need one of them, and `gh skill` needs GitHub CLI 2.90 or later.

npx

GitHub CLI

```bash
$ npx skills add conan-io/skills
```

```bash
$ gh skill install conan-io/skills conan
```

The [README](https://github.com/conan-io/skills#install) of the repository explains all the installation options.

When Conan detects that a coding agent runs it, its errors include a link to the skill, so that an agent that has not
loaded it can read it. [Environment variables](https://docs.conan.io/2/reference/environment.html.md#reference-environment-variables-coding-agents) explains how Conan
detects coding agents and how to disable the link.
