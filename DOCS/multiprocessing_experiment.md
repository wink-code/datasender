# Multiprocessing 实验记录 — df_OresFeed / multiproc_test

日期: 2025-11-10
作者: （自动生成）

## 1. 目的
简要记录在 `multiproc_test.py` 中使用 `concurrent.futures.ProcessPoolExecutor` 进行并行时遇到的问题、根因分析、已做的修复以及后续建议，供以后复盘与学习。

## 2. 环境
- 操作系统: Windows
- Python: （现场运行的是 Python 3.13）
- 工作区路径: `d:\workspace\data_sender`
- 相关文件:
  - `read_and_send_data.py` — 数据结构、生成器 `gen_row_to_json` 的定义
  - `multiproc_test.py` — 测试脚本（已修改）

## 3. 复现步骤（简要）
在 PowerShell/VS Code 终端运行：

```powershell
python "d:\workspace\data_sender\multiproc_test.py"
```

最初行为：无法在主终端看到预期的子进程输出（或子进程立即终止、没有反馈）。

## 4. 观察到的症状与错误
- 子进程没有输出或很快终止。
- 复现时看到的错误样例：
  - AttributeError: Can't get attribute 'send_by_column' on <module '__mp_main__' ...>
  - 可能的 pickling / TypeError 相关异常（在尝试把 generator 或含复杂对象传递到子进程时）
  - 子进程被“abruptly terminated while the future was running or pending"（进程池中任务异常终止）

## 5. 根因分析
1. Generator 不可序列化（不可 picklable）
   - 原始代码在主进程中创建了生成器对象（`df_OresFeed.gen_row_to_json(column)`），并把生成器对象直接作为参数传给子进程。ProcessPoolExecutor（在 Windows 上使用 spawn 模式）会尝试 pickle 参数来在进程间传递，generator 与闭包/包含 DataFrame 的对象通常无法被 pickle，导致提交失败或子进程异常退出。

2. 在 `if __name__ == '__main__'` 或函数内部定义 worker
   - 在 Windows 的 spawn 启动模式下，子进程会 import 主模块以取得要执行的函数对象。如果 worker 函数（例如 `send_by_column`）定义在 `if __name__ == '__main__'` 块内或以闭包形式存在，子进程导入模块时无法找到该名称，从而出现 `AttributeError: Can't get attribute '...'.`。

3. 子进程的 stdout/异常显示
   - 当子进程正常运行并 print 时，输出会流回到 VS Code / PowerShell 终端并可见。但如果子进程崩溃或在 spawn/import 阶段失败（如函数不可导入、pickle 失败），就不会看到预期输出。

## 6. 已采取的修复（代码改动要点）
1. 不在主进程创建 generator：
   - 旧：在主进程中创建 generator 列表并将 generator 作为参数提交到 executor。
   - 新：在主进程只传递 picklable 的标识（例如字符型 `column` 名称），并让每个 worker 在子进程内重新创建 generator（`df_OresFeed.gen_row_to_json(column)`)。

2. 把 worker 定义为模块顶层函数：
   - 将 `send_by_column` 提升到模块顶层（不是在 `if __name__ == '__main__'` 内或局部定义），保证子进程在 import 主模块时可以找到并 pickle/call 该函数。

3. 在主进程遍历 `as_completed(futures)` 并调用 `fut.result()`：
   - 这样可以显式抛出并捕获子进程中的异常并打印出来，避免异常被吞掉。

4. 运行验证：
   - 修复后，子进程的 `print` 输出现在已出现在 PowerShell/VS Code 终端（说明子进程成功运行且 stdout 被正确显示）。

## 7. 示例（关键片段说明，位于 `multiproc_test.py`）
- 主进程只传列名：
  - `columns = list(df_OresFeed.df.columns[1:])`
  - `futures = [executor.submit(send_by_column, col, 3) for col in columns]`
- 子进程内重建 generator （模块顶层 `send_by_column` 函数）：
  - `gen = df_OresFeed.gen_row_to_json(column)`
  - `for ele in gen: print(...)`

（注：此处在文档中不贴出完整实现，完整代码已保存到仓库文件 `multiproc_test.py`。）

## 8. 建议与最佳实践
- 对于 CPU 密集型任务使用 ProcessPool（multiprocessing），但确保传递给子进程的参数都是可 picklable（基本类型或自定义类的模块顶级可导入构造）。
- 对于 I/O 密集型或需要共享大型内存结构（如 Pandas DataFrame）时，考虑使用 ThreadPoolExecutor 或采用以下策略：
  - 在子进程内部读取/构造需要的数据（避免把大型对象 pickled 传递）
  - 使用共享内存/专门的进程间通信（Queue、Pipe、Manager）来传输必须的数据
- 在 Windows 上开发并行代码时，务必遵守：worker 函数和用户自定义类应位于模块顶层（可导入）。
- 使用 `as_completed` 和 `fut.result()` 来显式捕获与记录子进程中的异常。
- 使用 logging 代替直接 print，以便按进程写入不同日志文件或集中到主进程记录。
- 控制最大并发数（`max_workers`）以避免资源耗尽。

## 9. 后续改进（可选）
- 将 worker 改成返回数据给主进程，由主进程统一打印/上报（便于集中化处理与测试）。
- 编写单元测试覆盖：
  - 1 个快速执行的“返回空或少量元素”的生成器测试
  - 1 个处理异常并返回错误的 worker 测试
- 如果需要长期运行，增加重启/失败重试策略并记录每次异常堆栈。

## 10. 结论
通过把 generator 的创建移入子进程、确保 worker 可导入、并显式捕获 futures 异常，解决了“看不到子进程输出 / 子进程被异常终止”的问题。文档到此结束，文件已保存到工作区：

`d:\workspace\data_sender\DOCS\multiprocessing_experiment.md`

---
如需我把文档改成中文/英文双语版、或生成一个更正式的 README/汇报文档（带代码片段与运行截图说明），我可以继续完成。

## 附：如何在多进程中使用 `logging`（实践指南）

下面给出在多进程环境中使用 Python logging 的几种常见做法、注意点与示例代码，帮助你在将来把输出替换为更可靠、可配置的日志记录。

1) 简单方法 — 模块级配置（适合开发/调试）

- 做法：在模块顶层配置 logger（格式器和 handler），并在子进程中直接使用模块级 `logger`。在 Windows 的 spawn 模式下，子进程 import 模块时会执行模块顶层代码，因此会继承配置。
- 关键点：避免重复添加 handler（检查 `logger.handlers`），否则每次 import/配置会导致重复日志输出。

示例：

```python
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
   ch = logging.StreamHandler()
   ch.setFormatter(logging.Formatter('%(asctime)s %(processName)s[%(process)d] %(levelname)s: %(message)s'))
   logger.addHandler(ch)

# 在 worker 中直接使用 logger.info / logger.exception
```

优点：实现简单，能在终端看到子进程输出（开发时便捷）。

缺点：当进程数量多或模块被重复 import（导致重复 handler）时，输出可能重复或难以管理；不适合把日志集中到单一文件。

2) 推荐方法 — 集中式日志（QueueHandler + QueueListener，适合生产）

- 做法：在主进程创建一个 `multiprocessing.Queue()`，主进程启动一个 `logging.handlers.QueueListener` 来从队列读取 LogRecord 并写入真实 handler（如 FileHandler / StreamHandler）。在每个 worker 中，配置一个 `logging.handlers.QueueHandler(queue)`，把日志放到队列中，主进程负责最终输出。

示例（简化）：

```python
import logging
import logging.handlers
import multiprocessing

def main():
   q = multiprocessing.Queue(-1)
   handler = logging.StreamHandler()
   formatter = logging.Formatter('%(asctime)s %(processName)s[%(process)d] %(levelname)s: %(message)s')
   handler.setFormatter(formatter)

   listener = logging.handlers.QueueListener(q, handler)
   listener.start()

   # 在 worker/process 里使用 QueueHandler 将日志发送到 q
   # 例如： logger.addHandler(logging.handlers.QueueHandler(q))

   # ... 启动进程池 / 子进程 ...

   listener.stop()

if __name__ == '__main__':
   main()
```

优点：日志统一集中处理，主进程可统一写入文件或上报系统；避免多个进程互相写同一文件导致竞争问题。

3) 每进程写独立日志文件（按 PID 或进程名）

- 做法：在每个子进程启动时，根据 `os.getpid()` 或 `multiprocessing.current_process().name` 创建单独的 FileHandler，写入独立文件（例如 `worker-<pid>.log`）。
- 适用场景：调试单个进程或需要单独审计每个子进程的日志。

4) 其他注意事项与建议
- 在 worker 中使用 `logger.exception("msg")` 来记录异常及堆栈。
- 避免在 worker 中调用 `logging.basicConfig()` 多次（会为 root logger 添加重复 handler）；使用 `if not logger.handlers:` 检查并添加 handler。
- 对于高吞吐量的日志（大量短条目），倾向使用 Queue 模式以减轻 I/O 争用。
- 日志内容尽量序列化友好（LogRecord 会被 pickle 通过 Queue 传输），避免在日志参数中放不可序列化的大对象。
- 可以结合 `logging.handlers.RotatingFileHandler` 或 `TimedRotatingFileHandler` 做日志切割与归档。

示例资源：查看 Python 标准库 `logging.handlers.QueueHandler` 与 `QueueListener` 的文档能获得更多细节和配置选项。

---
添加了这段说明后，如果你希望我：
- 把文档里的示例代码直接复制成一个单独的 `examples/logging_queue_example.py` 文件并运行验证，或
- 把 `multiproc_test.py` 改为使用 QueueHandler/QueueListener 的集中式日志实现（我可以直接修改并验证），
请告诉我你想要哪一个，我会接着执行并验证。