conan config
============

Manage the Conan configuration in the Conan home.


conan config home
-----------------

.. autocommand::
    :command: conan config home -h


The ``conan config home`` command returns the path of the Conan home folder.

.. code-block:: text

    $ conan config home

    /home/user/.conan2


.. _reference_commands_conan_config_install:

conan config install
--------------------

.. autocommand::
    :command: conan config install -h


The ``conan config install`` command is intended to install in the current home a common shared Conan
configuration, like the definitions of ``remotes``, ``profiles``, ``settings``, ``hooks``, ``extensions``, etc.

The command can use as source any of the following:

- A URL pointing to a zip archive containing the configuration files
- A git repository containing the files
- A local folder
- Just one file

Files in the current Conan home will be replaced by the ones from the installation source.
All the configuration files can be shared and installed this way:

- ``remotes.json`` for the definition of remotes
- Any custom profile files inside a ``profiles`` subfolder
- Custom ``settings.yml``
- Custom ``global.conf``
- All the extensions, including plugins, hooks.
- Custom user commands.

This command reads a ``.conanignore`` file which, if present, filters which files and folders
are copied over to the user's Conan home folder.
This file uses `fnmatch <https://docs.python.org/3/library/fnmatch.html>`_ patterns
to match over the folder contents, excluding those entries that match from the config installation.
See `conan-io/command-extensions's .conanignore <https://github.com/conan-io/command-extensions/blob/main/.conanignore>`_ for an example of such a file.
You can force certain files to be copied over by using the ``!`` negation syntax:

.. code-block:: text

    # Ignore all files
    *
    # But copy the file named "settings.yml"
    !settings.yml


**Examples**:

- Install the configuration from a URL:

  .. code-block:: text

      $ conan config install http://url/to/some/config.zip


- Install the configuration from a URL, but only getting the files inside a *origin* folder
  inside the zip file, and putting them inside a *target* folder in the local cache:

  .. code-block:: text

      $ conan config install http://url/to/some/config.zip -sf=origin -tf=target

- Install configuration from 2 different zip files from 2 different urls, using different source
  and target folders for each one, then update all:

  .. code-block:: text

      $ conan config install http://url/to/some/config.zip -sf=origin -tf=target
      $ conan config install http://url/to/some/config.zip -sf=origin2 -tf=target2
      $ conan config install http://other/url/to/other.zip -sf=hooks -tf=hooks

- Install the configuration from a Git repository with submodules:

  .. code-block:: text

      $ conan config install http://github.com/user/conan_config/.git --args="--recursive"

  You can also force the git download by using :command:`--type git` (in case it is not deduced from the URL automatically):

  .. code-block:: text

      $ conan config install http://github.com/user/conan_config/.git --type git

- Install the configuration from a specific Git branch:

  .. code-block:: text

      $ conan config install http://github.com/user/conan_config/.git --args="--branch mybranch"

- Install from a URL skipping SSL verification:

  .. code-block:: text

      $ conan config install http://url/to/some/config.zip --verify-ssl=False

  This will disable the SSL check of the certificate.

- Install a specific file from a local path:

  .. code-block:: text

      $ conan config install my_settings/settings.yml

- Install the configuration from a local path:

  .. code-block:: text

      $ conan config install /path/to/some/config.zip


.. note::

    Since Conan 2.31, ``conan config install`` will warn if a ``config_version.json`` file
    already exists in the Conan home (which is created by ``conan config install-pkg`` to
    track installed configuration package versions). Mixing ``conan config install`` with
    ``conan config install-pkg`` is not recommended, as the plain ``conan config install``
    is not tracked in ``config_version.json`` and may result in a configuration that is
    inconsistent with the tracked versions. In that case, consider running
    ``conan config clean`` first, or avoid mixing the two commands.


.. _reference_commands_conan_config_install_pkg:

conan config install-pkg
------------------------

.. include:: ../../common/preview_warning.inc


.. autocommand::
    :command: conan config install-pkg -h


This command allows to install configuration from a Conan package stored in a Conan server.

The packages containing configuration follow some special rules:

- They must define the ``package_type = "configuration"``
- The configuration files must be packaged in the final "binary" package, following the same layout as they would for other ``conan config install`` cases.
- They cannot be used as ``requires`` of other packages, because that would result in a chicken-and-egg problem.
- They cannot contain ``requires`` to other packages
- The configuration packages are created with ``conan create`` and ``conan export-pkg`` as other packages, and uploaded to the servers with ``conan upload``

To install a configuration from a Conan configuration package, it is possible:

- To generate a lockfile file with ``--lockfile-out``. This lockfile file can be passed to ``conan config install-pkg --lockfile`` (it will automatically loaded it if is named ``conan.lock`` and found in the current directory) in the future to guarantee the same exact version.
- Version ranges can be used ``conan config install-pkg "myconf/[>=1.0 <2]"`` is correct, and it will install the latest one in that range.
- ``conan config install-pkg`` always look in the server for the latest version or revision.
- If the same version and revision was downloaded and installed from the server, ``conan config install-pkg`` will be a no-op unless ``--force`` is used, in this case the configuration will be overwritten.

It is also possible to make the version of the configuration affect all packages ``package_id`` and be part of the binary model, by activating the ``core.package_id:config_mode`` conf (this is also experimental), to any available mode, like ``minor_mode``. Note that the order of the installation of packages in case multiple configuration packages are installed is important. This is why Conan will raise an error if the relative order of installed configuration packages changes as the result of installing updates for those configuration packages.


As the ``conan config install-pkg`` command downloads the package from a Conan remote server, it can download from an already existing remote,
or it can download from a Conan remote directly specifying the repository URL:

.. code:: bash

    $ conan config install-pkg myconf/version --url=<url/conan/remote/repo>


In the same way that ``conan remote add`` can define ``--insecure`` to disable the SSL verification for that remote, it is possible to disable it for ``conan config install-pkg`` with:

.. code:: bash

    $ conan config install-pkg myconf/version --url=<url/conan/remote/repo> --insecure


If the repository does not allow anonymous access, and returns a 404 error to unauthenticated requests, it is possible to force
the authentication with ``--force-auth`` (it requires the ``--url`` argument). This has the same meaning as the ``--force-auth``
argument of ``conan remote add``:

.. code:: bash

    $ conan config install-pkg myconf/version --url=<url/conan/remote/repo> --force-auth

.. versionadded:: 2.36
    The ``--force-auth`` argument.


When specifying the ``--url`` argument, a Conan remote named ``config_install_url`` is created on the fly.
That means that if authentication is desired via env-vars, the env-var names will be ``CONAN_LOGIN_USERNAME_CONFIG_INSTALL_URL``
or ``CONAN_PASSWORD_CONFIG_INSTALL_URL``.

Conan configuration packages can also be parameterized depending on profiles, settings and options.
For example, if some organization would like to manage their configuration slightly differently for Windows and other platforms they could do:

.. code-block:: python

    import os
    from conan import ConanFile
    from conan.tools.files import copy

    class Conf(ConanFile):
        name = "myconf"
        version = "0.1"
        settings = "os"
        package_type = "configuration"
        def package(self):
            f = "win" if self.settings.os == "Windows" else "nix"
            copy(self, "*.conf", src=os.path.join(self.build_folder, f), dst=self.package_folder)


And if they had a layout with different ``global.conf`` for the different platforms, like:

.. code-block:: text

    conanfile.py
    win/global.conf
    nix/global.conf


They could create and upload their configuration package as:

.. code-block:: bash

    $ conan export-pkg . -s os=Windows
    $ conan export-pkg . -s os=Linux
    $ conan upload "*" -r=remote -c


Then, developers could do:

.. code-block:: bash

    $ conan config install-pkg "myconf/[*]" -s os=Linux
    # or even implicitly, if they default build profile defines os=Linux
    $ conan config install-pkg "myconf/[*]"


And they will get the correct configuration for their platform.

.. seealso::

  - If you lock installed configuration packages in a lockfile, you could use the 
    :ref:`conan lock upgrade-config<reference_commands_lock_upgrade_config>` command
    to update such a lockfile.


conanconfig.yml
+++++++++++++++

The ``conan config install-pkg`` admits also as an input a yaml ``conanconfig.yml`` file that can contain more than one package requirement, something like:

.. code-block:: yaml

    packages:
        - myconf_a/0.1
        - myconf_b/0.1
        - myconf_c/[>=1 <2]


and be used like ``conan config install-pkg .`` or even just ``conan config install-pkg``.

The file also admits the definition of ``urls`` with the same meaning as the ``--url`` command line argument, to simplify the initial installation
of configuration when doing a Conan setup:

.. code-block:: yaml
    :caption: conanconfig.yml

    packages:
        - myconf_a/0.1
        - myconf_b/0.1
        - myconf_c/[>=1 <2]
    urls:
        - https://my/conan/remote/repo/url


Like in the ``remotes.json`` file, the ``urls`` in the ``conanconfig.yml`` file can also add the ``verify_ssl`` specifier to disable SSL verification,
with the same behavior as the command line argument ``--insecure``:

.. code-block:: yaml
    :caption: conanconfig.yml
    
    packages:
        - myconf/0.1
    urls:
        - url: https://some.server.com
          verify_ssl: false


The ``urls`` can also define ``force_auth: true``, with the same behavior as the command line argument ``--force-auth``,
for repositories that do not allow anonymous access:

.. code-block:: yaml
    :caption: conanconfig.yml

    packages:
        - myconf/0.1
    urls:
        - url: https://some.server.com
          force_auth: true

.. versionadded:: 2.36
    The ``force_auth`` field in ``urls``.


.. important::

    When installing more than 1 configuration package, the order of installation is important, as the later installed packages can overwrite
    configuration files installed by the previous ones. Consequently, if you decide to make the configuration part of the packages ``package_id``
    via ``core.package_id:config_mode`` conf, the order is taken into account.
    
    Then any installation or re-installation of packages or updates that change this order will be raised as an error. For example if 
    after installing the configuration from the ``conanconfig.yml`` above we try to do a ``conan config install-pkg myconf_a/0.2``, that
    will be raised as an error, because that would make ``myconf_a`` to be the latest installed one, not the first.
    
    But on the other hand, doing an update with the previous file will not be an error, because it will re-install the ``myconf_a``, ``myconf_b``
    and ``myconf_c`` in order. Likewise, doing an update only for ``myconf_c`` wouldn't be an error, because it is the last one and
    preserves the relative order.


Configuration packages in lockfiles
+++++++++++++++++++++++++++++++++++

When a configuration package is stored in a lockfile, with the ``--lockfile-out`` argument, it will create an entry in the lockfile ``config_requires`` entry.
This entry has different purposes:

- When installing configuration packages with ``conan config install-pkg`` using command line arguments or a ``conanconfig.yml`` file that contains version ranges, or even pinned versions, but no recipe-revision, the provided lockfile can constraint that input to force and guarantee the exact version and recipe revision for that package defined in the lockfile.
- When using a lockfile as input in regular ``conan install/build/create/graph-info``, etc, it will perform a check of the installed configuration packages, and if they are not aligned with the lockfile defined ``config_requires`` it will raise an error. Users then can issue a ``conan config install-pkg`` command to install the required configuration packages so their environments align. The idea is that lockfiles ``config_requires`` are there to guarantee the same configuration. The check goes in both directions, configuration packages already installed in the current user cache must satisfy the lockfile constraints, and lockfile declared ``config_requires`` must be installed. If for any reason, this behaviour wouldn't be desired, it is possible to use a different lockfile just for the configurations, independent from the regular packages lockfiles, avoiding in this way a populated ``config_requires`` when using regular packages installation commands.


conan config list
-----------------

.. autocommand::
    :command: conan config list -h


Displays all the Conan built-in configurations. There are 2 groups:

- ``core.xxxx``: These can only be defined in ``global.conf`` and are used by Conan internally
- ``tools.xxxx``: These can be defined both in ``global.conf`` and profiles, and will be used by
  recipes and tools used within recipes, like ``CMakeToolchain``


.. autocommand::
    :command: conan config list

It is possible to list only the configurations that match a given pattern, like:

.. code:: bash

    $  conan config list proxy
    core.net.http:clean_system_proxy: If defined, the proxies system env-vars will be discarded
    core.net.http:no_proxy_match: List of urls to skip from proxies configuration
    core.net.http:proxies: Dictionary containing the proxy configuration


.. seealso::

    - These configurations can be defined in ``global.conf``, profile files and command line, see 
      :ref:`Conan configuration files <reference_config_files>`


conan config show
-----------------

.. autocommand::
    :command: conan config show -h


Shows the values of the conf items that match the given pattern.

For a *global.conf* consisting of

.. code-block:: text

    tools.build:jobs=42
    tools.files.download:retry_wait=10
    tools.files.download:retry=7
    core.net.http:timeout=30
    core.net.http:max_retries=5
    zlib*/:tools.files.download:retry_wait=100
    zlib*/:tools.files.download:retry=5

You can get all the values:

.. code-block:: text

    $ conan config show "*"

    core.net.http:max_retries: 5
    core.net.http:timeout: 30
    tools.files.download:retry: 7
    tools.files.download:retry_wait: 10
    tools.build:jobs: 42
    zlib*/:tools.files.download:retry: 5
    zlib*/:tools.files.download:retry_wait: 100

Or just those referring to the ``tools.files`` section:

.. code-block:: text

    $ conan config show "*tools.files*"

    tools.files.download:retry: 7
    tools.files.download:retry_wait: 10
    zlib*/:tools.files.download:retry: 5
    zlib*/:tools.files.download:retry_wait: 100

Notice the first ``*`` in the pattern. This will match all the package patterns.
Removing it will make the command only show global confs:

.. code-block:: text

    $ conan config show "tools.files*"

    tools.files.download:retry: 7
    tools.files.download:retry_wait: 10


conan config clean
------------------

.. autocommand::
    :command: conan config clean -h

Removes all the custom configuration from the Conan home, such as ``remotes.json``, profiles, settings, plugins, extensions, etc.
This does not remove packages, only the configuration files.
