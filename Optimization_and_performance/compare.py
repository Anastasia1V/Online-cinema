"""Замеряет запросы без индексов и с индексами, пишет таблицу в results.md."""

import statistics
import sys
from pathlib import Path

import psycopg

FOLDER = Path(__file__).parent
FILES = sorted((FOLDER / "queries").glob("*.sql")) + [FOLDER / "write_cost.sql"]


def get_explain(path):
    """Берёт из файла только команду EXPLAIN, без BEGIN и ROLLBACK."""
    text = path.read_text(encoding="utf-8")
    start = text.index("EXPLAIN")
    return text[start:].split(";")[0]


def get_nodes(plan):
    nodes = [plan["Node Type"]]
    for child in plan.get("Plans", []):
        nodes += get_nodes(child)
    return nodes


def measure(connection, query):
    json_query = query.replace(
        "(ANALYZE, BUFFERS)", "(ANALYZE, BUFFERS, FORMAT JSON)"
    )
    times = []
    for _ in range(5):
        row = connection.execute(json_query).fetchone()
        # Откат нужен, чтобы тестовый INSERT не остался в базе
        connection.rollback()
        result = row[0][0]
        times.append(result["Execution Time"])
    plan = result["Plan"]
    buffers = plan.get("Shared Hit Blocks", 0) + plan.get("Shared Read Blocks", 0)
    return statistics.median(times), buffers, " -> ".join(get_nodes(plan))


def run_script(connection, name):
    connection.execute((FOLDER / name).read_text(encoding="utf-8"))
    connection.execute("ANALYZE")
    connection.commit()


def save_plans(connection, name):
    lines = []
    for path in FILES:
        lines.append(f"===== {path.name}")
        for row in connection.execute(get_explain(path)).fetchall():
            lines.append(row[0])
        connection.rollback()
    (FOLDER / name).write_text("\n".join(lines), encoding="utf-8")


def main():
    database_name = "cinema_big"
    if len(sys.argv) > 1:
        database_name = sys.argv[1]
    with psycopg.connect(dbname=database_name) as connection:
        run_script(connection, "drop_indexes.sql")
        before = [measure(connection, get_explain(path)) for path in FILES]
        save_plans(connection, "plans_before.txt")
        run_script(connection, "create_indexes.sql")
        after = [measure(connection, get_explain(path)) for path in FILES]
        save_plans(connection, "plans_after.txt")

    lines = [
        "# Сравнение до и после индексов",
        "",
        "| Запрос | Время до, мс | Время после, мс | Буферы до | Буферы после |",
        "|---|---|---|---|---|",
    ]
    for path, old, new in zip(FILES, before, after):
        lines.append(
            f"| {path.stem} | {old[0]:.3f} | {new[0]:.3f} | {old[1]} | {new[1]} |"
        )
    lines += ["", "## Узлы планов", ""]
    for path, old, new in zip(FILES, before, after):
        lines.append(f"- {path.stem}: было `{old[2]}`, стало `{new[2]}`")
    text = "\n".join(lines) + "\n"
    (FOLDER / "results.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
