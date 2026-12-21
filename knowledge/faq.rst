.. _faq:

FAQ
===

.. seealso::

    There is a great community behind Conan with users helping each other in `Cpplang Slack`_.
    Please join us in the ``#conan`` channel!

.. _faq_missing_prebuilt_package:

ERROR: Missing prebuilt package
-------------------------------

When installing packages (with :command:`conan install` or :command:`conan create`) it is possible
that you get an error like the following one:

.. code-block:: text

    ERROR: Missing binary: zlib/1.3.1:b1d267f77ddd5d10d06d2ecf5a6bc433fbb7eeed

    zlib/1.3.1: WARN: Can't find a 'zlib/1.3.1' package binary 'b1d267f77ddd5d10d06d2ecf5a6bc433fbb7eeed' for the configuration:
    [settings]
    arch=x86_64
    build_type=Release
    compiler=apple-clang
    compiler.cppstd=gnu11
    compiler.libcxx=libc++
    compiler.version=14
    os=Macos
    [options]
    fPIC=True
    shared=False

    ERROR: Missing prebuilt package for 'zlib/1.3.1'. You can try:
        - List all available packages using 'conan list "{ref}:*" -r=remote'
        - Explain missing binaries: replace 'conan install ...' with 'conan graph explain ...'
        - Try to build locally from sources using the '--build=zlib/1.3.1' argument

    More Info at 'https://docs.conan.io/en/2/knowledge/faq.html#error-missing-prebuilt-package'

This means that the package recipe ``zlib/1.3.1`` exists, but for some reason there is no
precompiled package for your current settings or options. Maybe the package creator didn't build and
shared pre-built packages at all and only uploaded the package recipe, or they are only
providing packages for some platforms or compilers. E.g. the package creator built
packages from the recipe for apple-clang 11, but you are using apple-clang 14.
Also you may want to check your `package ID mode` as it may
have an influence on the packages available for it.

These would be the things to check:

- Run a ``conan graph explain`` with exactly the same arguments as you did. It will give you hints
  about the differences between the binaries that exists in the cache and remotes and the binaries
  you are requesting to install.
- You an also use a ``conan list <pkgname/version>:*`` command to list binaries in your cache and
  in your remotes and manually compare differences
- If the binaries are missing because dependencies versions diverge, maybe your current Conan 
  cache is using older revisions or versions, try adding an ``--update`` argument to the ``conan install``
  command.
- If finally the binary that is being requested doesn't really exists anywhere, you might want to
  build it from sources.

By default, Conan doesn't build packages from sources. There are several possibilities to
overcome this error:

- If you use the ConanCenter binaries with a newer ``apple-clang`` or ``msvc`` version than the ones
  ConanCenter builds with, you can set the ``core.graph:compatibility_plugin=conancenter`` conf to also
  use its binaries built with older versions of those compilers. Read
  :ref:`reference_extensions_binary_compatibility_conancenter` for more information.

- You can try to build the package for your settings from sources, indicating some build
  policy as argument, like :command:`--build zlib*` or :command:`--build missing`. If the
  package recipe and the source code work for your settings you will have your binaries
  built locally and ready for use.

- If building from sources fails, and you are using the `conancenter` remote, you can open
  an issue in `the Conan Center Index repository
  <https://github.com/conan-io/conan-center-index>`_



.. _faq_skipped_binaries:

Why are some dependencies binaries skipped and not downloaded or built?
-----------------------------------------------------------------------

When installing dependencies, it is possible to see some packages listed as "Skipped host binaries",
"Skipped build binaries" or ``Skip``. This is not an error. Conan computes the complete dependency graph, but only
downloads, builds and installs the binaries that are actually necessary. For example, a static library that has been
linked into a shared library or an application is no longer necessary to use that shared library or application,
and the ``tool_requires`` and ``test_requires`` of a package are only necessary if that package is built from source.

This also means that a missing binary that is skipped will not raise a "missing binary" error, and that
``--build=missing`` will not build it. If you need all the binaries of the graph, for example to deploy them or to
collect their license files, you can use ``-c tools.graph:skip_binaries=False`` (or ``-c:a`` to also include
the binaries of the "build" context, like the ``tool_requires``).

See :ref:`skipped binaries<reference_binary_model_skipped_binaries>` for a full explanation.


.. _error_invalid_setting:

ERROR: Invalid setting
----------------------

It might happen sometimes, when you specify a setting not present in the defaults
that you receive a message like this:

.. code-block:: bash

    $ conan install . -s compiler.version=4.19 ...

    ERROR: Invalid setting '4.19' is not a valid 'settings.compiler.version' value.
    Possible values are ['4.4', '4.5', '4.6', '4.7', '4.8', '4.9', '5.1', '5.2', '5.3', '5.4', '6.1', '6.2']


This doesn't mean that such compiler version is not supported by Conan, it is just that it is not present in the actual
defaults settings. You can find in your user home folder ``~/.conan2/settings.yml`` a settings file that you
can modify, edit, add any setting or any value, with any nesting if necessary. See :ref:`reference_config_files_settings_yml` to learn
how you can customize your settings to model your binaries at your will.

As long as your team or users have the same settings (``settings.yml`` and ``settings_user.yml`` an be easily shared with the
``conan config install`` command), everything will work. The *settings.yml* file is just a
mechanism so users agree on a common spelling for typical settings. Also, if you think that some settings would
be useful for many other conan users, please submit it as an issue or a pull request, so it is included in future
releases.

It is possible that some built-in helper or integrations, like ``CMake`` or ``CMakeToolchain`` will not understand the new added settings,
don't use them or even fail if you added some new unexpected value to existing settings. 
Such helpers as ``CMake`` are simple utilities to translate from conan settings to the respective
build system syntax and command line arguments, so they can be extended or replaced with your own
one that would handle your own private settings.

.. _`Cpplang Slack`: https://cppalliance.org/slack/

.. _faq_authentication_exception:

ERROR: AuthenticationException:
-------------------------------

This error can happen, if there are no or false authentication credentials in the HTTP request from conan. To get more information try enabling the debug level for HTTP connections:

.. code-block:: python

    import http.client
    http.client.HTTPConnection.debuglevel = 1
    
One source of error can be the ``.netrc`` file, which is `honored by the requests library <https://requests.readthedocs.io/en/latest/user/quickstart/#custom-headers>`_.
Note that the ``.netrc`` file is ignored if the ``core.net.http:clean_system_proxy`` conf is defined
(see :ref:`proxies configuration<reference_config_files_global_conf_proxies>`).

.. _faq_different_revisions:

ERROR: Obtaining different revisions in Linux and Windows
---------------------------------------------------------

Git will (by default) checkout files in Windows systems using ``CRLF`` line endings, effectively producing different files than in Linux that files will use ``LF`` line endings. As files are different, the Conan recipe revision will be different from the revisions computed in other platforms such as Linux, resulting in missing the respective binaries in the other revision.

Conan will not normalize or change in any way the source files, it is not its responsibility and there are risks of breaking things. The source control is the application changing the files, so that is a more correct place to handle this. It is necessary to instruct Git to do the checkout with the same line endings. This can be done several ways, for example, by adding a ``.gitattributes`` file to the project repository with something like:

.. code-block:: ini

    * text eol=lf

Above will mark all files in repo with ``text`` attribute and force ``lf`` as end of line. Treating binary files as ``text`` lead to data corruption although. If there are binary files alongside, make sure to exclude them back:

.. code-block:: ini

    * text eol=lf

    *.png binary
    *.jpg binary
    *.jpeg binary

Other approach would be to change the ``.gitconfig`` to change it globally. Modern editors (even Notepad) in Windows can perfectly work with files with ``LF``, it is no longer necessary to change the line endings.


.. _faq_different_options_values:

Defining options for dependencies in conanfile.py recipes doesn't work
----------------------------------------------------------------------

Conan expands the dependency graph depth-first, this is important to be able to implement many of the very special C/C++ propagation
logic (headers, static and shared libraries, applications, tool-requires, test-requires, conflicts, overrides, etc.).

This means that when a ``conanfile.py`` declares something like:

.. code-block:: python

  class MyPkg(ConanFile):
      name = "mypkg"
      version = "0.1"
      default_options = {"zlib/*:shared": True}
      # Or
      def requirements(self):
          self.requires("zlib/1.3", options={"shared": True})


it cannot be always honored, and the ``zlib`` dependency might end with different ``shared=False`` option value.
This in-recipe options values definition for dependencies only works if:

- There are no other packages depending on ``zlib`` in the graph
- There are other packages depending on ``zlib`` in the graph, but ``mypkg/0.1`` is the first require (the first branch
  in the dependency graph) that is required. That means that ``requires = "mypkg/0.1", "zlib/1.3"`` will work and will have 
  ``zlib`` as shared, but ``requires = "zlib/1.3", "mypkg/0.1"`` will expand first ``zlib`` with its default, which is 
  ``shared=False`` and when the ``mypkg/0.1`` is computed it will be too late to change ``zlib`` to be ``shared=True``.

In case there are some recipe that won't work at all with some option of the dependency, the recommendation is to define
a ``validate()`` method in the recipe to guarantee that it will raise an error if for some reason the upstream dependency
doesn't have the right options values.

Conan might be able to show some (not guaranteed to be exhaustive) of these issues in the output of the Conan commands,
please read it carefully.


.. code-block::

    Options conflicts
        liba/0.1:myoption=1 (current value)
            libc/0.1->myoption=2
        It is recommended to define options values in profiles, not in recipes

In general, it is more recommended to define options values in profile files, not in recipes.
Recipe defined options always have less precedence than options defined in profiles.

.. important::

    Defining options values for dependencies in recipes does not have strong guarantees:
    
    - This applies to any recipe definition of dependencies options, via ``default_options``,
      ``configure()``, or requirements ``options=`` trait.
    - It is not possible to change the options of non-visible transitive dependencies, for example
      ``test_requires`` or ``tool_requires`` of dependencies cannot be affected by any 
      definition of options values in downstream recipes, because they are private.
    - The "locality" of the definition makes it a bad location for large projects with developers
      working on different packages in the dependency graph. 
    
    So in general, defining options values for dependencies in recipes is **discouraged**.
    The strongly recommended way
    to define options values for dependencies is in **profile files**.


.. _faq_version_conflicts_version_ranges:

Getting version conflicts even when using version ranges
--------------------------------------------------------

It is possible that when installing dependencies, there are version conflict error messages like:

.. code-block::

  ...
  Version conflict: Conflict between math/1.0.1 and math/1.0 in the graph

This :ref:`tutorial about version conflicts<tutorial_versioning_conflicts>` summarizes how different versions of the same package dependency can conflict in a dependency graph and how to resolve those conflicts.

However, there are some situations in which the conflict is not that evident, for example when there are some mixed version ranges and fixed dependencies, something like:

.. code-block::  python

    def requirements(self):
      self.requires("libb/1.0")  # requires liba/[>=1.0 <2]
      self.requires("libc/1.0")  # requires liba/1.0

And it happens that ``libb/1.0`` has a transitive requirement to ``liba/[>=1.0 <2]``, and ``libc/1.0`` requires ``liba/1.0``, and there exist the ``liba/1.1`` or higher packages. In this case, Conan might also throw a "version conflict" error.

The root cause is that resolving the joint compatibility for all the possible constraints that version-ranges define in a graph is a known NP-hard problem, known as SAT-solver. Evaluating each hypothesis in this NP-hard problem in Conan is very expensive, because it usually requires to look for a version/revision in all remotes defined, then download such version/revision compressed files, unzip them, load and Python-parse and evaluate them and finally to do all the graph computation processing, which involves a full propagation down the already expanded graph to propagate the C/C++ requirement traits that can produce the conflicts. This would make the problem intractable in practice, that would require to wait for many hours to finish.

So instead of doing that, Conan uses a "greedy" algorithm that does not require backtracking, but still will try to reconcile version-ranges with fixed versions when possible. The most important point to know about this is that Conan implements a "depth-first" graph expansion, evaluating the ``requires`` in the order they are declared. Knowing this can help to solve this conflict. In the case above the error happens because ``libb/1.0`` is expanded first, it finds a requirement of ``liba/[>=1.0 <2]``, and as no other constraint to ``liba`` has been found before, it freely resolves to the latest ``liba/1.1``. When later ``libc/1.0`` is expanded, it finds a requirement to ``liba/1.0``, but it is already too late, as it will conflict with the previous ``liba/1.1``. Going back in the previous hypothesis is the "backtracking" part that converts the problem in NP-hard, so the algorithm stops there and raises the conflict.

This can be solved just by swapping the order of ``requires``:

.. code-block::  python

    def requirements(self):
      self.requires("libc/1.0")  # requires liba/1.0
      self.requires("libb/1.0")  # requires liba/[>=1.0 <2]
      
If ``libc/1.0`` is expanded first, it resolves to ``liba/1.0``. When later ``libb/1.0`` is expanded, its transitive requirement ``liba/[>=1.0 <2]`` can be successfully satisfied by the previous ``libb/1.0``, so it can resolve the graph successfully.

The general best practices are:

- For the same dependency, try to use the same approach everywhere: use version ranges everywhere, or fixed versions everywhere for that specific dependency.
- Keep the versions aligned. If using a version range try to use the same version range everywhere.
- Declare first dependencies that use fixed version, not version ranges
- Use the ``conan graph info ... --format=html > graph.html`` graphical interactive output to understand and navigate conflicts.

.. _faq_stdout_stderr_redirects:

Conan is redirecting its output to stderr
-----------------------------------------

As explained :ref:`in the commands reference<commands_output>`,
by design Conan redirects its logging information to the standard error output (stderr),
while the actual results of the commands are sent to the standard output (stdout).

This is done to allow users to easily redirect the output of Conan commands to files or other
processes without having the logging information mixed with the actual results.

For example, running a command like:

.. code-block:: text

   $ conan graph info --requires=zlib/1.3.1 --format=json > graph.json

   ...

   ======== Computing dependency graph ========
   Graph root
       cli
   Requirements
       zlib/1.3.1#b8bc2603263cf7eccbd6e17e66b0ed76 - Cache

   ======== Computing necessary packages ========
   Connecting to remote 'conancenter' anonymously
   Requirements
       zlib/1.3.1#b8bc2603263cf7eccbd6e17e66b0ed76:dbb40f41e6e9a5c4a9a1fd8d9e6ccf6d92676c92#8976086f07d37e3f6288e2fccf9650ae - Cache

will create a file named ``graph.json`` with the JSON output of the command, but it will not
include any logging information, which will be printed to the console.

Note that this approach is common in many command-line tools such as ``git`` and ``curl``,
and it is not specific to Conan.

.. _faq_tool_package_missing_binary:

Missing binary for a (tool) package that was just created with ``conan create``
-------------------------------------------------------------------------------

There is sometimes the case for a package, intended to be used as a ``tool_requires`` by other packages,
whose recipe contains a ``test_package`` folder that requires such tool as:

.. code-block:: python
    :caption: test_package/conanfile.py

    from conan import ConanFile


    class secure_scannerTestConan(ConanFile):
        settings = "os", "compiler", "build_type", "arch"

        def build_requirements(self):
            self.tool_requires(self.tested_reference_str)


Then, users doing the creation of the package with:

.. code-block:: bash

    $ conan create
    ...
    mytool/0.1: Package created successfully

    ======== Launching test_package ========
    ...
    ======== Computing necessary packages ========
    ...
    ERROR: Missing binary: mytool/0.1

will find a "Missing binary" error in the ``test_package`` step. How is this possible, if the package
binary was created a few lines above?

The ``conan create`` command by default creates packages for the "host" context, using
the "host" profile. But if the package we are creating is intended to be used as a tool,
that is, as a ``tool_requires``, then it needs to be built for the "build" context.

If for any reason, the "host" and the "build" context are not identical, then the binary that is built
in the initial package creation will be a binary for the "host" context, but then the ``test_package``
will require it as ``tool_requires()``, requiring it in the "build" context, and such binary will
be missing, as it hasn't been built.

This is evident in the case of a cross-compilation, from example, building on a Windows laptop a
binary for the RaspberryPI with a cross-compiler. The "build" context will be the "Windows" one,
while the "host" context will be the "RaspberryPI" one. A regular ``conan create .`` for "mytool/0.1",
will create by default a binary for "RaspberryPI"! So when later, the ``test_package`` wants to use
it as a ``tool_requires()`` it will look for the "Windows" binary, as it needs to run it in the current
Windows machine, the "build" context.

The ``--build-require`` argument specifies this. When this argument is provided, the
current recipe binary will be built to run in the "build" context

.. note::

    When doing ``conan create`` for a package intended to be used as a ``tool_requires``, always
    specify the ``conan create ... --build-require`` argument.


.. _faq_ssl_corporate_certificates:

Using Conan with both corporate and public remotes (SSL certificates)
---------------------------------------------------------------------

In corporate environments it is common to need access to both a private Artifactory remote
(secured with a self-signed or internal CA certificate) and a public remote such as
ConanCenter at the same time.

The problem appears because:

* Without any custom CA configuration Conan may reject the corporate remote
  (``CERTIFICATE_VERIFY_FAILED``).
* Setting ``core.net.http:cacert_path`` to point **only** to the corporate CA makes ConanCenter
  unreachable, because the public root CAs are no longer in the trust bundle.

The solution is to build a **single combined CA bundle** that contains both the public root
certificates **and** the corporate CA, and then configure Conan to use it via
``core.net.http:cacert_path`` (see :ref:`reference_config_files_global_conf_ssl_certificates`).

The combined bundle can be created by appending the corporate CA (in PEM format) to the default
public CA bundle. The ``certifi`` Python package ships the Mozilla root CA bundle that Conan uses
by default:

.. code-block:: bash

    # 1. Copy the default public CA bundle to a working location
    cp "$(python -m certifi)" combined-ca-bundle.pem

    # 2. Append the corporate CA (PEM format) to the bundle
    cat my-corporate-ca.crt >> combined-ca-bundle.pem

You can append as many additional CAs as needed. Then point Conan at the combined file:

.. code-block:: text
    :caption: **[CONAN_HOME]/global.conf**

    core.net.http:cacert_path=/path/to/combined-ca-bundle.pem

.. seealso::

    :ref:`reference_config_files_global_conf_ssl_certificates` for the full reference on
    ``core.net.http:cacert_path``, ``core.net.http:client_cert``, and alternative ways to
    aggregate certificates (including ``update-ca-certificates`` on Debian/Ubuntu).


Conan doesn't skip failing remotes
----------------------------------

This frequent question happens when users have defined some remotes, some of them are not available for any reasons, and Conan fails with an error reporting about that unresponsive or disconnected server remote.

There are different scenarios in which silently skipping a server can cause production issues, for example when trying to build a new binary of an application that had some new versions of some new dependencies in that server. If that server doesn't work properly and the pipeline continues it will result in a binary without the new versions without the bug fixes on upgrades. There could be extra checks later, validation gates, etc, to try to avoid that binary without the fixes in production, but those are often too late or just non existing.

So Conan will always treat the defined and available servers as "must be alive", and fail immediately if they do not work. Conan already provides some mechanisms to control the remote servers that are used for package resolution:

- ``conan remote enable/disable`` to temporarily enable, disable servers
- Explicit listing of the remotes you want to use conan install ``-r=remote1 -r=remote8 -r=remote3``, in the order you want the precedence
- ``conan config install/install-pkg`` for easy configuration of remotes for different projects or needs.
