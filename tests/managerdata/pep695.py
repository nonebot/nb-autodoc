type IntList = list[int]

type Pair[T] = tuple[T, T]


def identity[T](x: T) -> T:
    return x


class Box[T: int]:
    value: T

    def __init__(self, value: T) -> None:
        self.value = value
