"""Кейс №2: восстановление процесса по событиям заказов, транзакций и подписок.

Важно: это производный журнал СОЗДАНИЯ записей, а не журнал смены статусов.
"""
import pandas as pd
from common import save_csv

ACTIVITIES = (
    ("orders", "id", "Заказ создан"),
    ("transactions", "order_id", "Транзакция создана"),
    ("subscribe", "order_id", "Подписка создана"),
)


def build_event_log(orders: pd.DataFrame, transactions: pd.DataFrame,
                    subscribe: pd.DataFrame) -> pd.DataFrame:
    """Собрать события по case_id=orders.id и отсортировать по времени."""
    frames = {"orders": orders, "transactions": transactions, "subscribe": subscribe}
    events = []
    for name, key, activity in ACTIVITIES:
        part = frames[name][[key, "created_at"]].rename(
            columns={key: "case_id", "created_at": "timestamp"}).copy()
        part["activity"] = activity
        events.append(part)
    result = pd.concat(events, ignore_index=True).dropna(subset=["case_id", "timestamp"])
    return result.sort_values(["case_id", "timestamp", "activity"], kind="stable").reset_index(drop=True)


def process_variants(log: pd.DataFrame) -> pd.DataFrame:
    """Частота наблюдаемых последовательностей событий."""
    sequences = log.groupby("case_id", sort=False).activity.agg(" → ".join)
    return sequences.value_counts().rename_axis("variant").reset_index(name="cases")


def check_anomalies(orders: pd.DataFrame, transactions: pd.DataFrame,
                    subscribe: pd.DataFrame) -> pd.DataFrame:
    """Проверить связи таблиц и потенциальные расхождения."""
    paid = orders.loc[orders.status.eq("paid"), "id"]
    trans_ids = set(transactions.order_id.dropna())
    sub_ids = set(subscribe.order_id.dropna())
    repeated = subscribe.order_id.value_counts()
    pending = orders.loc[orders.status.eq("pending"), "id"]
    rows = [
        ("Оплаченный заказ без транзакции", (~paid.isin(trans_ids)).sum()),
        ("Оплаченный заказ без подписки", (~paid.isin(sub_ids)).sum()),
        ("Ожидающий заказ с подпиской", pending.isin(sub_ids).sum()),
        ("Заказ с несколькими подписками", (repeated > 1).sum()),
        ("Транзакция без заказа", (~transactions.order_id.isin(orders.id)).sum()),
        ("Подписка без заказа", (~subscribe.order_id.isin(orders.id)).sum()),
    ]
    return pd.DataFrame(rows, columns=["проверка", "количество"])


def time_intervals(orders: pd.DataFrame, transactions: pd.DataFrame,
                   subscribe: pd.DataFrame) -> pd.DataFrame:
    """Время от создания заказа до первой транзакции/подписки."""
    base = orders[["id", "created_at"]].drop_duplicates("id")
    result = []
    for name, frame in (("Транзакция", transactions), ("Подписка", subscribe)):
        first = frame.groupby("order_id", as_index=False).created_at.min()
        joined = base.merge(first, left_on="id", right_on="order_id", suffixes=("_order", "_event"))
        seconds = (joined.created_at_event - joined.created_at_order).dt.total_seconds().dropna()
        result.append({"событие": name, "пар": len(seconds),
                       "медиана_сек": round(seconds.median(), 2),
                       "p95_сек": round(seconds.quantile(.95), 2),
                       "отрицательных_интервалов": int((seconds < 0).sum())})
    return pd.DataFrame(result)


def run(orders: pd.DataFrame, transactions: pd.DataFrame,
        subscribe: pd.DataFrame, output) -> dict:
    """Выполнить анализ и сохранить CSV-результаты."""
    log = build_event_log(orders, transactions, subscribe)
    variants = process_variants(log)
    anomalies = check_anomalies(orders, transactions, subscribe)
    intervals = time_intervals(orders, transactions, subscribe)
    save_csv(log, output / "event_log_derived.csv")
    save_csv(variants.head(30), output / "variants_top30.csv")
    save_csv(anomalies, output / "anomalies.csv")
    save_csv(intervals, output / "time_intervals.csv")
    return {"events": log, "variants": variants, "anomalies": anomalies,
            "intervals": intervals, "orders": orders}
