import sys
import typing as t

from nb_autodoc.typing import isgenericalias


def test_isgenericalias() -> None:
    assert isgenericalias(t.List[int])
    assert not isgenericalias(int)
    assert not isgenericalias(1)


def test_isgenericalias_pep604() -> None:
    if sys.version_info < (3, 10):
        return
    # PEP 604 implicit union type alias
    assert isgenericalias(int | str)
