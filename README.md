# URL Shortener & Analytics Service

[![Python](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/fastapi-0.104.1-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/docker-compose-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Микросервис для сокращения ссылок с полной аналитикой, созданный как пет-проект для демонстрации навыков backend разработки на Python.

## 🚀 Возможности

- ✂️ **Создание коротких ссылок** из любых URL
- 🔗 **Автоматический редирект** по коротким ссылкам
- 📊 **Полная аналитика** по каждому клику:
  - IP-адреса пользователей
  - Информация о браузерах и устройствах
  - Источники переходов (реферреры)
  - Точное время кликов (по Московскому времени)
- 📈 **Сводная статистика** по ссылкам
- 📉 **Мониторинг в реальном времени** с Prometheus и Grafana
- 🐳 **Docker-контейнеризация** для легкого развертывания
- 📚 **Автодокументация** API (Swagger/OpenAPI)
- 🧪 **Тестирование** с pytest

## 🛠️ Технологии

- **Python 3.11** - основной язык программирования
- **FastAPI** - асинхронный веб-фреймворк
- **PostgreSQL** - реляционная база данных
- **SQLAlchemy 2.0** - ORM с асинхронной поддержкой
- **Docker & Docker Compose** - контейнеризация и оркестрация
- **Prometheus** - сбор метрик производительности
- **Grafana** - визуализация метрик и создание дашбордов
- **Pytest** - автоматическое тестирование
- **Pydantic** - валидация данных и сериализация

## 🔐 Безопасность

### Конфигурация

Проект использует переменные окружения для хранения конфиденциальных данных:

1. **Скопируйте шаблон конфигурации:**
   ```bash
   cp .env.example .env
   ```

2. **Отредактируйте файл `.env`** с вашими данными:
   ```env
   POSTGRES_DB=url_shortener
   POSTGRES_USER=your_username
   POSTGRES_PASSWORD=your_secure_password
   DATABASE_URL=postgresql+asyncpg://your_username:your_secure_password@db:5432/url_shortener
   SECRET_KEY=your_very_secret_key_here
   ```

### ⚠️ Важно

- **Никогда не коммитьте файл `.env` в репозиторий**
- Файл `.env` уже добавлен в `.gitignore`
- Используйте сильные пароли в production
- В коде НЕТ дефолтных паролей - всё берется из переменных окружения

## 📦 Установка и запуск

### С помощью Docker (рекомендуется)

```bash
# Клонируем репозиторий
git clone https://github.com/ваш-логин/url-shortener.git
cd url-shortener

# Создаем файл конфигурации из шаблона
cp .env.example .env

# Редактируем .env файл с вашими данными
# nano .env или откройте в вашем редакторе

# Запускаем все сервисы
docker-compose up -d

# Сервисы будут доступны:
# 🌐 API и документация: http://localhost:8000
# 📊 Prometheus: http://localhost:9090
# 📈 Grafana: http://localhost:3000
```

### Локальная установка (для разработки)

```bash
# Создаем виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Устанавливаем зависимости
pip install -r requirements.txt

# Создаем .env файл
cp .env.example .env
# Редактируем .env с вашими данными

# Запускаем приложение
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📚 API Endpoints

### Создание короткой ссылки
```http
POST /api/v1/urls/
Content-Type: application/json

{
  "original_url": "https://очень-длинная-ссылка.com/с-параметрами"
}
```

### Перенаправление по короткой ссылке
```http
GET /api/v1/urls/{short_code}
```

### Получение информации о ссылке
```http
GET /api/v1/urls/{short_code}/info
```

### Сводная аналитика по ссылке
```http
GET /api/v1/analytics/summary/{short_code}?days=30
```

### Детальная информация о кликах
```http
GET /api/v1/analytics/clicks/{short_code}?skip=0&limit=100
```

## 📊 Пример использования

### 1. Создание короткой ссылки:
```bash
curl -X POST http://localhost:8000/api/v1/urls/ \
  -H "Content-Type: application/json" \
  -d '{"original_url": "https://github.com"}'
```

Ответ:
```json
{
  "id": 1,
  "original_url": "https://github.com",
  "short_code": "abc123",
  "full_short_url": "http://localhost:8000/api/v1/urls/abc123",
  "created_at": "2024-01-15T10:30:00",
  "expires_at": null,
  "click_count": 0
}
```

### 2. Переход по ссылке:
Открой в браузере: `http://localhost:8000/api/v1/urls/abc123`

### 3. Просмотр аналитики:
```bash
curl http://localhost:8000/api/v1/analytics/summary/abc123
```

```json
{
  "total_clicks": 45,
  "unique_ips": 32,
  "top_referrers": {
    "https://google.com": 15
  },
  "clicks_by_day": {
    "2024-01-15": 12,
    "2024-01-16": 18
  }
}
```

### 4. Детальная аналитика кликов:
```bash
curl http://localhost:8000/api/v1/analytics/clicks/abc123
```

```json
[
  {
    "id": 78,
    "ip_address": "172.19.0.1",
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "referrer": "https://google.com",
    "timestamp": "2025-08-13T22:01:52.440184",
    "readable_timestamp": "2025-08-14 01:01:52"
  }
]
```

## 📈 Мониторинг с Prometheus и Grafana

### Prometheus
- **Адрес:** http://localhost:9090
- **Метрики:** Количество запросов, время ответа, ошибки

### Grafana
- **Адрес:** http://localhost:3000
- **Логин:** admin
- **Пароль:** admin
- **Возможности:** Создание дашбордов, визуализация метрик

## 🧪 Тестирование

```bash
# Запуск тестов
docker exec -it url_shortener_app pytest

# Запуск с покрытием
docker exec -it url_shortener_app pytest --cov=app tests/
```

## 🏗️ Структура проекта

```
url-shortener/
├── app/
│   ├── api/          # API роуты
│   ├── models/       # Модели базы данных
│   ├── schemas/      # Pydantic схемы
│   ├── core/         # Конфигурация и настройки
│   ├── utils/        # Вспомогательные функции
│   └── main.py       # Точка входа приложения
├── tests/            # Тесты
├── docker/           # Docker конфигурации
├── docker-compose.yml # Оркестрация контейнеров
├── Dockerfile        # Конфигурация приложения
├── requirements.txt  # Зависимости
├── .env.example      # Шаблон конфигурации
├── .gitignore        # Игнорируемые файлы
├── LICENSE           # Лицензия
└── README.md         # Документация
```

## 🚀 Для чего этот проект?

Этот пет-проект создан для демонстрации профессиональных навыков backend-разработчика:

- **Работа с асинхронными фреймворками** (FastAPI)
- **Проектирование REST API** с валидацией данных
- **Работа с реляционными базами данных** (PostgreSQL)
- **Контейнеризация приложений** (Docker)
- **Настройка мониторинга и метрик** (Prometheus + Grafana)
- **Написание автоматических тестов** (pytest)
- **Документирование API** (Swagger/OpenAPI)
- **Безопасное хранение конфигурации** (переменные окружения)

## 📈 Планы по улучшению

- [ ] Добавить аутентификацию и авторизацию
- [ ] Реализовать rate limiting для защиты от DDoS
- [ ] Добавить кэширование с Redis
- [ ] Расширить аналитику (геолокация, устройства)
- [ ] Добавить админ-панель
- [ ] Реализовать автоматическое удаление устаревших ссылок

## 👨‍💻 Автор

Создано как пет-проект для демонстрации навыков Python Backend разработки.

## 📄 Лицензия

MIT License - см. файл [LICENSE](LICENSE) для подробностей.