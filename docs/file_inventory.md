# Полный перечень файлов проекта

| Файл | Назначение |
|---|---|
| `.dockerignore` | Исключения из контекста Docker build. |
| `.env.example` | Шаблон переменных окружения; реальные секреты сюда не записываются. |
| `.gitignore` | Файлы и каталоги, которые не следует добавлять в Git. |
| `Dockerfile` | Сборка образа Python-приложения и инструментов. |
| `Optimization_and_performance/analysis.md` | Обоснование запросов, индексов и методики эксперимента. |
| `Optimization_and_performance/compare.py` | Сравнивает планы EXPLAIN ANALYZE BUFFERS до и после индексов. |
| `Optimization_and_performance/create_indexes.sql` | Индексы для характерных запросов. |
| `Optimization_and_performance/drop_indexes.sql` | Удаляет проверяемые индексы для замера до оптимизации. |
| `Optimization_and_performance/queries/1_user_history.sql` | Характерный запрос для анализа плана и индексов. |
| `Optimization_and_performance/queries/2_movie_reviews.sql` | Характерный запрос для анализа плана и индексов. |
| `Optimization_and_performance/queries/3_ending_subscriptions.sql` | Характерный запрос для анализа плана и индексов. |
| `Optimization_and_performance/queries/4_movie_by_title.sql` | Характерный запрос для анализа плана и индексов. |
| `Optimization_and_performance/write_cost.sql` | Измерение стоимости индексов на пакетной вставке. |
| `README.md` | Инструкция по установке, запуску, проверке и демонстрации. |
| `SQL_and_analytical_functionality/queries/01_user_watch_history.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/queries/02_movies_without_views.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/queries/03_popular_genres.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/queries/04_movies_above_genre_rating.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/queries/05_active_subscribers_with_favorites.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/queries/06_subscribers_without_reviews.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/queries/07_top_movies_in_genre.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/queries/08_monthly_revenue_report.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/queries/09_user_segments_report.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/queries/10_watch_intervals.sql` | Операционный или аналитический SQL-запрос. |
| `SQL_and_analytical_functionality/views/mv_monthly_revenue.sql` | Материализованный отчёт по выручке и функция обновления. |
| `SQL_and_analytical_functionality/views/v_movie_statistics.sql` | Представление статистики фильмов. |
| `SQL_and_analytical_functionality/views/v_watch_history.sql` | Представление истории с данными связанных сущностей. |
| `SQL_and_analytical_functionality/views/views_demo.sql` | Примеры обращения к представлениям. |
| `Server_logic_and_data_integrity/03_roles_and_permissions.sql` | Роли приложения и SQL-логики, GRANT/REVOKE. |
| `Server_logic_and_data_integrity/04_constraints_test.sql` | Ручные SQL-сценарии проверки ограничений. |
| `Server_logic_and_data_integrity/exceptions_demo.sql` | Демонстрация обработки исключений PostgreSQL. |
| `Server_logic_and_data_integrity/functions.sql` | Функции покупки/отмены подписки, просмотра и отчётных вычислений. |
| `Server_logic_and_data_integrity/triggers.sql` | Проверки периодов, времени просмотра, оплаты и аудит-триггеры. |
| `Transactions_and_concurrent_access/buy_subscription_transaction.sql` | Создание подписки и оплаты в одной транзакции. |
| `Transactions_and_concurrent_access/concurrent_demo.py` | Воспроизводимая демонстрация гонки и защиты индексом. |
| `Transactions_and_concurrent_access/register_user_transaction.sql` | Регистрация пользователя и профиля в одной транзакции. |
| `Transactions_and_concurrent_access/session_1.sql` | Первая сессия сценария конкурентного доступа. |
| `Transactions_and_concurrent_access/session_2.sql` | Вторая сессия сценария конкурентного доступа. |
| `backend/app/__init__.py` | Вспомогательный файл проекта. |
| `backend/app/auth.py` | Проверка токена и прав администратора. |
| `backend/app/common.py` | Общие CRUD, фильтрация, сортировка и пагинация. |
| `backend/app/crud.py` | Регистрация повторно используемых CRUD-маршрутов. |
| `backend/app/database.py` | Подключение SQLAlchemy под отдельной ролью cinema_app. |
| `backend/app/errors.py` | Преобразование SQLSTATE PostgreSQL в HTTP-ошибки. |
| `backend/app/main.py` | Создание FastAPI-приложения и подключение маршрутов. |
| `backend/app/models.py` | SQLAlchemy 2 ORM-модели предметных таблиц. |
| `backend/app/routes_admin.py` | Административный CRUD и служебные действия. |
| `backend/app/routes_auth.py` | Публичная регистрация, вход и получение своего аккаунта. |
| `backend/app/routes_public.py` | Публичный каталог, жанры, тарифы и отзывы. |
| `backend/app/routes_reports.py` | Доступ к аналитическим отчётам. |
| `backend/app/routes_user.py` | Личный кабинет, история, избранное, отзывы и подписки. |
| `backend/app/schemas.py` | Pydantic-схемы и проверки входных данных. |
| `backend/app/security.py` | PBKDF2-HMAC-SHA256 и выпуск/проверка JWT. |
| `backend/app/static/app.js` | Клиентская логика форм регистрации/входа и личного кабинета. |
| `backend/app/static/index.html` | Веб-интерфейс регистрации, входа и каталога. |
| `backend/app/static/style.css` | Оформление веб-интерфейса. |
| `backend/tests/conftest.py` | Создание отдельной тестовой БД и фикстуры подключений. |
| `backend/tests/control_data.sql` | Контрольные данные для тестов аналитики и сценариев. |
| `backend/tests/test_api.py` | Проверки регистрации, API, CRUD и пользовательских сценариев. |
| `backend/tests/test_concurrent_access.py` | Проверки двух конкурентных подключений. |
| `backend/tests/test_constraints.py` | Проверки UNIQUE, CHECK и бизнес-ограничений. |
| `backend/tests/test_permissions.py` | Проверки минимальных прав ролей БД. |
| `backend/tests/test_reports.py` | Проверки аналитических запросов на известных результатах. |
| `backend/tests/test_transactions.py` | Проверки составных транзакций и откатов. |
| `compose.yaml` | Сервисы PostgreSQL, API, инициализации, тестов и pgAdmin. |
| `database/description.md` | Предметная модель, связи, функциональные зависимости и 3НФ. |
| `database/initial_dictionaries.sql` | Начальные записи справочников жанров и тарифов. |
| `database/schema.sql` | Исходная схема одиннадцати предметных таблиц. |
| `docs/contribution.md` | Описание индивидуального вклада участника. |
| `docs/er_diagram.dot` | Исходник ER-диаграммы Graphviz. |
| `docs/er_diagram.png` | Изображение ER-диаграммы. |
| `docs/individual_note.docx` | Редактируемая индивидуальная пояснительная записка. |
| `docs/individual_note.pdf` | PDF-версия индивидуальной пояснительной записки. |
| `docs/realization_by_tz.md` | Таблица соответствия пунктам технического задания и файлам. |
| `migrations/alembic.ini` | Конфигурация Alembic. |
| `migrations/env.py` | Подключение Alembic к PostgreSQL и метаданным SQLAlchemy. |
| `migrations/script.py.mako` | Шаблон новых Alembic-миграций. |
| `migrations/versions/001_add_cancel_reason.py` | Добавляет причину отмены и заполняет старые записи. |
| `migrations/versions/002_active_subscription_index.py` | Добавляет частичный уникальный индекс активных подписок. |
| `requirements.txt` | Зафиксированные зависимости Python. |
| `run.sh` | Команды управления проектом из Bash. |
| `scripts/generate_data.py` | Воспроизводимый генератор малого и большого наборов. |
| `scripts/load_movies.py` | Построчная CSV-загрузка с SAVEPOINT и обработкой ошибок. |
| `scripts/movies_batch.csv` | Пример CSV для пакетной загрузки, включая ошибочные строки. |
| `scripts/setup_database.py` | Создаёт БД, применяет миграции, загружает данные и права. |
| `scripts/test_migration.py` | Проверяет сохранение существующих данных при миграции. |
| `docs/file_inventory.md` | Этот перечень файлов. |
