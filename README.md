# Лабораторная работа №10 — Go (Gin) + Python (FastAPI)

**Студент:** Кучеренко Владимир Александрович
**Группа:** 221331
**Вариант:** 15 — онлайн-школа: каталог курсов

---

## Описание

Два сервиса:

- **go-service** (`:8091`, Gin) — каталог курсов в памяти и расчёт итогов заказа (`/analyze`);
- **py-service** (`:8092`, FastAPI) — шлюз для клиента: проксирует каталог в Go, а для заказа берёт итоги у Go
  и сам считает скидку (5% от 5 000, 10% от 20 000).

```
клиент ──> py-service :8092 ──httpx──> go-service :8091
```

## Задания варианта (7, 1, 3)

| Что сделано | Статус |
|---|---|
| CRUD курсов на Gin, валидация через `binding`-теги | ✅ |
| FastAPI-шлюз, `httpx.AsyncClient` создаётся в lifespan и закрывается при остановке | ✅ |
| Вложенные структуры: заказ со строками, топ-3 строки по сумме считает Go | ✅ |
| OpenAPI (`go-service/openapi.yaml`) и Swagger UI на `/docs` | ✅ |
| Логи запросов с временем ответа, graceful shutdown у обоих сервисов | ✅ |
| Тесты Go и Python | ✅ |
| Нагрузка: `bench/load.py` | ✅ |

## Эндпоинты

| Сервис | Метод и путь | Что делает |
|---|---|---|
| go | `GET /ping` | проверка |
| go | `GET /courses`, `POST /courses`, `GET /courses/{id}` | каталог |
| go | `POST /analyze` | сумма, число позиций, средняя строка, топ-3 |
| go | `GET /openapi.yaml`, `GET /docs` | спецификация и Swagger UI |
| py | `GET /ping` | проверка |
| py | `GET /courses`, `POST /courses` | прокси в go-service |
| py | `POST /orders` | итоги от Go + скидка |

## Запуск

```bash
git clone https://github.com/kucerenkovova12-tech/LR10_15.git
cd LR10_15

cd go-service
go run .                       # :8091, адрес меняется через ADDR

cd ../py-service
pip install -r requirements.txt
python run.py                  # :8092, адрес Go — GO_SERVICE_URL
```

Пример заказа:

```bash
curl -X POST localhost:8092/orders -H "Content-Type: application/json" \
  -d '{"customer":"Иван","lines":[{"name":"Go с нуля","price":3000,"qty":2}]}'
```

Нагрузочный тест (оба сервиса должны быть запущены):

```bash
python bench/load.py -n 2000 -c 50
```

## Тесты

```bash
cd go-service && go test ./... && cd ..
cd py-service && pytest && cd ..
```

В тестах py-service Go-сервис не нужен: вместо него `httpx.MockTransport`.

**Результат:** go test — 5 тестов, pytest — 9 passed.
