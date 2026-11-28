"""Графики для отчёта: статусы заказов и наблюдаемая модель процесса."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


def draw_statuses(orders, output):
    """Показать распределение конечных статусов заказов."""
    counts = orders.status.value_counts()
    labels = ["paid", "failed", "pending"]
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(labels, [counts.get(s, 0) for s in labels], color=["#777", "#aaa", "#ddd"])
    ax.bar_label(bars, fmt="%d", padding=3)
    ax.set_ylabel("Число заказов")
    ax.set_title("Распределение итоговых статусов заказов")
    fig.tight_layout()
    fig.savefig(output / "status_chart.png", dpi=180)
    plt.close(fig)


def draw_process(orders, transactions, subscribe, output):
    """Нарисовать схему связанных событий (не диаграмму переходов статусов)."""
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    nodes = [(0.4, "Заказ создан", len(orders)),
             (4.3, "Транзакция создана", len(transactions)),
             (8.3, "Подписка создана", len(subscribe))]
    for x, title, count in nodes:
        ax.add_patch(FancyBboxPatch((x, 2), 3.1, 1.1, boxstyle="round,pad=.12",
                                    facecolor="#f4f4f4", edgecolor="#555"))
        ax.text(x + 1.55, 2.55, f"{title}\n{count:,}", ha="center", va="center", fontsize=10)
    for x1, x2 in ((3.6, 4.2), (7.5, 8.2)):
        ax.add_patch(FancyArrowPatch((x1, 2.55), (x2, 2.55),
                                     arrowstyle="-|>", mutation_scale=14, color="#666"))
    ax.text(6, 0.85, "Связанные события создания записей; не все заказы проходят каждый этап",
            ha="center", fontsize=10)
    fig.tight_layout()
    fig.savefig(output / "process.png", dpi=180)
    plt.close(fig)
