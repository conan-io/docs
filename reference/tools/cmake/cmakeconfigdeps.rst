.. _conan_tools_cmakeconfigdeps:

CMakeConfigDeps
===============

.. include:: ../../../common/preview_warning.inc


This generator (available as experimental from Conan 2.25, and in preview from Conan 2.36) is designed as a replacement of the current ``CMakeDeps`` generator, with multiple pending fixes and improvements that couldn't easily be done in the current one without breaking.

.. note::
    
    To simplify the testing and validation of the ``CMakeDeps`` -> ``CMakeConfigDeps`` migration, the ``-c tools.cmake.cmakedeps:new=will_break_next`` configuration can be used. It performs a hot replacement of every ``CMakeDeps`` in recipes by ``CMakeConfigDeps``, without needing to edit the recipes at all. Note that this configuration is not necessary if the recipe explicitly uses ``CMakeConfigDeps``.



That means that it can be used as any other generator in conanfiles, and in command line ``-g CMakeConfigDeps``:

.. code-block::
   :caption: conanfile.txt

   [requires]
   hello/0.1

   [generators]
   CMakeConfigDeps


.. code-block:: python
   :caption: conanfile.py

   class Pkg(ConanFile):
      ...
      requires = "hello/0.1"
      generators = "CMakeConfigDeps"

Or: 

.. code-block:: python
   :caption: conanfile.py

   from conan import ConanFile
   from conan.tools.cmake import CMakeConfigDeps

   class TestConan(ConanFile):
      ...
      requires = "hello/0.1"
    
      def generate(self):
         deps = CMakeConfigDeps(self)
         deps.generate()


The ``CMakeConfigDeps`` generator produces the necessary files for each dependency to be able to use the cmake
``find_package()`` function to locate the dependencies. It can be used like:

.. code-block:: cmake
    :caption: **CMakeLists.txt**
    :emphasize-lines: 4

    cmake_minimum_required(VERSION 3.15)
    project(compressor C)

    find_package(hello CONFIG REQUIRED)

    add_executable(${PROJECT_NAME} src/main.c)
    target_link_libraries(${PROJECT_NAME} hello::hello)


By default, for a ``hello`` requires, you need to use ``find_package(hello)`` and link with the target ``hello::hello``.


Generated files
---------------

- **xxx-config.cmake**: By default, the ``CMakeConfigDeps`` generator will create config files declaring the targets for the dependencies
  and their components (if declared).

- This generator is only intended to generate ``xxx-config.cmake`` config files, it will not generate ``Find*.cmake`` find modules, and support for it is not planned. Use the ``CMakeDeps`` generator for that, or patch the consumers to use CMake config files instead of modules

- **Other necessary *.cmake**:  files like version, flags and directory data or configuration.

- **conan_cmakedeps_paths.cmake**: file containing the definition of ``xxx_DIR`` variables that point to the
  folder containing the ``xxx-config.cmake`` files to be located when doing the ``find_package()``. This file
  will be included by default by the ``conan_toolchain.cmake``, but it might also be useful in other tools like
  ``cmake-conan`` integration. This file will also contain other path variables such as ``CMAKE_VS_DEBUGGER_ENVIRONMENT``, ``CMAKE_PROGRAM_PATH``, ``CMAKE_LIBRARY_PATH``, etc., that help consumers
  to locate dependencies for different scenarios like runtime or with other CMake ``find_program()`` utilities.
  It also prepends the package folders of the dependencies to ``CMAKE_PREFIX_PATH``, as a fallback for the cases
  not covered by the ``<pkg>_DIR`` variables.


Improvements over ``CMakeDeps``
-------------------------------

This is a brief summary of the improvements and fixes of ``CMakeConfigDeps`` over ``CMakeDeps``:

- Creates real ``SHARED/STATIC/INTERFACE IMPORTED`` targets, no more artificial interface targets. The ``CONAN_LIB::`` and other similar targets do not exist anymore.
- Defines ``IMPORTED_CONFIGURATIONS`` for targets.
- ``CONFIG`` definition of dependencies matching the dependency ``Release/Debug/etc`` ``build_type``, no longer using the consumer one.
- Definition of ``IMPORTED_LOCATION`` and ``IMPORTED_IMPLIB`` for library targets.
- Definition of ``LINK_LANGUAGES`` based on the recipe ``languages`` and ``cpp_info/component`` ``languages`` properties.
- All these allows better propagation of linkage requirement and visibility, avoiding some linkage error of transitive shared libraries in Linux.
- Better definition of ``requires`` relationships across components inside the same package and with respect to other packages.
- It doesn't need any ``build_context_activated`` or ``build_context_suffix`` to use ``tool_requires`` dependencies.
- Checking CMake ``COMPONENTS`` definition by default.
- Definition of ``cpp_info/components`` ``.exe`` information (should include the ``.location`` definition too), to define ``EXECUTABLE`` targets that can be run.
- Executables from ``requires`` can also be used in non cross-build scenarios. When a ``tool_requires`` to the same dependency exists, then those executables will have priority.
- Creation of a new ``conan_cmakedeps_paths.cmake`` that contains definitions of ``<pkg>_DIR`` paths for direct finding of the dependencies. This file is also planned to be used in ``cmake-conan`` to extend its usage and avoid some current limitations due to the fact that a CMake driven installation cannot inject a toolchain later.
- Better management of the system OSX Frameworks through ``cpp_info.frameworks``.
- Definition of ``cpp_info/component.package_framework`` information (should include the ``.location`` definition too,
  e.g., ``os.path.join(self.package_folder, "MyFramework.framework", "MyFramework")``) to define the custom OSX Framework library to be linked against.
- Definition of ``self.cpp_info.sources = ["src/mylib.cpp", "src/other.cpp"]`` that will add ``INTERFACE_SOURCES`` to the CMake target to be consumed downstream.


.. _cmakeconfigdeps_build_modules_module_path:

Build modules and ``CMAKE_MODULE_PATH``
---------------------------------------

``CMakeDeps`` prepends the package ``builddirs`` to ``CMAKE_MODULE_PATH`` every time a package is loaded with
``find_package()``. This means that a ``cmake_build_modules`` file can ``include()`` other ``.cmake`` files shipped in
the same package **by name**, and it will work. ``CMakeConfigDeps`` does **not** do this.
The ``builddirs`` are only added to ``CMAKE_MODULE_PATH`` globally, when the ``conan_toolchain.cmake`` is loaded.
If the consumer project later modifies or replaces ``CMAKE_MODULE_PATH``,
for example with ``set(CMAKE_MODULE_PATH "${CMAKE_SOURCE_DIR}/cmake")``, the package ``builddirs`` are no longer there.
Then ``include(mypkg_helper)`` would fail with ``include could not find requested file``.

Relying on ``CMAKE_MODULE_PATH`` to locate files from the same package is fragile, because it depends on what the
consumer does with that variable. The upstream ``.cmake`` files of a package, and in particular those listed in
``cmake_build_modules``, should use `CMAKE_CURRENT_LIST_DIR <https://cmake.org/cmake/help/latest/variable/CMAKE_CURRENT_LIST_DIR.html>`_
to ``include()`` the files next to them, `as documented in the CMake examples for configuration package creation <https://cmake.org/cmake/help/v4.5/manual/cmake-packages.7.html#creating-a-package-configuration-file>`_.
For example:

.. code-block:: cmake

    # mypkg_module.cmake, listed in cmake_build_modules
    # Do not: include(mypkg_helper)
    include("${CMAKE_CURRENT_LIST_DIR}/mypkg_helper.cmake")

This works the same with ``CMakeConfigDeps`` and ``CMakeDeps``, whatever the consumer does with ``CMAKE_MODULE_PATH``.
If the recipe cannot be changed upstream, the recipe can patch the files in the ``source()`` or ``build()`` methods.



Targets generation
------------------

``CMakeConfigDeps`` can both generate CMake files from the dependencies ``package_info()`` information
or use the in-package ``xxx-config.cmake`` files (when ``self.cpp_info.set_property("cmake_find_mode", "none")`` is defined, that indicates that the generator will not create any files.

This section explains how ``CMakeConfigDeps`` generates CMake targets from the information of the ``package_info()`` dependencies method.

cpp_info
^^^^^^^^

``CMakeConfigDeps`` will use the common :ref:`self.cpp_info<conan_conanfile_model_cppinfo>` fields, like ``includedirs``, ``libs``, etc.
to create and populate the targets the consumers will use.

But besides these common fields, there are a few new fields, exclusively used at the moment by ``CMakeConfigDeps``, that implement some of the new capabilities of this generator that can be defined in the ``cpp_info`` or ``cpp_info.components``:

.. code-block:: python

   # EXPERIMENTAL FIELDS, used exclusively by new CMakeConfigDeps
   self.cpp_info.type  # The type of this artifact "shared-library", "static-library", etc (same as package_type)
   self.cpp_info.location # full location (path and filename with extension) of the artifact or the Apple Framework library one
   self.cpp_info.link_location  # Location of the import library for Windows .lib associated to a dll
   self.cpp_info.languages # same as "languages" attribute, it can be "C", "C++"
   self.cpp_info.exe  # Definition of an executable artifact
   self.cpp_info.package_framework  # Definition of an Apple Framework (new since Conan 2.14)
   self.cpp_info.sources  # List of paths to source files in the package (for packages that provide source code to consumers)


These fields will be auto-deduced from the other ``cpp_info`` and ``components`` definitions, like the ``libs`` or ``libdirs`` fields, but the automatic deduction might have limitations. Defining them explicitly will inhibit the auto deduction and use the value as provided by the recipe.

Declare sources for targets with:

.. code-block:: python

   self.cpp_info.sources = ["src/mylib.cpp", "src/other.cpp"]

This allows packages to provide source code as a dependency to consumers. The paths should be relative to the package folder.
The source files will be added as `INTERFACE_SOURCES` property to the CMake library (or component) target and consumers that
link with this target will compile the sources when building their own targets.

.. note::

    A package (or component) that only declares ``cpp_info.sources``, without any other field like ``includedirs`` or ``libs``,
    will still get an ``INTERFACE`` CMake target created for it (since Conan 2.33). Previously, packages that exclusively
    provided sources and nothing else were skipped, and no target was generated for them at all.

``INTERFACE_SOURCES`` are only set on the target when the package declaring them is a **direct** dependency of the consumer
for which the files are being generated (since Conan 2.33). If the package is only reachable transitively (for example,
through another dependency using ``transitive_headers``/``transitive_libs``), its target can still be generated, but without
the ``INTERFACE_SOURCES`` property, to avoid the same sources being unexpectedly compiled more than once through different
paths of the dependency graph.


Filtering of the target information based on requires traits
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Since Conan 2.34, ``CMakeConfigDeps`` filters the information injected in the generated targets according to the
:ref:`traits<reference_conanfile_methods_requirements>` (``headers``, ``libs``, ``run``...) of the
requirement as seen from the consumer, so that consumers do not get compile and link information from dependencies
that they do not really need to compile or link against. This is the same kind of filtering that ``CMakeDeps`` does.

- If ``headers=False``, the header-related information is not injected: ``includedirs`` and ``defines``.
- If ``headers=False`` and ``libs=False``, the remaining compile and link information is not injected either:
  ``cxxflags``, ``cflags``, ``sharedlinkflags``, ``exelinkflags`` and ``system_libs``. This is typically the case
  of a requirement that is only needed at runtime, like ``run=True``.
- If ``libs=False``, but ``headers=True``, the ``system_libs`` and the link flags of the dependency are still
  injected.
- For Apple ``package_framework``, the framework information is only injected if ``headers=True`` or ``libs=True``.

Some information is **not** filtered by the traits:

- The target is always declared, even if it ends up with no compile or link information, so that it can still be
  depended upon by other targets.
- The ``IMPORTED_LOCATION`` (and ``IMPORTED_IMPLIB``) and the type of the library targets are always defined,
  even for ``libs=False``. For example, if ``engine`` is a shared library that privately links ``matrix``
  (``transitive_libs=False``), an application requiring ``engine`` doesn't link ``matrix`` directly, but the Linux linker
  still needs to locate ``libmatrix.so`` when linking against ``libengine.so``, so the location of ``matrix`` is
  necessary.
- The ``cpp_info.sources`` are not filtered by ``headers`` or ``libs``; they follow the direct dependency rule
  explained above.


.. _CMakeConfigDeps Properties:

Properties
^^^^^^^^^^

The following properties affect the ``CMakeConfigDeps`` generator:

- **cmake_file_name**: The config file generated for the current package will follow the ``<VALUE>-config.cmake`` pattern,
  so to find the package you write ``find_package(<VALUE>)``.
- **cmake_file_names**: Dictionary to split a package into **several** CMake config files, each one containing a subset
  of the package components. The keys are the names of the CMake packages (the ``<KEY>-config.cmake`` files,
  found with ``find_package(<KEY>)``) and the values are dictionaries with the following fields:

  - ``components``: list of the package component names that belong to that config file.
  - ``properties`` (optional): dictionary of properties that apply only to that config file, overriding the
    package-level ones. For example ``system_package_version``, ``cmake_config_version_compat``,
    ``cmake_build_modules``, ``cmake_extra_variables``, ``cmake_additional_variables_prefixes``,
    ``cmake_extra_dependencies`` or ``cmake_file_name_variants``.

  See :ref:`CMakeConfigDeps multiple config files<cmakeconfigdeps_multiple_config_files>` for the details and
  limitations. This property is only available since Conan 2.34, it takes precedence over **cmake_file_name**
  (which is ignored if both are defined), and it cannot be set from the consumer for ``build_context=True`` dependencies.
- **cmake_file_name_variants**: List of upper/lower case variants of the cmake file name that consumers can use to find the package.
  This is useful to increase the compatibility with different CMake ``find_package()`` calls that might be used in the consumers.
  An error will be raised if the list contains words that are not variants of the ``cmake_file_name`` value unless
  the consumer explicitly sets a custom ``cmake_file_name``, in which case the variants will be ignored.
- **cmake_target_name**: Name of the target to be consumed.
- **cmake_target_aliases**: List of aliases that Conan will create for an already existing target.
- **cmake_find_mode**: Defaulted to ``config``. Possible values are:

  - ``config``: The ``CMakeConfigDeps`` generator will create config scripts for the dependency.
  - ``module``: Not supported, will be ignored and generate only ``xxx-config.cmake`` files (with a warning).
  - ``both``: Not supported, will be ignored and generate only ``xxx-config.cmake`` files (with a warning).
  - ``none``: Won't generate any file. It can be used, for instance, to create a system wrapper package so the consumers find the config files in the CMake installation config path and not in the generated by Conan (because it has been skipped).
- **cmake_build_modules**: List of ``.cmake`` files (path relative to root package folder) that are automatically
  included when the consumer run the ``find_package()``. This property cannot be set in the components, only in the root ``self.cpp_info``.
  These files should not rely on ``CMAKE_MODULE_PATH`` to ``include()`` other files of the same package, use
  ``CMAKE_CURRENT_LIST_DIR`` instead, see :ref:`cmakeconfigdeps_build_modules_module_path`.
- **cmake_config_version_compat**: By default ``SameMajorVersion``, it can take the values ``"AnyNewerVersion", "SameMajorVersion", "SameMinorVersion", "ExactVersion"``. It will use that policy in the generated ``<PackageName>ConfigVersion.cmake`` file
- **system_package_version**: version of the package used to generate the ``<PackageName>ConfigVersion.cmake`` file. Can be useful when creating system packages or other wrapper packages, where the conan package version is different to the eventually referenced package version to keep compatibility to ``find_package(<PackageName> <Version>)`` calls.
- **cmake_additional_variables_prefixes**: List of prefixes to be used when creating CMake variables in the config
  files. These variables are created with ``file_name`` as prefix by default, but setting this property will create
  additional variables with the specified prefixes alongside the default ``file_name`` one.
- **cmake_extra_variables**: Dictionary of extra variables to be added to the generated config file.
  The keys of the dictionary are the variable names and the values are the variable values,
  which can be a plain string, a number or a dict-like python object which must specify
  the ``value`` (string/number) , ``cache`` (boolean), ``type`` (CMake cache type) and optionally,
  ``docstring`` (string: defaulted to variable name) and ``force`` (boolean) keys. Note that this has
  less preference over those values defined in the ``tools.cmake.cmaketoolchain:extra_variables`` conf.
- **cmake_extra_dependencies**: List of extra package names for which a ``find_dependency()`` call will be
  added to the generated ``<pkg>-config.cmake`` file. Useful when the package depends on libraries located
  via CMake's ``find_package()`` but not declared as Conan ``requires`` (for example, system-provided
  dependencies like ``OpenMPI``). This property is only honored at the package level (setting it on a
  component has no effect).
- **cmake_extra_interface_libs**: List of extra libraries to be appended to the generated CMake target's
  ``INTERFACE_LINK_LIBRARIES``. Useful to declare additional libraries (such as system libraries, or
  libraries located by the packages declared in ``cmake_extra_dependencies``) that have to be linked
  together with the package's own libraries. Can be defined both at the package level and per-component.
- **cmake_link_feature**: Sets the link feature for the generated target. This can be any of the built-in
  link features supported by CMake like ``WHOLE_ARCHIVE`` etc., or a custom one, provided you also set
  the expected ``CMAKE_LINK_LIBRARY_USING_<FEATURE>_SUPPORTED`` and ``CMAKE_LINK_LIBRARY_USING_<FEATURE>`` variables.
  (Possibly using the **cmake_extra_variables** property). Supported when using CMake 3.24 or newer.
  This property performs **no** checks on the given feature, it is up to the recipe author to ensure
  that the feature is usable.
- **nosoname**: boolean value that should be used only by dependencies that are defined as ``SHARED`` and
  represent a library built without the ``soname`` flag option. When set to ``True``, the generated
  target will have the ``IMPORTED_NO_SONAME_<CONFIG>`` CMake property set to ``TRUE``, so CMake skips
  the SONAME check when linking. Can be set at the package level or per-component. Ignored for non-shared
  library types. Available since Conan 2.31.


Example:

.. code-block:: python

    def package_info(self):
        ...
        # MyFileName-config.cmake
        self.cpp_info.set_property("cmake_file_name", "MyFileName")
        # Names for targets are absolute, Conan won't add any namespace to the target names automatically
        self.cpp_info.set_property("cmake_target_name", "Foo::Foo")
        # Automatically include the lib/mypkg.cmake file when calling find_package()
        # This property cannot be set in a component.
        self.cpp_info.set_property("cmake_build_modules", [os.path.join("lib", "mypkg.cmake")])

        # Create a new target "MyFooAlias" that is an alias to the "Foo::Foo" target
        self.cpp_info.set_property("cmake_target_aliases", ["MyFooAlias"])

        # Skip this package when generating the files for the whole dependency tree in the consumer
        # note: it will make useless the previous adjustments.
        # self.cpp_info.set_property("cmake_find_mode", "none")

        # Add extra variables to the generated config file
        self.cpp_info.set_property("cmake_extra_variables", {
                                       "FOO": 42,
                                       "CMAKE_GENERATOR_INSTANCE": "${GENERATOR_INSTANCE}/buildTools/",
                                       "CACHE_VAR_DEFAULT_DOC": {"value": "hello world",
                                                                 "cache": True, "type": "STRING"}
                                   })

        self.cpp_info.set_property("cmake_link_feature", "WHOLE_ARCHIVE")
        # Additional names that consumers of this library might usually use in their find_package() calls,
        # so they can find the same config file with different lower/upper case variants.
        self.cpp_info.set_property("cmake_file_name_variants", ["myfilename", "MYFILENAME"])

        # Emit ``find_dependency(MyOpenMPI REQUIRED)`` in the generated <pkg>-config.cmake,
        # so consumers can locate dependencies not provided as Conan requires.
        self.cpp_info.set_property("cmake_extra_dependencies", ["MyOpenMPI"])

        # Append extra libraries to the generated target's INTERFACE_LINK_LIBRARIES
        self.cpp_info.set_property("cmake_extra_interface_libs", ["MyOpenMPI::MyOpenMPI"])

    # Or if using components
    def package_info(self):
        self.cpp_info.components["mycomponent"].set_property("cmake_target_name", "Foo::Var")

        # Create a new target "VarComponent" that is an alias to the "Foo::Var" component target
        self.cpp_info.components["mycomponent"].set_property("cmake_target_aliases", ["VarComponent"])

        # ``cmake_extra_interface_libs`` can also be set on a single component,
        # in which case it is appended only to that component's INTERFACE_LINK_LIBRARIES.
        self.cpp_info.components["mycomponent"].set_property("cmake_extra_interface_libs",
                                                             ["MyOpenMPI::MyOpenMPI"])


Using ``CMakeConfigDeps.set_property()`` method you can overwrite the property values set by the
Conan recipes from the consumer. This can be done for every property listed above.

.. code-block:: python
    :caption: conanfile.py

    class Pkg(ConanFile):

        requires = "zlib/1.3.1"
        ...

        def generate(self):
            deps = CMakeConfigDeps(self)
            # This will require in CMakeLists.txt a 
            # target_link_libraries(mytarget PUBLIC MyZlib::MyZlib)
            deps.set_property("zlib", "cmake_target_name", "MyZlib::MyZlib")
            deps.generate()


You can also use the ``set_property()`` method to invalidate the property values set by
the upstream recipe and use the values that Conan assigns by default. To do so, set the
value ``None`` to the property like ``deps.set_property("zlib", "cmake_target_name", None)``.

After doing this the generated target name for the Zlib library will be ``zlib::zlib``
instead of ``ZLIB::ZLIB`` which is the upstream default target name.

Additionally, `CMakeConfigDeps.set_property()` can also be used for packages that have
components. In this case, you will need to provide the package name along with its
component separated by a double colon (`::`). Here's an example:

.. code-block:: python

    def generate(self):
        deps = CMakeConfigDeps(self)
        deps.set_property("pkg::component", "cmake_target_name", <new_component_target_name>)
        deps.generate()


.. _cmakeconfigdeps_multiple_config_files:

Multiple CMake config files per package
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

By default, ``CMakeConfigDeps`` generates a single ``<name>-config.cmake`` file per package, containing the targets of
all its components. However, some libraries distribute **several CMake packages** from a single project, for example
``find_package(SPIRV-Tools)`` and ``find_package(SPIRV-Tools-opt)``. To be able to model that from a single Conan
package, use the ``cmake_file_names`` property (since Conan 2.34) to define which components belong to which CMake config file:

.. code-block:: python
    :caption: conanfile.py

    def package_info(self):
        self.cpp_info.set_property("cmake_file_names", {
            "SPIRV-Tools": {"components": ["spirv-tools-core"]},
            "SPIRV-Tools-opt": {"components": ["spirv-tools-opt"]},
            "SPIRV-Tools-link": {
                "components": ["spirv-tools-link"],
                # Properties that only apply to the SPIRV-Tools-link config files
                "properties": {"cmake_config_version_compat": "ExactVersion"},
            },
        })

        self.cpp_info.components["spirv-tools-core"].libs = ["SPIRV-Tools"]
        self.cpp_info.components["spirv-tools-opt"].libs = ["SPIRV-Tools-opt"]
        self.cpp_info.components["spirv-tools-opt"].requires = ["spirv-tools-core"]
        self.cpp_info.components["spirv-tools-link"].libs = ["SPIRV-Tools-link"]
        self.cpp_info.components["spirv-tools-link"].requires = ["spirv-tools-core", "spirv-tools-opt"]

The generator will create a complete set of files for each key (``SPIRV-ToolsConfig.cmake``,
``SPIRV-Tools-optConfig.cmake``, ``SPIRV-Tools-linkConfig.cmake``, their ``*Targets.cmake``, version files, etc.), and
a ``<KEY>_DIR`` variable for each of them in ``conan_cmakedeps_paths.cmake``. Consumers then use the
``find_package()`` of the CMake packages they need, and link the component targets directly:

.. code-block:: cmake
    :caption: CMakeLists.txt

    find_package(SPIRV-Tools-link CONFIG REQUIRED)

    add_executable(example src/main.cpp)
    target_link_libraries(example PRIVATE SPIRV-Tools-link)

When a component of one config file requires components that live in other config files (from the same or from other
Conan packages), the generated ``<KEY>-config.cmake`` automatically calls ``find_dependency()`` on the right config files.

When ``cmake_file_names`` is defined, these rules apply:

- Every component of the package must be listed in exactly one of the files. A ``ConanException`` is raised if a component
  does not exist, or if it is not added to any of the files.
- There is **no root config file** named after the package, and no root ``pkg::pkg`` target is created, so
  ``default_components`` are ignored. The targets are not aggregated either, because each config file declares only the
  targets of its own components.
- Consumers that require a package using ``cmake_file_names`` must declare which component they link with, using
  ``self.cpp_info.requires = ["pkg::component"]`` in their ``package_info()``. Otherwise, a ``ConanException`` is
  raised, because there is no ``pkg::pkg`` target to link against.
- Each component must define at most one library in ``libs``.
- It takes precedence over ``cmake_file_name``, which is ignored if both properties are defined.
- Properties like ``cmake_build_modules``, ``cmake_extra_variables`` or ``system_package_version`` defined in the
  ``properties`` field of a file, apply only to that file. The rest of properties are read as usual.
- The legacy variables of each config file (like ``<KEY>_INCLUDE_DIRS`` or ``<KEY>_LIBRARIES``) only contain the
  information of the components of that file. The ``<KEY>_VERSION_STRING`` is also generated for each file.

Consumers can also redefine the file names and their components with ``CMakeConfigDeps.set_property()``, in the same way as
any other property:

.. code-block:: python
    :caption: conanfile.py

    def generate(self):
        deps = CMakeConfigDeps(self)
        deps.set_property("spirv-tools", "cmake_file_names", {
            "SPIRV-Tools": {"components": ["spirv-tools-core", "spirv-tools-opt"]},
            "SPIRV-Tools-link": {"components": ["spirv-tools-link"]},
        })
        deps.generate()

.. note::

    ``cmake_file_names`` cannot be set with ``deps.set_property(..., build_context=True)`` for dependencies in the build context.


Configuration
^^^^^^^^^^^^^

Allows to define custom user CMake configuration besides the standard Release, Debug, etc ones.

.. code-block:: python

    def generate(self):
        deps = CMakeConfigDeps(self)
        # By default, ``deps.configuration`` will be ``self.settings.build_type``
        if self.options["hello"].shared:
            # Assuming the current project ``CMakeLists.txt`` defines the ReleasedShared configuration.
            deps.configuration = "ReleaseShared"
        deps.generate()


The ``CMakeConfigDeps`` is a *multi-configuration* generator, it can correctly create files for Release/Debug configurations
to be simultaneously used by IDEs like Visual Studio. In single configuration environments, it is necessary to have
a configuration defined, which must be provided via the ``cmake ... -DCMAKE_BUILD_TYPE=<build-type>`` argument in command line
(Conan will do it automatically when necessary, in the ``CMake.configure()`` helper).


Using "host" and "build" context dependencies
---------------------------------------------

With ``CMakeConfigDeps``, it is possible to use executable ``IMPORTED`` targets from regular "host" dependencies. This can only be done in case where platform binary compatibility is possible, and in other cases like cross-compiling, it will fail.

The ``IMPORTED`` executable targets will be automatically created from the ``self.cpp_info.exe`` and ``self.cpp_info.components["mycomponent"].exe`` information. These targets can be directly used by consumers in their own builds as tools.

When a Conan package recipe depends on the same package both as regular ``requires`` and ``tool-requires``, to be able to implement scenarios like cross-building, the "build" context will have priority when defining the executable ``IMPORTED`` targets. 
A common example is when using ``protobuf`` in a cross-building scenario, the ``protoc`` compiler inside the package that is used for the "host" architecture cannot be executed in the current "build" machine. So the recipe defines a ``self.requires("protobuf/version")`` and a ``self.tool_requires("protobuf/version")``. 
In this case, the library (headers, static/shared lib) targets will be obtained from the dependency in the "host" context, but the executable target for ``protoc`` will be defined from the "build" context.


Disable ``CMakeConfigDeps`` to use ``xxx-config.cmake`` files inside the package
--------------------------------------------------------------------------------

Some projects may want to disable the ``CMakeConfigDeps`` generator for downstream consumers. This can be done by setting ``cmake_find_mode`` to ``"none"``.
If the project wants to provide its own configuration targets, it should append them to the ``builddirs`` attribute of ``cpp_info``.

This method is intended to work with downstream consumers using the ``CMakeToolchain`` generator or by including the generated ``conan_cmakedeps_paths.cmake`` file, which will be populated with the ``builddirs`` attribute.

Example:

.. code-block:: python

    def package(self):
        ...
        cmake.install()

    def package_info(self):
        self.cpp_info.set_property("cmake_find_mode", "none") # Do NOT generate any files
        self.cpp_info.builddirs.append(os.path.join("lib", "cmake", "foo"))


Reference
---------

.. currentmodule:: conan.tools.cmake.cmakeconfigdeps.cmakeconfigdeps

.. autoclass:: CMakeConfigDeps
    :members:
