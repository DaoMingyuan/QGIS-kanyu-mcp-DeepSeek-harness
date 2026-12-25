# SIP — C++/Python 桥接 API 完整指南（QGIS/PyQt 底层技术）

> **版本覆盖**: SIP 6.x（6.8+ 至 6.15.3），ABI v12/v13
> **官方文档**: https://python-sip.readthedocs.io/en/latest/
> **GitHub 仓库**: https://github.com/Python-SIP/sip
> **适用场景**: QGIS 插件中需要绑定 Qt 重型 C++ 类库时使用（PyQt/PyQGIS 的底层基础）

---

## 目录

1. [SIP 简介与 PyQGIS 关系](#1-sip-简介与-pyqgis-关系)
2. [安装](#2-安装)
3. [.sip 规范文件语法](#3-sip-规范文件语法)
4. [模块/类/方法声明](#4-模块类方法声明)
5. [类型映射](#5-类型映射)
6. [指令（Directives）](#6-指令directives)
7. [手写代码块](#7-手写代码块)
8. [条件编译（%Feature / %If）](#8-条件编译)
9. [使用 pyqt-builder / sip-build 构建](#9-使用-pyqt-builder--sip-build-构建)
10. [pyproject.toml 配置](#10-pyprojecttoml-配置)
11. [QGIS 中 SIP 的使用](#11-qgis-中-sip-的使用)
12. [完整示例](#12-完整示例)
13. [API 参考表](#13-api-参考表)
14. [与 pybind11 对比](#14-与-pybind11-对比)
15. [跨库对照表](#15-跨库对照表)
16. [参考链接](#16-参考链接)

---

## 1. SIP 简介与 PyQGIS 关系

### 1.1 SIP 是什么

**SIP** 是一个用于为 C/C++ 库创建 Python 绑定的**代码生成器**。它通过读取 `.sip` 规范文件来生成相应的 C/C++ 代码，从而实现 Python 与 C/C++ 之间的互操作。

SIP 是 **PyQt 的底层基础工具** —— PyQt 正是利用 SIP 将 Qt C++ 库封装为 Python 可用的模块。**PyQGIS 则基于 PyQt 构建，因此也间接依赖 SIP**。

### 1.2 SIP 与 pybind11 的本质区别

| 特性 | SIP | pybind11 |
|------|-----|----------|
| **工作方式** | 代码生成器（生成 C++ 代码） | 仅头文件库（模板元编程） |
| **规范文件** | `.sip` 文件描述接口 | 直接在 C++ 中写绑定 |
| **Qt 集成** | 最佳（PyQt 基础） | 一般 |
| **学习曲线** | 高（需学 .sip 语法） | 中等 |
| **适用场景** | Qt 重型绑定 | 通用 C++ 绑定 |

### 1.3 SIP 的核心价值

- **PyQt/PySide 的基础**: 所有 Qt 类的 Python 绑定都基于 SIP
- **PyQGIS 的依赖**: QGIS 的 Python 接口通过 PyQt 间接依赖 SIP
- **成熟的工具链**: 完整的构建系统（`sip-build`、`sip-install`、`sip-wheel`）
- **丰富的指令系统**: 60+ 指令覆盖代码注入、类型转换、条件编译

### 1.4 版本信息

| 组件 | 当前版本 |
|------|---------|
| SIP 构建工具 | 6.15.3 |
| sip 模块 ABI v13 | 13.12.0 |
| sip 模块 ABI v12 | 12.19.0 |

### 1.5 适用场景

- **推荐使用**: 需要绑定 Qt C++ 类库
- **推荐使用**: 需要 PyQGIS 风格的 Python 绑定
- **推荐使用**: 需要与其他 SIP 绑定（如 PyQt）互操作
- **不推荐使用**: 通用 C++ 绑定（考虑 pybind11）
- **不推荐使用**: 简单 C 函数调用（考虑 ctypes）

---

## 2. 安装

### 2.1 安装 SIP 工具

```bash
# 基础安装
pip install sip

# 安装特定版本
pip install "sip>=6.8,<7"
```

### 2.2 安装 pyqt-builder

```bash
# PyQt 项目构建器
pip install pyqt-builder

# 同时安装 sip 和 pyqt-builder
pip install sip pyqt-builder
```

### 2.3 验证安装

```bash
# 检查 sip-build 版本
sip-build --version

# 检查 sip 模块
python -c "import sip; print(sip.SIP_VERSION_STR)"
```

### 2.4 版本常量

```python
import sip
print(sip.SIP_VERSION)     # 整数版本号
print(sip.SIP_VERSION_STR)  # 字符串版本号
```

### 2.5 平台支持

| 平台 | 支持 | 备注 |
|------|------|------|
| Windows | 是 | MSVC 2017+ |
| Linux | 是 | GCC 7+ |
| macOS | 是 | Clang |

---

## 3. .sip 规范文件语法

### 3.1 基本结构

一个 `.sip` 文件由一系列声明和指令组成，以分号 `;` 结尾，块结构用 `%End` 标记结束。

```
// 注释（C/C++ 风格）

%Module(name=MyModule, language="C++")

// 导入其他模块
%Import QtCore/QtCoremod.sip

// 包含其他 .sip 文件
%Include myclass.sip

class MyClass {
public:
    MyClass();
    ~MyClass();

    int getValue() const;
    void setValue(int value /PyName=value/);
};
```

### 3.2 语法约定

| 元素 | 说明 |
|------|------|
| `//` 或 `/* */` | 注释 |
| `;` | 声明结束符 |
| `%End` | 块结束标记 |
| `{}` | 代码块 |
| `/Annotation/` | 注解（附加到声明） |
| `%Directive` | 指令 |

### 3.3 附加说明（Annotations）

注解用 `/` 包裹，附加到声明后，用于精细控制绑定行为：

```
void function(int arg /Encoding="UTF-8"/);
int getValue() const /PyName=get_value/;
```

### 3.4 变长参数

```
void function(SIP_PYTUPLE args);
%MethodCode
    // 处理可变参数
%End
```

---

## 4. 模块/类/方法声明

### 4.1 模块声明

```
%Module name=MyModule

// 带选项的模块声明
%Module(name=MyModule, language="C++",
        all_raise_py_exception=True,
        call_super_init=True,
        keyword_arguments="Optional",
        use_argument_names=True)
```

**模块选项**:

| 选项 | 说明 |
|------|------|
| `name` | 模块名（可含点号表示包） |
| `language` | `"C++"`（默认）或 `"C"` |
| `all_raise_py_exception` | 所有函数都抛 Python 异常 |
| `call_super_init` | 自动调用父类 `__init__()` |
| `keyword_arguments` | 关键字参数支持级别 |
| `use_argument_names` | 使用真实参数名 |
| `use_limited_api` | 使用 PEP 384 有限 API |

### 4.2 类声明

```
class MyClass : public BaseClass {
public:
    MyClass();
    MyClass(int value);
    ~MyClass();

    int getValue() const;
    void setValue(int value);

    virtual void process();
    static int create();

private:
    int m_value;
};
```

### 4.3 方法声明

```
class Calculator {
public:
    // 普通方法
    int add(int a, int b);

    // const 方法
    int getValue() const;

    // 虚方法
    virtual void process();

    // 纯虚方法
    virtual void hook() = 0;

    // 静态方法
    static Calculator* create();

    // 返回引用
    const std::string& name() const;

    // 返回指针
    Data* getData();
};
```

### 4.4 注解示例

```
class MyClass {
public:
    // 重命名 Python 方法
    int getValue() const /PyName=get_value/;

    // 禁止关键字参数
    void setValue(int value /NoKeywordArgument/);

    // 自动转换为 Python 属性
    %Property(name=value, get=getValue, set=setValue)

    // 传输所有权给 C++
    void setData(Data* data /Transfer/);

    // 传输所有权给 Python
    Data* takeData() /TransferBack/;

    // 共享所有权
    Data* shareData() /GetWrapper/;
};
```

---

## 5. 类型映射

### 5.1 自动类型映射

SIP 自动处理基本 C++ 类型到 Python 类型的映射：

| C++ 类型 | Python 类型 |
|---------|-------------|
| `bool` | `bool` |
| `char` | `str`（长度1） |
| `signed char` | `int` |
| `short` | `int` |
| `int` | `int` |
| `long` | `int` |
| `long long` | `int` |
| `float` | `float` |
| `double` | `float` |
| `char*` | `bytes` / `str` |
| `std::string` | `str` |
| `void*` | `sip.voidptr` |
| `T*` | 包装的 Python 对象 |
| `T&` | 包装的 Python 对象 |
| `enum` | `int` 或 `enum.Enum` |

### 5.2 `%MappedType` — 自定义类型映射

定义 C 或 C++ 类型与 Python 类型之间的自动映射：

```
template<Type *>
%MappedType QList
{
%TypeHeaderCode
#include <qlist.h>
%End

%ConvertToTypeCode
    // Python -> C++
    if (sipIsErr == NULL) {
        if (!PyList_Check(sipPy))
            return 0;
        for (int i = 0; i < PyList_GET_SIZE(sipPy); ++i)
            if (!sipCanConvertToType(PyList_GET_ITEM(sipPy, i),
                                     sipType_Type, 0))
                return 0;
        return 1;
    }

    QList<Type *> *ql = new QList<Type *>;
    for (int i = 0; i < PyList_GET_SIZE(sipPy); ++i) {
        Type *t = reinterpret_cast<Type *>(sipConvertToType(
                                            PyList_GET_ITEM(sipPy, i),
                                            sipType_Type, 0, 0, 0,
                                            sipIsErr));
        if (*sipIsErr) {
            delete ql;
            return 0;
        }
        ql->append(t);
    }
    *sipCppPtr = ql;
    return sipGetState(sipTransferObj);
%End

%ConvertFromTypeCode
    // C++ -> Python
    PyObject *l;
    if ((l = PyList_New(sipCpp->size())) == NULL)
        return NULL;

    for (int i = 0; i < sipCpp->size(); ++i) {
        Type *t = sipCpp->at(i);
        PyObject *tobj;
        if ((tobj = sipConvertFromType(t, sipType_Type, sipTransferObj)) == NULL) {
            Py_DECREF(l);
            return NULL;
        }
        PyList_SET_ITEM(l, i, tobj);
    }
    return l;
%End
};
```

### 5.3 类型映射子指令

| 子指令 | 说明 |
|--------|------|
| `%TypeHeaderCode` | 类型库接口（包含头文件） |
| `%ConvertToTypeCode` | Python → C++ 转换 |
| `%ConvertFromTypeCode` | C++ → Python 转换 |
| `%ReleaseCode` | 释放映射类型实例 |
| `%TypeCode` | 附加代码（工具函数） |

---

## 6. 指令（Directives）

### 6.1 核心指令

#### `%Module` — 声明模块

```
%Module PyQt5.QtCore

%Module(name=MyModule, language="C++")
{
    %AutoPyName(remove_leading="Q")
}
```

#### `%Import` — 导入其他模块

```
%Import QtCore/QtCoremod.sip
```

搜索顺序：
1. 直接打开 `name`
2. 在 `name` 前加上当前规范文件所在目录
3. 在 `name` 前加上 `pyproject.toml` 中 `sip-include-dirs` 指定的每个目录

#### `%Include` — 包含其他文件

```
%Include qwidget.sip

// 带可选参数
%Include(name=filename, optional=True)
```

#### `%MappedType` — 映射类型

见 [5.2 节](#52-mappedtype--自定义类型映射)。

#### `%Property` — 定义属性

```
class Klass {
public:
    int get_count() const;
    void set_count();

    %Property(name=count, get=get_count, set=set_count)
};
```

#### `%Exception` — 定义异常

```
// 映射 std::exception 到新 Python 异常
%Exception std::exception(SIP_Exception) /PyName=StdException/
{
%TypeHeaderCode
#include <exception>
%End
%RaiseCode
    const char *detail = sipExceptionRef.what();
    SIP_BLOCK_THREADS
    PyErr_SetString(sipException_std_exception, detail);
    SIP_UNBLOCK_THREADS
%End
};

// 将 std::out_of_range 转换为标准 Python IndexError
%Exception std::out_of_range
{
%TypeHeaderCode
#include <stdexcept>
%End
%RaiseCode
    const char *detail = sipExceptionRef.what();
    SIP_BLOCK_THREADS
    PyErr_SetString(PyExc_IndexError, detail);
    SIP_UNBLOCK_THREADS
%End
};
```

### 6.2 代码注入指令

| 指令 | 用途 |
|------|------|
| `%MethodCode` | 替换方法体内的默认调用代码 |
| `%PreMethodCode` | 在方法体之前注入代码 |
| `%AccessCode` | 访问代码 |
| `%GetCode` | 属性 getter 代码 |
| `%SetCode` | 属性 setter 代码 |
| `%ReleaseCode` | 释放代码 |
| `%TypeCode` | 类型级代码（工具函数） |
| `%TypeHeaderCode` | 类型头文件代码 |
| `%UnitCode` | 编译单元代码 |
| `%UnitPostIncludeCode` | 包含后代码 |
| `%ModuleCode` | 模块级代码 |
| `%ModuleHeaderCode` | 模块头文件代码 |
| `%ExportedHeaderCode` | 导出头文件代码 |
| `%InitialisationCode` | 初始化代码 |
| `%PreInitialisationCode` | 预初始化代码 |
| `%PostInitialisationCode` | 后初始化代码 |
| `%FinalisationCode` | 终结代码 |
| `%InstanceCode` | 实例代码 |
| `%VirtualCallCode` | 虚函数调用代码 |
| `%VirtualCatcherCode` | 虚函数捕获代码 |
| `%VirtualErrorHandler` | 虚函数错误处理器 |

### 6.3 其他重要指令

| 指令 | 用途 |
|------|------|
| `%Copying` | 复制声明 |
| `%License` | 许可证声明 |
| `%DefaultEncoding` | 默认编码 |
| `%DefaultDocstringFormat` | 默认文档字符串格式 |
| `%DefaultMetatype` | 默认元类型 |
| `%DefaultSupertype` | 默认超类型 |
| `%Docstring` | 文档字符串 |
| `%Extract` | 提取代码 |
| `%End` | 指令块结束标记 |
| `%MinimumABIVersion` | 最小 ABI 版本 |
| `%SipModuleConfiguration` | SIP 模块配置 |
| `%AutoPyName` | 自动 Python 命名 |
| `%HideNamespace` | 隐藏命名空间 |

---

## 7. 手写代码块

### 7.1 `%MethodCode` — 最常用的手写代码

作为全局函数、类方法、运算符、构造函数或析构函数规范的一部分，用于指定手写代码来替代通常生成的对被包装函数的调用。

**可用变量**:

| 变量 | 说明 |
|------|------|
| `a0`, `a1` 等 | 每个 Python 签名参数对应的变量 |
| `a0Wrapper` 等 | 指定 `GetWrapper` 注解时可用的包装对象 |
| `sipCpp` | 指向结构体或类实例的指针 |
| `sipError` | 错误状态（`sipErrorContinue` / `sipErrorFail`） |
| `sipIsErr` | 错误标志 |
| `sipRes` | 返回结果 |
| `sipSelf` | 包装结构体或类实例的 Python 对象 |
| `sipSelfWasArg` | 是否显式传递 `self` 作为第一个参数 |

**完整示例**:

```
class Klass {
public:
    virtual int foo(SIP_PYTUPLE);
%MethodCode
    // The C++ API takes a 2 element array of integers but passing a
    // two element tuple is more Pythonic.

    int iarr[2];

    if (PyArg_ParseTuple(a0, "ii", &iarr[0], &iarr[1])) {
        Py_BEGIN_ALLOW_THREADS
        sipRes = sipSelfWasArg ? sipCpp->Klass::foo(iarr)
                               : sipCpp->foo(iarr);
        Py_END_ALLOW_THREADS
    } else {
        // PyArg_ParseTuple() will have raised the exception.
        sipIsErr = 1;
    }
%End
};
```

### 7.2 `%PostInitialisationCode` — 模块初始化末尾代码

```
%PostInitialisationCode
    // 此代码在模块首次导入且所有其他初始化完成后执行
    PyModule_AddObject(sipModule, "version", PyUnicode_FromString("1.0"));
%End
```

**可用变量**:
- `sipModule`: `Py_InitModule()` 返回的模块对象
- `sipModuleDict`: 模块字典对象

### 7.3 `%TypeCode` — 类型级代码

```
class Klass {
%TypeCode
// Print an instance on stderr for debugging purposes.
static void dump_klass(const Klass *k) {
    fprintf(stderr, "Klass %s at %p\n", k->name(), k);
}
%End

    // 类的其余规范
};
```

### 7.4 `%ConvertFromTypeCode` — C++ → Python

```
%ConvertFromTypeCode
    PyObject *l;

    if ((l = PyList_New(sipCpp->size())) == NULL)
        return NULL;

    for (int i = 0; i < sipCpp->size(); ++i) {
        QWidget *w = sipCpp->at(i);
        PyObject *wobj;

        if ((wobj = sipConvertFromType(w, sipType_QWidget, sipTransferObj)) == NULL) {
            Py_DECREF(l);
            return NULL;
        }
        PyList_SET_ITEM(l, i, wobj);
    }
    return l;
%End
```

**可用变量**:
- `sipCpp`: 指向要转换的 C/C++ 实例的指针
- `sipTransferObj`: 指定返回对象的所有权变更

### 7.5 `%ConvertToTypeCode` — Python → C++

```
%ConvertToTypeCode
    // 类型检查
    if (!sipIsErr) {
        return PyList_Check(sipPy);
    }

    // 执行转换
    QList<QPoint> *ql = new QList<QPoint>;
    for (int i = 0; i < PyList_GET_SIZE(sipPy); ++i) {
        QPoint *qp;
        int state;
        qp = reinterpret_cast<QPoint *>(sipForceConvertToType(
            PyList_GET_ITEM(sipPy, i),
            sipType_QPoint, 0, SIP_NOT_NONE, &state, sipIsErr));

        if (*sipIsErr) {
            sipReleaseType(qp, sipType_QPoint, state);
            delete ql;
            return 0;
        }
        ql->append(*qp);
        sipReleaseType(qp, sipType_QPoint, state);
    }
    *sipCppPtr = ql;
    return sipGetState(sipTransferObj);
%End
```

**可用变量**:
- `sipIsErr`: 若为 `NULL` 则仅做类型检查；否则执行转换
- `sipPy`: 要转换的 Python 对象
- `sipCppPtr`: 返回映射类型实例地址的指针
- `sipTransferObj`: 所有权变更指定

**返回标志**:
- `SIP_TEMPORARY`: 返回的实例是临时的
- `SIP_DERIVED_CLASS`: 返回的实例类型是派生类
- `SIP_USER`: 可由映射类型转换器返回的标志

---

## 8. 条件编译

### 8.1 `%Feature` — 声明特性

特性之间相互独立——任意特性组合都可以被启用或禁用。**默认所有特性都是启用的**。

```
%Feature FOO_SUPPORT

%If (FOO_SUPPORT)
void foo();
%End
```

如果特性被启用，SIP 会自动生成对应的 C 预处理符号 `SIP_FEATURE_FOO_SUPPORT`。

### 8.2 `%If` — 条件处理

与特性（`%Feature`）、平台（`%Platforms`）和版本（`%Timeline`）配合使用。

**语法**:
```
%If (expression)
    specification
%End
```

**表达式可以是**:
- `ored-qualifiers`: 限定符的或运算（`||`）
- `qualifier`: `[!][feature | platform]`
- `range`: `[version] - [version]`（从下界到上界，不含上界）

**完整示例**:
```
%Feature SUPPORT_FOO
%Platforms {WIN32_PLATFORM POSIX_PLATFORM MACOS_PLATFORM}
%Timeline {V1_0 V1_1 V2_0 V3_0}

%If (!SUPPORT_FOO)
    // 当 SUPPORT_FOO 特性被禁用时处理
%End

%If (POSIX_PLATFORM || MACOS_PLATFORM)
    // 当 POSIX_PLATFORM 或 MACOS_PLATFORM 平台启用时处理
%End

%If (V1_0 - V2_0)
    // 当 V1_0 或 V1_1 启用时处理
%End

%If (V2_0 - )
    // 当 V2_0 或 V3_0 启用时处理
%End

%If (SIP_5_1_0 - )
    // SIP v5.1.0 及以后版本处理
%End

%If ( - )
    // 总是处理
%End
```

> **注意**: 逻辑"与"只能通过嵌套 `%If` 指令实现。

### 8.3 `%Platforms` — 定义平台

```
%Platforms {WIN32_PLATFORM POSIX_PLATFORM MACOS_PLATFORM}
```

### 8.4 `%Timeline` — 定义版本时间线

```
%Timeline {V1_0 V1_1 V2_0 V3_0}
```

---

## 9. 使用 pyqt-builder / sip-build 构建

### 9.1 SIP 命令行工具

| 工具 | 用途 |
|------|------|
| `sip-build` | 构建绑定 |
| `sip-install` | 安装绑定 |
| `sip-wheel` | 构建 wheel 包 |
| `sip-sdist` | 构建源码分发包 |
| `sip-distinfo` | 生成 distinfo |
| `sip-module` | 模块相关操作 |

### 9.2 基本构建流程

```bash
# 在包含 pyproject.toml 的目录中执行
sip-build

# 构建并安装
sip-install

# 构建 wheel 包
sip-wheel
```

### 9.3 构建选项

```bash
# 指定目标目录
sip-build --target-dir /path/to/install

# 禁用进度消息
sip-build --quiet

# 启用详细输出
sip-build --verbose

# 指定 ABI 版本
sip-build --abi-version v13

# 禁用编译（仅生成代码）
sip-build --no-compile
```

### 9.4 构建输出

构建完成后，生成的文件位于 `build-dir`（默认为 `build`）目录：

```
build/
├── mymodule/               # 生成的 Python 包
│   ├── __init__.py
│   ├── mymodule.so         # 编译后的扩展模块
│   └── mymodule.pyi        # 类型提示存根（可选）
└── ...
```

---

## 10. pyproject.toml 配置

### 10.1 配置节概览

| 节 | 说明 |
|----|------|
| `[build-system]` | 构建系统配置（PEP 518） |
| `[tool.sip]` | 整个构建系统配置 |
| `[tool.sip.builder]` | 构建器配置 |
| `[tool.sip.metadata]` | 项目元数据（已弃用，用 `[project]`） |
| `[tool.sip.project]` | 项目整体配置 |
| `[tool.sip.bindings.name]` | 绑定配置（每个绑定一节） |

### 10.2 `[build-system]` 节

```toml
[build-system]
requires = ["sip >=5, <6"]
build-backend = "sipbuild.api"
```

### 10.3 `[tool.sip.metadata]` 节（已弃用）

> 自版本 6.8 起弃用，应使用 PEP 621 定义的 `[project]` 节替代。

```toml
[tool.sip.metadata]
name = "myexample"                           # 必须指定
version = "1.0.0"
requires-python = ">=3.7"
description-file = "DESCRIPTION.rst"
```

### 10.4 `[tool.sip.project]` 节

完整配置选项：

| 键 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `abi-version` | 字符串 | — | sip 模块 ABI 版本 |
| `api-dir` | 字符串 | — | QScintilla .api 文件目录 |
| `bindings-factory` | 可调用 | `Bindings` | 绑定工厂 |
| `build-dir` | 字符串 | — | 生成文件存放目录 |
| `build-tag` | 字符串 | — | wheel 名称构建标签 |
| `builder-factory` | 可调用 | `SetuptoolsBuilder` | 构建器工厂 |
| `compile` | 布尔 | `true` | 是否编译生成代码 |
| `console-scripts` | 列表 | — | 控制台脚本入口点 |
| `disable` | 列表 | — | 禁用的绑定列表 |
| `dunder-init` | 布尔 | `false` | 是否安装 `__init__.py` |
| `distinfo` | 布尔 | `true` | 是否创建 .dist-info 目录 |
| `enable` | 列表 | — | 启用的绑定列表 |
| `gui-scripts` | 列表 | — | GUI 脚本入口点 |
| `manylinux` | 布尔 | `true` | manylinux 平台标签支持 |
| `minimum-glibc-version` | 2元组 | `(2, 5)` | 最低 GLIBC 版本 |
| `minimum-macos-version` | 2元组 | — | 最低 macOS 版本 |
| `name` | 字符串 | — | 项目名称 |
| `py-debug` | 布尔 | 自动 | 使用 Python 调试构建 |
| `py-include-dir` | 字符串 | 自动 | Python.h 目录 |
| `py-platform` | 字符串 | 自动 | 目标 Python 平台 |
| `quiet` | 布尔 | `false` | 禁用进度消息 |
| `scripts-dir` | 字符串 | 自动 | 脚本安装目录 |
| `sip-files-dir` | 字符串 | pyproject.toml 目录 | .sip 文件目录 |
| `sip-include-dirs` | 列表 | — | 额外 .sip 搜索目录 |
| `sip-module` | 字符串 | — | sip 模块完全限定包名 |
| `target-dir` | 字符串 | site-packages | 安装目标目录 |
| `verbose` | 布尔 | `false` | 详细进度消息 |
| `version-info` | 布尔 | `true` | 生成代码包含 SIP 版本引用 |
| `wheel-includes` | 列表 | — | 包含在 wheel 中的文件 |

### 10.5 `[tool.sip.bindings.name]` 节

| 键 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `concatenate` | 数值 | 每个类一个文件 | 合并为 N 个源文件 |
| `debug` | 布尔 | `false` | 调试符号构建 |
| `define-macros` | 列表 | — | `#define` 宏列表 |
| `disabled-features` | 列表 | — | 禁用的 `%Feature` 标签 |
| `docstrings` | 布尔 | `true` | 生成文档字符串 |
| `exceptions` | 布尔 | `false` | 启用 C++ 异常支持 |
| `extra-compile-args` | 列表 | — | 额外编译器参数 |
| `extra-link-args` | 列表 | — | 额外链接器参数 |
| `extra-objects` | 列表 | — | 额外编译对象文件 |
| `generate-extracts` | 列表 | — | 提取列表 |
| `headers` | 列表 | — | 额外头文件 |
| `include-dirs` | 列表 | — | 额外头文件搜索目录 |
| `internal` | 布尔 | `false` | 内部绑定 |
| `libraries` | 列表 | — | 链接的库列表 |
| `library-dirs` | 列表 | — | 额外库搜索目录 |
| `pep484-pyi` | 布尔 | `false` | 生成 PEP 484 类型提示存根 |
| `protected-is-public` | 布尔 | 非 Windows: `true` | 将 protected 重定义为 public |
| `release-gil` | 布尔 | `false` | 始终释放 GIL |
| `static` | 布尔 | `false` | 构建为静态库 |
| `sip-file` | 字符串 | name.sip | .sip 规范文件名 |
| `source-suffix` | 字符串 | .cpp | 生成源文件扩展名 |
| `sources` | 列表 | — | 额外 C/C++ 源文件 |
| `tags` | 列表 | — | `%Platforms` 和 `%Timeline` 标签 |
| `tracing` | 布尔 | `false` | 生成跟踪调试语句 |

### 10.6 完整 pyproject.toml 示例

```toml
# [build-system] 节 - 构建系统配置 (PEP 518)
[build-system]
requires = ["sip >=6, <7"]
build-backend = "sipbuild.api"

# [tool.sip.metadata] 节 - 项目元数据（已弃用，建议用 [project]）
[tool.sip.metadata]
name = "myexample"
version = "1.0.0"
requires-python = ">=3.7"
description-file = "DESCRIPTION.rst"

# [tool.sip.project] 节 - 项目整体配置
[tool.sip.project]
sip-module = "myexample.sip"
sip-files-dir = "src"
build-dir = "build"
compile = true
manylinux = true
verbose = false

# [tool.sip.bindings.core] 节 - 核心绑定配置
[tool.sip.bindings.core]
sip-file = "src/core/core.sip"
include-dirs = ["/usr/local/include/mylib"]
headers = ["src/core/custom_helper.h"]
libraries = ["mylib"]
library-dirs = ["/usr/local/lib"]
sources = ["src/core/custom.cpp"]

# 启用 C++ 异常支持
exceptions = true
# 生成 PEP 484 类型提示存根
pep484-pyi = true
```

---

## 11. QGIS 中 SIP 的使用

### 11.1 QGIS 如何使用 SIP

QGIS 使用 SIP 将其 C++ API 暴露为 Python 接口（PyQGIS）。主要机制：

1. **CMake 配置**: QGIS 的 `CMakeLists.txt` 使用 SIP 宏生成绑定
2. **.sip 文件**: QGIS 源码中有 `.sip` 文件描述 Python 接口
3. **PyQt 依赖**: PyQGIS 基于 PyQt，间接依赖 SIP

### 11.2 QGIS CMake 集成（简要说明）

QGIS 的 CMake 配置使用以下宏处理 SIP：

```cmake
# QGIS 使用 SIP 的典型 CMake 配置（简化）
include(PyQtMacros)

# 生成 SIP 绑定
set(PYQGIS_CORE_SRCS
    core/qgsproject.sip
    core/qgsvectorlayer.sip
    # ...
)

add_sip_python_module(pyqgis.core core
    ${PYQGIS_CORE_SRCS}
    core/qgis.sip
)
```

### 11.3 QGIS .sip 文件示例

QGIS 源码中的 `.sip` 文件示例（简化）：

```
class QgsProject : QObject {
%TypeHeaderCode
#include <qgsproject.h>
%End

public:
    QgsProject(QObject *parent /TransferThis/ = 0);
    ~QgsProject();

    static QgsProject *instance();

    void setTitle(const QString &title);
    QString title() const;

    bool read(const QString &filename);

    QgsMapLayer *mapLayer(const QString &layerId) const;

signals:
    void layersAdded(const QList<QgsMapLayer *> &layers);
    void layerWasAdded(QgsMapLayer *layer /Transfer/);
};
```

### 11.4 QGIS GitHub 链接

- **QGIS 仓库**: https://github.com/qgis/QGIS
- **QGIS CMakeLists.txt**: https://github.com/qgis/QGIS/blob/master/CMakeLists.txt
- **QGIS SIP 文件目录**: https://github.com/qgis/QGIS/tree/master/python
- **PyQGIS 文档**: https://api.qgis.org/pyqgis/

### 11.5 在 QGIS 插件开发中使用 SIP

通常 QGIS 插件开发者**不需要直接使用 SIP**，因为：
1. PyQGIS 已经提供了完整的 QGIS API 绑定
2. PyQt 已经提供了完整的 Qt API 绑定

但如果需要绑定**自定义 C++ Qt 类**，则需要使用 SIP：

```toml
# pyproject.toml
[build-system]
requires = ["sip >=6, <7", "PyQt-builder"]
build-backend = "sipbuild.api"

[tool.sip.project]
sip-module = "myplugin.sip"
sip-files-dir = "sip"

[tool.sip.bindings.myplugin]
sip-file = "sip/myplugin.sip"
include-dirs = ["/usr/include/qt", "/usr/include/qgis"]
libraries = ["Qt5Core", "Qt5Widgets", "qgis_core"]
```

---

## 12. 完整示例

### 12.1 项目结构

```
my_sip_project/
├── pyproject.toml
├── src/
│   └── mymodule.sip          # SIP 规范文件
├── cpp/
│   ├── calculator.h          # C++ 头文件
│   └── calculator.cpp        # C++ 实现
└── build/                    # 构建输出（自动生成）
```

### 12.2 C++ 代码

**`cpp/calculator.h`**:
```cpp
#ifndef CALCULATOR_H
#define CALCULATOR_H

#include <string>
#include <vector>
#include <stdexcept>

class Calculator {
public:
    Calculator();
    ~Calculator();

    int add(int a, int b);
    double divide(int a, int b);  // 可能抛出 std::runtime_error

    std::vector<int> range(int start, int end);

    static Calculator* create();

private:
    std::string m_name;
};

#endif
```

**`cpp/calculator.cpp`**:
```cpp
#include "calculator.h"

Calculator::Calculator() : m_name("default") {}
Calculator::~Calculator() {}

int Calculator::add(int a, int b) {
    return a + b;
}

double Calculator::divide(int a, int b) {
    if (b == 0) {
        throw std::runtime_error("Division by zero");
    }
    return static_cast<double>(a) / b;
}

std::vector<int> Calculator::range(int start, int end) {
    std::vector<int> result;
    for (int i = start; i < end; ++i) {
        result.push_back(i);
    }
    return result;
}

Calculator* Calculator::create() {
    return new Calculator();
}
```

### 12.3 SIP 规范文件

**`src/mymodule.sip`**:
```
// 定义模块
%Module(name=mymodule, language="C++")

// 包含头文件
%TypeHeaderCode
#include "calculator.h"
%End

// 映射 std::vector<int> 到 Python list
%MappedType std::vector<int>
{
%TypeHeaderCode
#include <vector>
%End

%ConvertToTypeCode
    if (sipIsErr == NULL) {
        return PyList_Check(sipPy);
    }

    std::vector<int> *v = new std::vector<int>;
    for (int i = 0; i < PyList_GET_SIZE(sipPy); ++i) {
        v->push_back(PyLong_AsLong(PyList_GET_ITEM(sipPy, i)));
    }
    *sipCppPtr = v;
    return sipGetState(sipTransferObj);
%End

%ConvertFromTypeCode
    PyObject *l = PyList_New(sipCpp->size());
    if (!l) return NULL;
    for (size_t i = 0; i < sipCpp->size(); ++i) {
        PyList_SET_ITEM(l, i, PyLong_FromLong((*sipCpp)[i]));
    }
    return l;
%End
};

// 映射 std::runtime_error 到 Python RuntimeError
%Exception std::runtime_error
{
%TypeHeaderCode
#include <stdexcept>
%End
%RaiseCode
    SIP_BLOCK_THREADS
    PyErr_SetString(PyExc_RuntimeError, sipExceptionRef.what());
    SIP_UNBLOCK_THREADS
%End
};

// 包装 Calculator 类
class Calculator {
public:
    Calculator();
    ~Calculator();

    int add(int a, int b);
    double divide(int a, int b);

    std::vector<int> range(int start, int end);

    static Calculator* create() /Factory/;
};
```

### 12.4 pyproject.toml

```toml
[build-system]
requires = ["sip >=6, <7"]
build-backend = "sipbuild.api"

[tool.sip.metadata]
name = "mymodule"
version = "1.0.0"

[tool.sip.project]
sip-files-dir = "src"
build-dir = "build"

[tool.sip.bindings.mymodule]
sip-file = "src/mymodule.sip"
include-dirs = ["cpp"]
sources = ["cpp/calculator.cpp"]
exceptions = true
```

### 12.5 构建与安装

```bash
# 构建
sip-build

# 安装
sip-install

# 或构建 wheel
sip-wheel
```

### 12.6 Python 使用

```python
import mymodule

calc = mymodule.Calculator()

# 普通方法
print(calc.add(3, 4))           # 7
print(calc.divide(10, 3))       # 3.333...

# 异常处理
try:
    calc.divide(10, 0)
except RuntimeError as e:
    print(f"Error: {e}")        # Error: Division by zero

# 返回 vector（自动转换为 list）
print(calc.range(0, 5))         # [0, 1, 2, 3, 4]

# 静态工厂方法
calc2 = mymodule.Calculator.create()
```

---

## 13. API 参考表

### 13.1 核心指令

| 指令 | 说明 |
|------|------|
| `%Module` | 声明模块名称及属性 |
| `%Import` | 导入其他模块规范 |
| `%Include` | 包含其他文件内容 |
| `%MappedType` | 定义 C/C++ 与 Python 类型映射 |
| `%Property` | 定义 Python 属性 |
| `%Exception` | 定义/映射 Python 异常 |
| `%Feature` | 声明特性用于条件处理 |
| `%If` | 条件控制规范部分是否处理 |
| `%Platforms` | 定义平台标识符 |
| `%Timeline` | 定义版本时间线 |

### 13.2 代码注入指令

| 指令 | 用途 |
|------|------|
| `%MethodCode` | 替换方法体内的默认调用代码 |
| `%PreMethodCode` | 方法体之前注入代码 |
| `%AccessCode` | 访问代码 |
| `%GetCode` | 属性 getter 代码 |
| `%SetCode` | 属性 setter 代码 |
| `%ReleaseCode` | 释放代码 |
| `%TypeCode` | 类型级代码（工具函数） |
| `%TypeHeaderCode` | 类型头文件代码 |
| `%UnitCode` | 编译单元代码 |
| `%ModuleCode` | 模块级代码 |
| `%ModuleHeaderCode` | 模块头文件代码 |
| `%InitialisationCode` | 初始化代码 |
| `%PreInitialisationCode` | 预初始化代码 |
| `%PostInitialisationCode` | 后初始化代码 |
| `%FinalisationCode` | 终结代码 |
| `%VirtualCallCode` | 虚函数调用代码 |
| `%VirtualCatcherCode` | 虚函数捕获代码 |
| `%VirtualErrorHandler` | 虚函数错误处理器 |

### 13.3 类型转换指令

| 指令 | 说明 |
|------|------|
| `%ConvertFromTypeCode` | C/C++ → Python 转换代码 |
| `%ConvertToTypeCode` | Python → C/C++ 转换代码 |

### 13.4 `%MethodCode` 可用变量

| 变量 | 说明 |
|------|------|
| `a0`, `a1` 等 | 参数变量 |
| `a0Wrapper` 等 | 包装对象（指定 `GetWrapper` 时） |
| `sipCpp` | 类实例指针 |
| `sipError` | 错误状态 |
| `sipIsErr` | 错误标志 |
| `sipRes` | 返回结果 |
| `sipSelf` | Python 对象 |
| `sipSelfWasArg` | 是否显式传递 self |

### 13.5 `%ConvertToTypeCode` 返回标志

| 标志 | 说明 |
|------|------|
| `SIP_TEMPORARY` | 返回的实例是临时的 |
| `SIP_DERIVED_CLASS` | 返回的实例是派生类 |
| `SIP_USER` | 用户自定义标志 |

### 13.6 模块选项

| 选项 | 说明 |
|------|------|
| `name` | 模块名 |
| `language` | `"C++"` 或 `"C"` |
| `all_raise_py_exception` | 所有函数抛 Python 异常 |
| `call_super_init` | 自动调用父类 `__init__()` |
| `keyword_arguments` | 关键字参数支持级别 |
| `use_argument_names` | 使用真实参数名 |
| `use_limited_api` | 使用 PEP 384 有限 API |

### 13.7 命令行工具

| 工具 | 用途 |
|------|------|
| `sip-build` | 构建绑定 |
| `sip-install` | 安装绑定 |
| `sip-wheel` | 构建 wheel 包 |
| `sip-sdist` | 构建源码分发包 |
| `sip-distinfo` | 生成 distinfo |
| `sip-module` | 模块操作 |

### 13.8 常用注解

| 注解 | 说明 |
|------|------|
| `/PyName=name/` | 重命名 Python 方法 |
| `/Transfer/` | 传输所有权给 C++ |
| `/TransferBack/` | 传输所有权给 Python |
| `/Factory/` | 工厂方法（传输所有权给 Python） |
| `/NoKeywordArgument/` | 禁止关键字参数 |
| `/Encoding="UTF-8"/` | 字符串编码 |
| `/GetWrapper/` | 生成包装对象 |
| `/HoldReference/` | 持有引用防止垃圾回收 |

---

## 14. 与 pybind11 对比

| 特性 | SIP | pybind11 |
|------|-----|----------|
| **类型** | 代码生成器 | 仅头文件 C++ 库 |
| **工作方式** | 生成 C++ 代码 | 模板元编程 |
| **规范文件** | `.sip` 文件 | 直接在 C++ 中写绑定 |
| **Qt 集成** | 最佳（PyQt 基础） | 一般 |
| **学习曲线** | 高（需学 .sip 语法） | 中等 |
| **C++ 模板** | 支持 | 优秀 |
| **STL 转换** | 需手动（%MappedType） | 自动 |
| **NumPy 集成** | 需手动 | 内置（`py::array_t`） |
| **异常翻译** | 手动（%Exception） | 自动 |
| **虚函数重写** | 支持 | 支持（`PYBIND11_OVERRIDE`） |
| **构建系统** | sip-build / pyproject.toml | CMake |
| **文档生成** | 支持生成 .pyi 存根 | 支持生成 docstring |
| **成熟度** | 非常成熟（PyQt 使用） | 成熟 |
| **适用场景** | Qt 重型绑定 | 通用 C++ 绑定 |

### 何时使用 SIP

- 需要绑定 Qt C++ 类库
- 需要 PyQt 风格的 Python 绑定
- 需要与其他 SIP 绑定互操作
- 需要生成类型提示存根（.pyi）

### 何时使用 pybind11

- 需要绑定非 Qt 的 C++ 库
- 需要 STL 容器自动转换
- 需要 NumPy 数组集成
- 团队更熟悉 C++ 而非 .sip 语法
- 需要更简单的构建流程

---

## 15. 跨库对照表

| 特性 | pybind11 | ctypes | Cython | SIP |
|------|----------|--------|--------|-----|
| **类型** | 仅头文件 C++ 库 | Python 标准库 | 编译器 + 库 | 代码生成器 |
| **学习曲线** | 中等 | 低 | 中高 | 高 |
| **C++ 支持** | 优秀 | 无（仅 C ABI） | 优秀 | 优秀 |
| **Qt 集成** | 一般 | 无 | 一般 | 最佳（PyQt 基础） |
| **STL 自动转换** | 内置 | 需手动 | 内置（libcpp） | 需手动（%MappedType） |
| **NumPy 集成** | 内置 | 需手动 | 内置 | 需手动 |
| **异常翻译** | 自动 | 手动错误码 | 自动（except +） | 手动（%Exception） |
| **虚函数重写** | 支持 | 不支持 | 间接 | 支持 |
| **构建系统** | CMake | 无需构建 | setup.py | sip-build |
| **二进制大小** | 中等 | N/A | 较大 | 中等 |
| **QGIS 适用性** | 通用算法绑定 | 简单 C 函数 | 性能优化 | Qt 类绑定（PyQGIS 基础） |
| **详细文档** | [cpp-bridge-pybind11.md](cpp-bridge-pybind11.md) | [cpp-bridge-ctypes.md](cpp-bridge-ctypes.md) | [cpp-bridge-cython.md](cpp-bridge-cython.md) | [cpp-bridge-sip.md](cpp-bridge-sip.md) |

---

## 16. 参考链接

### 16.1 官方资源

- **SIP 官方文档**: https://python-sip.readthedocs.io/en/latest/
- **GitHub 仓库**: https://github.com/Python-SIP/sip
- **PyPI**: https://pypi.org/project/sip/
- **pyqt-builder PyPI**: https://pypi.org/project/PyQt-builder/

### 16.2 关键文档章节

- Introduction: https://python-sip.readthedocs.io/en/latest/introduction.html
- Specification Files: https://python-sip.readthedocs.io/en/latest/specification_files/index.html
- Directives: https://python-sip.readthedocs.io/en/latest/directives.html
- Annotations: https://python-sip.readthedocs.io/en/latest/annotations.html
- pyproject.toml Reference: https://python-sip.readthedocs.io/en/latest/pyproject_toml.html
- Command Line Tools: https://python-sip.readthedocs.io/en/latest/command_line_tools.html
- Examples: https://python-sip.readthedocs.io/en/latest/examples.html

### 16.3 GitHub 源码链接

- SIP 主仓库: https://github.com/Python-SIP/sip
- SIP README: https://github.com/Python-SIP/sip/blob/master/README.md
- 文档源码: https://github.com/Python-SIP/sip/tree/master/docs
- 示例代码: https://github.com/Python-SIP/sip/tree/master/docs/examples

### 16.4 PyQt 与 PyQGIS 相关

- **PyQt GitHub**: https://github.com/pyqt/python-qt5
- **PyQt 文档**: https://www.riverbankcomputing.com/static/Docs/PyQt5/
- **QGIS GitHub**: https://github.com/qgis/QGIS
- **PyQGIS 文档**: https://api.qgis.org/pyqgis/
- **QGIS SIP 文件**: https://github.com/qgis/QGIS/tree/master/python
- **QGIS CMakeLists.txt**: https://github.com/qgis/QGIS/blob/master/CMakeLists.txt

### 16.5 版本信息

- **SIP Release Notes**: https://python-sip.readthedocs.io/en/latest/release_notes.html
- **最新版本**: 6.15.3
- **ABI v13**: 13.12.0
- **ABI v12**: 12.19.0

### 16.6 其他资源

- **SIP C API**: https://python-sip.readthedocs.io/en/latest/c_api.html
- **ABI 版本管理**: https://python-sip.readthedocs.io/en/latest/abi_versions.html
- **对象所有权**: https://python-sip.readthedocs.io/en/latest/objects.html
- **GIL 处理**: https://python-sip.readthedocs.io/en/latest/gil.html
