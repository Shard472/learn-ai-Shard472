"""第 27 课 | 用并发读取模拟通知，按原顺序收集，再算加速比

打开本文件按 F5。只用标准库，不联网、不写数据文件。改三个 pass，末尾答一道笔记题。
对应 notices.py 的 collect_page。这里只练读取，去重和保存仍由外层负责。
先看每组的第一个失败项。自测会替换依赖，让三道题可以独立得分。
"""
import asyncio
import inspect
import time
import traceback
from unittest.mock import patch

# 用途：用短暂等待模拟一次网络请求，返回虚构的通知标题。
async def fetch(code: int) -> str:
    await asyncio.sleep(0.015 if code == 1 else 0.005)
    return f"通知{code}"


# 动手 1 | 3 个测试点。由 collect 调用，每次只读一条。
# 输入 code=3，sem 是外面传进来的共享信号量。等待名额 → 等待 fetch(3) → 返回 "通知3" (str)。
# 名额要覆盖整个请求。别在这里新建信号量，也别返回没等完的协程。
# 类比：async with printer: 里面写 await print_page()，离开缩进自动归还打印机。
# 用途：占用一个共享名额，读取并返回一条标题。
async def limited_fetch(code: int, sem: asyncio.Semaphore) -> str:
    async with sem:
        result = await fetch(code)
        return result


# 动手 2 | 4 个测试点。由计时函数调用。约定 limit 是正整数。
# 输入 [1, 2, 1], 2 → 三个协程共用一个容量为 2 的信号量 → ["通知1", "通知2", "通知1"] (list[str])。
# 先建一个 asyncio.Semaphore(limit)，再用 for 把 limited_fetch(...) 的协程放进列表。
# 循环结束后统一等待。异题示例：jobs = [wash("杯子"), wash("盘子")]
# await asyncio.gather(*jobs) 等价于 await asyncio.gather(jobs[0], jobs[1])。
# 空列表返回 []，保留重复编号。循环内逐个 await 会让请求排队。
# 用途：并发读取一批通知，按输入顺序返回所有标题。
async def collect(codes: list[int], limit: int) -> list[str]:
    sem = asyncio.Semaphore(limit)
    tasks = []
    for code in codes:
        tasks.append(limited_fetch(code,sem))

    return await asyncio.gather(*tasks)


# 动手 3 | 3 个测试点。由联测调用，两个参数都是秒数，均为正数。
# 输入 9.0, 4.0 → 9.0 ÷ 4.0 → 2.25 (float)。不要取整、拼单位或提前四舍五入。
# 异步也可能更慢，这时结果小于 1。计时示例看下方 measure。
# 用途：根据串行和并发耗时返回加速比。
def speedup(serial_time: float, concurrent_time: float) -> float:
    return serial_time / concurrent_time


# 笔记题 | 如果把动手 2 的信号量放进 for，每次都新建一个容量为 2 的信号量，
# 同时调度 6 条通知时，最多可能有几条正在请求？为什么？
# 我的回答：6，信号量第一次进来的时候请求塞不满信号量，然后后面的循环又加上新的信号量，信号量过剩，所以6个调度可以同时请求


# ----------------- 以下是计时和离线自测，不用修改 -----------------
# 用途：测量一次批量读取，返回标题列表和耗时秒数。
async def measure(codes: list[int], limit: int) -> tuple[list[str], float]:
    start = time.perf_counter()
    titles = await collect(codes, limit)
    elapsed = time.perf_counter() - start
    return titles, elapsed


# 用途：记录实际请求的编号、并发峰值和共享名额，返回自测所需的观测结果。
async def probe(group: int, codes: list[int], limit: int) -> tuple:
    active = peak = 0
    calls: list[int] = []
    gates: list[asyncio.Semaphore] = []
    gate = asyncio.Semaphore(limit)

    # 用途：记录每次模拟请求进入和离开时的并发数量，返回标题。
    async def observe(code: int) -> str:
        nonlocal active, peak
        calls.append(code)
        active += 1
        peak = max(active, peak)
        try:
            await asyncio.sleep(0.015 if code == 1 else 0.005)
            return f"通知{code}"
        finally:
            active -= 1

    # 用途：为动手 2 提供独立的单条读取器，并记录每次传来的信号量。
    async def single(code: int, sem: asyncio.Semaphore) -> str:
        gates.append(sem)
        async with sem:
            return await observe(code)

    if group == 1:
        with patch.dict(globals(), fetch=observe):
            titles = await asyncio.gather(*(limited_fetch(c, gate) for c in codes))
        shared = not gate.locked()
    else:
        with patch.dict(globals(), limited_fetch=single):
            titles = await collect(codes.copy(), limit)
        shared = len(gates) == len(codes) and all(g is gates[0] for g in gates)
    return titles, peak, sorted(calls), shared


# 用途：检查学生函数是否仍为占位，避免未作答时误报失败。
def pending(fn: object) -> bool:
    return inspect.getsource(fn).strip().endswith("    pass")


# 用途：显示一项结果及类型，元组内部按标题、峰值、请求编号排序副本和名额检查排列。
def show(value: object) -> str:
    return f"{value!r} ({type(value).__name__})"


# 用途：串联三个学生函数，核对标题、顺序和并发峰值，并输出两次实测耗时。
async def integration() -> None:
    codes = [1, 2, 3, 4, 5, 6]
    expected = [f"通知{c}" for c in codes]
    active = peak = 0
    original = fetch

    # 用途：在真实练习函数外统计峰值，仍使用本文件的离线请求。
    async def tracked(code: int) -> str:
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        try:
            return await original(code)
        finally:
            active -= 1

    with patch.dict(globals(), fetch=tracked):
        for limit in (1, 3):
            peak = 0
            print(f"输入 {codes}，上限 {limit}，预期 {show(expected)}，峰值 {limit}")
            titles, elapsed = await measure(codes, limit)
            print(f"实际 {show(titles)}，峰值 {peak}，耗时 {elapsed:.5f} 秒")
            if titles != expected or peak != limit:
                print("联测未通过，请检查顺序与并发名额")
                return
            if limit == 1:
                serial = elapsed
    ratio = speedup(serial, elapsed)
    print("预期加速比", show(serial / elapsed), "实际", show(ratio))
    print("联测通过" if ratio == serial / elapsed else "联测未通过")


# 用途：独立运行三组测试，保留调试输出和报错，汇总后自动进行联测。
async def check() -> None:
    batches = [([3], 1), ([1, 2, 3], 1), ([1, 2, 3, 4], 2)]
    groups = [
        ("动手 1 单条限流", limited_fetch, batches),
        ("动手 2 批量收集", collect, [([], 2), ([1, 2, 1], 2), ([3, 2], 1), ([1, 2, 3, 4], 3)]),
        ("动手 3 加速比", speedup, [(24.0, 4.0), (9.0, 4.0), (1.0, 3.0)]),
    ]
    scores: list[int] = []
    waiting: list[str] = []
    failed: list[str] = []
    print("动手 1、2 对比 (标题列表, 同时请求峰值, 排序后的请求编号, 名额检查)")
    for k, (name, fn, cases) in enumerate(groups, 1):
        passed = 0
        if pending(fn):
            waiting.append(name)
            print(name, "待完成")
        else:
            for i, (a, b) in enumerate(cases, 1):
                label = f"{name} 第{i}项"
                expected = a / b if k == 3 else (
                    [f"通知{c}" for c in a], min(len(a), b), sorted(a), True)
                print(f"\n{label} 输入 {a}, {b}\n预期 {show(expected)}", flush=True)
                try:
                    actual = speedup(a, b) if k == 3 else await asyncio.wait_for(probe(k, a, b), 2)
                    print("实际", show(actual))
                    if type(actual) is type(expected) and actual == expected:
                        passed += 1
                        print("通过")
                        continue
                    print("未通过")
                except Exception:
                    traceback.print_exc()
                failed.append(label)
        scores.append(passed)
        print(f"{name} 已通过 {passed}/{len(cases)}")
    print("\n成绩汇总")
    for (name, _, cases), score in zip(groups, scores):
        print(f"{name} {score}/{len(cases)}")
    print(f"测试已通过 {sum(scores)}/10")
    print("待完成", waiting or "无", "失败项", failed or "无")
    if sum(scores) == 10:
        try:
            await asyncio.wait_for(integration(), 3)
        except Exception:
            traceback.print_exc()
    else:
        print("联测待单测全部通过后运行")


if __name__ == "__main__":
    asyncio.run(check())
