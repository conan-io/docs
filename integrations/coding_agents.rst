.. _integrations_coding_agents:

Coding agents
=============

The `Conan skill <https://github.com/conan-io/skills>`_ tells coding agents such as Claude Code, Codex, GitHub
Copilot, Cursor or Gemini CLI how to use Conan 2. A skill is a folder with a ``SKILL.md`` file that the agent loads
when a task needs it. The Conan skill covers the Conan 2 workflow with CMake and other build systems, common errors,
Conan 1 migration, creating packages and cross-building. It works with Conan 2.5 or later.

To install it, copy the ``skills/conan`` folder of the repository into the skills folder of your agent. Claude Code
reads ``.claude/skills``, and most other agents read ``.agents/skills``, in the project or in your home folder. You can
also install it with either of these commands. You only need one of them, and ``gh skill`` needs GitHub CLI 2.90 or
later.

.. tabs::

   .. code-tab:: bash npx

        $ npx skills add conan-io/skills

   .. code-tab:: bash GitHub CLI

        $ gh skill install conan-io/skills conan

The `README <https://github.com/conan-io/skills#install>`_ of the repository explains all the installation options.

When Conan detects that a coding agent runs it, its errors include a link to the skill, so that an agent that has not
loaded it can read it. :ref:`Environment variables<reference_environment_variables_coding_agents>` explains how Conan
detects coding agents and how to disable the link.
