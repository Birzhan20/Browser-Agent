# Browser AI Agent

Автономный AI-агент для управления браузером с использованием Anthropic Claude и Playwright.

## Возможности

- Автоматизация браузера через Playwright
- Автономное принятие решений на основе Claude
- Динамический анализ DOM-структуры страницы
- Скриншоты для визуального контекста
- Интерактивный терминальный интерфейс

## Установка

```bash
# Клонируйте репозиторий
git clone <repo-url>
cd browser-ai-agent

# Создайте виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или venv\Scripts\activate  # Windows

# Установите зависимости
pip install -r requirements.txt

# Установите браузеры Playwright
playwright install firefox
```

## Настройка

1. Скопируйте `.env.example` в `.env`:
```bash
cp .env.example .env
```

2. Добавьте ваш Anthropic API ключ в `.env`:
```
ANTHROPIC_API_KEY=your_api_key_here
```

## Использование

```bash
python -m src.main
```

### Примеры задач

- "Открой google.com и найди погоду в Алматы"
- "Зайди на hh.ru и найди вакансии AI Engineer"
- "Открой Яндекс Лавку и добавь хот-дог в корзину"

## Архитектура

```
src/
├── agent/          # Логика агента
│   ├── core.py     # Главный цикл (ReAct pattern)
│   ├── context.py  # Управление контекстом
│   └── prompts.py  # Системные промпты
├── browser/        # Управление браузером
│   ├── controller.py  # Playwright wrapper
│   ├── extractor.py   # Извлечение DOM
│   └── actions.py     # Действия браузера
├── llm/            # Интеграция с LLM
│   ├── client.py   # Anthropic клиент
│   └── tools.py    # Определения инструментов
└── main.py         # Точка входа
```

## Лицензия

MIT
