"""Запуск кейса №2: python run_all.py "путь/к/db" [--output results]."""
import argparse
import time
from pathlib import Path
from common import load_data
from process_mining import run
from visualization import draw_statuses, draw_process


def main(db: Path, output: Path) -> None:
    start = time.perf_counter()
    output.mkdir(parents=True, exist_ok=True)
    print("Чтение исходных таблиц…", flush=True)
    orders, transactions, subscribe = load_data(db)
    print("Построение производного журнала событий…", flush=True)
    results = run(orders, transactions, subscribe, output)
    print("Построение графиков…", flush=True)
    draw_statuses(orders, output)
    draw_process(orders, transactions, subscribe, output)
    summary = ["# Кейс №2. Восстановление процесса по журналу событий", "",
               "Журнал построен по моментам создания записей, а не по переходам статусов.", "",
               f"Заказов: {len(orders):,}; транзакций: {len(transactions):,}; подписок: {len(subscribe):,}.",
               "", "## Проверки", ""]
    summary.extend(f"- {row.проверка}: {row.количество}" for row in results["anomalies"].itertuples(index=False))
    summary += ["", "## Ограничения", "",
                "Отсутствие записи не обязательно означает ошибку; причины проверяются по бизнес-логике и серверным журналам."]
    (output / "summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print(f"Готово за {time.perf_counter()-start:.1f} с. Результаты: {output.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Анализ процесса заказ → транзакция → подписка")
    parser.add_argument("db", type=Path, help="Папка db с CSV и db_structure")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()
    main(args.db, args.output)
