"""A python library for degree calculations and conversions."""
from cmath import phase as _phase
from collections.abc import Iterable, Callable
from math import (radians as _radians,
                  degrees as _degrees,
                  cos as _cos,
                  sin as _sin,
                  gcd as _gcd,
                  isclose as _isclose)
from typing import Any, overload, Never, TypeVar

__all__: list[str] = [
    "Degree",
    "degree2radian",
    "radian2degree",
    "normalize",
    "DEGREE",
    "MINUTE",
    "SECOND",
    "arg",  # 0.5.1+
    "NormalizedDegree"  # 0.5.2+
]

DEGREE = '\u00b0'
MINUTE = '\u2032'
SECOND = '\u2033'

class Degree:
    """Degree main class."""
    __slots__ = ('_ttu', '_s', '_d', '_m', '_si')
    __match_args__ = ('dms',)

    @overload
    def __init__(self, degree: int = 0, minute: int = 0, second: int = 0, micro: int | float = 0) -> None: ...
    @overload
    def __init__(self, degree: float) -> None: ...
    @overload
    def __init__(self, degree: 'Degree') -> None: ...
    def __init__(self, degree: int | float | 'Degree' = 0,
                 minute: int = 0,
                 second: int = 0,
                 micro: int | float = 0) -> None:
        """Create a degree object.
        Argument \"micro\" is optional and used for more accurate calculation (0.01 second)"""
        _mic: int = micro if isinstance(micro, int) else int(micro * 100)
        if not (degree or minute or second):
            # for +-*/%, // and so on
            object.__setattr__(self, '_ttu', _mic)
            return
        if isinstance(degree, float):
            # Degree(xxx.xxx)
            if second:
                raise TypeError("if the type of degree is float, second and minute must be 0")
            object.__setattr__(self, '_ttu', int(degree * 360000))
            return
        if isinstance(degree, Degree):
            # Degree(Degree(xxx))
            if second:
                raise ValueError("if the type of degree is Degree, minute and second must be 0")
            object.__setattr__(self, '_ttu', degree.total_units)
            return
# if isinstance(degree, int):
        # Degree(xxx), to make calculations faster, this "if" stmt is deprecated
        if (degree != 0 and (minute < 0 or second < 0)):
            raise ValueError("if degree is not 0, minute and second must be positive integer")
        object.__setattr__(self, '_ttu', (abs(degree) * 3600 + abs(minute) * 60 + abs(second)
                                          * 100 + micro))
        if degree < 0 or minute < 0 or second < 0:
            object.__setattr__(self, '_ttu', -getattr(self, '_ttu'))
        if minute != 0 and second < 0:
            raise ValueError("if degree is 0, but minute is not, second must be positive integer")
# endif

    def __abs__(self) -> 'Degree':
        """Return the absolute value of the degree object"""
        return self.__class__(second=self.total_units)

    def __str__(self) -> str:
        r: str = "" if self.total_units > 0 else "-"
        if not self.total_units:
            return f"0{DEGREE}"
        if self.deg and self.cs:
            return r + f"{self.deg}{DEGREE}{self.min}{MINUTE}{self.sec}{SECOND}{self.cs}"
        if self.deg:
            r += f"{self.deg}{DEGREE}"
        if self.min:
            r += f"{self.min}{MINUTE}"
        if self.sec:
            r += f'{self.sec}{SECOND}'
        if self.cs:
            r += f'{self.cs}'
        return r

    __str__.__doc__ = \
        f"""Return the string form of the degree object
    Examples:
        Degree(1) -> 1{DEGREE}
        Degree(1, 3, 5) -> 1{DEGREE}3{MINUTE}5{SECOND}
        Degree(1, 0, 5) -> 1{DEGREE}0{MINUTE}5{SECOND}
        Degree(1, 3) -> 1{DEGREE}3{MINUTE}
        Degree(-1, 2, 3, 4) -> -1{DEGREE}2{MINUTE}3{SECOND}4
        ..."""

    def __repr__(self) -> str:
        """return the repr form of the degree object"""
        return "degrees.Degree" + str(self.dmsu)

    def __pos__(self) -> 'Degree':
        """Return self unchanged"""
        return self

    def __neg__(self) -> 'Degree':
        """Return self negated"""
        return self.__class__(second=-self.total_units)

    def __ceil__(self) -> int:
        """Return the least Integral >= x"""
        if self < Degree(0):
            return int(self)
        if self == Degree(0):
            return 0
        if not (self.min or self.sec):
            return self.deg
        return self.deg + 1

    def __floor__(self) -> int:
        """Return the greatest Integral <= x"""
        if self > Degree(0):
            return int(self)
        if self == Degree(0):
            return 0
        if not (self.min or self.sec):
            return -self.deg
        return -self.deg - 1

    @overload
    def __round__(self, ndigits: int, /) -> 'Degree': ...
    @overload
    def __round__(self, ndigits: None = None, /) -> int: ...
    def __round__(self, ndigits: int | None = None, /) -> 'Degree | int':
        """Return the nearest integer to its input if ndigits is omitted or None.
        Return self rounded to nearest degree if ndigits is 1.
        Return self rounded to nearest minute if ndigits is 2.
        Return self not changed if ndigits is 3.
        Otherwise, raise ValueError."""
        tts = self.total_units

        match ndigits:
            case None:
                return (abs(tts) + 1800) // 3600 * self.sign
            case 1:
                return self.__class__(round(self))
            case 2:
                return self.__class__(second=(abs(tts) + 30) // 60 * 60 * self.sign)
            case 3:
                return self
            case _:
                raise ValueError('invalid value')

    def __int__(self) -> int:
        """Return the integer form of the degree object"""
        return self.deg * self.sign

    def __float__(self) -> float:
        """Return the float form of the degree object"""
        number = self.total_units / 3600
        return number

    def __bool__(self) -> bool:
        """Return True if the degree object is not equal to zero, else false"""
        return self != Degree(0)

    def __eq__(self, other: Any) -> bool:
        """Return self is equal to other"""
        if isinstance(other, int):
            return self.total_units == other * 3600
        if isinstance(other, Degree):
            return self.total_units == other.total_units
        if isinstance(other, float):
            return _isclose(self, other)
        return float(self) == other

    def __gt__(self, other: int | float | 'Degree') -> bool:
        """Return self is strictly greater than other"""
        if isinstance(other, Degree):
            return self.total_units > other.total_units
        if isinstance(other, int):
            return self.total_units > other * 3600
        if isinstance(other, float):  # type: ignore
            return float(self) > other
        raise TypeError("invalid type")

    def __lt__(self, other: int | float | 'Degree') -> bool:
        """Return self is strictly less than other"""
        return not self >= other

    def __ge__(self, other: int | float | 'Degree') -> bool:
        """Return self is greater than or equal to other"""
        return self > other or self == other

    def __le__(self, other: int | float | 'Degree') -> bool:
        """Return self is less than or equal to other"""
        return not self > other

    def __ne__(self, other: Any) -> bool:
        """Return self is not equal to other"""
        return not self == other

    def __add__(self, other: int | float | 'Degree') -> 'Degree':
        """Return the sum of self and other"""
        oth: Degree = Degree(other)
        ttsec: int = self.total_units + oth.total_units
        return self.__class__(second=ttsec)

    def __radd__(self, other: int | float | 'Degree') -> 'Degree':
        """Return the sum of other and self"""
        return self + other

    def __sub__(self, other: int | float | 'Degree') -> 'Degree':
        """Return the difference of self and other"""
        return self + -other

    def __rsub__(self, other: int | float | 'Degree') -> 'Degree':
        """Return the difference of other and self"""
        return -(self.__sub__(other))

    def __mul__(self, other: int | float) -> 'Degree':
        """Return the product of self and other"""
        if isinstance(other, (int, float)):  # type: ignore
            tts = int(self.total_units * other)
            return self.__class__(second=tts)
        raise TypeError("invalid type")

    def __rmul__(self, other: int | float) -> 'Degree':
        """Return the product of other and self"""
        return self * other

    @overload
    def __truediv__(self, other: 'Degree') -> float: ...
    @overload
    def __truediv__(self, other: int | float) -> 'Degree': ...
    def __truediv__(self, other: int | float | 'Degree') -> 'Degree | float':
        """Return the quotient of self and other"""
        if other == 0:
            raise ZeroDivisionError("division by zero")
        if isinstance(other, (int, float)):
            tts = int(self.total_units // other)
            return self.__class__(second=tts)  # type: ignore
        sts = self.total_units
        ots = other.total_units
        return sts / ots

    @overload
    def __floordiv__(self, other: 'Degree') -> int: ...
    @overload
    def __floordiv__(self, other: int | float) -> 'Degree': ...
    def __floordiv__(self, other: int | float | 'Degree') -> 'Degree | int':
        """Return the floored quotient of self and other"""
        if other == 0:
            raise ZeroDivisionError("division by zero")
        if isinstance(other, (int, float)):
            res = int(self.deg * self.sign // other)
            return self.__class__(res)
        sts = self.total_units
        ots = other.total_units
        return sts // ots

    def __mod__(self, other: 'Degree') -> 'Degree':
        """Return the remainder of 'self / other'"""
        if other == Degree(0):
            raise ZeroDivisionError("modulo by zero")
        sts = self.total_units
        ots = other.total_units
        # noinspection PyTypeChecker
        return self.__class__(second=sts % ots)  # type: ignore

    def __hash__(self) -> int:
        """Return the hash value of the degree object"""
        return hash((int if self.is_integer() else float)(self))

    def __setattr__(self, key: str, value: Any) -> Never:
        """You should never use this method!!!"""
        raise AttributeError("read-only attribute")

    __trunc__ = __int__

    @classmethod
    def _construct(cls, tts: int) -> object:
        obj = cls.__new__(cls)
        object.__setattr__(obj, '_ttu', tts)
        return obj

    def __reduce__(self) -> tuple[Callable[[int], object], tuple[int]]:
        return (
            self._construct,
            (self.total_units,)
        )

    @property
    def deg(self) -> int:
        """Return the total number of degrees"""
        if not hasattr(self, '_d'):
            object.__setattr__(self, '_d', abs(self.total_units) // 360000)
        return getattr(self, '_d')

    @property
    def min(self) -> int:
        """Return the total number of minutes"""
        if not hasattr(self, '_m'):
            object.__setattr__(self, '_m', abs(self.total_units) % 360000 // 6000)
        return getattr(self, '_m')

    @property
    def sec(self) -> int:
        """Return the total number of seconds"""
        if not hasattr(self, '_s'):
            object.__setattr__(self, '_s', abs(self.total_units) % 6000 // 100)
        return getattr(self, '_s')

    @property
    def cs(self) -> int:
        """Return the total number of microseconds"""
        if not hasattr(self, '_u'):
            object.__setattr__(self, '_u', abs(self.total_units) % 100)
        return getattr(self, '_u')

    @property
    def sign(self) -> int:
        """Return the sign of the degree"""
        if not hasattr(self, '_si'):
            _ = self.total_units
            if _ > 0:
                a = 1
            elif _ < 0:
                a = -1
            else:
                a = 0
            object.__setattr__(self, '_si', a)
        return getattr(self, '_si')

    @property
    def total_units(self) -> int:
        """Return the total number of seconds"""
        assert isinstance(_ := getattr(self, '_ttu'), int)
        return _

    @classmethod
    def from_str(cls, string: str) -> 'Degree':
        """Create a degree from a string"""
        return _t_from_str(string, (DEGREE, "'", '"'), '')

    @classmethod
    def from_unicode(cls, string: str) -> 'Degree':
        """Create a degree from a Unicode string"""
        return _t_from_str(string, (DEGREE, MINUTE, SECOND), 'Unicode ')

    @classmethod
    def from_iter(cls, iterable: Iterable[int]) -> 'Degree':
        """Return a degree object from an iterable
        Accept forms:
        1) (deg, min, sec)
        2) (deg, min, sec, sign)
        Note(for iterable with 4 items):
        if sign is greater than 0, return a positive degree object
        if sign is 0, return Degree(0). if sign is 0, the iterable must be (0, 0, 0, 0)
        if sign is less than 0, return a negative degree object"""
        # noinspection PyTypeChecker
        iter_ = tuple(iterable)  # type: ignore
        if len(iter_) == 3:
            return Degree(*iter_)
        elif len(iter_) == 4:
            if (iter_[0] != 0 or iter_[1] != 0 or iter_[2] != 0) and iter_[3] == 0:
                raise ValueError("Incorrect iter format.You can see the doc:\n" + str(Degree.from_iter.__doc__))
            _ = 1 if (iter_[3] > 0) else -1
            return Degree(*iter_[:3]) * _
        raise ValueError("Incorrect iter format")

    @property
    def dms(self) -> tuple[int, int, int]:
        """Return tuple(self.deg, self.min, self.sec) with sign(+-)"""
        d, m, s = self.deg, self.min, self.sec
        if self.sign == -1:
            if d > 0:
                d = -d
            elif m > 0:
                m = -m
            elif s > 0:
                s = -s
        return d, m, s

    @property
    def dmsu(self) -> tuple[int, int, int, int]:
        _dms = self.dms
        if _dms == (0, 0, 0):
            __u = self.cs
            return (0, 0, 0, __u if self.sign > 0 else -__u)
        return _dms + (self.cs,)

    def to_complex(self, r: int | float) -> complex:
        if r < 0:
            raise ValueError("radius must be non-negative")
        theta = degree2radian(self)
        return complex(
            r * _cos(theta),
            r * _sin(theta)
        )

    def as_integer_ratio(self) -> tuple[int, int]:
        """Return the degree object as a ratio of two integers"""
        tts = self.total_units
        if tts == 0:
            return 0, 1
        gcd = _gcd(tts, 3600)
        return tts // gcd, 3600 // gcd
    
    def is_integer(self) -> bool:
        """Return True if the degree object is an integer, else False"""
        return self.min == 0 and self.sec == 0

class NormalizedDegree(Degree):
    """A degree class that is always normalized to [0, 360)."""

    @overload
    def __init__(self, degree: int = 0, minute: int = 0, second: int = 0) -> None: ...
    @overload
    def __init__(self, degree: float) -> None: ...
    @overload
    def __init__(self, degree: 'Degree') -> None: ...
    def __init__(self, degree: int | float | 'Degree' = 0,
                 minute: int = 0,
                 second: int = 0,
                 micro: int | float = 0) -> None:
        super().__init__(
            normalize(
                Degree(degree, minute, second, micro) # pyright: ignore[reportArgumentType]
            )
        )

    @classmethod
    def from_str(cls, string: str) -> 'NormalizedDegree':
        return cls(
            Degree.from_str(string)
        )

    @classmethod
    def from_unicode(cls, string: str) -> 'NormalizedDegree':
        return cls(
            Degree.from_unicode(string)
        )

    @classmethod
    def from_iter(cls, iterable: Iterable[int]) -> 'NormalizedDegree':
        return cls(
            Degree.from_iter(iterable)
        )

def _t_from_str(string: str, signs: tuple[str, str, str], isuni: str) -> 'Degree':
    if string.isdecimal():
        return Degree(int(string))
    charset = ''
    if string[-1] not in signs:
        raise ValueError(f"Incorrect {isuni}string format")
    set_ = ()
    for i in string:
        if i.isdigit():
            charset += i
        else:
            set_ += ((int(charset), signs.index(i)),)
            charset = ''
    if len(set_) > 3:
        raise ValueError(f"Incorrect {isuni}string format")
    # noinspection PyTypeChecker
    if len(set_) >= 2 and set_[0][1] == 0 and set_[1][1] == 2:  # type: ignore
        raise ValueError(f'Incorrect {isuni}string format: do not support strings like "a{DEGREE}b{SECOND}", '
                         f'please use "a{DEGREE}0{MINUTE}b{SECOND}".')
    deg = min_ = sec = 0
    judge = -1
    for i in set_:
        # noinspection PyUnresolvedReferences
        if i[1] <= judge:  # type: ignore
            raise ValueError(f"Incorrect {isuni}string format")  # type: ignore
        # noinspection PyUnresolvedReferences
        judge = i[1]
        # noinspection PyUnresolvedReferences
        if judge == 0:  # type: ignore
            # noinspection PyUnresolvedReferences
            deg = i[0]  # type: ignore
        elif judge == 1:  # type: ignore
            # noinspection PyUnresolvedReferences
            min_ = i[0]  # type: ignore
        else:
            # noinspection PyUnresolvedReferences
            sec = i[0]  # type: ignore
    return Degree(deg, min_, sec)

_T = TypeVar('_T')

def _assert(x: _T, klass: Any, err: type[Exception] = TypeError, msg: str = 'invalid type') -> _T:  # type: ignore
    """Inner API. Do NOT use it."""
    if not isinstance(x, klass):
        # noinspection PyCallingNonCallable
        raise err(msg)
    return x

def normalize(x: Degree, /, origin: int | float | Degree = 0) -> Degree:
    """Normalize angle x to range [origin, origin + 360)."""
    tts = x.total_units
    norms = tts % 1_296_000_000000
    return Degree(second=norms) + origin

degree2radian: Callable[[Degree], int | float] = lambda x: _radians(x.total_units / 3600)
radian2degree: Callable[[int | float], Degree] = lambda x: Degree(_degrees(x))
arg: Callable[[int | float | complex], Degree] = lambda x: radian2degree(_phase(x))

degree2radian.__doc__ = 'Convert angle x from a degree object to radians.'
radian2degree.__doc__ = 'Convert angle x from radians to a degree object.'
arg.__doc__ = 'Return argument(a Degree object), also known as the phase angle, of a complex number.'

to_rad: Callable[[Degree], int | float] = degree2radian
from_rad: Callable[[int | float], Degree] = radian2degree

del Any, overload, Iterable, Never, TypeVar, _T
