# # циклы while/for
#
# num = 0
# while num <= 100:
#
#
#     num += 1
#     if num == 5:
#         continue
#
#     print(f"Число - {num}")
#
#     if num == 10:
#         print("Аварийная остановка цикла")
#         break
#


# проверяет истинность утверждения и выполняет инструкцию в
# своём теле до тех пор пока выражение истинно

# break полностью останавливает цикл
# continue



import random
import string
import time
from functools import wraps

TOTAL = 50_000_000
CHUNK = 1_000_000                 # только чтобы не плодить список на 50 млн элементов
ALPHABET = string.ascii_letters + string.digits + "-_"   # 64 символа

random.seed(42)


def time_manager(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            print(f"[{func.__name__}] Время выполнения: {time.perf_counter() - start:.2f} c", flush=True)
    return wrapper


@time_manager
def make_text(n):
    """Обычный цикл: собираем текст кусками по миллиону символов."""
    parts = []
    for start in range(0, n, CHUNK):
        size = min(CHUNK, n - start)
        parts.append("".join(random.choices(ALPHABET, k=size)))
    return "".join(parts)


@time_manager
def count_symbols(text):
    """Тот самый обычный for: по одному символу за итерацию."""
    counts = {}
    for ch in text:
        counts[ch] = counts.get(ch, 0) + 1
    return counts


if __name__ == '__main__':
    start = time.perf_counter()

    text = make_text(TOTAL)
    print(f"Сгенерировано {len(text):,} символов")

    counts = count_symbols(text)

    total = sum(counts.values())
    assert total == TOTAL, f"потеряли символы: {total} != {TOTAL}"

    elapsed = time.perf_counter() - start
    print(f"Пересчитано {total:,} символов, уникальных: {len(counts)}")
    print("Топ-5:", sorted(counts.items(), key=lambda kv: -kv[1])[:5])
    print(f"Общее время работы - {elapsed:.2f} сек")
    print(f"Скорость - {total / elapsed / 1e6:.1f}M символов/сек")

#скорость 3,4 секунд 50милионов симвалов 













import multiprocessing as mp
import os
import random
import string
import time
from collections import Counter
from functools import wraps

TOTAL_SYMBOLS = 50_000_000
CHUNK = 5_000_000
SEED = 42
ALPHABET = string.ascii_letters + string.digits + "-_"
_TABLE = bytes(ord(ALPHABET[i % len(ALPHABET)]) for i in range(256))


def time_manager(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            print(f"[{func.__name__} | pid {os.getpid()}] "
                  f"{time.perf_counter() - start:.3f} c", flush=True)
    return wrapper


def make_chunk(size: int, seed: int) -> str:
    return random.Random(seed).randbytes(size).translate(_TABLE).decode("ascii")


def make_tasks(total: int, chunk: int):
    full, rest = divmod(total, chunk)
    tasks = [(i, chunk) for i in range(full)]
    if rest:
        tasks.append((full, rest))
    return tasks


@time_manager
def count_worker(tasks, proc):
    acc = Counter()
    for idx, size in tasks:
        text = make_chunk(size, SEED + idx)   # seed от номера чанка, НЕ от воркера
        acc.update(Counter(text))
        print(f"  core {proc}: чанк {idx} ({size:,} символов) готов", flush=True)
    return acc


@time_manager
def pooled(total=TOTAL_SYMBOLS, core=None, chunk=CHUNK):
    num_proc = os.cpu_count() if core is None else core
    tasks = make_tasks(total, chunk)
    buckets = [b for b in (tasks[n::num_proc] for n in range(num_proc)) if b]  # поровну ±1

    with mp.Pool(processes=len(buckets)) as pool:
        parts = pool.starmap(count_worker, [(b, n) for n, b in enumerate(buckets)])

    result = Counter()
    for part in parts:
        result.update(part)
    return result, len(buckets)


if __name__ == '__main__':
    start = time.perf_counter()
    counts, workers = pooled(TOTAL_SYMBOLS, core=4)
    elapsed = time.perf_counter() - start

    total = sum(counts.values())
    assert total == TOTAL_SYMBOLS, f"потеряли символы: {total} != {TOTAL_SYMBOLS}"

    print(f"\nПересчитано {total:,} символов на {workers} воркерах за {elapsed:.2f} c")
    print(f"Скорость: {total / elapsed / 1e6:.1f}M символов/сек")
    print(f"Уникальных символов: {len(counts)}")
    print("Топ-5:", counts.most_common(5))


#за 0,8 сек 50милионов симвалов 




