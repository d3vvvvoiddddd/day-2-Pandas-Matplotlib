import sqlite3
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Сохраняем графики в PNG, даже если нет графического окна.
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "shop.db"
CHARTS_DIR = BASE_DIR / "charts"


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            "Не найдена база shop.db. Поместите analysis.py рядом с shop.db."
        )

    CHARTS_DIR.mkdir(exist_ok=True)

    # Получаем актуальные данные непосредственно из SQLite.
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query("SELECT * FROM sales", conn)

    if df.empty:
        print("В таблице sales пока нет данных.")
        return

    # Расчёт показателей.
    df["revenue"] = df["price"] * df["quantity"]

    total_revenue = int(df["revenue"].sum())
    total_quantity = int(df["quantity"].sum())
    product_revenue = df.groupby("product")["revenue"].sum().sort_values(ascending=False)
    category_revenue = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    product_quantity = df.groupby("product")["quantity"].sum().sort_values(ascending=False)
    top_three = product_revenue.head(3)

    print("=" * 60)
    print("АНАЛИЗ ПРОДАЖ ИНТЕРНЕТ-МАГАЗИНА")
    print("=" * 60)
    print(f"Количество записей о продажах: {len(df)}")
    print(f"Общая выручка: {total_revenue:,} тенге".replace(",", " "))
    print(f"Всего продано единиц товара: {total_quantity}")
    print("\nТоп-3 товара по выручке:")
    for number, (product, revenue) in enumerate(top_three.items(), start=1):
        print(f"{number}. {product}: {revenue:,} тенге".replace(",", " "))

    # График 1. Выручка по товарам.
    plt.figure(figsize=(12, 6))
    product_revenue.sort_values().plot(kind="barh")
    plt.title("Выручка по товарам")
    plt.xlabel("Выручка, тенге")
    plt.ylabel("Товар")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "revenue_by_product.png", dpi=150)
    plt.close()

    # График 2. Доля категорий в общей выручке.
    plt.figure(figsize=(8, 8))
    category_revenue.plot(kind="pie", autopct="%1.1f%%", startangle=90)
    plt.title("Распределение выручки по категориям")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "revenue_by_category.png", dpi=150)
    plt.close()

    # График 3. Количество проданных единиц по товарам.
    plt.figure(figsize=(12, 6))
    product_quantity.sort_values().plot(kind="barh")
    plt.title("Количество проданных товаров")
    plt.xlabel("Количество, шт.")
    plt.ylabel("Товар")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "quantity_by_product.png", dpi=150)
    plt.close()

    # Три вывода формируются автоматически по текущим данным.
    best_product = product_revenue.index[0]
    best_category = category_revenue.index[0]
    best_quantity_product = product_quantity.index[0]
    category_share = category_revenue.iloc[0] / total_revenue * 100 if total_revenue else 0

    print("\nАНАЛИТИЧЕСКИЕ ВЫВОДЫ")
    print(f"1. Наибольшую выручку принёс товар «{best_product}».")
    print(
        f"2. Самая доходная категория — «{best_category}» "
        f"(примерно {category_share:.1f}% общей выручки)."
    )
    print(f"3. Больше всего единиц продано товара «{best_quantity_product}».")

    print(f"\nГрафики сохранены в папке: {CHARTS_DIR.name}/")
    print("Созданы: revenue_by_product.png, revenue_by_category.png, quantity_by_product.png")


if __name__ == "__main__":
    main()
