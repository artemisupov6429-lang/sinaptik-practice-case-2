"""Общие функции: чтение выгрузки БД, проверка путей и временных меток."""
from pathlib import Path
import zipfile
import pandas as pd

TABLES = ("orders", "transactions", "subscribe")


def columns(db: Path, table: str) -> list[str]:
    """Получить названия полей из db_structure (папка или ZIP)."""
    folder = db / "db_structure" / f"{table}.csv"
    archive = db / "db_structure.zip"
    if folder.is_file():
        line = folder.read_text(encoding="utf-8-sig").splitlines()[0]
    elif archive.is_file():
        with zipfile.ZipFile(archive) as z:
            line = z.read(f"{table}.csv").decode("utf-8-sig").splitlines()[0]
    else:
        raise FileNotFoundError(f"Не найдена схема {table}: нужна папка db_structure или db_structure.zip")
    return line.strip().split(";")


def read_table(db: Path, table: str) -> pd.DataFrame:
    """Прочитать CSV с разделителем ; и колонками из схемы партнёра."""
    path = db / f"{table}.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Не найден файл: {path}")
    names = columns(db, table)
    with path.open(encoding="utf-8-sig") as f:
        first = f.readline().strip()
    has_header = first.split(";")[:2] == names[:2]
    df = pd.read_csv(path, sep=";", header=0 if has_header else None,
                     names=names, dtype=str, encoding="utf-8-sig", low_memory=False)
    for field in ("created_at", "updated_at"):
        if field in df.columns:
            df[field] = pd.to_datetime(df[field], errors="coerce", utc=True, format="mixed")
    return df


def load_data(db: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Загрузить три таблицы, необходимые для кейса №2."""
    return tuple(read_table(db, table) for table in TABLES)


def save_csv(df: pd.DataFrame, path: Path) -> None:
    """Сохранить CSV в кодировке, корректно открываемой Excel."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")
