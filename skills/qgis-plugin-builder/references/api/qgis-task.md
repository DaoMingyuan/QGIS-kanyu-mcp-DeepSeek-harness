# QgsTask — 后台任务 API 参考

> 来源：QGIS Python API 3.44 — [QgsTask](https://qgis.org/pyqgis/3.44/core/QgsTask.html) + [PyQGIS Cookbook — Tasks](https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/tasks.html)
> GitHub 源码：[src/core/qgstaskmanager.h](https://github.com/qgis/QGIS/blob/master/src/core/qgstaskmanager.h) — 类定义

## 概述

用于在后台线程执行耗时操作的抽象基类，避免阻塞 UI。

## ⚠️ 关键线程安全规则

> **任何后台任务（无论创建方式）都绝不能使用主线程上的 QObject**，例如：
> - 禁止访问 `QgsVectorLayer`、`QgsProject`
> - 禁止创建或操作 GUI 组件（QWidget 等）
> - 必须在任务启动前**复制**所需数据
> - `context` 和 `feedback` 对象的生命周期必须至少与任务一样长

## Flag 标志

| 标志 | 值 | 说明 |
|------|----|------|
| `CanCancel` | 2 | 任务可以被用户取消 |
| `CancelWithoutPrompt` | 4 | 取消时不弹出确认提示 |
| `Hidden` | 8 | 在 UI 中隐藏任务 |
| `Silent` | 16 | 静默执行，不显示进度 |

## TaskStatus 状态

| 状态 | 值 | 说明 |
|------|----|------|
| `Queued` | 0 | 已排队 |
| `OnHold` | 1 | 暂停中 |
| `Running` | 2 | 运行中 |
| `Complete` | 3 | 已完成 |
| `Terminated` | 4 | 已终止 |

## 三种创建方式

### 方式一：子类化 QgsTask（最灵活）

```python
from qgis.core import QgsTask, QgsMessageLog, Qgis

class MyTask(QgsTask):
    def __init__(self, description):
        super().__init__(description, QgsTask.CanCancel)
        self.result_data = None

    def run(self):
        """后台线程中执行 — 禁止使用主线程 QObject"""
        total = 100
        for i in range(total):
            if self.isCanceled():
                return False
            # ... 执行耗时操作 ...
            self.setProgress(int(i / total * 100))
        self.result_data = "processing result"
        return True  # 返回 True=成功, False=失败

    def finished(self, result):
        """主线程中调用 — 可安全操作 GUI"""
        if result:
            iface.messageBar().pushSuccess("完成", "任务成功")
        else:
            iface.messageBar().pushWarning("失败", "任务被取消或失败")

    def cancel(self):
        QgsMessageLog.logMessage("任务已取消", "MyPlugin", Qgis.Info)
        super().cancel()

# 添加到全局任务管理器
QgsApplication.taskManager().addTask(MyTask("My Background Task"))
```

### 方式二：从函数创建（简洁）

```python
def heavy_function(task, wait_time):
    """第一个参数是 QgsTask 实例"""
    for i in range(100):
        if task.isCanceled():
            return None
        task.setProgress(i)
        # ... 耗时操作 ...
    return {"result": "done", "iterations": 100}

def on_finished(exception, result=None):
    """exception=None 表示成功, result 是函数返回值"""
    if exception is None:
        iface.messageBar().pushSuccess("完成", str(result))
    else:
        iface.messageBar().pushCritical("错误", str(exception))

task = QgsTask.fromFunction(
    'heavy function',
    heavy_function,
    on_finished=on_finished,
    wait_time=5    # 额外关键字参数
)
QgsApplication.taskManager().addTask(task)
```

### 方式三：从 Processing 算法创建

```python
from qgis.core import (
    QgsProcessingAlgRunnerTask,
    QgsProcessingContext,
    QgsProcessingFeedback,
    QgsProject,
    QgsApplication,
)

# context 和 feedback 必须比 task 生命周期更长
context = QgsProcessingContext()
context.setProject(QgsProject.instance())
feedback = QgsProcessingFeedback()

params = {
    'EXTENT': '0.0,10.0,40,50 [EPSG:4326]',
    'MIN_DISTANCE': 0.0,
    'POINTS_NUMBER': 50000,
    'OUTPUT': 'memory:My random points'
}

alg = QgsApplication.processingRegistry().algorithmById('qgis:randompointsinextent')
task = QgsProcessingAlgRunnerTask(alg, params, context, feedback)
task.executed.connect(lambda ctx, success, results: (
    QgsProject.instance().addMapLayer(ctx.takeResultLayer(results['OUTPUT']))
    if success else None
))
QgsApplication.taskManager().addTask(task)
```

## 子任务依赖

```python
long_task = MyTask("long task", 20)
short_task = MyTask("short task", 10)
mini_task = MyTask("mini task", 5)
sub_task = MyTask("sub task", 5)

# sub_task 依赖 mini_task 和 long_task 完成后才能开始
short_task.addSubTask(sub_task, [mini_task, long_task])

# 子任务依赖关系选项
# SubTaskIndependent = 0    子任务独立于父任务（默认）
# ParentDependsOnSubTask = 1  父任务等待子任务完成

QgsApplication.taskManager().addTask(long_task)
QgsApplication.taskManager().addTask(short_task)
QgsApplication.taskManager().addTask(mini_task)
```

## 图层依赖

```python
task.setDependentLayers([layer1, layer2])
# 如果这些图层即将被移除，任务将自动取消
```

## 任务暂停与恢复

```python
task.hold()     # 暂停排队中的任务
task.unhold()   # 恢复暂停的任务
```

## 进度与状态

| 方法 | 签名 | 说明 |
|------|------|------|
| `setProgress()` | `(progress: float)` | 设置进度（0.0-100.0） |
| `isCanceled()` | `→ bool` | 任务是否应终止 |
| `progress()` | `→ float` | 获取当前进度 |
| `status()` | `→ TaskStatus` | 获取任务状态 |
| `elapsedTime()` | `→ int` | 已运行时间（毫秒） |

## 信号

| 信号 | 参数 | 说明 |
|------|------|------|
| `begun` | — | 任务开始 |
| `progressChanged` | `(float)` | 进度变化 |
| `statusChanged` | `(int)` | 状态变化 |
| `taskCompleted` | — | 任务成功完成 |
| `taskTerminated` | — | 任务非正常终止（取消/错误） |

## QgsTask 内置子类

| 子类 | 说明 |
|------|------|
| `QgsProcessingAlgRunnerTask` | 后台运行 Processing 算法 |
| `QgsVectorFileWriterTask` | 后台保存矢量文件 |
| `QgsRasterFileWriterTask` | 后台保存栅格文件 |
| `QgsMapRendererTask` | 后台渲染地图到图像 |
| `QgsNetworkContentFetcherTask` | 后台 HTTP 请求 |
| `QgsCopyFileTask` | 后台复制文件 |
| `QgsProxyProgressTask` | 代理进度报告外壳 |
