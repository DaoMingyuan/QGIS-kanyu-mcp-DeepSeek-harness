# QgsFeedback (C++ API Reference)

> **QGIS 3.34.0-Prizren** | core library | Header: `qgsfeedback.h`

## 类用途

`QgsFeedback` 是用于在工作线程中运行的操作的**取消反馈基类**。它提供了取消操作、报告进度（百分比 0-100）和报告已处理对象计数的能力。该类可直接使用，也可被子类化以扩展功能（例如报告预览数据）。主线程通过调用 `cancel()` 请求取消，工作线程通过轮询 `isCanceled()` 或连接 `canceled()` 信号来响应。自 QGIS 3.0 引入。

## 继承链

```
QObject
  └── QgsFeedback
        └── QgsProcessingFeedback  (processing 库)
```

## GitHub 源文件

- 头文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsfeedback.h
- 源文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsfeedback.cpp
- API 文档: https://api.qgis.org/api/3.34/classQgsFeedback.html

## 关键设计说明

当 `cancel()` 被调用时，内部代码有两种方式检查取消状态：

1. **事件循环方式**: 如果工作线程使用事件循环（例如网络通信），代码可以通过队列连接到 `canceled()` 信号，并在其槽函数中处理取消。
2. **轮询方式**: 如果工作线程不使用事件循环，可以定期轮询 `isCanceled()` 方法查看操作是否应取消。

该类**应在主线程中创建和销毁**。对于地图渲染，对象可在 `QgsMapLayerRenderer` 子类的构造函数中创建，并通过 `QgsMapLayerRenderer::feedback()` 方法访问。当地图渲染作业被取消时，所有图层反馈对象的 `cancel()` 方法都会被调用。

## 重要公共方法（完整 C++ 签名）

### 构造函数

```cpp
QgsFeedback(QObject *parent = nullptr);
```
构造反馈对象。

### 取消相关方法

```cpp
bool isCanceled() const;
```
告知操作是否已被取消。工作线程应定期调用此方法检查取消状态。

```cpp
void cancel();  // public slot
```
告知内部例程当前操作应被取消。**此方法应由主线程调用**。

### 进度相关方法

```cpp
double progress() const;
```
返回反馈对象报告的当前进度。返回值为百分比，范围 0-100。

```cpp
void setProgress(double progress);
```
设置反馈对象的当前进度。`progress` 参数为百分比，有效值范围 0-100。自 QGIS 3.0。

### 已处理计数相关方法（自 QGIS 3.24）

```cpp
unsigned long long processedCount() const;
```
返回反馈对象报告的当前已处理对象计数。返回值为无符号长整型，从 0 开始。

```cpp
void setProcessedCount(unsigned long long processedCount);
```
设置反馈对象的当前已处理对象计数。`processedCount` 参数为无符号长整型，从 0 开始。

## 关键信号

### `canceled()`
```cpp
void canceled();
```
当 `cancel()` 被调用时发射。内部例程如果使用事件循环，可连接到此信号处理取消。

### `progressChanged(double)`
```cpp
void progressChanged(double progress);
```
当反馈对象报告进度变化时发射。`progress` 参数为百分比，范围 0-100。自 QGIS 3.0。

### `processedCountChanged(unsigned long long)`
```cpp
void processedCountChanged(unsigned long long processedCount);
```
当反馈对象报告已处理对象数量变化时发射。`processedCount` 参数为无符号长整型，从 0 开始。自 QGIS 3.24。

## 完整方法列表

| 方法 | 类型 | 签名 |
|------|------|------|
| `QgsFeedback()` | 构造函数 | `QgsFeedback(QObject *parent = nullptr)` |
| `isCanceled()` | const | `bool isCanceled() const` |
| `progress()` | const | `double progress() const` |
| `processedCount()` | const | `unsigned long long processedCount() const` |
| `setProgress()` | 设置器 | `void setProgress(double progress)` |
| `setProcessedCount()` | 设置器 | `void setProcessedCount(unsigned long long processedCount)` |
| `cancel()` | public slot | `void cancel()` |
| `canceled` | signal | `void canceled()` |
| `progressChanged` | signal | `void progressChanged(double progress)` |
| `processedCountChanged` | signal | `void processedCountChanged(unsigned long long processedCount)` |

## C++ 代码示例

### 示例 1：在长任务中使用 QgsFeedback

```cpp
#include <qgsfeedback.h>
#include <qgsvectorlayer.h>

void processFeatures(QgsVectorLayer *layer)
{
    QgsFeedback feedback;

    // 主线程中连接进度信号（例如更新进度条）
    QObject::connect(&feedback, &QgsFeedback::progressChanged,
                     [](double progress) {
                         qDebug() << "Progress:" << progress << "%";
                     });

    // 连接取消信号
    QObject::connect(&feedback, &QgsFeedback::canceled,
                     []() { qDebug() << "Cancellation requested"; });

    // 模拟处理要素
    long long total = layer->featureCount();
    long long i = 0;
    QgsFeatureIterator it = layer->getFeatures();
    QgsFeature feat;

    while (it.nextFeature(feat)) {
        // 定期检查取消状态
        if (feedback.isCanceled()) {
            qDebug() << "Processing canceled by user";
            break;
        }

        // 处理要素...
        // ...

        // 更新进度
        feedback.setProgress(100.0 * i++ / total);
    }

    feedback.setProgress(100.0);
    qDebug() << "Processing complete";
}
```

### 示例 2：跨线程取消

```cpp
#include <qgsfeedback.h>
#include <QThread>
#include <QTimer>

class WorkerThread : public QThread
{
public:
    WorkerThread(QgsFeedback *feedback) : mFeedback(feedback) {}

    void run() override
    {
        for (int i = 0; i < 1000000; ++i) {
            if (mFeedback->isCanceled()) {
                return;  // 响应取消
            }
            // 执行工作...
            if (i % 10000 == 0) {
                mFeedback->setProgress(100.0 * i / 1000000);
            }
        }
    }

private:
    QgsFeedback *mFeedback;
};

// 主线程使用
QgsFeedback *feedback = new QgsFeedback();
WorkerThread *worker = new WorkerThread(feedback);

// 5秒后自动取消
QTimer::singleShot(5000, [feedback]() { feedback->cancel(); });

worker->start();
```

### 示例 3：使用 processedCount（自 3.24）

```cpp
QgsFeedback feedback;

// 连接 processedCountChanged 信号
QObject::connect(&feedback, &QgsFeedback::processedCountChanged,
                 [](unsigned long long count) {
                     qDebug() << "Processed:" << count << "features";
                 });

// 处理并报告计数
for (int i = 0; i < 1000; ++i) {
    if (feedback.isCanceled()) break;
    // 处理要素...
    feedback.setProcessedCount(i + 1);
}
```

## 使用模式总结

| 使用场景 | 推荐方式 |
|----------|----------|
| **轮询取消**（非事件循环线程） | 定期调用 `isCanceled()` |
| **信号取消**（事件循环线程） | 连接 `canceled()` 信号 |
| **报告进度** | 调用 `setProgress(double)`，监听 `progressChanged(double)` |
| **报告已处理计数** | 调用 `setProcessedCount(ull)`，监听 `processedCountChanged(ull)` |
| **地图渲染** | 通过 `QgsMapLayerRenderer::feedback()` 访问 |
| **处理算法** | 通过 `QgsProcessingFeedback`（子类）使用 |

## 交叉引用

- `QgsProcessingFeedback` — Processing 框架的反馈子类
- `QgsProcessingAlgorithm` — 使用 feedback 的处理算法基类
- `QgsMapLayerRenderer` — 持有 feedback 的地图渲染器基类
- `QgsFeedback` — 本类（进度/取消反馈）
- `QObject` — Qt 父类

## 说明

> **当在遵循 qgis-plugin-builder 架构的 C++ 核心库中使用此类时**，请记住 C++ 核心库**不应**依赖 QGIS 头文件 —— 这些参考用于理解 QGIS 内部实现或用于特殊深度集成场景。`QgsFeedback` 是 QGIS 中所有长任务取消/进度报告的标准机制，应在主线程创建，工作线程通过 `isCanceled()` 轮询或 `canceled()` 信号响应取消请求。

