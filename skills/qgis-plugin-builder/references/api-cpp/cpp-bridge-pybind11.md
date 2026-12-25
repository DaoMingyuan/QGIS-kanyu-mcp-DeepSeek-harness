# pybind11 — C++/Python 桥接 API 完整指南

> **版本覆盖**: pybind11 2.13.x（稳定）与 3.0+（开发分支）
> **官方文档**: https://pybind11.readthedocs.io/en/stable/
> **GitHub 仓库**: https://github.com/pybind/pybind11
> **适用场景**: QGIS 插件中将性能关键的 C++ 算法暴露为 Python 可调用模块

---

## 目录

1. [库简介与适用场景](#1-库简介与适用场景)
2. [安装（全平台）](#2-安装全平台)
3. [最小示例（CMakeLists.txt + .cpp）](#3-最小示例cmakeilstxt--cpp)
4. [绑定函数](#4-绑定函数)
5. [绑定类](#5-绑定类)
6. [继承（单继承/多继承/虚函数/重写）](#6-继承)
7. [STL 容器自动转换](#7-stl-容器自动转换)
8. [NumPy 数组集成](#8-numpy-数组集成)
9. [Buffer Protocol](#9-buffer-protocol)
10. [异常与错误处理](#10-异常与错误处理)
11. [回调与 Python 函数传递](#11-回调与-python-函数传递)
12. [GIL 管理](#12-gil-管理)
13. [多线程](#13-多线程)
14. [构建系统：CMake 集成](#14-构建系统cmake-集成)
15. [QGIS 插件集成](#15-qgis-插件集成)
16. [API 参考表](#16-api-参考表)
17. [跨库对照表](#17-跨库对照表)
18. [参考链接](#18-参考链接)

---

## 1. 库简介与适用场景

**pybind11** 是一个轻量级、仅头文件的库，用于在 C++11 及以上版本和 Python 之间建立桥接。其语法大量借鉴 Boost.Python，但实现完全不同 —— 无需依赖 Boost，不引入中间翻译步骤。

### 核心特性

| 特性 | 说明 |
|------|------|
| 仅头文件 | 无需链接特殊库，无中间翻译步骤 |
| 自动类型推断 | 通过模板元编程自动推断参数与返回类型 |
| STL 自动转换 | `std::vector`、`std::map`、`std::string`、`std::optional`、`std::variant` 等自动转换 |
| NumPy 集成 | `py::array_t<T>` 提供零拷贝数组访问 |
| 异常翻译 | C++ 异常自动翻译为 Python 异常 |
| 虚函数重写 | 支持 Python 代码重写 C++ 虚函数 |
| 嵌入解释器 | 既可扩展 Python，也可将 Python 嵌入 C++ 应用 |

### 适用场景

- **推荐使用**: 需要在 QGIS 插件中调用 C++ 算法库（GDAL、GEOS、自研算法）
- **推荐使用**: 需要传递复杂 STL 容器或 NumPy 数组
- **推荐使用**: 需要在 C++ 中回调 Python 函数
- **不推荐使用**: 仅需调用少量 C 函数（考虑 ctypes）
- **不推荐使用**: 需要绑定大型 Qt 库（考虑 SIP）

---

## 2. 安装（全平台）

### 2.1 pip 安装（推荐）

```bash
# Windows / Linux / macOS 通用
pip install pybind11

# 包含全局工具
pip install "pybind11[global]"
```

### 2.2 conda 安装

```bash
conda install -c conda-forge pybind11
```

### 2.3 vcpkg 安装（Windows）

```powershell
vcpkg install pybind11
```

### 2.4 源码安装

```bash
git clone https://github.com/pybind/pybind11.git
cd pybind11
pip install .

# 或安装到 CMake 系统目录
cmake -S . -B build
cmake --build build -j 4
cmake --install build
```

### 2.5 作为子模块（CMake `add_subdirectory`）

```bash
git clone https://github.com/pybind/pybind11.git extern/pybind11
```

```cmake
add_subdirectory(extern/pybind11)
pybind11_add_module(my_module src.cpp)
```

### 2.6 验证安装

```bash
python -c "import pybind11; print(pybind11.__version__)"
python -m pybind11 --includes
python -m pybind11 --extension-suffix
```

---

## 3. 最小示例（CMakeLists.txt + .cpp）

### 3.1 项目结构

```
my_plugin/
├── CMakeLists.txt
├── example.cpp
└── extern/
    └── pybind11/   (可选子模块)
```

### 3.2 C++ 源文件 `example.cpp`

```cpp
#include <pybind11/pybind11.h>

namespace py = pybind11;

int add(int i, int j) {
    return i + j;
}

PYBIND11_MODULE(example, m, py::mod_gil_not_used()) {
    m.doc() = "pybind11 example plugin";

    m.def("add", &add, "A function that adds two numbers");
}
```

**关键说明**：
- `PYBIND11_MODULE()` 宏创建一个在 Python `import` 时调用的函数
- 第一个参数 `example` 是模块名（**不要加引号**）
- 第二个参数 `m` 是 `py::module_` 类型变量，是创建绑定的主接口
- `pybind11/pybind11.h` 包含了 `Python.h`，必须是源文件中第一个包含的头文件

### 3.3 `CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.15...4.2)
project(example LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17 CACHE STRING "C++ version selection")
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# 方式 1：使用 find_package（pybind11 已安装到系统）
set(PYBIND11_FINDPYTHON ON)
find_package(pybind11 CONFIG REQUIRED)

# 方式 2：使用 add_subdirectory（pybind11 作为子模块）
# add_subdirectory(extern/pybind11)

pybind11_add_module(example example.cpp)
install(TARGETS example DESTINATION .)
```

### 3.4 构建与运行

```bash
mkdir build && cd build
cmake ..
cmake --build . --config Release

# Linux/macOS 手动编译（备选）
c++ -O3 -Wall -shared -std=c++17 -fPIC \
    $(python3 -m pybind11 --includes) \
    example.cpp \
    -o example$(python3-config --extension-suffix)

# Windows MSVC（建议用 CMake）
cmake -G "Visual Studio 17 2022" -A x64 ..
cmake --build . --config Release
```

### 3.5 Python 调用

```python
import example
print(example.add(1, 2))  # 输出 3
```

---

## 4. 绑定函数

### 4.1 基本函数绑定

```cpp
int add(int i, int j) { return i + j; }

m.def("add", &add, "A function which adds two numbers");
```

### 4.2 关键字参数

```cpp
// 常规写法
m.def("add", &add, "A function which adds two numbers",
      py::arg("i"), py::arg("j"));

// 简写（需 using namespace pybind11::literals;）
using namespace pybind11::literals;
m.def("add", &add, "i"_a, "j"_a);
```

Python 调用：
```python
example.add(i=1, j=2)
```

### 4.3 默认参数

pybind11 **无法自动提取** C++ 默认参数，需手动指定：

```cpp
int add(int i = 1, int j = 2) { return i + j; }

m.def("add", &add, "A function which adds two numbers",
      py::arg("i") = 1, py::arg("j") = 2);

// 简写
m.def("add", &add, "i"_a = 1, "j"_a = 2);
```

### 4.4 `*args` / `**kwargs`

```cpp
void generic_func(py::args args, py::kwargs kwargs) {
    for (auto arg : args) {
        py::print("arg:", arg);
    }
    for (auto item : kwargs) {
        py::print("kwarg:", item.first, "=", item.second);
    }
}

m.def("generic_func", &generic_func);
```

Python 调用：
```python
example.generic_func(1, 2, 3, name="hello", x=42)
```

### 4.5 导出变量

```cpp
PYBIND11_MODULE(example, m, py::mod_gil_not_used()) {
    m.attr("the_answer") = 42;
    py::object world = py::cast("World");
    m.attr("what") = world;
}
```

---

## 5. 绑定类

### 5.1 基本类绑定

```cpp
struct Pet {
    Pet(const std::string &name) : name(name) { }
    void setName(const std::string &name_) { name = name_; }
    const std::string &getName() const { return name; }
    std::string name;
};
```

```cpp
#include <pybind11/pybind11.h>
namespace py = pybind11;

PYBIND11_MODULE(example, m, py::mod_gil_not_used()) {
    py::class_<Pet>(m, "Pet")
        .def(py::init<const std::string &>())
        .def("setName", &Pet::setName)
        .def("getName", &Pet::getName);
}
```

Python 调用：
```python
p = example.Pet("Molly")
p.getName()       # 'Molly'
p.setName("Charly")
```

### 5.2 Lambda 函数（实现 `__repr__`）

```cpp
py::class_<Pet>(m, "Pet")
    .def(py::init<const std::string &>())
    .def("setName", &Pet::setName)
    .def("getName", &Pet::getName)
    .def("__repr__",
        [](const Pet &a) {
            return "<example.Pet named '" + a.name + "'>";
        }
    );
```

### 5.3 实例和静态字段

```cpp
// 读写字段
py::class_<Pet>(m, "Pet")
    .def(py::init<const std::string &>())
    .def_readwrite("name", &Pet::name);

// 只读字段（const 字段）
// .def_readonly("name", &Pet::name);
```

### 5.4 属性（getter/setter）

```cpp
py::class_<Pet>(m, "Pet")
    .def(py::init<const std::string &>())
    .def_property("name", &Pet::getName, &Pet::setName)
    // 只读属性
    // .def_property_readonly("name", &Pet::getName)
    // 只写属性（传入 nullptr 作为 getter）
    ;
```

### 5.5 静态成员

```cpp
py::class_<Pet>(m, "Pet")
    .def_static("create", &Pet::create)                    // 静态方法
    .def_readwrite_static("count", &Pet::count)            // 静态读写字段
    .def_readonly_static("max_count", &Pet::max_count)     // 静态只读字段
    .def_property_static("instance_count",
                         &Pet::get_instance_count,
                         &Pet::set_instance_count);        // 静态属性
```

### 5.6 运算符重载

```cpp
#include <pybind11/operators.h>

py::class_<Vector2>(m, "Vector2")
    .def(py::init<float, float>())
    .def(py::self + py::self)        // operator+
    .def(py::self - py::self)        // operator-
    .def(py::self * float())         // operator*(scalar)
    .def(py::self == py::self)       // operator==
    .def(py::self != py::self)       // operator!=
    .def(-py::self)                  // operator- (unary)
    .def("__getitem__", &Vector2::operator[])
    ;
```

### 5.7 动态属性

默认 pybind11 类不支持动态添加属性。启用方式：

```cpp
py::class_<Pet>(m, "Pet", py::dynamic_attr())
    .def(py::init<>())
    .def_readwrite("name", &Pet::name);
```

```python
p = example.Pet()
p.age = 2  # OK，动态添加
p.__dict__ # {'age': 2}
```

### 5.8 方法重载

使用 `static_cast` 消歧：

```cpp
struct Pet {
    void set(int age_) { age = age_; }
    void set(const std::string &name_) { name = name_; }
};

py::class_<Pet>(m, "Pet")
    .def("set", static_cast<void (Pet::*)(int)>(&Pet::set),
         "Set the pet's age")
    .def("set", static_cast<void (Pet::*)(const std::string &)>(&Pet::set),
         "Set the pet's name");
```

使用 `py::overload_cast`（C++14）：

```cpp
py::class_<Pet>(m, "Pet")
    .def("set", py::overload_cast<int>(&Pet::set), "Set age")
    .def("set", py::overload_cast<const std::string &>(&Pet::set), "Set name");
```

基于 const 的重载：

```cpp
py::class_<Widget>(m, "Widget")
   .def("foo_mutable", py::overload_cast<int, float>(&Widget::foo))
   .def("foo_const",   py::overload_cast<int, float>(&Widget::foo, py::const_));
```

### 5.9 枚举（pybind11 v3+）

```cpp
#include <pybind11/native_enum.h>

struct Pet {
    enum Kind { Dog = 0, Cat };
};

py::native_enum<Pet::Kind>(pet, "Kind", "enum.Enum")
    .value("Dog", Pet::Kind::Dog)
    .value("Cat", Pet::Kind::Cat)
    .export_values()
    .finalize();
```

---

## 6. 继承

### 6.1 单继承

```cpp
struct Pet {
    Pet(const std::string &name) : name(name) { }
    std::string name;
};

struct Dog : Pet {
    Dog(const std::string &name) : Pet(name) { }
    std::string bark() const { return "woof!"; }
};
```

**方法 1：通过模板参数指定 C++ 父类**

```cpp
py::class_<Pet>(m, "Pet")
   .def(py::init<const std::string &>())
   .def_readwrite("name", &Pet::name);

py::class_<Dog, Pet /* <- 指定 C++ 父类 */>(m, "Dog")
    .def(py::init<const std::string &>())
    .def("bark", &Dog::bark);
```

**方法 2：传递父类 `class_` 对象**

```cpp
py::class_<Pet> pet(m, "Pet");
pet.def(py::init<const std::string &>())
   .def_readwrite("name", &Pet::name);

py::class_<Dog>(m, "Dog", pet /* <- 指定 Python 父类 */)
    .def(py::init<const std::string &>())
    .def("bark", &Dog::bark);
```

### 6.2 多继承

```cpp
struct Base1 { int a; };
struct Base2 { int b; };
struct Derived : Base1, Base2 { int c; };

py::class_<Base1>(m, "Base1").def_readwrite("a", &Base1::a);
py::class_<Base2>(m, "Base2").def_readwrite("b", &Base2::b);

py::class_<Derived, Base1, Base2 /* 多个父类 */>(m, "Derived")
    .def(py::init<>())
    .def_readwrite("c", &Derived::c);
```

### 6.3 虚函数与 Python 重写

```cpp
class Animal {
public:
    virtual ~Animal() = default;
    virtual std::string sound() const { return "?"; }
};

class PyAnimal : public Animal {
public:
    using Animal::Animal;
    std::string sound() const override {
        PYBIND11_OVERRIDE_PURE(std::string, Animal, sound);
    }
};

py::class_<Animal, PyAnimal>(m, "Animal")
    .def(py::init<>())
    .def("sound", &Animal::sound);
```

Python 侧重写：
```python
class Dog(example.Animal):
    def sound(self):
        return "woof!"

d = Dog()
d.sound()  # 'woof!'
```

### 6.4 自动向下转型

当 C++ 类型有至少一个虚函数时，pybind11 自动识别为多态类型并执行自动向下转型：

```cpp
struct PolymorphicPet { virtual ~PolymorphicPet() = default; };
struct PolymorphicDog : PolymorphicPet {
    std::string bark() const { return "woof!"; }
};

py::class_<PolymorphicPet>(m, "PolymorphicPet");
py::class_<PolymorphicDog, PolymorphicPet>(m, "PolymorphicDog")
    .def(py::init<>())
    .def("bark", &PolymorphicDog::bark);

m.def("pet_store", []() {
    return std::unique_ptr<PolymorphicPet>(new PolymorphicDog);
});
```

```python
p = example.pet_store()
type(p)      # PolymorphicDog（自动向下转型）
p.bark()     # 'woof!'
```

---

## 7. STL 容器自动转换

pybind11 可自动转换大量 STL 容器，无需手动绑定。包含 `<pybind11/stl.h>` 即可启用：

```cpp
#include <pybind11/stl.h>
#include <pybind11/stl/filesystem.h>  // std::filesystem (C++17)
```

### 7.1 支持的容器

| C++ 类型 | Python 类型 |
|---------|-------------|
| `std::string` | `str` |
| `std::wstring` | `str` |
| `std::vector<T>` | `list` |
| `std::array<T, N>` | `list` |
| `std::deque<T>` | `list` |
| `std::list<T>` | `list` |
| `std::pair<T1, T2>` | `tuple` |
| `std::tuple<Ts...>` | `tuple` |
| `std::map<K, V>` | `dict` |
| `std::unordered_map<K, V>` | `dict` |
| `std::set<T>` | `set` |
| `std::unordered_set<T>` | `set` |
| `std::optional<T>` | `Optional[T]`（None 或 T） |
| `std::variant<Ts...>` | `Union[Ts...]` |
| `std::complex<T>` | `complex` |
| `std::filesystem::path` | `str` / `pathlib.Path` |

### 7.2 使用示例

```cpp
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <vector>
#include <map>
#include <optional>
#include <variant>

namespace py = pybind11;

std::vector<int> square_all(const std::vector<int>& input) {
    std::vector<int> result;
    for (int x : input) result.push_back(x * x);
    return result;
}

std::map<std::string, int> count_words(const std::vector<std::string>& words) {
    std::map<std::string, int> counts;
    for (const auto& w : words) counts[w]++;
    return counts;
}

std::optional<int> find_first_even(const std::vector<int>& nums) {
    for (int x : nums) if (x % 2 == 0) return x;
    return std::nullopt;
}

using Variant = std::variant<int, double, std::string>;
Variant process(Variant v) {
    if (std::holds_alternative<int>(v)) return std::get<int>(v) * 2;
    if (std::holds_alternative<double>(v)) return std::get<double>(v) * 2.0;
    return std::get<std::string>(v) + "!";
}

PYBIND11_MODULE(example, m) {
    m.def("square_all", &square_all);
    m.def("count_words", &count_words);
    m.def("find_first_even", &find_first_even);
    m.def("process", &process);
}
```

Python 调用：
```python
example.square_all([1, 2, 3])           # [1, 4, 9]
example.count_words(["a", "b", "a"])    # {'a': 2, 'b': 1}
example.find_first_even([1, 3, 4, 5])   # 4
example.find_first_even([1, 3, 5])      # None
example.process(42)                     # 84
example.process(3.14)                   # 6.28
example.process("hi")                   # 'hi!'
```

> **注意**: 类型转换会复制数据。对于大型容器，考虑使用 `py::object` 或自定义引用语义。

---

## 8. NumPy 数组集成

包含 `<pybind11/numpy.h>` 启用 NumPy 集成：

```cpp
#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>

namespace py = pybind11;
```

### 8.1 接收 NumPy 数组

```cpp
double sum_array(py::array_t<double> arr) {
    py::buffer_info buf = arr.request();
    double *ptr = static_cast<double *>(buf.ptr);
    double sum = 0;
    for (ssize_t i = 0; i < buf.size; ++i) {
        sum += ptr[i];
    }
    return sum;
}

m.def("sum_array", &sum_array);
```

### 8.2 零拷贝访问（推荐）

```cpp
py::array_t<double> add_one(py::array_t<double> input) {
    py::buffer_info buf = input.request();
    double *ptr = static_cast<double *>(buf.ptr);

    // 直接修改输入数组（零拷贝）
    for (ssize_t i = 0; i < buf.size; ++i) {
        ptr[i] += 1.0;
    }
    return input;
}
```

### 8.3 创建新数组

```cpp
py::array_t<double> create_arange(int n) {
    py::array_t<double> result(n);
    py::buffer_info buf = result.request();
    double *ptr = static_cast<double *>(buf.ptr);
    for (int i = 0; i < n; ++i) {
        ptr[i] = static_cast<double>(i);
    }
    return result;
}
```

### 8.4 多维数组

```cpp
py::array_t<double> matrix_transpose(py::array_t<double> matrix) {
    py::buffer_info buf = matrix.request();
    if (buf.ndim != 2) {
        throw std::runtime_error("Expected 2D array");
    }
    ssize_t rows = buf.shape[0];
    ssize_t cols = buf.shape[1];
    double *ptr = static_cast<double *>(buf.ptr);

    py::array_t<double> result({cols, rows});
    py::buffer_info res_buf = result.request();
    double *res_ptr = static_cast<double *>(res_buf.ptr);

    for (ssize_t i = 0; i < rows; ++i) {
        for (ssize_t j = 0; j < cols; ++j) {
            res_ptr[j * rows + i] = ptr[i * cols + j];
        }
    }
    return result;
}
```

### 8.5 类型约束与广播

```cpp
// 强制特定类型与维度
m.def("process_2d", [](py::array_t<double, py::array::c_style | py::array::forcecast> arr) {
    /* arr 保证是 C 连续的 double 数组 */
});

// 使用 py::array（不指定类型）
m.def("generic", [](py::array arr) { /* ... */ });
```

### 8.6 Python 调用

```python
import numpy as np
import example

arr = np.array([1.0, 2.0, 3.0])
example.sum_array(arr)              # 6.0
example.add_one(arr)                # arr 现在是 [2.0, 3.0, 4.0]
example.create_arange(5)            # array([0., 1., 2., 3., 4.])

mat = np.array([[1, 2], [3, 4]], dtype=float)
example.matrix_transpose(mat)       # array([[1., 3.], [2., 4.]])
```

---

## 9. Buffer Protocol

pybind11 支持通过 `py::buffer_protocol()` 暴露 C++ 数据结构为 Python 缓冲区：

```cpp
class Matrix {
public:
    Matrix(size_t rows, size_t cols) : rows_(rows), cols_(cols), data_(new float[rows * cols]) {}
    ~Matrix() { delete[] data_; }
    float* data() { return data_; }
    size_t rows() const { return rows_; }
    size_t cols() const { return cols_; }
private:
    size_t rows_, cols_;
    float* data_;
};

py::class_<Matrix>(m, "Matrix", py::buffer_protocol())
    .def(py::init<size_t, size_t>())
    .def_buffer([](Matrix &m) -> py::buffer_info {
        return py::buffer_info(
            m.data(),                          // 指向数据
            sizeof(float),                     // 元素大小
            py::format_descriptor<float>::format(), // 格式描述符
            2,                                  // 维度数
            { m.rows(), m.cols() },            // 形状
            { sizeof(float) * m.cols(),        // 步幅（字节）
              sizeof(float) }
        );
    });
```

Python 调用：
```python
import numpy as np
m = example.Matrix(3, 4)
arr = np.array(m, copy=False)  # 零拷贝视图
arr[0, 0] = 42.0
```

---

## 10. 异常与错误处理

### 10.1 内置 C++ 到 Python 异常翻译

| C++ 异常 | Python 异常 |
|---------|-------------|
| `std::exception` | `RuntimeError` |
| `std::bad_alloc` | `MemoryError` |
| `std::domain_error` | `ValueError` |
| `std::invalid_argument` | `ValueError` |
| `std::length_error` | `ValueError` |
| `std::out_of_range` | `IndexError` |
| `std::range_error` | `ValueError` |
| `std::overflow_error` | `OverflowError` |
| `pybind11::stop_iteration` | `StopIteration` |
| `pybind11::index_error` | `IndexError` |
| `pybind11::key_error` | `KeyError` |
| `pybind11::value_error` | `ValueError` |
| `pybind11::type_error` | `TypeError` |
| `pybind11::buffer_error` | `BufferError` |
| `pybind11::import_error` | `ImportError` |
| `pybind11::attribute_error` | `AttributeError` |
| 其他 | `RuntimeError` |

### 10.2 注册自定义异常翻译器

```cpp
// 简单注册：创建名为 PyExp 的 Python 异常类
py::register_exception<CppExp>(module, "PyExp");

// 指定基类
py::register_exception<CppExp>(module, "PyExp", PyExc_RuntimeError);

// 局部翻译器（仅对当前模块生效）
py::register_local_exception<CppExp>(module, "PyExp");

// 高级：自定义翻译逻辑
py::register_exception_translator([](std::exception_ptr p) {
    try {
        if (p) std::rethrow_exception(p);
    } catch (const MyCustomException &e) {
        py::set_error(PyExc_RuntimeError, e.what());
    } catch (const OtherException &e) {
        py::set_error(PyExc_ValueError, e.what());
    }
});
```

### 10.3 在 C++ 中处理 Python 异常

```cpp
try {
    auto file = py::module_::import("io").attr("open")("missing.txt", "r");
    auto text = file.attr("read")();
    file.attr("close")();
} catch (py::error_already_set &e) {
    if (e.matches(PyExc_FileNotFoundError)) {
        py::print("File not found");
    } else if (e.matches(PyExc_PermissionError)) {
        py::print("Permission denied");
    } else {
        throw;
    }
}
```

### 10.4 链式异常（raise from）

```cpp
try {
    py::eval("print(1 / 0)");
} catch (py::error_already_set &e) {
    py::raise_from(e, PyExc_RuntimeError, "could not divide by zero");
    throw py::error_already_set();
}
```

### 10.5 noexcept 函数中的异常处理

```cpp
void nonthrowing_func() noexcept(true) {
    try {
        // ...
    } catch (py::error_already_set &eas) {
        eas.discard_as_unraisable(__func__);
    } catch (const std::exception &e) {
        // 记录并丢弃 C++ 异常
    }
}
```

---

## 11. 回调与 Python 函数传递

### 11.1 接受 Python 可调用对象

```cpp
#include <pybind11/functional.h>

void run_callback(py::function callback) {
    callback(42, "hello");
}

m.def("run_callback", &run_callback);
```

Python 调用：
```python
def my_callback(num, text):
    print(f"Got {num} and {text}")

example.run_callback(my_callback)
```

### 11.2 使用 `std::function`

```cpp
#include <functional>
#include <pybind11/functional.h>

int apply_operation(int a, int b, std::function<int(int, int)> op) {
    return op(a, b);
}

m.def("apply_operation", &apply_operation);
```

```python
example.apply_operation(3, 4, lambda x, y: x + y)  # 7
example.apply_operation(3, 4, lambda x, y: x * y)  # 12
```

### 11.3 持有 Python 函数在 C++ 中

```cpp
class EventEmitter {
public:
    void on(std::string event, py::function callback) {
        callbacks_[event] = callback;
    }
    void emit(std::string event, py::object arg) {
        auto it = callbacks_.find(event);
        if (it != callbacks_.end()) {
            it->second(arg);
        }
    }
private:
    std::map<std::string, py::function> callbacks_;
};

py::class_<EventEmitter>(m, "EventEmitter")
    .def(py::init<>())
    .def("on", &EventEmitter::on)
    .def("emit", &EventEmitter::emit);
```

### 11.4 迭代器支持

```cpp
py::class_<Range>(m, "Range")
    .def(py::init<int, int>())
    .def("__iter__", [](Range &r) {
        return py::make_iterator(r.begin(), r.end());
    }, py::keep_alive<0, 1>());  // 保持 Range 在迭代器存活期间不被销毁
```

---

## 12. GIL 管理

### 12.1 释放 GIL（让其他 Python 线程运行）

```cpp
#include <pybind11/pybind11.h>

void heavy_computation() {
    py::gil_scoped_release release;  // 释放 GIL
    // 此处可安全执行 C++ 计算，其他 Python 线程可运行
    expensive_c_plus_plus_code();
    // release 析构时重新获取 GIL
}
```

### 12.2 在 C++ 线程中获取 GIL

```cpp
#include <thread>

void start_thread() {
    std::thread([]() {
        py::gil_scoped_acquire acquire;  // 获取 GIL
        py::print("Hello from C++ thread");
        // acquire 析构时释放 GIL
    }).detach();
}
```

### 12.3 在后台线程中回调 Python

```cpp
class AsyncWorker {
public:
    void start(py::function callback) {
        callback_ = std::move(callback);
        std::thread(&AsyncWorker::run, this).detach();
    }
private:
    void run() {
        // 后台计算（无需 GIL）
        int result = compute();
        // 回调 Python（需要 GIL）
        py::gil_scoped_acquire acquire;
        callback_(result);
    }
    int compute() { /* ... */ return 42; }
    py::function callback_;
};
```

### 12.4 模块级 GIL 声明

```cpp
// 声明模块不需要 GIL
PYBIND11_MODULE(example, m, py::mod_gil_not_used()) {
    // ...
}
```

---

## 13. 多线程

### 13.1 线程安全的模块

```cpp
// 声明模块使用 GIL（默认）
PYBIND11_MODULE(example, m) { /* ... */ }

// 声明模块不使用 GIL（free-threaded Python）
PYBIND11_MODULE(example, m, py::mod_gil_not_used()) { /* ... */ }
```

### 13.2 并行计算示例

```cpp
#include <thread>
#include <vector>

void parallel_process(py::array_t<double> arr) {
    py::buffer_info buf = arr.request();
    double *ptr = static_cast<double *>(buf.ptr);
    ssize_t n = buf.size;

    // 释放 GIL 允许 Python 线程运行
    py::gil_scoped_release release;

    unsigned int num_threads = std::thread::hardware_concurrency();
    std::vector<std::thread> threads;
    ssize_t chunk = n / num_threads;

    for (unsigned int t = 0; t < num_threads; ++t) {
        ssize_t start = t * chunk;
        ssize_t end = (t == num_threads - 1) ? n : start + chunk;
        threads.emplace_back([ptr, start, end]() {
            for (ssize_t i = start; i < end; ++i) {
                ptr[i] = std::sqrt(ptr[i]);
            }
        });
    }
    for (auto& th : threads) th.join();
}

m.def("parallel_process", &parallel_process);
```

---

## 14. 构建系统：CMake 集成

### 14.1 `pybind11_add_module` 函数

```cmake
pybind11_add_module(<name> [MODULE | SHARED] [EXCLUDE_FROM_ALL]
                    [NO_EXTRAS] [THIN_LTO] [OPT_SIZE] source1 [source2 ...])
```

| 参数 | 说明 |
|------|------|
| `MODULE` | 默认类型，创建 Python 专属模块 |
| `SHARED` | 创建传统动态库 |
| `EXCLUDE_FROM_ALL` | 从默认构建中移除 |
| `NO_EXTRAS` | 禁用 LTO 和符号裁剪（不推荐） |
| `THIN_LTO` | 优先使用 ThinLTO |
| `OPT_SIZE` | 启用基于大小的优化（减少约 25% 二进制大小） |

### 14.2 完整 CMakeLists.txt 示例

```cmake
cmake_minimum_required(VERSION 3.15...4.2)
project(my_qgis_plugin LANGUAGES CXX)

# C++ 标准
set(CMAKE_CXX_STANDARD 17 CACHE STRING "C++ version")
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# 使用现代 FindPython 模块
set(PYBIND11_FINDPYTHON ON)
find_package(pybind11 CONFIG REQUIRED)

# 主模块
pybind11_add_module(my_plugin
    src/bindings.cpp
    src/algorithm.cpp
    src/io.cpp
)

# 链接外部库
target_link_libraries(my_plugin PRIVATE
    ${GDAL_LIBRARY}
    ${GEOS_LIBRARY}
)

# 包含目录
target_include_directories(my_plugin PRIVATE
    ${GDAL_INCLUDE_DIR}
    ${GEOS_INCLUDE_DIR}
)

# 安装到 QGIS 插件目录
install(TARGETS my_plugin
    DESTINATION "${QGIS_PLUGIN_DIR}"
)
```

### 14.3 FindPython 模式

```cmake
find_package(Python 3.8 COMPONENTS Interpreter Development.Module REQUIRED)
find_package(pybind11 CONFIG REQUIRED)
pybind11_add_module(example example.cpp)
```

### 14.4 接口库目标

| 目标 | 说明 |
|------|------|
| `pybind11::headers` | 仅头文件 |
| `pybind11::pybind11` | Python 头文件 + headers |
| `pybind11::module` | 扩展模块所需的一切 |
| `pybind11::embed` | 嵌入解释器所需的一切 |
| `pybind11::lto` | 链接时优化 |
| `pybind11::windows_extras` | MSVC 的 `/bigobj` 和 `/mp` |
| `pybind11::opt_size` | 大小优化 |

### 14.5 嵌入 Python 解释器

```cmake
add_executable(my_app main.cpp)
target_link_libraries(my_app PRIVATE pybind11::embed)
```

### 14.6 跨平台手动编译

**Linux (GCC)**:
```bash
c++ -O3 -Wall -shared -std=c++17 -fPIC \
    $(python3 -m pybind11 --includes) \
    example.cpp \
    -o example$(python3-config --extension-suffix)
```

**macOS (Clang)**:
```bash
c++ -O3 -Wall -shared -std=c++17 -undefined dynamic_lookup \
    $(python3 -m pybind11 --includes) \
    example.cpp \
    -o example$(python3-config --extension-suffix)
```

**Windows (MSVC)**：建议使用 CMake，`pybind11_add_module` 自动处理所有标志。

### 14.7 文件扩展名

| 平台 | 扩展名 | 示例 |
|------|--------|------|
| Linux | `.so` | `example.cpython-311-x86_64-linux-gnu.so` |
| macOS | `.so` / `.dylib` | `example.cpython-311-darwin.so` |
| Windows | `.pyd` | `example.cp311-win_amd64.pyd` |

`python3-config --extension-suffix` 自动返回正确后缀，`pybind11_extension()` CMake 函数也自动处理。

### 14.8 重要：不要链接 libpython（Linux/macOS）

> 在 Linux 和 macOS 上，最好**有意地不链接** `libpython`。扩展库加载到 Python 进程时符号会被解析。这样插件可在同一 Python 版本的多个安装上工作。

---

## 15. QGIS 插件集成

### 15.1 项目结构

```
my_qgis_plugin/
├── CMakeLists.txt
├── metadata.txt
├── __init__.py
├── plugin.py              # Python 插件主代码
├── processing_provider.py # Processing 算法
├── ext/
│   └── pybind11/          # pybind11 子模块（可选）
├── cpp/
│   ├── bindings.cpp       # pybind11 绑定代码
│   ├── algorithm.cpp      # C++ 算法实现
│   └── algorithm.h
└── build/                 # 构建输出（不打包到 release ZIP）
```

### 15.2 构建脚本 `build_cpp.bat` / `build_cpp.sh`

```bash
#!/bin/bash
# 使用 QGIS 自带 Python 构建
QGIS_PYTHON="/usr/bin/python3"  # 或 OSGeo4W 的 python
QGIS_PREFIX="/usr"              # QGIS 安装前缀

mkdir -p build && cd build
cmake .. \
    -DPython_EXECUTABLE=$QGIS_PYTHON \
    -DCMAKE_PREFIX_PATH=$QGIS_PREFIX \
    -DCMAKE_BUILD_TYPE=Release
cmake --build . --config Release
cp my_plugin.*$($QGIS_PYTHON -c "import sys; print(sysconfig.get_config_var('EXT_SUFFIX'))") ../
```

### 15.3 Python 插件加载 C++ 模块

```python
# plugin.py
import os
import sys

# 将 C++ 模块目录添加到路径
CPP_MODULE_DIR = os.path.dirname(__file__)
if CPP_MODULE_DIR not in sys.path:
    sys.path.insert(0, CPP_MODULE_DIR)

try:
    from . import my_cpp_module  # 导入编译好的 .pyd/.so
except ImportError as e:
    # 提供纯 Python 回退实现
    import warnings
    warnings.warn(f"C++ acceleration not available: {e}")
    my_cpp_module = None


class MyAlgorithm:
    def process(self, features):
        if my_cpp_module is not None:
            # 使用 C++ 加速版本
            return my_cpp_module.process_features(features)
        else:
            # 纯 Python 回退
            return self._process_python(features)

    def _process_python(self, features):
        # 较慢的 Python 实现
        pass
```

### 15.4 平台特定注意事项

| 平台 | 编译器 | 目标 Python | 注意事项 |
|------|--------|-------------|---------|
| Windows | MSVC 2017+ | OSGeo4W Python | 必须使用与 QGIS 相同的 Python 版本和位数 |
| Linux | GCC 7+ | 系统 Python | 注意 manylinux 兼容性 |
| macOS | Clang | Homebrew/系统 Python | 注意 `-undefined dynamic_lookup` |

### 15.5 Release ZIP 排除规则

在 `metadata.txt` 或打包脚本中排除以下文件：

```
# 不要打包到 release ZIP 的文件
build/
extern/pybind11/
*.cpp
*.h
*.cxx
CMakeLists.txt
*.bat
*.sh
```

只保留编译后的二进制文件（`.pyd` / `.so`）和 Python 源码。

### 15.6 使用 `plugin_reloader` 调试

开发时可在 QGIS 中安装 Plugin Reloader 插件，避免每次修改 C++ 后重启 QGIS。

---

## 16. API 参考表

### 16.1 核心宏与函数

| API | 说明 |
|-----|------|
| `PYBIND11_MODULE(name, variable, ...)` | 定义 Python 模块 |
| `py::class_<T>(m, "Name")` | 创建类绑定 |
| `py::module_::def(name, func, ...)` | 绑定函数 |
| `py::mod_gil_not_used()` | 声明模块不使用 GIL |
| `py::init<Args...>()` | 绑定构造函数 |
| `py::arg("name")` | 命名参数 |
| `py::arg("name") = value` | 默认参数 |
| `py::overload_cast<Args...>` | 重载消歧（C++14） |
| `PYBIND11_OVERRIDE(ret_type, parent, name, ...)` | 重写虚函数 |
| `PYBIND11_OVERRIDE_PURE(ret_type, parent, name, ...)` | 重写纯虚函数 |
| `PYBIND11_OVERRIDE_NAME(ret_type, parent, py_name, name, ...)` | 重写并指定 Python 名称 |

### 16.2 类绑定方法

| 方法 | 说明 |
|------|------|
| `.def(py::init<...>())` | 构造函数 |
| `.def("name", &Class::method)` | 成员函数 |
| `.def_static("name", &Class::static_method)` | 静态函数 |
| `.def_readwrite("name", &Class::field)` | 读写字段 |
| `.def_readonly("name", &Class::field)` | 只读字段 |
| `.def_readwrite_static("name", &Class::static_field)` | 静态读写字段 |
| `.def_readonly_static("name", &Class::static_field)` | 静态只读字段 |
| `.def_property("name", getter, setter)` | 属性 |
| `.def_property_readonly("name", getter)` | 只读属性 |
| `.def_property_static("name", getter, setter)` | 静态属性 |
| `.def("__repr__", lambda)` | repr 方法 |
| `.def_buffer(lambda)` | Buffer protocol |

### 16.3 类型转换相关

| 头文件 | 说明 |
|--------|------|
| `pybind11/stl.h` | STL 容器转换 |
| `pybind11/stl/filesystem.h` | `std::filesystem::path` |
| `pybind11/numpy.h` | NumPy 数组 |
| `pybind11/functional.h` | `std::function` / Python 回调 |
| `pybind11/chrono.h` | `std::chrono` 类型 |
| `pybind11/complex.h` | `std::complex` |
| `pybind11/eigen.h` | Eigen 矩阵 |
| `pybind11/operators.h` | 运算符重载 |

### 16.4 GIL 与线程

| API | 说明 |
|-----|------|
| `py::gil_scoped_acquire acquire;` | 获取 GIL（RAII） |
| `py::gil_scoped_release release;` | 释放 GIL（RAII） |
| `py::mod_gil_not_used()` | 模块不使用 GIL |
| `py::call_guard<py::gil_scoped_release>()` | 函数调用时释放 GIL |

### 16.5 异常相关

| API | 说明 |
|-----|------|
| `py::register_exception<CppExp>(m, "PyExp")` | 注册异常翻译 |
| `py::register_local_exception<CppExp>(m, "PyExp")` | 局部异常翻译 |
| `py::register_exception_translator(fn)` | 自定义翻译器 |
| `py::set_error(type, message)` | 设置 Python 错误 |
| `py::error_already_set` | Python 异常的 C++ 包装 |
| `py::raise_from(e, type, msg)` | 链式异常 |

### 16.6 CMake 函数

| 函数 | 说明 |
|------|------|
| `pybind11_add_module(name src...)` | 创建 Python 扩展模块 |
| `pybind11_extension(target)` | 设置正确的扩展名 |
| `pybind11_strip(target)` | 裁剪符号 |
| `find_package(pybind11 CONFIG REQUIRED)` | 查找 pybind11 |

---

## 17. 跨库对照表

| 特性 | pybind11 | ctypes | Cython | SIP |
|------|----------|--------|--------|-----|
| **类型** | 仅头文件 C++ 库 | Python 标准库 | 编译器 + 库 | 代码生成器 |
| **学习曲线** | 中等（需懂 C++ 模板） | 低（纯 Python） | 中高（新语法） | 高（.sip 语法） |
| **C++ 支持** | 优秀（C++11+） | 无（仅 C ABI） | 优秀（C++11+） | 优秀（为 Qt 优化） |
| **STL 自动转换** | 内置 | 需手动 | 内置（libcpp） | 需手动（%MappedType） |
| **NumPy 集成** | 内置（`py::array_t`） | 需手动 | 内置（memoryviews） | 需手动 |
| **Qt 集成** | 一般 | 无 | 一般 | 最佳（PyQt 基础） |
| **虚函数重写** | 支持（`PYBIND11_OVERRIDE`） | N/A | 支持 | 支持 |
| **构建系统** | CMake / setuptools | 无需构建 | setup.py / pyproject.toml | sip-build / pyproject.toml |
| **二进制大小** | 中等 | N/A | 较大 | 中等 |
| **编译速度** | 快（仅头文件） | N/A | 慢（生成 C 代码） | 快 |
| **QGIS 适用性** | 通用算法绑定 | 简单 C 函数调用 | 性能关键代码 | Qt 类绑定 |
| **详细文档** | [cpp-bridge-pybind11.md](cpp-bridge-pybind11.md) | [cpp-bridge-ctypes.md](cpp-bridge-ctypes.md) | [cpp-bridge-cython.md](cpp-bridge-cython.md) | [cpp-bridge-sip.md](cpp-bridge-sip.md) |

---

## 18. 参考链接

### 18.1 官方资源

- **官方文档**: https://pybind11.readthedocs.io/en/stable/
- **GitHub 仓库**: https://github.com/pybind/pybind11
- **PyPI**: https://pypi.org/project/pybind11/

### 18.2 关键文档章节

- First steps: https://pybind11.readthedocs.io/en/stable/basics.html
- Object-oriented code: https://pybind11.readthedocs.io/en/stable/classes.html
- Type conversions: https://pybind11.readthedocs.io/en/stable/advanced/cast/index.html
- Exceptions: https://pybind11.readthedocs.io/en/stable/advanced/exceptions.html
- Build systems: https://pybind11.readthedocs.io/en/stable/compiling.html
- Embedding: https://pybind11.readthedocs.io/en/stable/advanced/embedding.html
- Threads: https://pybind11.readthedocs.io/en/stable/advanced/threads.html

### 18.3 示例仓库

- **python_example**: https://github.com/pybind/python_example （setuptools 构建）
- **cmake_example**: https://github.com/pybind/cmake_example （CMake 构建）
- **numpy_example**: https://github.com/pybind/numpy_example （NumPy 集成）

### 18.4 GitHub 源码链接（关键示例）

- PYBIND11_MODULE 宏: https://github.com/pybind/pybind11/blob/master/include/pybind11/detail/common.h
- 类绑定实现: https://github.com/pybind/pybind11/blob/master/include/pybind11/pybind11.h
- STL 转换: https://github.com/pybind/pybind11/blob/master/include/pybind11/stl.h
- NumPy 集成: https://github.com/pybind/pybind11/blob/master/include/pybind11/numpy.h
- 异常处理: https://github.com/pybind/pybind11/blob/master/include/pybind11/pybind11.h

### 18.5 QGIS 相关

- QGIS C++ API 文档: https://api.qgis.org/api/
- PyQGIS 文档: https://api.qgis.org/pyqgis/
- QGIS 插件开发指南: https://docs.qgis.org/testing/en/docs/pyqgis_developer_cookbook/
