import time
import json
import os
from datasketch import HyperLogLog


def extract_ips(file_path):
    """
    Генератор, який читає лог-файл по одному рядку і витягує IP-адреси
    безпосередньо з JSON-поля 'remote_addr'.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            try:
                # Перетворюємо рядок логу на словник Python
                log_data = json.loads(line)

                # Витягуємо IP-адресу клієнта
                ip = log_data.get("remote_addr")

                # Якщо поле існує і не є порожнім, повертаємо його
                if ip:
                    yield ip

            except json.JSONDecodeError:
                # Ігноруємо рядки, які не є коректним JSON
                continue


def exact_count(file_path):
    """Точний підрахунок унікальних IP-адрес за допомогою set."""
    unique_ips = set()
    for ip in extract_ips(file_path):
        unique_ips.add(ip)
    return len(unique_ips)


def hll_count(file_path, p=14):
    """
    Наближений підрахунок унікальних IP-адрес за допомогою HyperLogLog.
    """
    hll = HyperLogLog(p=p)
    for ip in extract_ips(file_path):
        hll.update(ip.encode("utf-8"))
    return hll.count()


def measure_time(func, *args, **kwargs):
    """Функція-обгортка для вимірювання часу виконання іншої функції."""
    start_time = time.perf_counter()
    result = func(*args, **kwargs)
    end_time = time.perf_counter()
    return result, end_time - start_time


if __name__ == "__main__":
    log_file = "task-2/lms-stage-access.log"

    if not os.path.exists(log_file):
        print(f"Помилка: Файл '{log_file}' не знайдено.")
    else:
        print("Обробка даних. Зачекайте...\n")

        # Виконання підрахунків
        exact_res, exact_time = measure_time(exact_count, log_file)
        hll_res, hll_time = measure_time(hll_count, log_file)

        # Вивід результатів
        print("Результати порівняння:")
        print(f"{'':<25} {'Точний підрахунок':>20} {'HyperLogLog':>15}")
        print(
            f"{'Унікальні елементи':<25} {float(exact_res):>20.1f} {float(hll_res):>15.1f}"
        )
        print(f"{'Час виконання (сек.)':<25} {exact_time:>20.5f} {hll_time:>15.5f}")
