# GUI Calculator (Python + Tkinter)

Настольный калькулятор с графическим интерфейсом на Tkinter, историей вычислений и поддержкой системного буфера обмена.

## Возможности
- Базовые арифметические операции и вычисления со скобками
- Защита от деления на ноль и некорректного ввода (AST-парсер вместо eval)
- История выполненных операций
- Экспорт результата в буфер обмена («Копия»)

## Запуск и разработка
```bash
python3 -m venv .venv
source .venv/bin/activate  # на Windows: .venv\Scripts\activate
pip install ruff pytest pytest-cov
python run.py
```

## Тестирование и стиль
- Проверка стиля: `ruff check .`
- Запуск тестов и отчёт покрытия:
  `pytest --cov=src/calculator --cov-report=term-missing --cov-fail-under=80`
