#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

usage() {
    cat <<'HELP'
Команды:
  ./run.sh up               Запустить PostgreSQL, API и начальные данные
  ./run.sh down             Остановить контейнеры
  ./run.sh reset            Удалить том PostgreSQL и создать всё заново
  ./run.sh logs             Показать логи
  ./run.sh status           Показать состояние сервисов
  ./run.sh tests            Запустить автоматические тесты
  ./run.sh large            Создать отдельную БД с большим набором данных
  ./run.sh migrate          Применить новые Alembic-миграции
  ./run.sh migration-test   Проверить миграцию на существующих данных
  ./run.sh concurrency-demo Показать гонку и защиту уникальным индексом
  ./run.sh pgadmin          Запустить pgAdmin
  ./run.sh performance      Сравнить планы запросов до и после индексов
  ./run.sh help             Показать эту справку
HELP
}

command="${1:-help}"

case "$command" in
    up)
        docker compose up -d --build
        ;;
    down)
        docker compose down
        ;;
    reset)
        docker compose down -v
        docker compose up -d --build
        ;;
    logs)
        docker compose logs -f --tail=100
        ;;
    status)
        docker compose ps
        ;;
    tests)
        docker compose --profile test run --rm tests
        ;;
    large)
        docker compose run --rm setup \
            python scripts/setup_database.py cinema_big large --reset
        ;;
    migrate)
        docker compose --profile tools run --rm tools \
            python -m alembic -c migrations/alembic.ini upgrade head
        ;;
    migration-test)
        docker compose --profile tools run --rm tools \
            python scripts/test_migration.py
        ;;
    concurrency-demo)
        docker compose --profile tools run --rm \
            -e PGDATABASE=cinema_big tools \
            python Transactions_and_concurrent_access/concurrent_demo.py
        ;;
    pgadmin)
        docker compose --profile tools up -d pgadmin
        ;;
    performance)
        docker compose run --rm setup \
            python scripts/setup_database.py cinema_big large --reset
        docker compose --profile tools run --rm tools \
            python Optimization_and_performance/compare.py cinema_big
        ;;
    help)
        usage
        ;;
    *)
        echo "Неизвестная команда: $command" >&2
        usage >&2
        exit 1
        ;;
esac
