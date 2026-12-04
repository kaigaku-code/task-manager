# Базовый образ Python
FROM python:3.10-slim

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем зависимости и устанавливаем их
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь код приложения
COPY . .

# Команда запуска сервера (по умолчанию)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]