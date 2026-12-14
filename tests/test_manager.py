import sys

import pytest

from nb_autodoc.manager import Function, ModuleManager
from nb_autodoc.utils import stringify_signature

from .utils import uncache_import


@pytest.fixture(scope="module", name="simple_manager")
def _():
    with uncache_import("tests", "simple_pkg"):
        return ModuleManager("simple_pkg")


# def test__refine_autodoc_from_ast(simple_manager: ModuleManager):
#     module = simple_manager.modules["simple_pkg"]
#     reexport = simple_manager.modules["simple_pkg.reexport"]
#     refine = _refine_autodoc_from_ast
#     assert refine(module, "___") == None
#     assert refine(module, "Foo") == AutodocRefineResult(
#         "simple_pkg", "Foo", False, False
#     )
#     assert refine(module, "Api") == AutodocRefineResult(
#         "simple_pkg.api", "Api", True, False
#     )
#     assert refine(module, "Union") == AutodocRefineResult(
#         "simple_pkg", "Union", False, True
#     )
#     assert refine(reexport, "inter_A") == AutodocRefineResult(
#         "simple_pkg.reexport._sample", "A", True, False
#     )
#     assert refine(reexport, "reexport_inter_A") == AutodocRefineResult(
#         "simple_pkg.reexport._sample", "A", True, False
#     )


class TestModuleManager:
    # def test_refine_autodoc(self, simple_manager: ModuleManager):
    #     assert simple_manager.whitelist == {
    #         "simple_pkg.Foo.__call__",
    #         "simple_pkg.reexport.Path",
    #         "simple_pkg.reexport._sample.fa",
    #         "simple_pkg.reexport._sample.A",
    #         "simple_pkg.reexport._sample._fc",
    #         "simple_pkg.reexport._sample.A._fc",
    #         "simple_pkg.reexport._sample.A._fe",
    #         "simple_pkg.reexport._sample._fe",
    #     }
    #     assert simple_manager.blacklist == {
    #         "simple_pkg.Foo.privatefunc",
    #         "simple_pkg.reexport._sample.A.fa",
    #     }
    #     has_reexport_check = ["simple_pkg.reexport"]
    #     assert simple_manager.modules["simple_pkg.reexport"].exist_external == {
    #         "fa": Reference("simple_pkg.reexport._sample", "fa"),
    #         "_fc": Reference("simple_pkg.reexport._sample", "_fc"),
    #         "A": Reference("simple_pkg.reexport._sample", "A"),
    #         "inter_A": Reference("simple_pkg.reexport._sample", "A"),
    #         "reexport_inter_A": Reference("simple_pkg.reexport._sample", "A"),
    #         "Path": LibraryAttr(
    #             "simple_pkg.reexport", "Path", "stdlib pathlib.Path docstring..."
    #         ),
    #     }
    #     # generic check empty reference / libraryattr
    #     for name in filter(
    #         lambda x: x not in has_reexport_check, simple_manager.modules
    #     ):
    #         module = simple_manager.modules[name]
    #         assert module.exist_external == {}

    def test_single_file_module(self):
        manager = ModuleManager("tests.managerdata.single")
        assert manager.name == "tests.managerdata.single"
        assert len(manager.modules) == 1
        single = manager.modules["tests.managerdata.single"]
        assert single.members.keys() == {"foo", "func"}

        with uncache_import("tests/managerdata", "single") as m:
            manager = ModuleManager(m)
            assert manager.name == "single"
            assert len(manager.modules) == 1
            single = manager.modules["single"]
            assert single.members.keys() == {"foo", "func"}

    def test_get_definition_dotted(self):
        manager = ModuleManager("tests.managerdata.get_canonical_member")
        moda = manager.modules["tests.managerdata.get_canonical_member.a"]
        modb = manager.modules["tests.managerdata.get_canonical_member.b"]
        moda_A_a = moda.members["A"].members["a"]
        moda_b = moda.members["b"]
        moda_B_b = moda.members["B"].members["b"]
        modb_a = modb.members["a"]
        modb_C = modb.members["C"]
        modb_C_c = modb_C.members["c"]
        assert (
            manager.get_definition("tests.managerdata.get_canonical_member.a", "C")
            is modb_C
        )
        assert (
            manager.get_definition("tests.managerdata.get_canonical_member.a", "b")
            is moda_b
        )
        assert (
            manager.get_definition_dotted(
                "tests.managerdata.get_canonical_member.a.A.a"
            )
            is moda_A_a
        )
        assert (
            manager.get_definition_dotted(
                "tests.managerdata.get_canonical_member.a.B.b"
            )
            is moda_B_b
        )
        assert (
            manager.get_definition_dotted("tests.managerdata.get_canonical_member.a.C")
            is modb_C
        )
        assert (
            manager.get_definition_dotted(
                "tests.managerdata.get_canonical_member.a.C.c"
            )
            is modb_C_c
        )
        assert (
            manager.get_definition_dotted(
                "tests.managerdata.get_canonical_member.a.B.c"
            )
            is modb_C_c
        )
        Foo_a = manager.modules["tests.managerdata.get_canonical_member.Foo"].members[
            "a"
        ]
        assert (
            manager.get_definition_dotted(
                "tests.managerdata.get_canonical_member.Foo.a"
            )
            is Foo_a
        )


class TestModule:
    def test_get_canonical_member(self):
        from .managerdata import get_canonical_member

        manager = ModuleManager(get_canonical_member)
        module = manager.modules["tests.managerdata.get_canonical_member.a"]
        assert (
            module.get_canonical_member("a").fullname
            == "tests.managerdata.get_canonical_member.b:a"
        )
        assert (
            module.get_canonical_member("b").fullname
            == "tests.managerdata.get_canonical_member.a:b"
        )
        assert (
            module.get_canonical_member("A.a").fullname
            == "tests.managerdata.get_canonical_member.a:A.a"
        )
        assert (
            module.get_canonical_member("B.a").fullname
            == "tests.managerdata.get_canonical_member.a:A.a"
        )
        assert (
            module.get_canonical_member("B.b").fullname
            == "tests.managerdata.get_canonical_member.a:B.b"
        )
        assert (
            module.get_canonical_member("B.c").fullname
            == "tests.managerdata.get_canonical_member.b:C.c"
        )


class TestClass:
    def test_instvar_combination(self):
        from .managerdata import class_instvar_combination

        manager = ModuleManager(class_instvar_combination)
        name, module = manager.modules.popitem()
        assert module.members["A"].members["a"].astobj.annotation.id == "str"
        assert module.members["A"].members["a"].astobj.docstring == "a docstring"
        assert module.members["A"].members["b"].astobj.docstring == "b docstring"

    def test_mro(self):
        from .managerdata import class_bases

        manager = ModuleManager(class_bases)
        module = manager.modules["tests.managerdata.class_bases"]
        module_base = manager.modules["tests.managerdata.class_bases.base"]
        assert module.members["Mixin"].mro == ()
        assert module.members["A"].mro == (
            module.members["Mixin"],
            module_base.members["Base"],
        )

    def test_prepare(self):
        from .managerdata import class_prepare

        manager = ModuleManager(class_prepare)
        module = manager.modules["tests.managerdata.class_prepare.instvar"]
        # NamedTuple fields is all instance var
        assert module.members["A"].members["a"].is_instvar is True
        assert module.members["A"].members["f"].__class__ is Function
        # normal class tests
        assert module.members["B"].members["a"].is_instvar is True
        assert module.members["B"].members["b"].is_instvar is False
        assert module.members["B"].members["c"].is_instvar is False
        assert module.members["B"].members["d"].is_instvar is False
        assert module.members["B"].members["e"].is_instvar is True
        assert module.members["B"].members["__call__"].__class__ is Function
        assert module.members["B"].members["__getitem__"].is_instvar is False
        # the instance var order is uncompromised but we check here
        assert list(module.members["B"].members.keys()) == [
            "a",
            "d",
            "e",
            "b",
            "c",
            "__init__",
            "_call_impl",
            "__call__",
            "__getitem__",
        ]


class TestClassSignature:
    def test_generated_and_inherited_init(self):
        from .managerdata import class_signature

        manager = ModuleManager(class_signature)
        module = next(iter(manager.modules.values()))
        error = module.members["MyError"]
        assert error.signature is not None
        assert stringify_signature(error.signature) == "(status=0, message=None)"

        data = module.members["Data"]
        assert data.signature is not None
        assert list(data.signature.parameters) == ["a", "b", "c"]
        assert data.signature.parameters["c"].default == "field(default_factory=list)"

        point = module.members["Point"]
        assert point.signature is not None
        assert list(point.signature.parameters) == ["x", "y"]
        assert point.signature.parameters["y"].default == "0"


class TestPEP695:
    def test_type_alias_and_type_params(self):
        if sys.version_info < (3, 12):
            return
        from .managerdata import pep695

        manager = ModuleManager(pep695)
        module = next(iter(manager.modules.values()))
        intlist = module.members["IntList"]
        assert intlist.is_typealias
        assert str(intlist.annotation) == "list[int]"
        pair = module.members["Pair"]
        assert pair.is_typealias
        assert len(pair.type_params) == 1
        assert str(pair.annotation) == "tuple[T, T]"
        assert len(module.members["identity"].type_params) == 1
        box = module.members["Box"]
        assert len(box.type_params) == 1
        # class title renders type params once, signature must not carry them
        assert box.signature is not None
        assert not getattr(box.signature, "type_params", ())

        from nb_autodoc.builders.markdown import get_class_title, get_function_title

        assert get_class_title(box) == "_class_ `Box[T: int](value)`"
        assert get_function_title(module.members["identity"]) == (
            "_def_ `identity[T](x)`"
        )


class TestVariable:
    def test_pep604_alias(self):
        if sys.version_info < (3, 10):
            return
        from .managerdata import multiline_union, union_alias

        manager = ModuleManager(union_alias)
        module = next(iter(manager.modules.values()))
        alias = module.members["h"]
        assert alias.is_typealias
        assert str(alias.annotation) == "int | str"

        # inline comments must not truncate a multi-line PEP 604 alias
        manager = ModuleManager(multiline_union)
        module = next(iter(manager.modules.values()))
        alias = module.members["FileTypes"]
        assert alias.is_typealias
        assert str(alias.annotation) == "int | str | bytes"

    def test_is_typealias(self):
        from .managerdata import variable_is_typealias

        manager = ModuleManager(variable_is_typealias)
        name, module = manager.modules.popitem()
        assert module.members["a"].is_typealias
        assert module.members["b"].is_typealias
        assert module.members["c"].is_typealias
        assert module.members["f"].is_typealias
        assert module.members["g"].is_typealias
        assert not module.members["d"].is_typealias
        assert not module.members["e"].is_typealias

    def test_multiline_typealias_annotation(self):
        from .managerdata import variable_is_typealias

        manager = ModuleManager(variable_is_typealias)
        _, module = manager.modules.popitem()
        annotation = module.members["f"].annotation
        assert annotation is not None
        assert (
            str(annotation)
            == "set[int] | set[str] | dict[int, f] | dict[str, f] | None"
        )
        # inline comments in multi-line type alias must not truncate the expression
        annotation = module.members["g"].annotation
        assert annotation is not None
        assert str(annotation) == "set[int] | set[str] | dict[int, g]"
