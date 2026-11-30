.. _videos:

Videos
======

.. warning::

    This section presents some conference talks and presentations regarding Conan.
    While they can be very informative and educational, please note that some of them might
    be outdated. Always use the documentation and reference as the source of truth, not the
    videos.

.. _cppcon2026_workspaces:

CppCon 2026
-----------

`"Component Based or Monolithic Development for Large C and C++ Projects: Why Not Both?"` - Diego Rodriguez-Losada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    Developers of large C and C++ projects have to choose between two main development paradigms:
    component based development and monolith based development, each one with its own advantages
    and disadvantages.

    In component based development, projects can be split in multiple repositories that allow to
    decouple development and releasing, which suits well for many organizations that split the work
    in different teams with different development speeds. But this approach requires efficient
    dependency management, complicates working simultaneously in multiple components and it adds
    extra challenges to implement Continuous Integration at scale.

    On the other hand, in monolithic/monorepo based development, the build system tool manages the
    whole project efficiently, simplifying some development and integration flows. But it can be
    resource-intensive on the CI side and it also pushes the whole organization to move at the same
    speed, often with little or almost no versioning: the “live at head” paradigm.

    It is said that by Conway's law, organizations are forced in practice to choose between them.
    But what if modern C and C++ tooling allowed us to have the best of both worlds?

    This talk will present the novel Conan2 “Workspaces”, a monolithic view of multiple independent
    components that can be dynamically added and removed from the monolithic build, and how
    leveraging CMake FetchContent, such a single monolithic build can be implemented.

    Also, for the cases where not only CMake is involved, a quick overview of the orchestration of
    workspace incremental builds for heterogeneous build systems and CI at scale will also be
    introduced.

    The talk will describe the basics, tools, design and architecture of the solutions, and it will
    also show full working demonstrations for them. See the :ref:`workspaces tutorial<tutorial_workspaces>`
    for the documentation of this feature.

.. youtube:: pRqxQjO5wVU

.. _using_stdcpp2026_cuda:

Using std::cpp 2026
-------------------

`"Using std::cpp 2026: Cross-Platform C++ AI Development with Conan, CMake, and CUDA"` - Luis Caro
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    Every year, the ISO C++ survey delivers the same verdict: dependency management is the #1 pain
    point for developers. For AI and machine learning development, introducing CUDA into the mix
    can cause that "pain point" to become a bigger bottleneck when developers these days are
    demanding “one-line, cross-platform” solutions.

    Setting up a cross-platform AI development environment can involve a fragile "ritual" of manual
    installs, environment variables, and platform-specific hacks. Moving from a Windows dev-box to
    a Linux CI server or a Jetson Orin at the edge? That’s often a week of lost productivity,
    especially for large teams that need to support multiple versions of CUDA on multiple platforms.

    This talk demonstrates how to use Conan and CMake to model the CUDA compatibility matrix
    directly in your code, achieving an ideal pipeline that works both on development machines, and
    CI, regardless of your target platform: One source checkout. One command. Identical builds on
    every platform.

.. youtube:: jnKeUE2C8_I

.. _accu2025:

ACCU 2025
---------
`"Continuous Integration for Large Scale C/C++ Projects With Conan2"` - Diego Rodriguez-Losada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    There are two main paradigms to develop large scale C, C++ projects: using mono-repos and package-based development, both have different pros and cons. Using package managers such as Conan allows easy retrieval of dependencies, including binaries, avoiding continuous and expensive rebuilds from source.
    While this works easily for third party dependencies, when dependencies are very stable, quick evolution in a large dependency graph when there are different developers working concurrently in different packages, can be more challenging.

    With Conan 2's new tools it is possible to implement an efficient Continuous Integration process for large scale projects, computing what packages need to be built, and in what specific order and parallelism.

    The concept of "products pipeline" will be introduced as an scalable approach that allows to focus on the business value while allowing efficiency. The dependency graph build order for every different product can be computed, for every different configuration (platform, compiler, build_type, etc). This is done efficiently, taking into account the versioning scheme and the package types (header-only, static library, shared library, application) with a explicit novel model of the dependencies effect in the packages binaries.

    Then all the different computed graph "build-orders" can be merged into a single one to avoid duplicated builds. The final graph merged "build-order" can be distributed efficiently to different build agents, as it also specifies which package builds can be done in parallel. For projects with concurrent changes, using lockfiles is very important in this stage to guarantee consistency and reproducibility of the dependencies.

    Finally, the concept of stages in the CI process using multiple server repositories and copying of packages across those repositories will be presented. This process is known as package promotions and is a known best practice in DevOps for other technologies, and is critical to avoid disruptions to developers and production systems that the CI builds could introduce.

    The talk will present both the theoretical foundations and a full real example with available source code to demonstrate the presented functionalities.


.. youtube:: A3X1MpvYTrM


.. _using_stdcpp2025_cps:

Using std::cpp 2025
-------------------

`"An introduction to the Common Package Specification (CPS) for C and C++"` - Diego Rodriguez-Losada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    The Common Package Specification format is an effort to create a standard
    description of binary packages to improve the reuse of C and C++ software
    and the interoperability of different build systems and tools.

    This talk briefly introduces the specification and its main concepts,
    the project, and summarize the efforts of the team so far.

    This specification already has some experimental support in different open
    source tools, like CMake and Conan C++ package manager. This will be
    demonstrated, showing how it can achieve such interoperability of build
    systems.

.. youtube:: C1OCKEl7x_w

.. _using_stdcpp2025_audit:

`"Open source C++ packages vulnerabilities and tools"` - Luis Caro Campos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    The highest priority of the C++ language is security in the language
    itself. But what happens after a security issue is identified in some
    existing open source C or C++ library?

    This talk gives an introduction of CVEs for C and C++ packages, report
    the state of the art and introduce different tools in this domain.

    It also presents the Software Build of Materials (SBOMs) concept, and
    the main standards such as CycloneDX and SPDX.

    The talk finish demonstrating some of these concepts with Conan C++
    package manager and the JFrog platform security tools.

.. youtube:: sTqbfdiOSUY


.. _cppcon2024_cps:

CppCon 2024
-----------

`"Common Package Specification (CPS) in Practice: Working Implementation in Conan C++ Package Manager"` - Diego Rodriguez-Losada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    A talk about the ideas of a standard package specification and an early implementation in Conan,
    including the round trip with CMake. Note that it is not strictly about the current CPS
    specification, which has evolved since then. See the :ref:`CPS integration<integrations_cps>`
    documentation.

.. youtube:: pFQHQEm98Ho

.. _using_stdcpp2024:
.. _cppcon2024:

Using std::cpp 2024
-------------------
`"Unlock the power of Conan 2 - 15 new features you didn’t know about!"` - Luis Caro & Diego Rodriguez-Losada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    | Conan 2.0 was released over a year ago with a large number of new features and improvements. Since its release, the team has continued to add improvements based on user feedback, releasing many more new features than in the previous years combined.
    | Join Diego and Luis from the Conan team for an overview of practical examples of what Conan 2 can do for your C and C++ package management development workflows. Some highlights include: transparent fall back to system-provided dependencies, managing metadata files, and the flexible and fully transparent CMake integrations, and more!

.. youtube:: yC3ERwB-Njc

.. _accu2022:

ACCU 2022
---------
`"Advanced Dependencies Model in Conan 2.0 C, C++ Package Manager"` - Diego Rodriguez-Losada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    Conan 2.0 introduces a new dependencies model with requirements "traits" like visibility,
    definition and propagation of headers and libraries independently, and more that allow modeling all these advanced use cases.
    This talk will present this new model, and apply it to solve different advanced use cases, with real life examples

.. youtube:: kKGglzm5ous

.. _cppcon2022:

CppCon 2022
-----------
`"What's New in Conan 2.0 C/C++ Package Manager"` - Diego Rodriguez-Losada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    During the years since Conan 1.0 was released, we have continued to learn from the C++ ecosystem as we watched it grow;
    learning many lessons, challenges and trends in the industry from the feedback from tens of thousands of conversations with users and customers,
    including many of the largest C++ related companies in the world. This talk summarizes some of these lessons
    and how they have been used to create the new major version of Conan.

.. youtube:: NM-xp3tob2Q

.. _cppcon2023_build_tools:

CppCon 2023
-----------

`"Getting Build Tools to Talk to Each Other: Lessons Learned"` - Diego Rodriguez-Losada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    A talk about the challenges of making package managers and build systems interoperate, and the
    lessons learned. It was presented before the Common Package Specification (CPS) was
    standardized, but it is closely related to its motivation. See the
    :ref:`CPS integration<integrations_cps>` documentation.

.. youtube:: ZTjG8fy6Bek

.. _meeting_cpp2023:

Meeting C++ 2023
----------------
`"CMake and Conan: past, present and future"` - Diego Rodriguez-Losada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    | This talk will quickly review the past approaches, their pitfalls, and how modern CMake and Conan integrations have improved over them:
    | From variables, to targets, to transparent targets integration with modern Conan generators
    | Better separation of concerns to align binary configurations using CMake toolchains
    | Improving the developer experience with CMake presets
    | The new CMake-Conan integration using CMake’s new dependency providers feature for transparent installation of dependencies

.. youtube:: s0q6s5XzIrA

.. _using_stdcpp2021:

Using std::cpp 2021
-------------------
`"Why you shouldn’t write your own C++ package manager"` - Luis Caro Campos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    |  This talk will provide a quick overview of how Conan deals with intrinsic C++ complexities:
    |  Headers vs binary symbols
    |  Shared and static library
    |  Symbol visibility
    |  Binary compatibility: is there a one-size fits all approach to modeling it?
    |  Build-time dependency resolution is only half the battle, what about runtime dependencies?

.. youtube:: 8Go5g2jVJWo

.. _cpp_book_fair2023:

Meeting C++ online book & tool fair
-----------------------------------
`"Conan 2.0 demo"` - Chris McArthur
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. youtube:: 1q5oIOupwjg
