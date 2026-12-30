.. _examples_config_files_settings_libc:

Model the libc version (glibc) in your settings
===============================================

By default, Conan does not model the C library (libc) that Linux binaries are linked against.
A binary built in a system with a recent glibc can fail to run in a system with an older one,
even if both use the same compiler and compiler version.

There are several approaches to deal with this:

* Build with a relatively old glibc, so the binaries also work in systems with newer versions.
  This is what ConanCenter does.
* Model the Linux distribution and its version in the settings, instead of the libc. This approach
  works well for many users, scales better and is more intuitive, as each distribution version also
  defines the versions of the other system libraries, not only the glibc one:

  .. code-block:: yaml
      :caption: **settings_user.yml**

      os:
        Linux:
          distro:
            null:
            ubuntu:
              version: ["20.04", "22.04", "24.04"]
            rhel:
              version: ["8", "9"]

* Model the libc and its version explicitly in the settings, so binaries built against different
  versions get a different ``package_id``.

This example shows the last approach, extending the settings with a ``settings_user.yml`` file
and defining the compatibility between libc versions in the ``compatibility.py`` plugin.

.. note::

    To understand better this example, it is highly recommended to read previously the reference
    about :ref:`customizing settings<reference_config_files_customizing_settings>` and the
    :ref:`binary compatibility plugin<reference_extensions_binary_compatibility>`.


Extend the settings
-------------------

Add the libc as a sub-setting of ``os=Linux``, with the version nested under each libc implementation:

.. code-block:: yaml
    :caption: **settings_user.yml**

    os:
      Linux:
        libc:
          null:
          gnu:
            version: ["2.28", "2.31", "2.35", "2.39"]
          musl:
            version: ["1.2.4", "1.2.5"]

This follows the same structure that the default ``settings.yml`` uses for the ``os.subsystem.ios_version``
of ``Macos``:

* Nesting ``version`` under each implementation keeps the glibc and musl versions separated.
* The ``null`` value keeps valid the existing Linux profiles and binaries that don't define a libc.
* Listing the versions explicitly instead of using ``ANY`` means that a new glibc version has to be
  added before it can be used. This is usually desired, as it forces an explicit decision.

Copy the file into your ``[CONAN_HOME]/`` folder:

.. code-block:: bash

    $ conan config install settings_user.yml

.. note::

    The ``settings_user.yml``, the ``compatibility.py`` plugin and the profiles of this example would typically be
    part of the full configuration of your organization, installed with ``conan config install <git-url>`` or
    ``conan config install-pkg``. See :ref:`reference_commands_conan_config_install` and
    :ref:`reference_commands_conan_config_install_pkg`.

As ``libc`` is a sub-setting of ``os``, it is taken into account in the ``package_id`` of every recipe
that declares the ``os`` setting, without modifying the recipes.


Define the libc in your profiles
--------------------------------

.. code-block:: ini
    :caption: **profiles/linux**
    :emphasize-lines: 3,4

    [settings]
    os=Linux
    os.libc=gnu
    os.libc.version=2.31
    arch=x86_64
    build_type=Release
    compiler=gcc
    compiler.version=13
    compiler.libcxx=libstdc++11
    compiler.cppstd=gnu17

These values describe the system where the binaries will run, so it is recommended to define them
explicitly in the profiles. The :ref:`detect_api<reference_config_files_profiles_detect_api>` provides
an experimental ``detect_libc()`` function, but it detects the libc of the machine running Conan,
which is not correct when cross-building or building against a sysroot.


Define the compatibility between libc versions
----------------------------------------------

glibc is backward compatible. A binary built against an older glibc runs in systems with a newer one.
With the settings above, though, a consumer using ``os.libc.version=2.39`` will not find a binary built
with ``os.libc.version=2.31``, because their ``package_id`` is different.

To fall back to binaries built against older versions, add a new factor to the ``compatibility.py``
plugin in ``[CONAN_HOME]/extensions/plugins/compatibility/``:

.. code-block:: python
    :caption: **compatibility.py**

    from conan.tools.scm import Version
    ...

    def libc_compat(conanfile):
        libc = conanfile.settings.get_safe("os.libc")
        version = conanfile.settings.get_safe("os.libc.version")
        if not libc or not version:
            return []
        known = conanfile.settings.possible_values()["os"]["Linux"]["libc"][libc]["version"]
        # Closest older version first
        older = sorted((v for v in known if Version(v) < Version(version)), key=Version, reverse=True)
        return [[{"os.libc.version": v} for v in older]] if older else []


    def compatibility(conanfile):
        ...
        # Append more factors for your custom compatibility rules here
        factors.extend(libc_compat(conanfile))
        ...

* ``conanfile.settings.possible_values()`` returns the merged definition of ``settings.yml`` and
  ``settings_user.yml``, so the versions don't need to be repeated in the plugin.
* The returned factor is combined with the other ones of the default plugin, like the ``compiler.cppstd`` one.
* Remove the first comment ``# This file was generated by Conan`` from the plugin, otherwise Conan
  will overwrite your changes.

With a simple recipe that declares the ``os`` setting:

.. code-block:: python
    :caption: **conanfile.py**

    from conan import ConanFile

    class PkgConan(ConanFile):
        name = "pkg"
        version = "1.0"
        settings = "os", "compiler", "build_type", "arch"

Create the package with glibc 2.31 and consume it from a system with glibc 2.39:

.. code-block:: bash
    :emphasize-lines: 6

    $ conan create . -pr profiles/linux
    ...
    $ conan install --requires=pkg/1.0 -pr profiles/linux -s os.libc.version=2.39
    ...
    pkg/1.0: Main binary package '961db379303382ad765dee847c5e8e3c9e60f0ed' missing
    pkg/1.0: Found compatible package '59cedab16f2dec1e8dfa57fb4eee791e1643f9af': os.libc.version=2.31

Using ``-s os.libc.version=2.28`` instead results in a missing binary, as a binary built against a newer
glibc is not compatible with an older one.

Some things to take into account:

* Keep the list of libc versions in ``settings_user.yml`` limited to the ones you actually build with.
  The plugin generates a compatible candidate for every older version in that list, and every
  candidate not found in the cache is checked in the remotes. Defining the experimental
  ``core.graph:compatibility_mode=optimized`` conf in the
  :ref:`global.conf<reference_config_files_global_conf>` checks all the compatible candidates in a
  single request to each remote.
* This relies on glibc symbol versioning, and it doesn't cover other system libraries (SONAMEs).
  Packages linking against system libraries might be better served by modeling the Linux distribution,
  as described at the beginning of this example.

.. seealso::

    - :ref:`examples_config_files_settings_user`
    - :ref:`reference_binary_model_custom_compatibility`
    - :ref:`compatibility() method reference<reference_conanfile_methods_compatibility>`
