# Cython — C/C++/Python 桥接 API 完整指南

> **版本覆盖**: Cython 3.0+（含 3.3 alpha 特性）
> **官方文档**: https://cython.readthedocs.io/en/latest/
> **GitHub 仓库**: https://github.com/cython/cython
> **适用场景**: QGIS 插件中性能关键代码的 C++ 加速、封装现有 C/C++ 库

---

## 目录

1. [库简介与适用场景](#1-库简介与适用场景)
2. [安装（全平台）](#2-安装全平台)
3. [基本 .pyx 文件结构](#3-基本-pyx-文件结构)
4. [构建系统](#4-构建系统)
5. [类型化变量](#5-类型化变量)
6. [C 函数声明（cdef/cpdef/inline）](#6-c-函数声明)
7. [C++ 集成](#7-c-集成)
8. [STL 容器](#8-stl-容器)
9. [内存管理](#9-内存管理)
10. [异常处理](#10-异常处理)
11. [NumPy 集成与内存视图](#11-numpy-集成与内存视图)
12. [包装 C++ 类](#12-包装-c-类)
13. [QGIS 插件集成](#13-qgis-插件集成)
14. [与 pybind11 对比](#14-与-pybind11-对比)
15. [API 参考表](#15-api-参考表)
16. [跨库对照表](#16-跨库对照表)
17. [参考链接](#17-参考链接)

---

## 1. 库简介与适用场景

**Cython** 是一个编程语言，它是 Python 的超集，允许在 Python 代码中混入 C/C++ 类型声明和直接调用 C/C++ 函数。Cython 源代码（`.pyx`）被编译为 C/C++ 代码，再编译为 Python 扩展模块（`.so` / `.pyd`）。

### 核心特性

| 特性 | 说明 |
|------|------|
| Python 超集 | 合法 Python 代码即为合法 Cython 代码 |
| 静态类型 | 通过 `cdef` 声明 C 类型，获得 C 级性能 |
| C/C++ 集成 | 直接调用 C/C++ 函数、类、模板 |
| STL 支持 | 内置 `libcpp` 模块声明常见 STL 容器 |
| NumPy 集成 | 类型化内存视图（memoryviews）提供零拷贝访问 |
| 异常翻译 | `except +` 自动将 C++ 异常翻译为 Python 异常 |
| 纯 Python 模式 | 支持用标准 Python 语法（类型注解）编写 |

### 编译流程

```
.pyx 文件  ──Cython──>  .c/.cpp 文件  ──C/C++ 编译器──>  .so/.pyd 模块
```

### 适用场景

- **推荐使用**: 性能关键的数值计算循环
- **推荐使用**: 封装现有 C/C++ 库（与 pybind11 类似）
- **推荐使用**: 需要 NumPy 数组的高性能处理
- **推荐使用**: 需要逐步优化 Python 代码（可逐行加类型）
- **不推荐使用**: 简单的 C 函数调用（考虑 ctypes）
- **不推荐使用**: Qt 类绑定（考虑 SIP）

---

## 2. 安装（全平台）

### 2.1 pip 安装

```bash
# 基础安装
pip install cython

# 包含所有可选依赖
pip install "cython[all]"
```

### 2.2 conda 安装

```bash
conda install -c conda-forge cython
```

### 2.3 验证安装

```bash
cython --version
# Cython version 3.0.x
```

### 2.4 构建依赖

Cython 生成的 C/C++ 代码需要 C/C++ 编译器：

| 平台 | 推荐编译器 | 安装 |
|------|-----------|------|
| Windows | MSVC 2017+ | Visual Studio Build Tools |
| Linux | GCC 7+ | `apt install build-essential` |
| macOS | Clang | Xcode Command Line Tools |

---

## 3. 基本 .pyx 文件结构

### 3.1 最简示例 `hello.pyx`

```cython
def say_hello_to(name):
    print(f"Hello {name}!")
```

### 3.2 带类型声明的示例

```cython
# cython: language_level=3
# distutils: language = c++

cdef extern from "<cmath>" namespace "std":
    double sqrt(double x)

cpdef double compute_distance(double x1, double y1, double x2, double y2):
    """计算两点间距离"""
    cdef double dx = x2 - x1
    cdef double dy = y2 - y1
    return sqrt(dx * dx + dy * dy)
```

### 3.3 文件类型

| 后缀 | 用途 |
|------|------|
| `.pyx` | 实现文件（主源文件） |
| `.pxd` | 定义文件（声明 C 变量/函数，类似头文件） |
| `.pxi` | 包含文件（已弃用，推荐用 `.pxd`） |

> 当 `.pyx` 文件编译时，Cython 会先检查是否存在同名的 `.pxd` 文件并优先处理。

### 3.4 编译器指令

在 `.pyx` 文件顶部通过注释指定：

```cython
# cython: language_level=3, boundscheck=False, wraparound=False
# distutils: language = c++
# distutils: sources = Rectangle.cpp
# distutils: include_dirs = /usr/local/include
# distutils: libraries = mylib
# distutils: library_dirs = /usr/local/lib
# distutils: define_macros=MY_MACRO=1
```

---

## 4. 构建系统

### 4.1 使用 `setup.py`（推荐）

**`hello.pyx`**:
```cython
def say_hello_to(name):
    print(f"Hello {name}!")
```

**`setup.py`**:
```python
from setuptools import setup
from Cython.Build import cythonize

setup(
    name='Hello world app',
    ext_modules=cythonize("hello.pyx"),
)
```

构建命令：
```bash
python setup.py build_ext --inplace
```

### 4.2 使用 `pyproject.toml`（现代方式）

**`pyproject.toml`**:
```toml
[build-system]
requires = ["setuptools>=61.0", "wheel", "Cython>=3.0"]
build-backend = "setuptools.build_meta"

[project]
name = "my_cython_module"
version = "0.1.0"
```

**`setup.py`**（仅构建扩展）:
```python
from setuptools import setup, Extension
from Cython.Build import cythonize

extensions = [
    Extension("my_module", ["my_module.pyx"]),
]

setup(
    ext_modules=cythonize(extensions, compiler_directives={
        "language_level": "3",
        "boundscheck": False,
    }),
)
```

### 4.3 构建 C++ 扩展

```python
from setuptools import Extension, setup
from Cython.Build import cythonize

setup(
    ext_modules=cythonize([
        Extension(
            "rect",
            sources=["rect.pyx", "Rectangle.cpp"],  # 包含 C++ 源文件
            language="c++",                          # 使用 C++ 编译器
            extra_compile_args=["-std=c++17"],
        )
    ])
)
```

### 4.4 使用 `cythonize` 命令行

```bash
# 编译单个文件（in-place）
cythonize -i hello.pyx

# 仅生成 .c 文件
cython hello.pyx

# 生成带注释的 HTML（用于性能分析）
cython -a hello.pyx
```

### 4.5 使用 Pyximport（开发时）

```python
import pyximport
pyximport.install()

import hello  # 自动编译
hello.say_hello_to("World")
```

### 4.6 使用 Jupyter Notebook

```python
%load_ext Cython

%%cython
a: cython.int = 0
for i in range(10):
    a += i
print(a)

%%cython --annotate
# 显示代码分析
```

---

## 5. 类型化变量

### 5.1 三种声明方式

```python
# 1. Cython 特有的 cdef 语句
cdef int i
cdef double f

# 2. PEP-484/526 类型注释（Pure Python 模式）
i: cython.int
f: cython.float

# 3. cython.declare() 函数（Pure Python 模式）
i = cython.declare(cython.int)
f = cython.declare(cython.float, 2.5)  # 带初始值
```

### 5.2 支持的数值类型

| Cython 类型 | Pure Python 类型 | C 类型 |
|-------------|-----------------|--------|
| `bint` | `cython.bint` | `int`（布尔） |
| `char` | `cython.char` | `char` |
| `signed char` | `cython.schar` | `signed char` |
| `unsigned char` | `cython.uchar` | `unsigned char` |
| `short` | `cython.short` | `short` |
| `unsigned short` | `cython.ushort` | `unsigned short` |
| `int` | `cython.int` | `int` |
| `unsigned int` | `cython.uint` | `unsigned int` |
| `long` | `cython.long` | `long` |
| `unsigned long` | `cython.ulong` | `unsigned long` |
| `long long` | `cython.longlong` | `long long` |
| `unsigned long long` | `cython.ulonglong` | `unsigned long long` |
| `float` | `cython.float` | `float` |
| `double` | `cython.double` | `double` |
| `long double` | `cython.longdouble` | `long double` |
| `float complex` | `cython.floatcomplex` | `float complex` |
| `double complex` | `cython.doublecomplex` | `double complex` |
| `size_t` | `cython.size_t` | `size_t` |
| `Py_ssize_t` | `cython.Py_ssize_t` | `Py_ssize_t` |

### 5.3 类型限定符

```python
# const
@cython.cfunc
def sum(a: cython.const[cython.int], b: cython.const[cython.int]) -> cython.const[cython.int]:
    return a + b

# volatile
def use_volatile():
    i: cython.volatile[cython.int] = 5

# restrict（优化提示）
@cython.cfunc
def vector_add(
    a: cython.restrict[cython.pointer[cython.const[cython.int]]],
    b: cython.restrict[cython.pointer[cython.const[cython.int]]],
    result: cython.restrict[cython.pointer[cython.int]],
    n: cython.int
) -> cython.void:
    for i in range(n):
        result[i] = a[i] + b[i]
```

**快捷类型对照表**:

| Cython | 完整注释类型 | 快捷类型 |
|--------|-------------|---------|
| `const float` | `cython.const[cython.float]` | `cython.const_float` |
| `const void *` | `cython.pointer[cython.const[cython.void]]` | `cython.p_const_void` |
| `const int *` | `cython.pointer[cython.const[cython.int]]` | `cython.p_const_int` |
| `const long **` | `cython.pointer[cython.pointer[cython.const[cython.long]]]` | `cython.pp_const_long` |

### 5.4 C 数组

```python
# 两种声明方式
cdef int arr1[4], arr2[4]  # C 风格（软弃用）
cdef int[4] arr1, arr2     # Java 风格（推荐）

# 初始化（仅 Java 风格支持）
cdef int[4] g = [1, 2, 3, 4]  # OK
cdef int g[4] = [1, 2, 3, 4]  # 错误
```

### 5.5 类型定义（typedef）

```python
ULong = cython.typedef(cython.ulong)
IntPtr = cython.typedef(cython.p_int)
```

### 5.6 Structs, Unions, Enums

**Struct**:
```python
Grail = cython.struct(
    age=cython.int,
    volume=cython.float)

def main():
    grail: Grail = Grail(5, 3.0)
    print(grail.age, grail.volume)
```

**Packed Struct**（与 NumPy 结构化数组匹配）:
```cython
cdef packed struct StructArray:
    int[4] spam
    signed char[5] eggs
```

**Union**:
```python
Food = cython.union(
    spam=cython.p_char,
    eggs=cython.p_float)
```

**Enum**:
```cython
cdef enum CheeseType:
    cheddar, edam, camembert

cdef enum CheeseState:
    hard = 1
    soft = 2
    runny = 3

# PEP 435 风格的 Python 包装器
cpdef enum CheeseState:
    hard = 1
    soft = 2
    runny = 3
```

### 5.7 扩展类型（Extension Types）

```python
@cython.cclass
class Shrubbery:
    width: cython.int
    height: cython.int

    def __init__(self, w, h):
        self.width = w
        self.height = h

    def describe(self):
        print("This shrubbery is", self.width,
              "by", self.height, "cubits.")
```

---

## 6. C 函数声明

### 6.1 三种函数类型

| 类型 | 声明方式 | 说明 |
|------|---------|------|
| **Python 函数** | `def` | 接受 Python 对象参数，可被外部调用 |
| **C 函数** | `cdef` / `@cfunc` | 接受 C 值或 Python 对象，仅模块内部可调用 |
| **混合函数** | `cpdef` / `@ccall` | 可从任何地方调用，Cython 内部用更快的 C 调用 |

```python
def spam(i: cython.int, s: cython.p_char):
    ...

@cython.cfunc
def eggs(l: cython.ulong, f: cython.float) -> cython.int:
    ...

@cython.ccall
def ham(x: cython.int) -> cython.int:
    ...
```

### 6.2 使用 ctuple

```python
@cython.cfunc
def chips(t: tuple[cython.long, cython.long, cython.double]) -> tuple[cython.int, cython.float]:
    ...
```

### 6.3 默认返回值

- `cdef`/`@cfunc` 函数返回 Python 对象类型时，无显式返回值则返回 `None`
- 非 Python 对象返回类型，返回等价于零的值（如 `0` 对应 `int`，`False` 对应 `bint`，`NULL` 对应指针类型）

### 6.4 可选参数

```python
@cython.cclass
class A:
    @cython.cfunc
    def foo(self):
        print("A")

@cython.cclass
class B(A):
    @cython.cfunc
    def foo(self, x=None):
        print("B", x)

@cython.cclass
class C(B):
    @cython.ccall
    def foo(self, x=True, k:cython.int = 3):
        print("C", x, k)
```

在 `.pxd` 文件中用 `*` 代替默认值：
```cython
cdef class C(B):
    cpdef foo(self, x=*, int k=*)
```

### 6.5 Keyword-only Arguments

```python
def f(a, b, *args, c, d = 42, e, **kwds):
    ...

def g(a, b, *, c, d):
    ...
```

### 6.6 函数指针

```cython
cdef int(*ptr_add)(int, int)

cdef int add(int a, int b):
    return a + b

ptr_add = add
print(ptr_add(1, 3))  # 4
```

### 6.7 异常返回值声明

```python
@cython.cfunc
@cython.exceptval(-1)
def spam() -> cython.int:
    ...

# 带检查的异常返回值
@cython.cfunc
@cython.exceptval(-1, check=True)
def spam() -> cython.int:
    ...

# void 返回类型
@cython.cfunc
@cython.exceptval(check=True)
def spam() -> cython.void:
    ...

# noexcept
@cython.cfunc
@cython.exceptval(check=False)
def spam() -> cython.int:
    ...
```

---

## 7. C++ 集成

### 7.1 基本流程

1. 在 `setup.py` 或源文件中指定 C++ 语言
2. 创建 `.pxd` 文件，使用 `cdef extern from` 块声明 C++ 命名空间和类
3. 在 `.pyx` 扩展模块中 `cimport` 这些声明

### 7.2 示例 C++ API

**`Rectangle.h`**:
```cpp
#ifndef RECTANGLE_H
#define RECTANGLE_H

namespace shapes {
    class Rectangle {
        public:
            int x0, y0, x1, y1;
            Rectangle();
            Rectangle(int x0, int y0, int x1, int y1);
            ~Rectangle();
            int getArea();
            void getSize(int* width, int* height);
            void move(int dx, int dy);
    };
}

#endif
```

**`Rectangle.cpp`**:
```cpp
#include <iostream>
#include "Rectangle.h"

namespace shapes {
    Rectangle::Rectangle () {}
    Rectangle::Rectangle (int x0, int y0, int x1, int y1) {
        this->x0 = x0; this->y0 = y0;
        this->x1 = x1; this->y1 = y1;
    }
    Rectangle::~Rectangle () {}
    int Rectangle::getArea () {
        return (this->x1 - this->x0) * (this->y1 - this->y0);
    }
    void Rectangle::getSize (int *width, int *height) {
        (*width) = x1 - x0;
        (*height) = y1 - y0;
    }
    void Rectangle::move (int dx, int dy) {
        this->x0 += dx; this->y0 += dy;
        this->x1 += dx; this->y1 += dy;
    }
}
```

### 7.3 在 Cython 中声明 C++ 类

**`Rectangle.pxd`**:
```cython
cdef extern from "Rectangle.cpp":
    pass

cdef extern from "Rectangle.h" namespace "shapes":
    cdef cppclass Rectangle:
        Rectangle() except +
        Rectangle(int, int, int, int) except +
        int x0, y0, x1, y1
        int getArea()
        void getSize(int* width, int* height)
        void move(int, int)
```

**关键要点**：
- 构造函数声明为 `except +`，以便 C++ 异常能被安全转换为 Python 异常
- 使用 `cdef extern from "Rectangle.cpp": pass` 来包含 C++ 源代码
- 也可在 `.pyx` 文件中使用 distutils 指令：`# distutils: sources = Rectangle.cpp`

### 7.4 `cdef cppclass` — 声明 C++ 类

```cython
cdef extern from "Rectangle.h" namespace "shapes":
    cdef cppclass Rectangle:
        Rectangle() except +
        Rectangle(int, int, int, int) except +
        int x0, y0, x1, y1
        int getArea()
        void getSize(int* width, int* height)
        void move(int, int)
```

### 7.5 嵌套类声明

```cython
# distutils: language = c++

cdef extern from "<vector>" namespace "std":
    cdef cppclass vector[T]:
        cppclass iterator:
            T operator*()
            iterator operator++()
            bint operator==(iterator)
            bint operator!=(iterator)
        vector()
        void push_back(T&)
        T& operator[](int)
        T& at(int)
        iterator begin()
        iterator end()

cdef vector[int].iterator iter  # vector<int>::iterator
```

### 7.6 模板支持

**模板类**:
```cython
cdef extern from "<vector>" namespace "std":
    cdef cppclass vector[T]:
        vector()
        void push_back(T&)
        T& operator[](int)

cdef vector[int] *v = new vector[int]()
cdef int i
for i in range(10):
    v.push_back(i)
del v
```

> 多个模板参数定义为列表：`[T, U, V]` 或 `[int, bool, char]`。可选模板参数：`[T, U, V=*]`

**模板函数**:
```cython
cdef extern from "<algorithm>" namespace "std":
    T max[T](T a, T b)

print(max[long](3, 4))      # 4
print(max(1.5, 2.5))         # 2.5（模板参数推导）
```

### 7.7 `cython.operator` — C++ 运算符支持

Cython 提供特殊模块 `cython.operator` 来替代不兼容 Python 语法的 C++ 运算符：

| 函数 | 生成的 C++ | 说明 |
|------|-----------|------|
| `dereference(x)` | `*x` | 解引用 |
| `preincrement(x)` | `++x` | 前自增 |
| `predecrement(x)` | `--x` | 前自减 |
| `postincrement(x)` | `x++` | 后自增 |
| `postdecrement(x)` | `x--` | 后自减 |
| `comma(a, b)` | `((a), (b))` | 逗号运算符 |
| `address(x)` | `&x` | 取地址（也可直接用 `&x`） |

```cython
from cython.operator cimport dereference as deref, preincrement as inc

cdef vector[int].iterator it = v.begin()
while it != v.end():
    print(deref(it))
    inc(it)
```

**运算符重载示例**:
```cython
cdef extern from "foo.h":
    cdef cppclass Foo:
        Foo()
        Foo operator+(Foo)
        Foo operator-(Foo)
        int operator*(Foo)
        int operator/(int)
        int operator*(int, Foo)  # 允许 1*Foo()

cdef Foo foo = new Foo()
foo2 = foo + foo
foo2 = foo - foo
x = foo * foo2
x = foo / 1
```

### 7.8 静态成员方法

```cython
cdef extern from "Rectangle.h" namespace "shapes":
    cdef cppclass Rectangle:
        @staticmethod
        void do_something()
```

### 7.9 函数重载

```cython
cdef extern from "Foo.h":
    cdef cppclass Foo:
        Foo(int)
        Foo(bool)
        Foo(int, bool)
        Foo(int, int)
```

### 7.10 作用域枚举

```cython
cdef enum class Cheese:
    cheddar = 1
    camembert = 2

# 指定底层类型
cdef extern from "Foo.h":
    cdef enum class Spam(unsigned int):
        x = 10
        y = 20
```

### 7.11 RTTI 和 `typeid()`

```cython
from cython.operator cimport typeid
from libcpp.typeinfo cimport type_info
cdef const type_info* info = &typeid(MyClass)
```

---

## 8. STL 容器

C++ 标准库容器已在 `/Cython/Includes/libcpp` 的 `.pxd` 文件中声明，包括：**deque, list, map, pair, queue, set, stack, vector**。

### 8.1 vector 示例

```cython
# distutils: language = c++

from libcpp.vector cimport vector

cdef vector[int] vect
cdef int i, x

for i in range(10):
    vect.push_back(i)

for i in range(10):
    print(vect[i])

for x in vect:
    print(x)
```

### 8.2 STL 容器迭代

```cython
# distutils: language = c++

from libcpp.vector cimport vector

def main():
    cdef vector[int] v = [4, 6, 5, 10, 3]

    cdef int value
    for value in v:
        print(value)

    return [x*x for x in v if x % 2 == 0]
```

### 8.3 Python 与 C++ 类型自动转换

```cython
# cython: language_level=3
# distutils: language=c++

from libcpp.complex cimport complex, conj
from libcpp.string cimport string
from libcpp.vector cimport vector

py_bytes_object = b'The knights who say ni'
py_unicode_object = u'Those who hear them seldom live to tell the tale.'

cdef string s = py_bytes_object
print(s)  # b'The knights who say ni'

cdef string cpp_string = <string> py_unicode_object.encode('utf-8')
print(cpp_string)  # b'Those who hear them seldom live to tell the tale.'

cdef vector[int] vect = range(1, 10, 2)
print(vect)  # [1, 3, 5, 7, 9]

cdef vector[string] cpp_strings = b'It is a good shrubbery'.split()
print(cpp_strings[1])   # b'is'

complex_val = 1+2j
cdef complex[double] c_value1 = complex_val
print(c_value1)  # (1+2j)

cdef complex[double] c_value2 = conj(c_value1)
print(c_value2)  # (1-2j)
```

### 8.4 类型转换对照表

| Python 类型 | C++ 类型 | Python 类型 |
|-------------|----------|-------------|
| bytes | std::string | bytes |
| iterable | std::vector | list |
| iterable | std::list | list |
| iterable | std::set | set |
| iterable | std::unordered_set | set |
| mapping | std::map | dict |
| mapping | std::unordered_map | dict |
| iterable (len 2) | std::pair | tuple (len 2) |
| complex | std::complex | complex |

> 所有转换都会创建新容器并复制数据，包括递归转换嵌套容器。

### 8.5 可用的 libcpp 模块

| 模块 | 说明 |
|------|------|
| `libcpp.vector` | `std::vector` |
| `libcpp.list` | `std::list` |
| `libcpp.deque` | `std::deque` |
| `libcpp.map` | `std::map` |
| `libcpp.unordered_map` | `std::unordered_map` |
| `libcpp.set` | `std::set` |
| `libcpp.unordered_set` | `std::unordered_set` |
| `libcpp.pair` | `std::pair` |
| `libcpp.queue` | `std::queue` |
| `libcpp.stack` | `std::stack` |
| `libcpp.string` | `std::string` |
| `libcpp.complex` | `std::complex` |
| `libcpp.memory` | 智能指针 |
| `libcpp.typeinfo` | `std::type_info` |
| `libcpp.exception` | 异常处理 |

---

## 9. 内存管理

### 9.1 堆分配与栈分配

```cython
# distutils: language = c++

from Rectangle cimport Rectangle

def main():
    # 堆分配
    rec_ptr = new Rectangle(1, 2, 3, 4)
    try:
        rec_area = rec_ptr.getArea()
    finally:
        del rec_ptr  # 释放堆对象

    # 栈分配
    cdef Rectangle rec_stack
```

### 9.2 使用默认构造函数进行栈分配

```cython
cdef extern from "Foo.h":
    cdef cppclass Foo:
        Foo()

def func():
    cdef Foo foo
    ...
```

### 9.3 使用指针管理无默认构造函数的类

```cython
# distutils: language = c++

from Rectangle cimport Rectangle

cdef class PyRectangle:
    cdef Rectangle*c_rect  # 持有 C++ 实例指针

    def __cinit__(self):
        self.c_rect = new Rectangle()

    def __init__(self, int x0, int y0, int x1, int y1):
        self.c_rect.x0 = x0
        self.c_rect.y0 = y0
        self.c_rect.x1 = x1
        self.c_rect.y1 = y1

    def __dealloc__(self):
        del self.c_rect
```

### 9.4 简化包装（使用默认构造函数）

```cython
# distutils: language = c++

from libcpp.vector cimport vector

cdef class VectorStack:
    cdef vector[int] v  # 栈分配，自动管理

    def push(self, x):
        self.v.push_back(x)

    def pop(self):
        if self.v.empty():
            raise IndexError()
        x = self.v.back()
        self.v.pop_back()
        return x
```

> Cython 会在 Python 对象创建时自动实例化 C++ 对象，在垃圾回收时自动删除。

### 9.5 `cpp_locals` 指令（实验性）

使 C++ 变量像 Python 对象变量一样工作——仅在首次赋值时初始化，不再需要无参构造函数：

```cython
def function(dont_write):
    cdef SomeCppClass c  # 未初始化
    if dont_write:
        return c.some_cpp_function()  # UnboundLocalError
    else:
        c = SomeCppClass(...)  # 初始化
        return c.some_cpp_function()  # OK
```

> 该指令使用 `std::optional` 实现，需要 C++17 兼容编译器。可通过 `CYTHON_USE_BOOST_OPTIONAL` 定义使用 `boost::optional` 替代。

---

## 10. 异常处理

### 10.1 `except +` — 自动异常转换

```cython
cdef extern from "some_file.h":
    cdef int foo() except +
```

### 10.2 C++ 到 Python 异常映射表

| C++ 异常 | Python 异常 |
|---------|-------------|
| `bad_alloc` | `MemoryError` |
| `bad_cast` | `TypeError` |
| `bad_typeid` | `TypeError` |
| `domain_error` | `ValueError` |
| `invalid_argument` | `ValueError` |
| `ios_base::failure` | `IOError` |
| `out_of_range` | `IndexError` |
| `overflow_error` | `OverflowError` |
| `range_error` | `ArithmeticError` |
| `underflow_error` | `ArithmeticError` |
| (所有其他) | `RuntimeError` |

> `what()` 消息会被保留。

### 10.3 指定特定异常类型

```cython
cdef int bar() except +MemoryError
```

### 10.4 `except +*` — 同时处理 Python 和 C++ 异常

```cython
cdef int raise_py_or_cpp() except +*
```

### 10.5 Cython 3.3+ 自定义异常处理器

```cython
# distutils: language = c++

from libcpp.exception cimport runtime_error, delegate_to_exception_handlers

class MyRuntimeError(Exception):
    pass

class UnknownError(Exception):
    pass

cdef void handle_runtime_error(const runtime_error& e) except*:
    raise MyRuntimeError(e.what().decode("ascii"))

cdef void handle_anything() except*:
    raise UnknownError

cdef void custom_exception_handler() except*:
    delegate_to_exception_handlers(handle_runtime_error, handle_anything)

cdef extern from *:
    void may_raise() except +custom_exception_handler

def call_may_raise():
    may_raise()
```

### 10.6 手动自定义异常处理

```cython
cdef int raise_py_error()
cdef int something_dangerous() except +raise_py_error
```

### 10.7 `except *` / `exceptval(check=True)`

```python
@cython.cfunc
@cython.exceptval(check=True)
def spam() -> cython.void:
    ...
# 等效于 C 代码：
# spam()
# if (PyErr_Occurred()) goto error_handler;
```

### 10.8 重要注意事项

- `cdef` 函数同时是 `extern` 的，隐式声明为 `noexcept`
- 异常值只能为返回 C 整数、枚举、浮点或指针类型的函数声明
- 返回 `void` 或结构体/联合体（按值）的函数只能使用 `except *` 形式
- 异常值规范是函数签名的一部分

---

## 11. NumPy 集成与内存视图

### 11.1 类型化内存视图（Typed Memoryviews）

类型化内存视图是 Cython 处理 NumPy 数组（以及任何支持 buffer protocol 的对象）的推荐方式：

```cython
# cython: boundscheck=False, wraparound=False

import numpy as np

def sum_array(double[:, ::1] arr):
    """对二维数组求和"""
    cdef Py_ssize_t i, j
    cdef double total = 0.0
    cdef Py_ssize_t n = arr.shape[0]
    cdef Py_ssize_t m = arr.shape[1]

    for i in range(n):
        for j in range(m):
            total += arr[i, j]
    return total
```

### 11.2 内存视图语法

```cython
# 一维数组
def f1(double[:] arr):
    ...

# 二维数组（C 连续）
def f2(double[:, ::1] arr):
    ...

# 二维数组（Fortran 连续）
def f3(double[::1, :] arr):
    ...

# 三维数组
def f4(double[:, :, :] arr):
    ...

# 完全连续
def f5(double[::1, ::1] arr):
    ...
```

### 11.3 内存视图步幅说明

| 语法 | 说明 |
|------|------|
| `[:]` | 任意步幅 |
| `[::1]` | 连续（C 顺序最后一维） |
| `[::1, :]` | 第一维连续（Fortran 顺序） |
| `[:, ::1]` | 最后一维连续（C 顺序） |

### 11.4 使用 NumPy 数组

```cython
# cython: boundscheck=False, wraparound=False

import numpy as np
cimport numpy as np

def process_numpy(np.ndarray[double, ndim=2] arr):
    """传统方式（仍支持，但推荐用内存视图）"""
    cdef int i, j
    cdef double total = 0.0
    for i in range(arr.shape[0]):
        for j in range(arr.shape[1]):
            total += arr[i, j]
    return total

def process_memoryview(double[:, ::1] arr):
    """推荐方式：内存视图"""
    cdef Py_ssize_t i, j
    cdef double total = 0.0
    for i in range(arr.shape[0]):
        for j in range(arr.shape[1]):
            total += arr[i, j]
    return total

# Python 调用
arr = np.random.rand(100, 100)
process_numpy(arr)
process_memoryview(arr)
```

### 11.5 创建数组并返回

```cython
import numpy as np

def create_doubled(double[:, ::1] input):
    cdef Py_ssize_t n = input.shape[0]
    cdef Py_ssize_t m = input.shape[1]

    # 创建输出数组
    result = np.zeros((n, m), dtype=np.float64)
    cdef double[:, ::1] result_view = result

    cdef Py_ssize_t i, j
    for i in range(n):
        for j in range(m):
            result_view[i, j] = input[i, j] * 2.0

    return result
```

### 11.6 Packed Struct 与 NumPy 结构化数组

```cython
cdef packed struct StructArray:
    int[4] spam
    signed char[5] eggs

def process_structured(arr):
    """处理 NumPy 结构化数组"""
    cdef StructArray[:] view = arr
    # ...
```

---

## 12. 包装 C++ 类

### 12.1 基本 wrapper 类

**`rect.pyx`**:
```cython
# distutils: language = c++

from Rectangle cimport Rectangle

cdef class PyRectangle:
    cdef Rectangle c_rect  # 持有 C++ 实例

    def __init__(self, int x0, int y0, int x1, int y1):
        self.c_rect = Rectangle(x0, y0, x1, y1)

    def get_area(self):
        return self.c_rect.getArea()

    def get_size(self):
        cdef int width, height
        self.c_rect.getSize(&width, &height)
        return width, height

    def move(self, dx, dy):
        self.c_rect.move(dx, dy)
```

### 12.2 带属性访问的 wrapper 类

```cython
# distutils: language = c++

from Rectangle cimport Rectangle

cdef class PyRectangle:
    cdef Rectangle c_rect

    def __init__(self, int x0, int y0, int x1, int y1):
        self.c_rect = Rectangle(x0, y0, x1, y1)

    def get_area(self):
        return self.c_rect.getArea()

    def get_size(self):
        cdef int width, height
        self.c_rect.getSize(&width, &height)
        return width, height

    def move(self, dx, dy):
        self.c_rect.move(dx, dy)

    # 属性访问
    @property
    def x0(self):
        return self.c_rect.x0
    @x0.setter
    def x0(self, x0):
        self.c_rect.x0 = x0

    @property
    def x1(self):
        return self.c_rect.x1
    @x1.setter
    def x1(self, x1):
        self.c_rect.x1 = x1

    @property
    def y0(self):
        return self.c_rect.y0
    @y0.setter
    def y0(self, y0):
        self.c_rect.y0 = y0

    @property
    def y1(self):
        return self.c_rect.y1
    @y1.setter
    def y1(self, y1):
        self.c_rect.y1 = y1
```

### 12.3 使用指针的 wrapper（无默认构造函数）

```cython
# distutils: language = c++

from Rectangle cimport Rectangle

cdef class PyRectangle:
    cdef Rectangle*c_rect  # 持有指针

    def __cinit__(self):
        self.c_rect = new Rectangle()

    def __init__(self, int x0, int y0, int x1, int y1):
        self.c_rect.x0 = x0
        self.c_rect.y0 = y0
        self.c_rect.x1 = x1
        self.c_rect.y1 = y1

    def __dealloc__(self):
        del self.c_rect

    def get_area(self):
        return self.c_rect.getArea()
```

---

## 13. QGIS 插件集成

### 13.1 项目结构

```
my_qgis_plugin/
├── metadata.txt
├── __init__.py
├── plugin.py                # Python 插件主代码
├── cython/
│   ├── algorithm.pyx        # Cython 源码（不打包到 release）
│   ├── algorithm_pxd.pxd    # 声明文件
│   ├── Rectangle.h          # C++ 头文件（不打包）
│   ├── Rectangle.cpp        # C++ 源码（不打包）
│   └── setup.py             # 构建脚本
└── build/
    └── algorithm.*.pyd/.so  # 编译产物（打包到 release）
```

### 13.2 构建脚本 `setup.py`

```python
from setuptools import setup, Extension
from Cython.Build import cythonize
import numpy as np

extensions = [
    Extension(
        "algorithm",
        sources=[
            "cython/algorithm.pyx",
            "cython/Rectangle.cpp",
        ],
        language="c++",
        include_dirs=[
            np.get_include(),  # NumPy 头文件
            "cython/",         # 自定义头文件
        ],
        extra_compile_args=["-std=c++17"],
        compiler_directives={
            "language_level": "3",
            "boundscheck": False,
            "wraparound": False,
        },
    )
]

setup(
    name="algorithm",
    ext_modules=cythonize(extensions),
)
```

### 13.3 构建命令

```bash
# 开发模式（in-place）
cd cython
python setup.py build_ext --inplace

# 构建后复制到插件目录
cp algorithm.*.pyd ../  # Windows
cp algorithm.*.so ../   # Linux/macOS
```

### 13.4 Python 插件加载 Cython 模块

```python
# plugin.py
import os
import sys

# 将 C++ 模块目录添加到路径
PLUGIN_DIR = os.path.dirname(__file__)
if PLUGIN_DIR not in sys.path:
    sys.path.insert(0, PLUGIN_DIR)

try:
    from . import algorithm  # 导入编译好的 Cython 模块
except ImportError as e:
    import warnings
    warnings.warn(f"Cython acceleration not available: {e}")
    algorithm = None


class MyProcessingAlgorithm:
    def processAlgorithm(self, parameters, context, feedback):
        # 获取输入图层
        layer = self.parameterAsVectorLayer(parameters, "INPUT", context)

        if algorithm is not None:
            # 使用 Cython 加速版本
            result = algorithm.process_features(layer)
        else:
            # 纯 Python 回退
            result = self._process_python(layer)

        return result

    def _process_python(self, layer):
        # 较慢的 Python 实现
        pass
```

### 13.5 Release ZIP 排除规则

打包到 release ZIP 时**包含**：
- `build/algorithm.*.pyd`（或 `.so` / `.dylib`）
- `plugin.py`
- `metadata.txt`
- `__init__.py`

**不包含**（必须排除）：
- `cython/`（整个 Cython 源码目录）
- `*.pyx` / `*.pxd` / `*.h` / `*.cpp`
- `setup.py`
- `build/` 中的中间文件（`.c` / `.obj`）

### 13.6 平台特定注意事项

| 平台 | 编译器 | 注意事项 |
|------|--------|---------|
| Windows | MSVC 2017+ | 需要 `vcvarsall.bat` 设置环境 |
| Linux | GCC 7+ | 注意 manylinux 兼容性 |
| macOS | Clang | 注意 `MACOSX_DEPLOYMENT_TARGET` |

### 13.7 与 QGIS Processing 框架集成

```python
from qgis.core import QgsProcessingAlgorithm, QgsProcessingParameterFeatureSource

class FastBufferAlgorithm(QgsProcessingAlgorithm):
    def processAlgorithm(self, parameters, context, feedback):
        layer = self.parameterAsSource(parameters, "INPUT", context)

        # 提取几何数据
        geometries = [f.geometry().asWkt() for f in layer.getFeatures()]

        # 调用 Cython 加速的缓冲区计算
        if algorithm is not None:
            buffered = algorithm.compute_buffers(geometries, distance)
        else:
            buffered = [self._buffer_python(g, distance) for g in geometries]

        # 创建输出图层
        # ...

        return {"OUTPUT": ...}
```

---

## 14. 与 pybind11 对比

| 特性 | Cython | pybind11 |
|------|--------|----------|
| **类型** | 编译器 + 库 | 仅头文件 C++ 库 |
| **语言** | Python 超集（`.pyx`） | C++ |
| **学习曲线** | 中高（需学习新语法） | 中等（C++ 模板） |
| **Python 优化** | 优秀（逐行加类型） | 不适用（需 C++ 编写） |
| **C++ 类包装** | 优秀 | 优秀 |
| **STL 转换** | 内置（libcpp） | 内置 |
| **NumPy 集成** | 内置（memoryviews） | 内置（`py::array_t`） |
| **异常翻译** | `except +` | 自动 |
| **虚函数重写** | 间接（需手写包装） | 直接（`PYBIND11_OVERRIDE`） |
| **构建系统** | setup.py / pyproject.toml | CMake |
| **编译速度** | 慢（生成 C 代码） | 快（仅头文件） |
| **二进制大小** | 较大 | 中等 |
| **调试** | 困难（生成 C 代码） | 容易（直接 C++） |
| **适用场景** | 性能优化 + C++ 封装 | 纯 C++ 绑定 |

### 何时使用 Cython

- 需要优化现有 Python 代码（逐行加类型）
- 需要 NumPy 数组高性能处理
- 希望用 Python 语法写 C 扩展
- 需要逐步迁移到 C++

### 何时使用 pybind11

- 需要绑定完整的 C++ 库
- 需要虚函数重写
- 团队更熟悉 C++
- 需要更好的调试体验

---

## 15. API 参考表

### 15.1 编译器指令

| 指令 | 默认值 | 说明 |
|------|--------|------|
| `language_level` | `2` | Python 语言版本（推荐 `3`） |
| `boundscheck` | `True` | 数组边界检查 |
| `wraparound` | `True` | 支持负索引 |
| `cdivision` | `False` | C 风格除法（不检查除零） |
| `initializedcheck` | `True` | 检查内存视图是否初始化 |
| `nonecheck` | `False` | 检查 None 对象访问 |
| `overflowcheck` | `False` | 算术溢出检查 |
| `embedsignature` | `False` | 在 docstring 中嵌入签名 |
| `language` | `c` | 目标语言（`c` 或 `c++`） |

### 15.2 函数声明

| 关键字 | Pure Python | 说明 |
|--------|-------------|------|
| `def` | `def` | Python 函数 |
| `cdef` | `@cython.cfunc` | C 函数（仅内部） |
| `cpdef` | `@cython.ccall` | 混合函数（内部+外部） |
| `inline` | `@cython.inline` | 内联函数 |
| `cdef class` | `@cython.cclass` | 扩展类型 |
| `cdef cppclass` | N/A | C++ 类声明 |

### 15.3 C++ 相关

| 关键字/函数 | 说明 |
|-------------|------|
| `cdef extern from "header"` | 声明外部 C/C++ 函数 |
| `namespace "ns"` | C++ 命名空间 |
| `cdef cppclass Name` | 声明 C++ 类 |
| `except +` | 自动 C++ 异常翻译 |
| `except +CustomHandler` | 自定义异常处理器 |
| `new Type(args)` | 堆分配 |
| `del ptr` | 释放堆对象 |
| `&var` | 取地址 |
| `cython.operator.dereference(x)` | 解引用 `*x` |
| `cython.operator.preincrement(x)` | 前自增 `++x` |
| `cython.operator.address(x)` | 取地址 `&x` |

### 15.4 libcpp 模块

| 模块 | C++ 类型 |
|------|---------|
| `libcpp.vector` | `std::vector` |
| `libcpp.list` | `std::list` |
| `libcpp.map` | `std::map` |
| `libcpp.set` | `std::set` |
| `libcpp.pair` | `std::pair` |
| `libcpp.string` | `std::string` |
| `libcpp.complex` | `std::complex` |
| `libcpp.memory` | 智能指针 |

### 15.5 异常处理

| 语法 | 说明 |
|------|------|
| `except +` | 自动翻译所有 C++ 异常 |
| `except +SpecificError` | 翻译为特定 Python 异常 |
| `except +*` | 同时处理 Python 和 C++ 异常 |
| `except +custom_handler` | 自定义异常处理器 |
| `except -1` | 返回 -1 表示错误 |
| `except? -1` | 返回 -1 且检查 PyErr_Occurred |
| `except *` | 总是检查 PyErr_Occurred |
| `exceptval(check=True)` | Pure Python 等价形式 |

---

## 16. 跨库对照表

| 特性 | pybind11 | ctypes | Cython | SIP |
|------|----------|--------|--------|-----|
| **类型** | 仅头文件 C++ 库 | Python 标准库 | 编译器 + 库 | 代码生成器 |
| **学习曲线** | 中等 | 低 | 中高 | 高 |
| **C++ 支持** | 优秀 | 无（仅 C ABI） | 优秀 | 优秀 |
| **Python 优化** | 不适用 | 不适用 | 优秀 | 不适用 |
| **STL 自动转换** | 内置 | 需手动 | 内置（libcpp） | 需手动 |
| **NumPy 集成** | 内置（`py::array_t`） | 需手动 | 内置（memoryviews） | 需手动 |
| **异常翻译** | 自动 | 手动错误码 | 自动（`except +`） | 手动（`%Exception`） |
| **构建系统** | CMake | 无需构建 | setup.py | sip-build |
| **QGIS 适用性** | 通用算法绑定 | 简单 C 函数 | 性能优化 + C++ 封装 | Qt 类绑定 |
| **详细文档** | [cpp-bridge-pybind11.md](cpp-bridge-pybind11.md) | [cpp-bridge-ctypes.md](cpp-bridge-ctypes.md) | [cpp-bridge-cython.md](cpp-bridge-cython.md) | [cpp-bridge-sip.md](cpp-bridge-sip.md) |

---

## 17. 参考链接

### 17.1 官方资源

- **官方文档**: https://cython.readthedocs.io/en/latest/
- **GitHub 仓库**: https://github.com/cython/cython
- **PyPI**: https://pypi.org/project/Cython/

### 17.2 关键文档章节

- Tutorial: https://cython.readthedocs.io/en/latest/src/quickstart/build.html
- Language Basics: https://cython.readthedocs.io/en/latest/src/userguide/language_basics.html
- C++ Integration: https://cython.readthedocs.io/en/latest/src/userguide/wrapping_CPlusPlus.html
- Typed Memoryviews: https://cython.readthedocs.io/en/latest/src/userguide/memoryviews.html
- Source Files and Compilation: https://cython.readthedocs.io/en/latest/src/userguide/source_files_and_compilation.html
- Pure Python Mode: https://cython.readthedocs.io/en/latest/src/tutorial/pure.html

### 17.3 GitHub 源码链接

- Cython 主仓库: https://github.com/cython/cython
- libcpp 声明: https://github.com/cython/cython/tree/master/Cython/Includes/libcpp
- cython.operator: https://github.com/cython/cython/blob/master/Cython/Includes/cython/operator.pxd
- 示例代码: https://github.com/cython/cython/tree/master/docs/examples
- Cython 错误处理: https://github.com/cython/cython/blob/master/Cython/Includes/libcpp/exception.pxd

### 17.4 QGIS 相关

- QGIS C++ API 文档: https://api.qgis.org/api/
- PyQGIS 文档: https://api.qgis.org/pyqgis/
- QGIS Processing 框架: https://docs.qgis.org/testing/en/docs/user_manual/processing/scripts.html
- NumPy 文档: https://numpy.org/doc/stable/user/basics.types.html
