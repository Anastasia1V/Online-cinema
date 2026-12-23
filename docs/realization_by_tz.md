# Реализация технического задания

## 1. Общая цель

Реализована реляционная информационная система Online-cinema на PostgreSQL.
Предметная логика включает регистрацию пользователей, каталог, историю,
избранное, отзывы, тарифы, подписки, покупки и отчётность. REST API и веб-клиент
работают с одной базой данных.

## 2. Проектирование базы данных

### 2.1. Логическая модель и целостность

- Не менее восьми связанных содержательных таблиц: реализовано 11 таблиц в
  `database/schema.sql`.
- Связи 1:1, 1:M и M:N: `profiles`, `subscriptions/purchases`, `history`,
  `reviews`, `movie_genres`, `favorites`.
- 3НФ, функциональные зависимости и объяснение решений: `database/description.md`.
- ER-диаграмма: `docs/er_diagram.png`; исходник `docs/er_diagram.dot`.
- Типы, PK, FK, NOT NULL, UNIQUE и CHECK: `database/schema.sql` и
  `backend/app/models.py`.
- ON DELETE/ON UPDATE: FK-ограничения в `database/schema.sql`, rationale в
  `database/description.md`.
- Бизнес-ограничения: частичный уникальный индекс в миграции 002; ограничения
  отзывов и покупок в схеме; проверка периодов и блокировка строки пользователя
  в `Server_logic_and_data_integrity/triggers.sql`.

### 2.2. Данные и изменение схемы

- Реалистичный воспроизводимый набор: `scripts/generate_data.py`.
- Малый объём: 1 000 пользователей, 500 фильмов, 20 жанров, 3 тарифа,
  200 подписок и покупок, 2 000 просмотров, 2 000 избранных, 500 отзывов.
- Большой объём: 100 000 пользователей, 5 000 фильмов, 20 жанров, 3 тарифа,
  20 000 подписок и покупок, 200 000 просмотров, 50 000 избранных,
  30 000 отзывов. Дополнительно генерируются связи фильмов с жанрами.
- Генератор использует `COPY`, фиксируемый seed, проверяет количества,
  кардинальности связей и ограничения по числу записей истории/избранного.
- Поштучная CSV-загрузка с SAVEPOINT на строку и сохранением сообщений об
  ошибках: `scripts/load_movies.py`.
- Миграции: Alembic, `migrations/versions/001_add_cancel_reason.py` и
  `002_active_subscription_index.py`. Первая добавляет колонку, переносит
  старые строки в новое состояние и добавляет CHECK; вторая добавляет частичный
  уникальный индекс. Существующие пользовательские строки не удаляются.
- Проверка миграции на непустой базе: `scripts/test_migration.py`.

## 3. SQL-запросы и отчёты

Десять самостоятельных запросов находятся в
`SQL_and_analytical_functionality/queries/`.
Они используют внутренние и внешние соединения, агрегаты, GROUP BY/HAVING,
подзапросы, EXISTS/NOT EXISTS, CTE, RANK, ROW_NUMBER и LAG.

Два многоэтапных отчёта: `08_monthly_revenue_report.sql` и
`09_user_segments_report.sql`. Представления: `v_watch_history` и
`v_movie_statistics`; материализованное представление — `mv_monthly_revenue`.
Обновление обычным способом доступно через функцию
`refresh_monthly_revenue()`. Для конкурентного обновления приведён отдельный
SQL-сценарий в `views/views_demo.sql`.

## 4. Функции, триггеры и аудит

Функции и процедура: `Server_logic_and_data_integrity/functions.sql`:
`get_movie_rating`, `buy_subscription`, `cancel_subscription`, `record_watch`,
`update_sub_states`. Триггеры находятся в `triggers.sql`: контроль состояния и
пересечения подписок, проверка времени просмотра, сохранение суммы покупки,
аудит. Аудит охватывает `users`, `movies`, `subscriptions` и `reviews`, хранит
операцию, время и старые/новые значения. Хеш пароля удаляется из JSON аудита.

## 5. Транзакции и конкуренция

- Регистрация + профиль: транзакция API (`backend/app/routes_auth.py`) и
  воспроизводимый SQL-сценарий в
  `Transactions_and_concurrent_access/register_user_transaction.sql`.
- Подписка + покупка: `buy_subscription` и
  `Transactions_and_concurrent_access/buy_subscription_transaction.sql`.
- Откат при ошибке: `backend/tests/test_transactions.py`.
- Две независимые сессии: `session_1.sql`, `session_2.sql`.
- Гонка check-then-act и защита: `concurrent_demo.py`.
- Реальная операция подписки защищена блокировкой пользователя `FOR UPDATE`,
  частичным уникальным индексом active и проверкой непересечения интервалов.
  Автотест: `backend/tests/test_concurrent_access.py`.

## 6. Производительность

Четыре прикладных запроса — `Optimization_and_performance/queries/`.
Для каждого используется `EXPLAIN (ANALYZE, BUFFERS)`. Скрипты
`drop_indexes.sql` и `create_indexes.sql` позволяют снять планы до и после
индексов. `compare.py` выполняет несколько повторов и формирует `results.md`,
`plans_before.txt` и `plans_after.txt`. Отдельный `write_cost.sql` показывает
стоимость индексов при вставке. Числа не фиксируются в репозитории заранее:
их нужно получать на конкретной машине и большом наборе данных.

## 7. Приложение и интеграция

- REST API: FastAPI, `backend/app/`.
- Валидация: Pydantic-схемы `backend/app/schemas.py`.
- CRUD каталога и справочников: `routes_admin.py` и `add_crud` в `crud.py`.
- Самостоятельная регистрация: `POST /auth/register`, доступна без входа.
  Веб-клиент `backend/app/static/index.html` содержит форму регистрации;
  JavaScript отправляет данные в API и после успешной регистрации выполняет
  вход. Регистрация создаёт профиль в той же транзакции.
- Полные сценарии: регистрация/вход, личный кабинет, история, избранное,
  отзывы, покупка и отмена подписки.
- Фильтры, сортировка и пагинация: `common.py` и параметры маршрутов.
- OpenAPI/Swagger: `/docs`; ReDoc: `/redoc`.
- Роль подключения `cinema_app` и внутренняя роль `cinema_logic NOLOGIN`;
  функции `SECURITY DEFINER` принадлежат ограниченной роли, а не суперпользователю.
  Настройка прав: `.env.example`, Compose и `03_roles_and_permissions.sql`.
- Авторизация через JWT; права администратора и владельца строк проверяются
  сервером, пользовательский идентификатор не принимается из тела запроса.

## 8. Тестирование и воспроизводимый запуск

- `backend/tests/test_constraints.py`: ограничения и некорректные операции.
- `backend/tests/test_permissions.py`: разграничение ролей `cinema_app` и
  `cinema_logic`, включая запрет изменения `is_admin`.
- `test_api.py`: публичная регистрация, вход, клиентские сценарии и CRUD.
- `test_transactions.py`: атомарность, rollback и бизнес-операции.
- `test_concurrent_access.py`: два соединения и безопасная параллельная покупка.
- `test_reports.py`: три аналитических отчёта на фиксированном наборе с
  заранее известными результатами.
- `compose.yaml`: PostgreSQL, setup, API, вспомогательные инструменты,
  тесты и pgAdmin. Команды запуска собраны в `run.sh`.

