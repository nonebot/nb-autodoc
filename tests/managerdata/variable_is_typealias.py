import typing as t
import typing_extensions as te

a = t.Dict[str, str]

b: te.TypeAlias = "dict[str, str]"

# TODO: add this after ast unparse expr implemented
c: "te.TypeAlias" = "dict[str, str]"

f: te.TypeAlias = t.Union[
    t.Set[int],
    t.Set[str],
    t.Dict[int, "f"],
    t.Dict[str, "f"],
    None,
]


g: te.TypeAlias = t.Union[  # inline comment
    t.Set[int],  # another inline comment
    t.Set[str],
    t.Dict[int, "g"],
]

d: int = 1

e = 1
