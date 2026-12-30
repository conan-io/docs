.. _integrations_yocto:

|yocto_logo| Yocto
==================

The `Yocto Project <https://www.yoctoproject.org/>`_ builds custom Linux images for embedded devices. With the
`meta-conan <https://github.com/conan-io/meta-conan>`_ layer, the apps in those images can use Conan packages. The layer includes the
Conan client and generates the Conan profiles for your device from the configuration of the image.

There are three ways to use it:

- `Cross-compile your app on your own machine`_, with the Yocto SDK and outside bitbake.
- `Build your app as part of the image`_, in a bitbake recipe that gets the dependencies from Conan.
- `Install a published Conan package into the image`_, with a single bitbake recipe without sources.

You can also combine the first and the last ways: `Build a package with the SDK and install it into the image`_.

The guides and the examples of the layer are the reference, and they are tested in CI. The Yocto releases that the layer supports are
listed in its `README <https://github.com/conan-io/meta-conan#supported-releases>`_. To report an issue or ask a question, use the
`issue tracker of meta-conan <https://github.com/conan-io/meta-conan/issues>`_.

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

.. code-block:: text
    :caption: *local.conf* of the image builder

    IMAGE_CLASSES += "conan-sdk"

.. code-block:: bash
    :caption: After sourcing the environment script of the SDK

    $ conan install . -pr:h "$CONAN_YOCTO_HOST_PROFILE" -pr:b "$CONAN_YOCTO_BUILD_PROFILE" --build=missing

The environment script of the SDK sets these profiles: the host profile describes the device, and the build profile describes
your machine, where :ref:`tool requirements<consuming_packages_tool_requires>` run. See
:ref:`consuming_packages_cross_building_with_conan`.

See the `guide <https://github.com/conan-io/meta-conan/blob/main/docs/sdk.md>`__ and the
`example <https://github.com/conan-io/meta-conan/tree/main/examples/sdk>`__.


Build your app as part of the image
-----------------------------------

**Problem:** your app must be built by bitbake: offline, reusing Yocto libraries such as zlib, with license checks like any other
bitbake recipe.

**Solution:** inherit ``conan`` in the bitbake recipe of your app. Conan provides the dependencies declared in your conanfile within
the Yocto build.

.. code-block:: text
    :caption: Bitbake recipe of your app

    inherit cmake conan

See the `guide <https://github.com/conan-io/meta-conan/blob/main/docs/recipe.md>`__ and the
`example <https://github.com/conan-io/meta-conan/tree/main/examples/recipe>`__.


Install a published Conan package into the image
------------------------------------------------

**Problem:** a package is already in a Conan remote and you want it in the image, without writing a bitbake recipe for it and for
each of its dependencies.

**Solution:** set its reference in a single bitbake recipe without sources. The package and all its Conan dependencies are installed.

.. code-block:: text
    :caption: Bitbake recipe without sources

    CONAN_PKG = "mosquitto/2.0.18"

    inherit conan

See the `guide <https://github.com/conan-io/meta-conan/blob/main/docs/image.md>`__ and the
`example <https://github.com/conan-io/meta-conan/tree/main/examples/deploy>`__.


Build a package with the SDK and install it into the image
----------------------------------------------------------

**Problem:** you want to build a package with the SDK, outside bitbake, and install it into the image.

**Solution:** build the package with the SDK, upload it to a Conan remote and install it into the image with a bitbake recipe that
sets ``CONAN_PKG``.

See the `guide <https://github.com/conan-io/meta-conan/blob/main/docs/sdk-to-image.md>`__.


More information
----------------

- `Variables reference <https://github.com/conan-io/meta-conan/blob/main/docs/variables.md>`_: all the variables that configure the
  layer.
- `Migrating from the previous conan.bbclass <https://github.com/conan-io/meta-conan/blob/main/docs/migration.md>`_.
- `Issue tracker <https://github.com/conan-io/meta-conan/issues>`_: report issues and ask questions about the layer.


.. |yocto_logo| image:: ../images/integrations/conan-yocto-logo.png
