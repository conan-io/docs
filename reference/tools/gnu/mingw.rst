.. _conan_tools_gnu_mingw:

is_mingw
========

.. currentmodule:: conan.tools.gnu

.. autofunction:: is_mingw

The helper detects a MinGW toolchain from the recipe settings:

* ``os`` is ``"Windows"``;
* ``os.subsystem`` is **not** ``"cygwin"`` (Cygwin uses a POSIX layer
  rather than a MinGW runtime);
* ``compiler`` is ``"gcc"`` (matches the canonical ConanCenter check;
  Windows ``clang`` / MSYS2 Clang environments and ``clang-cl`` return
  ``False``).

Pass ``build_context=True`` to inspect ``settings_build`` instead of the
host settings (mirrors :ref:`is_msvc <conan_tools_microsoft_helpers>`).

Example:

.. code-block:: python

    from conan import ConanFile
    from conan.tools.gnu import is_mingw

    class Pkg(ConanFile):
        settings = "os", "arch", "compiler", "build_type"

        def generate(self):
            if is_mingw(self):
                # MinGW-specific branch: Autotools-style build, MinGW
                # import-library naming, etc.
                ...
