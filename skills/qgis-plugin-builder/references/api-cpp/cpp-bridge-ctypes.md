# ctypes — C/C++ 桥接 API 完整指南

> **版本覆盖**: Python 标准库 `ctypes` 模块（Python 3.8+，含 3.13/3.14 新特性）
> **官方文档**: https://docs.python.org/3/library/ctypes.html
> **GitHub 源码**: https://github.com/python/cpython/tree/main/Lib/ctypes
> **适用场景**: QGIS 插件中调用简单 C 函数库（无需 C++ 编译器）

---

## 目录

1. [库简介与适用场景](#1-库简介与适用场景)
2. [安装](#2-安装)
3. [加载共享库](#3-加载共享库)
4. [调用约定](#4-调用约定)
5. [基本数据类型映射](#5-基本数据类型映射)
6. [结构体与联合](#6-结构体与联合)
7. [数组和指针](#7-数组和指针)
8. [函数原型（argtypes/restype）](#8-函数原型argtypesrestype)
9. [回调函数](#9-回调函数)
10. [字符串处理](#10-字符串处理)
11. [内存管理](#11-内存管理)
12. [错误处理](#12-错误处理)
13. [完整示例（C 端 + Python 端）](#13-完整示例)
14. [QGIS 插件集成](#14-qgis-插件集成)
15. [与 pybind11 对比](#15-与-pybind11-对比)
16. [API 参考表](#16-api-参考表)
17. [跨库对照表](#17-跨库对照表)
18. [参考链接](#18-参考链接)

---

## 1. 库简介与适用场景

**ctypes** 是 Python 标准库的一部分，提供 C 兼容的数据类型，允许 Python 调用动态链接库（DLL/`.so`/`.dylib`）中的函数。它是纯 Python 实现，**无需编译任何代码即可使用**。

### 核心特性

| 特性 | 说明 |
|------|------|
| 标准库 | 随 Python 发行，无需额外安装 |
| 纯 Python | 无需 C/C++ 编译器 |
| 跨平台 | Windows / Linux / macOS 通用 |
| 低开销 | 直接调用 C 函数，无中间层 |
| 完整 C ABI | 支持结构体、联合、指针、回调 |
| COM 支持 | Windows 上支持 COM 接口（3.14+ 增强） |

### 适用场景

- **推荐使用**: 调用现成的 C 函数库（GDAL、GEOS 的 C API）
- **推荐使用**: 只需调用少量函数，不值得用 pybind11 编译
- **推荐使用**: 需要快速原型验证，不想配置编译环境
- **推荐使用**: Windows API 调用
- **不推荐使用**: 需要传递复杂 C++ 对象（考虑 pybind11/SIP）
- **不推荐使用**: 需要异常安全（C++ 异常无法跨 ABI）
- **不推荐使用**: 性能关键且频繁调用（函数调用开销较高）

> **警告**: `ctypes` 提供对本地库和进程内存的低级访问，绕过 Python 安全机制。不当使用可能导致数据损坏、信息泄露、崩溃等问题。

---

## 2. 安装

**无需安装** —— `ctypes` 是 Python 标准库的一部分，自 Python 2.5 起内置。

```python
import ctypes
print(ctypes.__version__)  # 某些发行版提供 __version__
```

### 验证可用性

```python
from ctypes.util import find_library
print(find_library("m"))     # Linux: 'libm.so.6', macOS: '/usr/lib/libm.dylib'
print(find_library("c"))     # Linux: 'libc.so.6'
print(find_library("msvcrt")) # Windows: None（用 cdll.msvcrt 直接访问）
```

---

## 3. 加载共享库

### 3.1 四种库加载器

| 类 | 调用约定 | 返回类型 | 平台 |
|----|---------|---------|------|
| `CDLL` | `cdecl` | `int` | 全平台 |
| `WinDLL` | `stdcall` | `int` | Windows |
| `OleDLL` | `stdcall` | `HRESULT`（失败时抛 `OSError`） | Windows |
| `PyDLL` | `cdecl` | `int`（不释放 GIL，检查 Python 错误标志） | 全平台 |

### 3.2 LibraryLoader 对象

| 对象 | 创建的类 | 说明 |
|------|---------|------|
| `ctypes.cdll` | `CDLL` | 标准 C 调用约定 |
| `ctypes.windll` | `WinDLL` | Windows API（仅 Windows） |
| `ctypes.oledll` | `OleDLL` | COM/OLE（仅 Windows） |
| `ctypes.pydll` | `PyDLL` | 不释放 GIL |
| `ctypes.pythonapi` | `PyDLL` | 暴露 Python C API |

### 3.3 加载方式

**Windows（通过属性访问）**:
```python
from ctypes import *
print(windll.kernel32)  # <WinDLL 'kernel32', handle ... at ...>
print(cdll.msvcrt)      # <CDLL 'msvcrt', handle ... at ...>
```

**Linux（通过 `LoadLibrary` 或构造函数）**:
```python
cdll.LoadLibrary("libc.so.6")
libc = CDLL("libc.so.6")
```

**macOS**:
```python
cdll.LoadLibrary("libc.dylib")
libc = CDLL("libc.dylib")
```

### 3.4 `CDLL` 类详解

```python
class ctypes.CDLL(name, mode=DEFAULT_MODE, handle=None,
                   use_errno=False, use_last_error=False, winmode=None)
```

- 使用标准 C 调用约定，假定返回 `int`
- 调用函数时**释放 GIL**
- `name` 为 `None` 时打开主程序作为库（可访问 C 标准库）

```python
# 访问主程序（含 C 标准库）
printf = ctypes.CDLL(None).printf
printf.argtypes = [ctypes.c_char_p]
printf(b"hello\n")  # 输出 hello，返回 6
```

### 3.5 查找共享库

```python
from ctypes.util import find_library

# name 不含前缀（lib）和后缀（.so、.dylib）
find_library("m")       # Linux: 'libm.so.6'
find_library("c")       # macOS: '/usr/lib/libc.dylib'
find_library("bz2")     # macOS: '/usr/lib/libbz2.dylib'
```

### 3.6 列出已加载的共享库（Python 3.14+）

```python
from ctypes.util import dllist
dllist()
# ['', 'linux-vdso.so.1', '/lib/x86_64-linux-gnu/libm.so.6', ...]
```

---

## 4. 调用约定

### 4.1 cdecl vs stdcall

| 调用约定 | 说明 | 适用平台 | ctypes 类 |
|---------|------|---------|----------|
| `cdecl` | 调用者清理栈，C 标准调用约定 | 全平台 | `CDLL`, `PyDLL` |
| `stdcall` | 被调用者清理栈，Windows API 约定 | Windows | `WinDLL`, `OleDLL` |

### 4.2 错误使用调用约定的后果

```python
# 错误：stdcall 函数用 cdecl 调用
cdll.kernel32.GetModuleHandleA(None)
# ValueError: Procedure probably called with not enough arguments (4 bytes missing)

# 错误：cdecl 函数用 stdcall 调用
windll.msvcrt.printf(b"spam")
# ValueError: Procedure probably called with too many arguments (4 bytes in excess)
```

---

## 5. 基本数据类型映射

### 5.1 完整类型对照表

| ctypes 类型 | C 类型 | Python 类型 | `_type_` |
|------------|--------|------------|---------|
| `c_bool` | `_Bool` | `bool` | `'?'` |
| `c_char` | `char` | 1-character `bytes` | `'c'` |
| `c_wchar` | `wchar_t` | 1-character `str` | `'u'` |
| `c_byte` | `signed char` | `int` | `'b'` |
| `c_ubyte` | `unsigned char` | `int` | `'B'` |
| `c_short` | `short` | `int` | `'h'` |
| `c_ushort` | `unsigned short` | `int` | `'H'` |
| `c_int` | `int` | `int` | `'i'` |
| `c_int8` | `int8_t` | `int` | |
| `c_int16` | `int16_t` | `int` | |
| `c_int32` | `int32_t` | `int` | |
| `c_int64` | `int64_t` | `int` | |
| `c_uint` | `unsigned int` | `int` | `'I'` |
| `c_uint8` | `uint8_t` | `int` | |
| `c_uint16` | `uint16_t` | `int` | |
| `c_uint32` | `uint32_t` | `int` | |
| `c_uint64` | `uint64_t` | `int` | |
| `c_long` | `long` | `int` | `'l'` |
| `c_ulong` | `unsigned long` | `int` | `'L'` |
| `c_longlong` | `long long` | `int` | `'q'` |
| `c_ulonglong` | `unsigned long long` | `int` | `'Q'` |
| `c_size_t` | `size_t` | `int` | |
| `c_ssize_t` | `Py_ssize_t` | `int` | |
| `c_time_t` | `time_t` | `int` | |
| `c_float` | `float` | `float` | `'f'` |
| `c_double` | `double` | `float` | `'d'` |
| `c_longdouble` | `long double` | `float` | `'g'` |
| `c_char_p` | `char*` (NUL 终止) | `bytes` 或 `None` | `'z'` |
| `c_wchar_p` | `wchar_t*` (NUL 终止) | `str` 或 `None` | `'Z'` |
| `c_void_p` | `void*` | `int` 或 `None` | `'P'` |
| `py_object` | `PyObject*` | `object` | `'O'` |

### 5.2 复数类型（IEC 60559 兼容时）

| ctypes 类型 | C 类型 | Python 类型 |
|------------|--------|------------|
| `c_float_complex` | `float complex` | `complex` |
| `c_double_complex` | `double complex` | `complex` |
| `c_longdouble_complex` | `long double complex` | `complex` |

### 5.3 创建实例与修改值

```python
from ctypes import *

i = c_int(42)
print(i.value)    # 42
i.value = -99
print(i.value)    # -99

# 指针类型赋新值改变指向的内存位置，而非内存块内容
s = "Hello, World"
c_s = c_wchar_p(s)
c_s.value = "Hi, there"
print(s)          # 原始对象未变：'Hello, World'
```

### 5.4 原生可用的参数类型

调用 C 函数时可直接传递：
- `None` → C `NULL` 指针
- 整数 → 平台默认 C `int`
- bytes 对象 → `char*`
- 字符串 → `wchar_t*`

---

## 6. 结构体与联合

### 6.1 Structure 基本用法

```python
from ctypes import *

class POINT(Structure):
    _fields_ = [("x", c_int),
                ("y", c_int)]

point = POINT(10, 20)
print(point.x, point.y)  # 10 20
point = POINT(y=5)
print(point.x, point.y)  # 0 5
```

### 6.2 嵌套结构体

```python
class RECT(Structure):
    _fields_ = [("upperleft", POINT),
                ("lowerright", POINT)]

rc = RECT(POINT(1, 2), POINT(3, 4))
rc = RECT((1, 2), (3, 4))  # 也可用元组
print(rc.upperleft.x)  # 1
```

### 6.3 字段描述符

```python
print(POINT.x)
# <ctypes.CField 'x' type=c_int, ofs=0, size=4>
print(POINT.y)
# <ctypes.CField 'y' type=c_int, ofs=4, size=4>
```

### 6.4 布局、对齐和字节序

| 属性 | 说明 |
|------|------|
| `_pack_` | 指定字段最大对齐 |
| `_align_` | 指定结构体本身最大对齐 |
| `_layout_` | 完全覆盖默认布局行为 |

**非本地字节序**（不能含指针字段）:
- `BigEndianStructure` / `LittleEndianStructure`
- `BigEndianUnion` / `LittleEndianUnion`

### 6.5 位域

```python
class Int(Structure):
    _fields_ = [("first_16", c_int, 16),
                ("second_16", c_int, 16)]

print(Int.first_16)
# <ctypes.CField 'first_16' type=c_int, ofs=0, bit_size=16, bit_offset=0>
```

> **警告**: `ctypes` 不支持将含位域的结构体/联合按值传递给函数，应通过指针传递。

### 6.6 Union（联合体）

```python
class U(Union):
    _fields_ = [("l", c_long),
                ("d", c_double)]

u = U()
u.l = 42
print(u.d)  # 解释为 double
```

### 6.7 不完整类型（前向引用）

```python
class cell(Structure):
    pass

cell._fields_ = [("name", c_char_p),
                 ("next", POINTER(cell))]

c1 = cell(); c1.name = b"foo"
c2 = cell(); c2.name = b"bar"
c1.next = pointer(c2)
c2.next = pointer(c1)
```

---

## 7. 数组和指针

### 7.1 创建数组类型

```python
TenPointsArrayType = POINT * 10
arr = TenPointsArrayType()
```

### 7.2 数组初始化

```python
TenIntegers = c_int * 10
ii = TenIntegers(1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
for i in ii:
    print(i, end=" ")  # 1 2 3 4 5 6 7 8 9 10
```

### 7.3 结构体中包含数组

```python
class MyStruct(Structure):
    _fields_ = [("a", c_int),
                ("b", c_float),
                ("point_array", POINT * 4)]
print(len(MyStruct().point_array))  # 4
```

### 7.4 创建指针

```python
i = c_int(42)
pi = pointer(i)
print(pi.contents)  # c_long(42)

# 注意：ctypes 没有 OOR（原始对象返回）
pi.contents is i          # False
pi.contents is pi.contents  # False

# 指针索引
pi[0] = 99
print(i.value)  # 99
```

### 7.5 POINTER 函数（创建指针类型）

```python
PI = POINTER(c_int)
print(PI)  # <class 'ctypes.LP_c_long'>
p = PI(c_int(42))
```

### 7.6 NULL 指针

```python
null_ptr = POINTER(c_int)()
print(bool(null_ptr))  # False
null_ptr[0]  # ValueError: NULL pointer access
```

### 7.7 `byref` — 轻量级指针

```python
ctypes.byref(obj[, offset])
```

比 `pointer()` 更快，仅用于函数调用参数：

```python
i = c_int()
f = c_float()
s = create_string_buffer(b'\000' * 32)
libc.sscanf(b"1 3.14 Hello", b"%d %f %s", byref(i), byref(f), s)
print(i.value, f.value, repr(s.value))  # 1 3.1400001049 b'Hello'
```

### 7.8 `cast` — 类型转换

```python
a = (c_byte * 4)()
p = cast(a, POINTER(c_int))
print(p)  # <ctypes.LP_c_long object at ...>
```

---

## 8. 函数原型（argtypes/restype）

### 8.1 argtypes — 指定参数类型

```python
printf = libc.printf
printf.argtypes = [c_char_p, c_char_p, c_int, c_double]
printf(b"String '%s', Int %d, Double %f\n", b"Hi", 10, 2.2)
# String 'Hi', Int 10, Double 2.200000

# 类型不匹配会抛出 ArgumentError
printf(b"%d %d %d", 1, 2, 3)
# ctypes.ArgumentError: argument 2: TypeError: 'int' object cannot be interpreted as ctypes.c_char_p
```

### 8.2 restype — 指定返回类型

```python
libc.time.restype = c_time_t
libc.time.argtypes = (POINTER(c_time_t),)
print(libc.time(None))  # 1150640792
```

**strchr 示例**:
```python
strchr = libc.strchr
strchr(b"abcdef", ord("d"))  # 8059983（整数）

strchr.restype = c_char_p
strchr(b"abcdef", ord("d"))  # b'def'
print(strchr(b"abcdef", ord("x")))  # None

strchr.argtypes = [c_char_p, c_char]
strchr(b"abcdef", b"d")  # b'def'
```

### 8.3 restype 使用可调用对象进行错误检查

```python
GetModuleHandle = windll.kernel32.GetModuleHandleA

def ValidHandle(value):
    if value == 0:
        raise WinError()
    return value

GetModuleHandle.restype = ValidHandle
GetModuleHandle(None)  # 486539264
GetModuleHandle("something silly")  # OSError: [Errno 126] ...
```

### 8.4 errcheck — 更灵活的错误检查

```python
def errcheck(result, func, args):
    if not result:
        raise WinError()
    return args

GetWindowRect.errcheck = errcheck
```

`errcheck` 可调用对象接收三个参数：
- `result`: 返回值
- `func`: 函数对象
- `arguments`: 原始参数元组

### 8.5 函数原型工厂

```python
ctypes.CFUNCTYPE(restype, *argtypes, use_errno=False, use_last_error=False)
    # cdecl 调用约定，释放 GIL

ctypes.WINFUNCTYPE(restype, *argtypes, use_errno=False, use_last_error=False)
    # stdcall 调用约定，释放 GIL（仅 Windows）

ctypes.PYFUNCTYPE(restype, *argtypes)
    # Python 调用约定，不释放 GIL
```

### 8.6 实例化方式

| 调用方式 | 说明 |
|---------|------|
| `prototype(address)` | 从整数地址创建函数 |
| `prototype(callable)` | 从 Python 可调用对象创建回调函数 |
| `prototype(func_spec, paramflags)` | 从库导出函数创建 |
| `prototype(vtbl_index, name, paramflags, iid)` | 创建 COM 方法调用 |

### 8.7 paramflags 参数

每个参数的元组包含：
- **第一项**（方向标志）: `1`=输入，`2`=输出，`4`=输入（默认 0）
- **第二项**（可选）: 参数名（字符串）
- **第三项**（可选）: 默认值

**MessageBox 示例**:
```python
from ctypes import c_int, WINFUNCTYPE, windll
from ctypes.wintypes import HWND, LPCWSTR, UINT

prototype = WINFUNCTYPE(c_int, HWND, LPCWSTR, LPCWSTR, UINT)
paramflags = (1, "hwnd", 0), (1, "text", "Hi"), \
             (1, "caption", "Hello from ctypes"), (1, "flags", 0)
MessageBox = prototype(("MessageBoxW", windll.user32), paramflags)

MessageBox()
MessageBox(text="Spam, spam, spam")
MessageBox(flags=2, text="foo bar")
```

**输出参数示例（GetWindowRect）**:
```python
from ctypes import POINTER, WINFUNCTYPE, windll, WinError
from ctypes.wintypes import BOOL, HWND, RECT

prototype = WINFUNCTYPE(BOOL, HWND, POINTER(RECT))
paramflags = (1, "hwnd"), (2, "lprect")
GetWindowRect = prototype(("GetWindowRect", windll.user32), paramflags)
```

单个输出参数自动返回该值；多个输出参数返回元组。

---

## 9. 回调函数

### 9.1 创建回调

```python
IntArray5 = c_int * 5
ia = IntArray5(5, 1, 7, 33, 99)
qsort = libc.qsort
qsort.restype = None

CMPFUNC = CFUNCTYPE(c_int, POINTER(c_int), POINTER(c_int))

def py_cmp_func(a, b):
    print("py_cmp_func", a[0], b[0])
    return a[0] - b[0]

cmp_func = CMPFUNC(py_cmp_func)

qsort(ia, len(ia), sizeof(c_int), cmp_func)
# py_cmp_func 5 1
# py_cmp_func 33 99
# ...

for i in ia:
    print(i, end=" ")  # 1 5 7 33 99
```

### 9.2 用作装饰器

```python
@CFUNCTYPE(c_int, POINTER(c_int), POINTER(c_int))
def py_cmp_func(a, b):
    print("py_cmp_func", a[0], b[0])
    return a[0] - b[0]

qsort(ia, len(ia), sizeof(c_int), py_cmp_func)
```

> **重要**: 必须保持对 `CFUNCTYPE()` 对象的引用，否则可能被垃圾回收导致崩溃。在 Python 控制之外的线程中调用回调时，每次调用都会创建新的虚拟 Python 线程，`threading.local` 的值不会跨回调保留。

---

## 10. 字符串处理

### 10.1 `create_string_buffer`（bytes）

```python
# 3 字节缓冲区，初始化为 NUL
p = create_string_buffer(3)
print(sizeof(p), repr(p.raw))  # 3 b'\x00\x00\x00'

# 包含 NUL 终止的字符串
p = create_string_buffer(b"Hello")
print(sizeof(p), repr(p.raw))  # 6 b'Hello\x00'
print(repr(p.value))           # b'Hello'

# 10 字节缓冲区
p = create_string_buffer(b"Hello", 10)
p.value = b"Hi"
print(repr(p.raw))  # b'Hi\x00lo\x00\x00\x00\x00\x00'
```

> **警告**: `size == len(init)` 时不添加 NUL 终止符

### 10.2 `create_unicode_buffer`（str）

创建可变 Unicode 字符缓冲区，用法类似，`init` 为字符串，`size` 按 `c_wchar` 计数。

### 10.3 printf 示例

```python
printf = libc.printf
printf(b"Hello, %s\n", b"World!")     # Hello, World!
printf(b"Hello, %S\n", "World!")      # Hello, World!（%S 用于 wchar_t）
printf(b"%d bottles of beer\n", 42)   # 42 bottles of beer
printf(b"An int %d, a double %f\n", 1234, c_double(3.14))
```

### 10.4 string_at / wstring_at

```python
ctypes.string_at(ptr, size=-1)      # 返回 ptr 处的字节串
ctypes.wstring_at(ptr, size=-1)     # 返回 ptr 处的宽字符串
ctypes.memoryview_at(ptr, size, readonly=False)  # Python 3.14+，不复制内存
```

---

## 11. 内存管理

### 11.1 memmove

```python
ctypes.memmove(dst, src, count)
```

同 C `memmove`，从 `src` 复制 `count` 字节到 `dst`。

### 11.2 memset

```python
ctypes.memset(dst, c, count)
```

同 C `memset`，用值 `c` 填充 `dst` 处 `count` 字节。

### 11.3 resize

```python
ctypes.resize(obj, size)
```

调整 ctypes 对象的内部内存缓冲区大小，不能小于类型的自然大小：

```python
short_array = (c_short * 4)()
print(sizeof(short_array))  # 8
resize(short_array, 4)      # ValueError: minimum size is 8
resize(short_array, 32)
print(sizeof(short_array))  # 32
print(sizeof(type(short_array)))  # 8
```

### 11.4 addressof / sizeof / alignment

```python
ctypes.addressof(obj)          # 返回内存地址（整数）
ctypes.sizeof(obj_or_type)     # 返回内存块大小（字节）
ctypes.alignment(obj_or_type)  # 返回对齐要求
```

### 11.5 `_CData` 基类公共方法

```python
ctypes._CData.from_buffer(source[, offset])       # 共享 source 缓冲区（必须可写）
ctypes._CData.from_buffer_copy(source[, offset])  # 复制 source 缓冲区内容（只需可读）
ctypes._CData.from_address(address)               # 从整数地址创建实例
ctypes._CData.from_param(obj)                     # 将 obj 适配为 ctypes 类型
```

---

## 12. 错误处理

### 12.1 errno 机制

```python
ctypes.get_errno()          # 获取 ctypes 私有 errno 副本
ctypes.set_errno(value)     # 设置并返回旧值
```

启用方式：`CDLL(..., use_errno=True)`

### 12.2 Windows LastError 机制

```python
ctypes.get_last_error()     # 获取 ctypes 私有 LastError 副本
ctypes.set_last_error(value)
ctypes.GetLastError()       # 直接调用 Windows API
ctypes.FormatError([code])  # 返回错误码的文本描述
ctypes.WinError(code=None, descr=None)  # 创建 OSError 实例
```

启用方式：`CDLL(..., use_last_error=True)`

### 12.3 错误处理示例

```python
# Windows API 错误处理
GetModuleHandle = windll.kernel32.GetModuleHandleA
GetModuleHandle.restype = ValidHandle  # 自定义 restype

def ValidHandle(value):
    if value == 0:
        raise WinError()
    return value

try:
    GetModuleHandle("nonexistent.dll")
except OSError as e:
    print(f"Error: {e}")
```

---

## 13. 完整示例

### 13.1 C 端代码 `mymath.c`

```c
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT __attribute__((visibility("default")))
#endif

// 简单加法
EXPORT int32_t add(int32_t a, int32_t b) {
    return a + b;
}

// 点积
EXPORT double dot_product(const double* a, const double* b, int32_t n) {
    double sum = 0.0;
    for (int32_t i = 0; i < n; ++i) {
        sum += a[i] * b[i];
    }
    return sum;
}

// 回调示例
typedef int32_t (*comparator_t)(int32_t a, int32_t b);

EXPORT void sort_array(int32_t* arr, int32_t n, comparator_t cmp) {
    // 简单冒泡排序
    for (int32_t i = 0; i < n - 1; ++i) {
        for (int32_t j = 0; j < n - i - 1; ++j) {
            if (cmp(arr[j], arr[j + 1]) > 0) {
                int32_t tmp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = tmp;
            }
        }
    }
}

// 结构体示例
typedef struct {
    double x;
    double y;
    const char* label;
} Point;

EXPORT double distance(const Point* p1, const Point* p2) {
    double dx = p1->x - p2->x;
    double dy = p1->y - p2->y;
    return sqrt(dx * dx + dy * dy);
}

// 错误码示例
EXPORT int32_t divide(int32_t a, int32_t b, double* result) {
    if (b == 0) {
        return -1;  // 错误码
    }
    *result = (double)a / (double)b;
    return 0;  // 成功
}
```

### 13.2 编译为共享库

**Linux (GCC)**:
```bash
gcc -O2 -shared -fPIC -o libmymath.so mymath.c
```

**macOS (Clang)**:
```bash
clang -O2 -shared -o libmymath.dylib mymath.c
```

**Windows (MSVC)**:
```powershell
cl /O2 /LD mymath.c /Fe:mymath.dll
```

**Windows (MinGW)**:
```bash
gcc -O2 -shared -o mymath.dll mymath.c
```

### 13.3 C++ 端代码（需 `extern "C"`）

如果使用 C++ 编译器，必须用 `extern "C"` 包装导出函数：

```cpp
// mymath.cpp
extern "C" {

#define EXPORT __declspec(dllexport)  // Windows
// #define EXPORT __attribute__((visibility("default")))  // Linux/macOS

EXPORT int32_t add(int32_t a, int32_t b) {
    return a + b;
}

}  // extern "C"
```

### 13.4 Python 端 `use_mymath.py`

```python
import ctypes
import os
import sys
from ctypes import (
    CDLL, c_int32, c_double, c_char_p, c_void_p,
    POINTER, Structure, byref, CFUNCTYPE, create_string_buffer
)

# ---------- 平台检测与库加载 ----------
def load_library():
    lib_dir = os.path.dirname(__file__)
    if sys.platform == "win32":
        lib_path = os.path.join(lib_dir, "mymath.dll")
    elif sys.platform == "darwin":
        lib_path = os.path.join(lib_dir, "libmymath.dylib")
    else:
        lib_path = os.path.join(lib_dir, "libmymath.so")
    return CDLL(lib_path)

lib = load_library()

# ---------- 简单函数 ----------
lib.add.argtypes = [c_int32, c_int32]
lib.add.restype = c_int32

print(lib.add(3, 4))  # 7

# ---------- 数组与指针 ----------
lib.dot_product.argtypes = [POINTER(c_double), POINTER(c_double), c_int32]
lib.dot_product.restype = c_double

a = (c_double * 3)(1.0, 2.0, 3.0)
b = (c_double * 3)(4.0, 5.0, 6.0)
print(lib.dot_product(a, b, 3))  # 32.0

# ---------- 回调 ----------
CMPFUNC = CFUNCTYPE(c_int32, c_int32, c_int32)

@CMPFUNC
def ascending(a, b):
    return a - b

@CMPFUNC
def descending(a, b):
    return b - a

lib.sort_array.argtypes = [POINTER(c_int32), c_int32, CMPFUNC]
lib.sort_array.restype = None

arr = (c_int32 * 5)(5, 2, 8, 1, 9)
lib.sort_array(arr, 5, ascending)
print([arr[i] for i in range(5)])  # [1, 2, 5, 8, 9]

arr = (c_int32 * 5)(5, 2, 8, 1, 9)
lib.sort_array(arr, 5, descending)
print([arr[i] for i in range(5)])  # [9, 8, 5, 2, 1]

# ---------- 结构体 ----------
class Point(Structure):
    _fields_ = [
        ("x", c_double),
        ("y", c_double),
        ("label", c_char_p),
    ]

lib.distance.argtypes = [POINTER(Point), POINTER(Point)]
lib.distance.restype = c_double

p1 = Point(0.0, 0.0, b"origin")
p2 = Point(3.0, 4.0, b"target")
print(lib.distance(byref(p1), byref(p2)))  # 5.0

# ---------- 错误码处理 ----------
lib.divide.argtypes = [c_int32, c_int32, POINTER(c_double)]
lib.divide.restype = c_int32

result = c_double()
ret = lib.divide(10, 3, byref(result))
if ret == 0:
    print(f"10 / 3 = {result.value}")  # 3.333...
else:
    print("Division by zero")

ret = lib.divide(10, 0, byref(result))
if ret != 0:
    print("Error: division by zero")
```

---

## 14. QGIS 插件集成

### 14.1 项目结构

```
my_qgis_plugin/
├── metadata.txt
├── __init__.py
├── plugin.py
├── cpp/
│   ├── mymath.c             # C 源码
│   └── build.bat            # 编译脚本
└── bin/
    ├── mymath.dll           # Windows 编译产物
    ├── libmymath.so         # Linux 编译产物
    └── libmymath.dylib      # macOS 编译产物
```

### 14.2 平台检测与库加载

```python
# plugin.py
import os
import sys
import ctypes
from ctypes import CDLL

def load_native_module():
    """加载平台对应的本地库"""
    bin_dir = os.path.join(os.path.dirname(__file__), "bin")

    if sys.platform == "win32":
        lib_file = "mymath.dll"
    elif sys.platform == "darwin":
        lib_file = "libmymath.dylib"
    else:
        lib_file = "libmymath.so"

    lib_path = os.path.join(bin_dir, lib_file)

    if not os.path.exists(lib_path):
        return None

    try:
        return CDLL(lib_path)
    except OSError as e:
        # 记录到 QGIS 消息栏
        from qgis.core import QgsMessageLog, Qgis
        QgsMessageLog.logMessage(
            f"Failed to load native library: {e}",
            "MyPlugin", Qgis.Warning)
        return None

# 模块级加载
_native = load_native_module()

if _native:
    _native.add.argtypes = [ctypes.c_int32, ctypes.c_int32]
    _native.add.restype = ctypes.c_int32

    def fast_add(a, b):
        return _native.add(a, b)
else:
    def fast_add(a, b):
        return a + b  # 纯 Python 回退
```

### 14.3 C 函数导出规范

**Windows (`__declspec(dllexport)`)**:
```c
#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT __attribute__((visibility("default")))
#endif

EXPORT int my_function(int arg);
```

**C++ 必须 `extern "C"`**:
```cpp
extern "C" {
    EXPORT int my_function(int arg);
}
```

### 14.4 Release ZIP 打包

打包到 release ZIP 时**包含**：
- `bin/mymath.dll`（或 `.so` / `.dylib`）
- `plugin.py`
- `metadata.txt`
- `__init__.py`

**不包含**：
- `cpp/`（源码目录）
- `build.bat`（编译脚本）

### 14.5 调用 GDAL/GEOS C API 示例

```python
# 直接调用 GDAL C API（QGIS 已自带）
from osgeo import gdal
# 或通过 ctypes 加载
import ctypes
from ctypes.util import find_library

gdal_lib = ctypes.CDLL(find_library("gdal"))
# ... 设置 argtypes/restype
```

> **注意**: QGIS 已通过 `osgeo` 模块提供 Python 绑定，通常无需直接使用 ctypes 调用 GDAL。此示例仅展示原理。

---

## 15. 与 pybind11 对比

| 特性 | ctypes | pybind11 |
|------|--------|----------|
| **类型** | Python 标准库 | 仅头文件 C++ 库 |
| **安装** | 无需安装 | pip install pybind11 |
| **编译** | 无需编译 | 需要 C++ 编译器 + CMake |
| **C 支持** | 优秀 | 通过 `extern "C"` 支持 |
| **C++ 支持** | 无（仅 C ABI） | 优秀 |
| **STL 转换** | 需手动 | 自动 |
| **异常处理** | 手动错误码 | 自动翻译 |
| **虚函数重写** | 不支持 | 支持 |
| **回调** | CFUNCTYPE | std::function / py::function |
| **性能** | 中等（每次调用有开销） | 高（模板特化） |
| **类型安全** | 弱（运行时检查） | 强（编译时检查） |
| **开发效率** | 高（快速原型） | 中（需编写绑定代码） |
| **适用场景** | 简单 C 函数调用 | 复杂 C++ 库绑定 |

### 何时使用 ctypes

- 调用现成的 C 函数库（系统 API、第三方 C 库）
- 快速原型验证
- 不想引入 C++ 编译器依赖
- 只需调用少量函数

### 何时使用 pybind11

- 需要绑定 C++ 类
- 需要传递 STL 容器或 NumPy 数组
- 需要异常安全
- 需要虚函数重写
- 性能关键且频繁调用

---

## 16. API 参考表

### 16.1 库加载类

| 类/函数 | 说明 |
|---------|------|
| `CDLL(name, ...)` | cdecl 调用约定，全平台 |
| `WinDLL(name, ...)` | stdcall 调用约定，Windows |
| `OleDLL(name, ...)` | stdcall + HRESULT，Windows |
| `PyDLL(name, ...)` | cdecl + 不释放 GIL |
| `ctypes.cdll` | CDLL 的 LibraryLoader |
| `ctypes.windll` | WinDLL 的 LibraryLoader |
| `ctypes.oledll` | OleDLL 的 LibraryLoader |
| `ctypes.pydll` | PyDLL 的 LibraryLoader |
| `ctypes.pythonapi` | Python C API 的 PyDLL |
| `ctypes.util.find_library(name)` | 查找共享库 |

### 16.2 数据类型

| 类型 | 说明 |
|------|------|
| `c_bool`, `c_char`, `c_wchar` | 基本类型 |
| `c_int8` ... `c_int64` | 固定宽度整数 |
| `c_uint8` ... `c_uint64` | 固定宽度无符号整数 |
| `c_float`, `c_double`, `c_longdouble` | 浮点数 |
| `c_char_p` | C `char*`（NUL 终止） |
| `c_wchar_p` | C `wchar_t*`（NUL 终止） |
| `c_void_p` | C `void*` |
| `c_size_t`, `c_ssize_t`, `c_time_t` | 大小/时间类型 |
| `py_object` | Python 对象 |
| `c_float_complex`, `c_double_complex` | 复数 |

### 16.3 复合类型

| 类 | 说明 |
|----|------|
| `Structure` | 结构体 |
| `Union` | 联合体 |
| `BigEndianStructure` | 大端结构体 |
| `LittleEndianStructure` | 小端结构体 |
| `BigEndianUnion` | 大端联合体 |
| `LittleEndianUnion` | 小端联合体 |
| `POINTER(type)` | 指针类型 |
| `type * N` | 数组类型 |

### 16.4 函数原型

| 函数 | 说明 |
|------|------|
| `CFUNCTYPE(restype, *argtypes)` | cdecl 原型 |
| `WINFUNCTYPE(restype, *argtypes)` | stdcall 原型 |
| `PYFUNCTYPE(restype, *argtypes)` | Python 原型 |

### 16.5 内存管理

| 函数 | 说明 |
|------|------|
| `memmove(dst, src, count)` | 内存移动 |
| `memset(dst, c, count)` | 内存填充 |
| `resize(obj, size)` | 调整缓冲区大小 |
| `addressof(obj)` | 获取地址 |
| `sizeof(obj_or_type)` | 获取大小 |
| `alignment(obj_or_type)` | 获取对齐 |
| `pointer(obj)` | 创建指针 |
| `byref(obj[, offset])` | 轻量级指针引用 |
| `cast(obj, type)` | 类型转换 |

### 16.6 字符串

| 函数 | 说明 |
|------|------|
| `create_string_buffer(init, size)` | 创建 bytes 缓冲区 |
| `create_unicode_buffer(init, size)` | 创建 str 缓冲区 |
| `string_at(ptr, size)` | 读取字节串 |
| `wstring_at(ptr, size)` | 读取宽字符串 |
| `memoryview_at(ptr, size, readonly)` | 内存视图（3.14+） |

### 16.7 错误处理

| 函数 | 说明 |
|------|------|
| `get_errno()` / `set_errno(value)` | errno 机制 |
| `get_last_error()` / `set_last_error(value)` | Windows LastError |
| `GetLastError()` | 直接调用 Windows API |
| `FormatError([code])` | 错误码文本描述 |
| `WinError(code, descr)` | 创建 OSError 实例 |

---

## 17. 跨库对照表

| 特性 | pybind11 | ctypes | Cython | SIP |
|------|----------|--------|--------|-----|
| **类型** | 仅头文件 C++ 库 | Python 标准库 | 编译器 + 库 | 代码生成器 |
| **学习曲线** | 中等 | 低 | 中高 | 高 |
| **C++ 支持** | 优秀 | 无（仅 C ABI） | 优秀 | 优秀 |
| **STL 自动转换** | 内置 | 需手动 | 内置（libcpp） | 需手动 |
| **NumPy 集成** | 内置 | 需手动 | 内置 | 需手动 |
| **异常翻译** | 自动 | 手动错误码 | 自动（except +） | 手动（%Exception） |
| **构建系统** | CMake | 无需构建 | setup.py | sip-build |
| **编译需求** | C++ 编译器 | 无需编译 | C/C++ 编译器 | C++ 编译器 |
| **QGIS 适用性** | 通用算法绑定 | 简单 C 函数 | 性能关键代码 | Qt 类绑定 |
| **详细文档** | [cpp-bridge-pybind11.md](cpp-bridge-pybind11.md) | [cpp-bridge-ctypes.md](cpp-bridge-ctypes.md) | [cpp-bridge-cython.md](cpp-bridge-cython.md) | [cpp-bridge-sip.md](cpp-bridge-sip.md) |

---

## 18. 参考链接

### 18.1 官方资源

- **官方文档**: https://docs.python.org/3/library/ctypes.html
- **GitHub 源码**: https://github.com/python/cpython/tree/main/Lib/ctypes
- **Python 文档（扩展）**: https://docs.python.org/3/extending/extending.html

### 18.2 关键文档章节

- ctypes 教程: https://docs.python.org/3/library/ctypes.html#ctypes-tutorial
- ctypes 参考手册: https://docs.python.org/3/library/ctypes.html#ctypes-reference
- 共享库加载: https://docs.python.org/3/library/ctypes.html#loading-shared-libraries
- 数据类型: https://docs.python.org/3/library/ctypes.html#fundamental-data-types
- 结构体: https://docs.python.org/3/library/ctypes.html#structures-and-unions
- 回调函数: https://docs.python.org/3/library/ctypes.html#callback-functions

### 18.3 GitHub 源码链接

- ctypes 模块: https://github.com/python/cpython/tree/main/Lib/ctypes
- `__init__.py`: https://github.com/python/cpython/blob/main/Lib/ctypes/__init__.py
- `util.py`: https://github.com/python/cpython/blob/main/Lib/ctypes/util.py
- `wintypes.py`: https://github.com/python/cpython/blob/main/Lib/ctypes/wintypes.py
- `_endian.py`: https://github.com/python/cpython/blob/main/Lib/ctypes/_endian.py
- C 实现: https://github.com/python/cpython/tree/main/Modules/_ctypes

### 18.4 QGIS 相关

- QGIS C++ API 文档: https://api.qgis.org/api/
- PyQGIS 文档: https://api.qgis.org/pyqgis/
- GDAL Python 绑定: https://gdal.org/api/python.html
- GEOS C API: https://libgeos.org/doxygen/geos__c_8h.html
