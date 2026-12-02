<a id="reference-conanfile-methods-build-requirements"></a>

# build_requirements()

The `build_requirements()` method is functionally equivalent to the `requirements()` one, it is executed just after it. It is not strictly necessary, in theory everything that is inside this method, could be done in the end of the `requirements()` one. Still, `build_requirements()` is good for having a dedicated place to define `tool_requires` and `test_requires`:

```python
def build_requirements(self):
   self.tool_requires("cmake/3.23.5")
   self.test_requires("gtest/1.13.0")
```

For simple cases the attribute syntax can be enough, like `tool_requires = "cmake/3.23.5"` and `test_requires = "gtest/1.13.0"`. The method form can be necessary for conditional or parameterized requirements.

The `tool_requires` and `test_requires` methods are just a specialized instance of `requires` with some predefined trait values. See the [requires() reference](https://docs.conan.io/2/reference/conanfile/methods/requirements.html.md#reference-conanfile-methods-requirements) for more information about traits.

There are 2 **experimental** `confs` that can be used to avoid the expansion of these types of requirements:

- `tools.graph:skip_build` allows to skip `tool_requires` dependencies completely. This can be done if two conditions are met: the packages requiring these tools do not need to be built from sources, and the tool requirements do not affect the consumers `package_id`. If this happens, Conan will raise an error.
- `tools.graph:skip_test` allows to skip `test_requires` dependencies completely. If these dependencies are skipped, but then some package needs to be built from source and `tools.build:skip_test` was not activated, it will fail to locate the `test_requires`. So in most cases, the `tools.build:skip_test` should also be defined.

Note that if tool and/or test requirements are skipped they will not be part of the dependency graph, and they will not become part of possible generated lockfiles or package lists, with a potential impact on future reproducibility. Also, in most cases, Conan is able to mark tool and test requirements as unnecessary (`Skip`, see [skipped binaries](https://docs.conan.io/2/reference/binary_model/skipped_binaries.html.md#reference-binary-model-skipped-binaries)), avoiding the download of the heavy binaries, just downloading the recipe which is usually very fast. That means that in most cases these `confs` are not necessary and the Conan defaults are good, please use them being aware of the tradeoffs.

<a id="reference-conanfile-methods-build-requirements-tool-requires"></a>

## tool_requires()

The `tool_requires` is equivalent to `requires()` with the following traits:

- `build=True`. This dependency is in the “build” context, being necessary at build time, but not at application runtime, and will receive the “build” profile and configuration.
- `visible=False`. The dependency to a tool requirement is not propagated downstream. For example, one package can call `tool_requires("cmake/3.23.5")`, but that doesn’t mean that the consumer packages also use `cmake`, they could even use a different build system, or a different version, without causing conflicts.
- `run=True`. This dependency has some executables or runtime that needs to be ran at build time.
- `headers=False` A tool requirement does not have headers.
- `libs=False`: A tool requirement does not have libraries to be linked by the consumer (if it had libraries they would be in the “build” context and could be incompatible with the “host” context of the consumer package).

Recall that `tool_requires` are intended exclusively for depending on tools like `cmake` or `ninja`, which run in the “build” context, but not for library-like dependencies that would be linked into binaries. For libraries or library-like dependencies, use `requires` or `test_requires`.

<a id="reference-conanfile-build-requirements-host-version"></a>

### <host_version>

#### WARNING
This feature is experimental and subject to breaking changes.
See [the Conan stability](https://docs.conan.io/2/introduction.html.md#stability) section for more information.

This syntax is useful when you’re using the same package recipe as a *requires* and as a *tool_requires* and you want to avoid
version mismatches if any user decides to override the original *requires* version in the *host* context, i.e., the user could end up with
two different versions in the host and build contexts of the same dependency.

In a nutshell, the `<host_version>` specifier allows us to ensure that the version resolved for the *tool_requires*
always matches the one for the host requirement.

For instance, let’s show a simple recipe using *protobuf*:

```python
from conan import ConanFile

class mylibRecipe(ConanFile):
    name = "mylib"
    version = "0.1"
    def requirements(self):
        self.requires("protobuf/3.18.1")
    def build_requirements(self):
        self.tool_requires("protobuf/<host_version>")
```

Then, if any user wants to use *mylib/0.1*, but another version of *protobuf*, there shouldn’t be any problems overriding it:

```python
from conan import ConanFile

class myappRecipe(ConanFile):
    name = "myapp"
    version = "0.1"
    def requirements(self):
        self.requires("protobuf/3.21.9", override=True)
        self.requires("mylib/0.1")
```

The `<host_version>` defined upstream is ensuring that the host and build contexts are using the same version of that requirement.

Additionally, the syntax `<host_version:mylib>` can be used to specify the name of the package to be tracked,
should the *requires* and *tool_requires* have different names. For instance:

```python
from conan import ConanFile

class mylibRecipe(ConanFile):
    name = "mylib"
    version = "0.1"
    def requirements(self):
        self.requires("gettext/2.31")
    def build_requirements(self):
        self.tool_requires("libgettext/<host_version:gettext>")
```

#### WARNING
It’s important to note that the reference match is only performed over the package name,
not the full reference, so variations on the `user` and `channel` fields are allowed, for example,
having `self.requires("protobuf/3.18.1@mycompany/fork")` and `self.tool_requires("protobuf/<host_version>")`
will work and look for a `protobuf/3.18.1` package in the build context, without `user` nor `channel` fields.

If we want to also keep the same `user` and `channel` fields, we’d need to
specify it in the tool requirements reference as well, i.e., `self.tool_requires("protobuf/<host_version>@mycompany/fork")`.

The `<host_version>` feature also works when the requirement is replaced using the [[replace_requires]](https://docs.conan.io/2/reference/config_files/profiles.html.md#reference-config-files-profiles-replace-requires)
section in your profile, so that the replaced version would be used in both contexts at once.

#### NOTE
If your `[replace_requires]` is replacing not only the version, but also the `user`/`channel` fields,
(so for example replacing `protobuf/*: protobuf/3.18.1@mycompany/fork`)
and you would like to also use the same `user` and `channel` fields in the build context,
you should use the [[replace_tool_requires]](https://docs.conan.io/2/reference/config_files/profiles.html.md#reference-config-files-profiles-replace-tool-requires)
to replace it in the build context as well, otherwise the `<host_version>` will look for
`protobuf/3.18.1` without the `user` and `channel` fields in the build context as explained in the previous warning,
which could lead to unexpected results.

<a id="reference-conanfile-methods-build-requirements-test-requires"></a>

## test_requires

The `test_requires` is equivalent to `requires()` with the following traits:

- `test=True`. This dependency is a “test” dependency, existing in the “host” context, but not aiming to be part of the final product.
- `visible=False`. The dependency to a test requirement is not propagated downstream. For example, one package can call `self.test_requires("gtest/1.13.0")`, but that doesn’t mean that the consumer packages also use `gtest`, they could even use a different test framework, or the same `gtest` with a different version, without causing conflicts.

#### WARNING
As the `test_requires` defines a `visible=False` trait,
care must be taken to avoid having transitive dependencies with a normal requirement to the same packages
used in the `test_requires`. This is because having direct `visible=False` requirements
can create conflicts if a transitive dependency has a `visible=True`
requirement to the same package that the current recipe is requiring as a test dependency.
In these cases where different visibility rules reach the same package, the visible transitive
dependency will be used and propagated downstream.

It is possible to further modify individual traits of `tool_requires()` and `test_requires()` if necessary, for example:

```python
def build_requirements(self):
   self.tool_requires("cmake/3.23.5", options={"shared": False})
```

#### WARNING
Defining options values for dependencies in recipes does not have strong guarantees, please check
[this FAQ about options values for dependencies](https://docs.conan.io/2/knowledge/faq.html.md#faq-different-options-values). The recommended way
to define options values for dependencies is in **profile files**.

For the `tool_requires/test_requires` defining the `options` trait is more feasible than with regular
requires, because they are not visible and not propagated, but don’t apply `options` trait to regular
requires if possible, and use **profile files** instead.

Still, both `tool_requires` and `test_requires` are private (`visible=False`), only the recipe
that declares them has visibility and can use them. The consumers of the package will not see or know about
their existence. Consequently, they cannot be affected by consumers `options``values definitions, it doesn't
matter that a consumer of the package defines options like ``cmake*:some_option=somevalue`, because `cmake`
is `visible=False` and it will never receive that value from downstream consumers.

The `test_requires()` allows the `force=True` trait in case there are transitive test requirements with conflicting versions, and likewise `tool_requires()` support the `override=True` trait, for overriding possible transitive dependencies of the direct tool requirements.

Both `tool_requires()` and `test_requires()` also accept the experimental [git trait](https://docs.conan.io/2/reference/conanfile/methods/requirements.html.md#reference-conanfile-methods-requirements-git), to obtain the recipe of the requirement from a public GitHub repository instead of from a Conan remote. It is intended for the open source community and discouraged in production, see [Requirements from Git repositories](https://docs.conan.io/2/devops/git_requires.html.md#devops-git-requires).

#### NOTE
**Best practices**

- `tool_requires` are exclusively for build time **tools**, not for libraries that would be included and linked into the consumer package. For libraries with some special characteristics, use a `requires()` with custom trait values.
- The `self.test_requires()` and `self.tool_requires()` methods should exclusively be used in the `build_requirements()` method, with the only possible exception being the `requirements()` method. Using them in any other method is forbidden. To access information about dependencies when necessary in some methods, the [self.dependencies](https://docs.conan.io/2/reference/conanfile/methods/generate.html.md#conan-conanfile-model-dependencies) attribute should be used.

#### SEE ALSO
- Follow the [tutorial about consuming Conan packages as tools](https://docs.conan.io/2/tutorial/consuming_packages/use_tools_as_conan_packages.html.md#consuming-packages-tool-requires).
- Read the [tutorial about creating tool_requires packages](https://docs.conan.io/2/tutorial/creating_packages/other_types_of_packages/tool_requires_packages.html.md#tutorial-other-tool-requires-packages).
- [Using the same requirement as a requires and as a tool_requires](https://docs.conan.io/2/examples/graph/tool_requires/using_protobuf.html.md#examples-graph-tool-requires-protobuf)
- [Requirements from Git repositories (experimental)](https://docs.conan.io/2/devops/git_requires.html.md#devops-git-requires)
