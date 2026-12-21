.. _reference_commands_workspace:

conan workspace
===============

.. include:: ../../common/experimental_warning.inc


The ``conan workspace`` command allows to open, add, and remove packages from the current workspace. Check the
``conan workspace -h`` help and the help of the subcommands to check their usage.


.. autocommand::
    :command: conan workspace -h


conan workspace init
--------------------

.. autocommand::
    :command: conan workspace init -h


The command ``conan workspace init [path]`` creates an empty ``conanws.yml`` file and a minimal ``conanws.py`` within that path
if they don't exist yet. That path can be relative to your current working directory.

.. code-block:: bash

   $ conan workspace init myfolder
   Created empty conanws.yml in myfolder
   Created minimal conanws.py in myfolder


conan workspace [add | remove]
------------------------------

.. autocommand::
    :command: conan workspace add -h

.. autocommand::
    :command: conan workspace remove -h


Use these commands to add or remove editable packages to the current workspace. The ``conan workspace add <path>``
folder must contain a ``conanfile.py``. That path can be relative to your current workspace.

When adding a package, the reference ``conan workspace add --ref <ref>`` can be used instead of the individual
arguments  ``--name``, ``--version``, etc.
Also, the optional ``--folder`` argument can be used to control the relative path (to the workspace root) where 
the package will be added. Subfolders are allowed, e.g. ``--folder=libs/mypkg``.

The ``conanws.py`` has a default implementation, but it is possible to override the default behavior:

.. code-block:: python
   :caption: conanws.py

   import os
   from conan import Workspace

   class MyWorkspace(Workspace):
      def name(self):
         return "myws"

      def add(self, ref, path, *args, **kwargs):
         self.output.info(f"Adding {ref} at {path}")
         super().add(ref, path, *args, **kwargs)

      def remove(self, path, *args, **kwargs):
         self.output.info(f"Removing {path}")
         return super().remove(path, *args, **kwargs)

See :ref:`conan workspace complete<workspace_complete_command>` command to open/add multiple packages that are missing
in the package to connect different packages already existing in the workspace.


conan workspace info
--------------------

.. autocommand::
    :command: conan workspace info -h


Use this command to show information about the current workspace

.. code-block:: bash

   $ cd myfolder
   $ conan new workspace
   $ conan workspace info
   WARN: Workspace found
   WARN: Workspace is a dev-only feature, exclusively for testing
   name: myfolder
   folder: /path/to/myfolder
   packages
     - path: liba
       ref: liba/0.1
     - path: libb
       ref: libb/0.1
     - path: app1
       ref: app1/0.1


conan workspace clean
---------------------

.. autocommand::
    :command: conan workspace clean -h


The new ``conan workspace clean`` command removes by default the ``output-folder`` of every package in the workspace if it was defined.
If it is not defined, it won't remove anything by default, as removing files in user space is dangerous, and could destroy user changes or files.
It would be recommended that users manage that cleaning with ``git clean -xdf`` or similar strategies.
It is also possible to define a custom clean logic by implementing the ``clean()`` method:

.. code-block:: python

   class Ws(Workspace):
      def name(self):
         return "my_workspace"
      def clean(self):
         self.output.info("MY CLEAN!!!!")



conan workspace open
--------------------

.. autocommand::
    :command: conan workspace open -h


The new ``conan workspace open`` command implements a new concept. The packages containing an ``scm`` information in
the ``conandata.yml`` (with ``git.coordinates_to_conandata()``) can be automatically cloned and checkout inside the
current workspace from their Conan recipe reference (including recipe revision).

The optional ``--folder`` argument can be used together with an explicit reference to control the relative path
(to the workspace root) where the package will be cloned. Subfolders are allowed, e.g. ``--folder=libs/mypkg``:

.. code-block:: bash

   $ conan workspace open mypkg/1.0 --folder=libs/mypkg


If ``conan workspace open`` is called without a reference argument, it will read the current ``conanws`` file and
automatically open every package it defines whose folder doesn't already exist yet, cloning each one into its
workspace-defined path:

.. code-block:: bash

   $ conan workspace open


See :ref:`conan workspace complete<workspace_complete_command>` command to open/add multiple packages that are missing
in the package to connect different packages already existing in the workspace.


conan workspace root
--------------------

.. autocommand::
    :command: conan workspace root -h


Return the folder containing the conanws.py/conanws.yml workspace file.


conan workspace source
----------------------

.. autocommand::
    :command: conan workspace source -h

The command ``conan workspace source`` performs the equivalent of ``conan source <package-path>`` for every ``package``
defined within the workspace.


conan workspace install
-----------------------

.. autocommand::
    :command: conan workspace install -h


The command ``conan workspace install`` performs the equivalent of ``conan install <package-path>`` for every ``package``
defined within the workspace in the correct order.

.. versionadded:: 2.36
    The ``--format=json`` argument.

With ``--format=json``, the command outputs the ``build-order`` graph that has been used to install the workspace packages.


conan workspace build
---------------------

.. autocommand::
    :command: conan workspace build -h


The command ``conan workspace build`` performs the equivalent of ``conan build <package-path>`` for every ``package``
defined within the workspace in the correct order.

.. versionadded:: 2.36
    The ``--format=json`` argument.

With ``--format=json``, the command outputs the ``build-order`` graph that has been used to build the workspace packages.


conan workspace create
----------------------

.. autocommand::
    :command: conan workspace create -h

The command ``conan workspace create`` performs the equivalent of ``conan create <package-path>`` for every ``package``
defined within the workspace in the correct order. They will be created in the Conan cache, not locally.


conan workspace super-install
-----------------------------

.. autocommand::
    :command: conan workspace super-install -h


The command ``conan workspace super-install`` is useful to install and build the current workspace
as a monolithic super-project of the editables.

By default it uses all the ``editable`` packages in the workspace. It is possible to select
only a subset of them with the ``conan workspace super-install --pkg=pkg_name1 --pkg=pkg_name2`` optional
arguments. Only the subgraph of those packages, including their dependencies and transitive
dependencies will be installed.

.. note::

   As the super-project only generates one shared set of dependency files, a dependency reachable
   through different contexts or visibilities from different workspace packages can be ambiguous.
   Since Conan 2.33, Conan prioritizes the ``host`` context and visible requirements to resolve it,
   warning when it does so. See the :ref:`monolithic build tutorial<tutorial_workspaces_monolithic>`
   for more details.


.. _workspace_complete_command:

conan workspace complete
------------------------

.. autocommand::
    :command: conan workspace complete -h


The ``conan workspace complete`` command is intended to complete the ``conan workspace open/add`` commands.
When there are packages in a workspace that have dependencies on some packages in the Conan cache, and in turn
those cache packages depend on packages that are in the workspace, this creates an undesired and risky situation.

Packages in the Conan cache must be reproducible, including their dependencies. Having binaries in the Conan cache
that build against headers and libraries in a workspace, that are not really packages yet, and might never be, is
a dangerous situation. It means that it is very easy to have Conan packages in the cache that build and link against
code and binaries that never exist in Conan, that are never uploaded as packages. When the cache packages are uploaded
and later deployed to production they will link and/or run with different packages, which can cause different issues,
from compile or link problems to very difficult to debug and understand runtime errors.

So when a Conan ``workspace`` command detects this situation, it will raise an error like:

.. code-block::

    ERROR: Workspace definition error. Package mypkg/version in the Conan cache 
    has dependencies to packages in the workspace: ["dep1/1.0", "dep2/0.2"]
    Try the 'conan workspace complete' to open/add intermediate packages

This could be solved by manually doing a ``conan workspace open/add <dep>`` for the missing packages, and
add them to the workspace, then repeat the previous command until the error is gone. The ``conan workspace complete``
command is basically a helper to do this process automatically, detecting what are the missing packages
and adding all of them to the workspace.


.. seealso::

    - Read the :ref:`Workspace tutorial<tutorial_workspaces>` section.
    - Read the :ref:`conan new workspace<reference_commands_new>` command section.
