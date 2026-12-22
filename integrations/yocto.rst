.. _integrations_yocto:

|yocto_logo| Yocto
==================

The `meta-conan <https://github.com/conan-io/meta-conan>`_ layer brings Conan to the `Yocto Project <https://www.yoctoproject.org/>`_.
It offers three ways to use Conan. Find your problem and follow the guide of the layer:

- `Cross-compile your app on your own machine`_, with the Yocto SDK and outside bitbake.
- `Build your app as part of the image`_, in a bitbake recipe that gets the dependencies from Conan.
- `Install a published Conan package into the image`_, with a single bitbake recipe without sources.

This page describes the ``main`` branch of the layer. The Yocto releases that it supports are listed in its
`README <https://github.com/conan-io/meta-conan#supported-releases>`_.

Adding the layer
----------------

The layer needs `openembedded-core <https://git.openembedded.org/openembedded-core>`_ plus ``meta-oe`` and ``meta-python`` from
`meta-openembedded <https://git.openembedded.org/meta-openembedded>`_. Add them to your Yocto build with the layer:

.. code-block:: bash

    $ bitbake-layers add-layer ../meta-openembedded/meta-oe
    $ bitbake-layers add-layer ../meta-openembedded/meta-python
    $ bitbake-layers add-layer ../meta-conan


Cross-compile your app on your own machine
------------------------------------------

**Problem:** your app declares its dependencies in a conanfile and you want to cross-compile it for the device, without
learning Yocto.

**Solution:** the image builder adds Conan to the Yocto SDK. You build with the usual Conan and CMake commands, outside bitbake.

.. image:: ../images/integrations/yocto/yocto-sdk.png
    :align: center
    :alt: The image builder enables conan-sdk in local.conf inside bitbake and builds the SDK installer with populate_sdk. The app developer installs the SDK on their own machine, outside bitbake, and cross-compiles the project with the Conan client and the host and build profiles to get a binary for the device. Dependencies come from the Conan remote.

The image builder enables Conan in the SDK of the images in the ``local.conf`` file, and builds the SDK:

.. code-block:: text

    IMAGE_CLASSES += "conan-sdk"

.. code-block:: bash

    $ bitbake <image> -c populate_sdk

The app developer installs the SDK, sources its environment script and builds the project with the profiles that the SDK provides:

.. code-block:: bash

    $ source <sdk-dir>/environment-setup-<target>
    $ conan install . -pr:h "$CONAN_YOCTO_HOST_PROFILE" -pr:b "$CONAN_YOCTO_BUILD_PROFILE" --build=missing
    $ cmake --preset conan-release
    $ cmake --build --preset conan-release

This is :ref:`cross building<consuming_packages_cross_building_with_conan>`: the host profile describes the device and the build
profile describes your machine. The host profile uses the target sysroot of the SDK, so CMake finds the libraries in that sysroot and
you can mix them with Conan packages. A library of the image is in the sysroot when its development package is part of the SDK. Build
tools that your project needs, such as code generators, are built to run on your machine.

See the `guide <https://github.com/conan-io/meta-conan/blob/main/docs/sdk.md>`__ for the details and the
`example <https://github.com/conan-io/meta-conan/tree/main/examples/sdk>`__ that builds the SDK, cross-compiles an app and runs it
with QEMU.


Build your app as part of the image
-----------------------------------

**Problem:** your app must be built by bitbake: offline, reusing Yocto libraries such as zlib, with license checks like any other
bitbake recipe.

**Solution:** inherit ``conan`` in the bitbake recipe of your app. Conan provides the dependencies declared in your conanfile within
the Yocto build.

.. image:: ../images/integrations/yocto/yocto-recipe.png
    :align: center
    :alt: Inside bitbake, the conan.bbclass tasks run in order: do_conan_fetch, do_conan_install and do_configure. Only do_conan_fetch accesses the network, where it gets the dependencies and prebuilt binaries from the Conan remote. Your layer provides conan-example.bb, conanfile.txt and conan.lock, and the Yocto layers provide zlib. The build process produces a Linux image with the app.

The sources of the app need a ``conanfile.txt`` or ``conanfile.py`` with the ``CMakeDeps`` and ``CMakeToolchain`` generators. The
bitbake recipe is a regular CMake recipe that also inherits ``conan``, and lists the conanfile and the lockfile in ``SRC_URI``:

.. code-block:: text

    LICENSE = "MIT & Apache-2.0"
    LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"
    DEPENDS = "zlib"

    SRC_URI = "\
        file://conanfile.txt \
        file://conan.lock \
        file://CMakeLists.txt \
        file://main.cpp \
    "
    S = "${@d.getVar('UNPACKDIR') or d.getVar('WORKDIR')}"

    inherit cmake conan

Then build it with ``bitbake <recipe>`` and add it to ``IMAGE_INSTALL`` to install the app into an image.

The class adds two tasks before ``do_configure``. ``do_conan_fetch`` is the only task that accesses the network. It downloads the
Conan recipes, the sources of the dependencies and the prebuilt binaries that match the host profile into ``DL_DIR``.
``do_conan_install`` works without network access. It builds the dependencies without a prebuilt binary from source, with the
toolchain and the sysroot of the bitbake recipe, and generates the CMake toolchain and config files. CMake then finds both the Conan
packages and the libraries of the Yocto build with ``find_package()``.

You do not write a bitbake recipe for each Conan dependency. To use a library from Yocto instead of the Conan one, add its bitbake
recipe to ``DEPENDS`` and set it in ``CONAN_PLATFORM_REQUIRES``, which fills the
:ref:`platform_requires<reference_config_files_profiles_platform_requires>` section of the host profile. Pin the versions of the
dependencies with a :ref:`lockfile<tutorial_consuming_packages_versioning_lockfiles>`.

See the `guide <https://github.com/conan-io/meta-conan/blob/main/docs/recipe.md>`__ for the details and the
`example <https://github.com/conan-io/meta-conan/tree/main/examples/recipe>`__ with a complete bitbake recipe.


Install a published Conan package into the image
------------------------------------------------

**Problem:** a package is already in a Conan remote and you want it in the image, without writing a bitbake recipe for it and for
each of its dependencies.

**Solution:** set its reference in a single bitbake recipe without sources. The package and all its Conan dependencies are installed.

.. image:: ../images/integrations/yocto/yocto-image.png
    :align: center
    :alt: Inside bitbake, a recipe in your layer sets CONAN_PKG to conan-mosquitto, and conan.bbclass from the meta-conan layer gets the package and its dependencies from the Conan remote, while the Yocto layers provide openssl. The build process produces a Linux image with the executables in /usr/local/bin, the shared libraries in /usr/local/lib and a linker file in /etc/ld.so.conf.d.

The bitbake recipe sets ``CONAN_PKG`` and inherits ``conan``:

.. code-block:: text

    LICENSE = "EPL-2.0 & MIT"
    LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/EPL-2.0;md5=2dd765ca47a05140be15ebafddbeadfe \
                        file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

    CONAN_PKG = "mosquitto/2.0.18"
    CONAN_OPTIONS = "*:shared=True mosquitto/*:clients=True"

    inherit conan

Add the bitbake recipe to ``IMAGE_INSTALL`` to install the package into an image:

.. code-block:: text

    IMAGE_INSTALL:append = " conan-mosquitto"

The class installs the executables of the packages into ``bindir`` and their shared libraries into ``libdir``, under the
``/usr/local`` prefix by default. It also adds an ``/etc/ld.so.conf.d`` file so that the executables find the libraries.

See the `guide <https://github.com/conan-io/meta-conan/blob/main/docs/image.md>`__ for the details and the
`example <https://github.com/conan-io/meta-conan/tree/main/examples/deploy>`__ that installs the Mosquitto MQTT clients into an image.


More information
----------------

- `Variables reference <https://github.com/conan-io/meta-conan/blob/main/docs/variables.md>`_: all the variables that configure the
  layer.
- `SDK to image <https://github.com/conan-io/meta-conan/blob/main/docs/sdk-to-image.md>`_: build a package with the SDK, upload it
  to a remote and install it into the image.
- `Migrating from the previous conan.bbclass <https://github.com/conan-io/meta-conan/blob/main/docs/migration.md>`_.


.. |yocto_logo| image:: ../images/integrations/conan-yocto-logo.png
