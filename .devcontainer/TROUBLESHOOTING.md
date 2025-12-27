# Troubleshooting Codespaces Auto-Start

## Как проверить, запускался ли postStartCommand

### 1. Проверить логи создания контейнера

В Codespaces логи всех команд (`postCreateCommand`, `postAttachCommand`, `postStartCommand`) сохраняются в специальном файле.

**Способ 1: Через UI VS Code**
1. Откройте Command Palette (Cmd/Ctrl + Shift + P)
2. Введите "View Creation Log"
3. Выберите "Codespaces: View Creation Log"

**Способ 2: Через файловую систему**
```bash
# Логи находятся в одном из этих мест:
cat /workspaces/.codespaces/.persistedshare/creation.log
cat ~/.config/vscode-remote/logs/*/devcontainer.log
ls -la /tmp/*.log
```

### 2. Проверить, запускался ли скрипт запуска сервера

```bash
# Проверить, есть ли процесс сервера
ps aux | grep external-retail-server

# Проверить, создавался ли лог-файл
ls -la /tmp/external_retail_server.log

# Проверить, создавался ли PID-файл
ls -la /tmp/external_retail_server.pid
```

### 3. Проверить статус сервера
```bash
./scripts/manage_server.sh status
```

## Известные проблемы и решения

### ❌ Проблема 1: log_info: command not found
**Причина:** В `scripts/create_python_venv.sh` использовалась несуществующая команда `log_info`

**Решение:** ✅ ИСПРАВЛЕНО - изменено на `print_info`

### ❌ Проблема 2: No `pyproject.toml` found
**Причина:** Скрипт `create_python_venv.sh` пытался запустить `uv sync` в корне монорепозитория, где нет `pyproject.toml`

**Решение:** ✅ ИСПРАВЛЕНО - добавлена проверка наличия `pyproject.toml` перед созданием venv

**Что делать:**
```bash
# Обновить код из репозитория
git pull

# Или перезапустить Codespace
```

### ❌ Проблема 3: postStartCommand не выполнился
**Возможные причины:**
1. Ошибка в предыдущих командах (postCreateCommand, postAttachCommand)
2. Таймаут выполнения
3. Ошибка в самом скрипте

**Что делать:**
```bash
# 1. Проверить логи (см. выше)

# 2. Запустить сервер вручную
./scripts/start_server_background.sh 8080

# 3. Проверить статус
./scripts/manage_server.sh status
```

### ❌ Проблема 4: Сервер запустился, но упал
**Проверка:**
```bash
# Посмотреть логи
./scripts/manage_server.sh logs

# Или напрямую
cat /tmp/external_retail_server.log
```

**Типичные ошибки:**
- Порт уже занят
- Не установлены зависимости
- Ошибка в JSON файлах данных

## Как запустить сервер вручную

### Вариант 1: Через manage_server.sh (рекомендуется)
```bash
./scripts/manage_server.sh start
```

### Вариант 2: Через start_server_background.sh
```bash
./scripts/start_server_background.sh 8080
```

### Вариант 3: Напрямую (для отладки)
```bash
cd mcp_servers/external_retail_server_v3
export JWT_SECRET_KEY="dev-secret-key"
export PORT=8080
uv sync
uv run external-retail-server-v3
```

## Проверка работоспособности

После запуска сервера:

```bash
# 1. Проверить статус
./scripts/manage_server.sh status

# 2. Проверить health endpoint
curl http://localhost:8080/health

# 3. Открыть в браузере
# Найдите forwarded port в VS Code (вкладка "Ports")
# Или постройте URL:
# https://${CODESPACE_NAME}-8080.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}
```

## Получить информацию о Codespace

```bash
# Имя Codespace
echo $CODESPACE_NAME

# Домен для port forwarding
echo $GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN

# Полный URL сервера
echo "https://${CODESPACE_NAME}-8080.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"

# Переменные окружения Codespace
env | grep CODESPACE
```

## Отладка postStartCommand

Если хотите проверить, что именно происходит при запуске:

### Способ 1: Добавить логирование во временный файл
```bash
# Измените postStartCommand в .devcontainer/devcontainer.json на:
"postStartCommand": "scripts/start_server_background.sh 8080 > /tmp/poststart.log 2>&1 || echo 'Failed' > /tmp/poststart_failed.txt"

# После rebuild проверьте:
cat /tmp/poststart.log
cat /tmp/poststart_failed.txt
```

### Способ 2: Запустить команду вручную
```bash
# Выполните ту же команду, что и postStartCommand
scripts/start_server_background.sh 8080
```

## Перезапуск Codespace с чистого листа

Если ничего не помогает:

### Вариант 1: Rebuild контейнера
1. Command Palette (Cmd/Ctrl + Shift + P)
2. "Codespaces: Rebuild Container"
3. Подождите, пока контейнер пересоберётся

### Вариант 2: Удалить и создать новый Codespace
1. Зайдите на GitHub
2. Code → Manage Codespaces
3. Удалите текущий Codespace
4. Создайте новый

## Финальная проверка после исправлений

```bash
# 1. Убедитесь, что все файлы актуальны
git status
git pull

# 2. Проверьте, что скрипты исполняемые
ls -la scripts/*.sh

# 3. Проверьте синтаксис скриптов
bash -n scripts/start_server_background.sh
bash -n scripts/manage_server.sh
bash -n scripts/create_python_venv.sh

# 4. Запустите сервер вручную
./scripts/manage_server.sh start

# 5. Проверьте работу
curl http://localhost:8080/health
./scripts/manage_server.sh status
```

## Полезные команды для мониторинга

```bash
# Проверить запущенные процессы Python
ps aux | grep python

# Проверить открытые порты
ss -tulpn | grep 8080
# или
lsof -i :8080

# Проверить использование ресурсов
top -p $(cat /tmp/external_retail_server.pid 2>/dev/null || echo 1)

# Следить за логами в реальном времени
./scripts/manage_server.sh logs follow
```

## Git Watchdog

### Что это такое?

Git Watchdog - это процесс, который автоматически мониторит репозиторий на наличие изменений и перезапускает сервер при их обнаружении.

Watchdog автоматически запускается при старте контейнера через `postStartCommand` в `devcontainer.json`:
```json
"postStartCommand": "scripts/start_server_background.sh 8080 && scripts/start_watchdog_background.sh 8080"
```

### Как проверить, работает ли watchdog?

```bash
# Проверить статус watchdog
./scripts/git_watchdog.sh status

# Проверить процесс
ps aux | grep git_watchdog

# Проверить PID файл
cat /tmp/git_watchdog.pid

# Посмотреть логи
tail -f /tmp/git_watchdog.log
```

### Как работает watchdog?

1. **Каждые 10 секунд** делает `git fetch` для проверки изменений
2. **Сравнивает** локальный и remote commit hash
3. **При обнаружении изменений**:
   - Выполняет `git pull`
   - Перезапускает сервер через `start_server_background.sh`
   - Логирует все действия

### Управление watchdog

```bash
# Остановить watchdog
./scripts/git_watchdog.sh stop

# Перезапустить watchdog
./scripts/git_watchdog.sh restart

# Запустить вручную
./scripts/start_watchdog_background.sh 8080
```

### Проблемы с watchdog

#### Watchdog не обнаруживает изменения

**Проверьте:**
```bash
# 1. Работает ли git fetch
git fetch origin $(git branch --show-current)

# 2. Настроен ли remote tracking
git branch -vv

# 3. Посмотрите логи на ошибки
tail -f /tmp/git_watchdog.log
```

#### Сервер не перезапускается после обнаружения изменений

**Проверьте:**
```bash
# 1. Логи сервера
tail -f /tmp/external_retail_server.log

# 2. Логи watchdog
tail -f /tmp/git_watchdog.log

# 3. Ручной перезапуск сервера
./scripts/start_server_background.sh 8080
```

#### Несколько экземпляров watchdog

Если случайно запустили несколько watchdog процессов:
```bash
# Найти все процессы
ps aux | grep git_watchdog

# Остановить все
pkill -f git_watchdog

# Запустить заново
./scripts/start_watchdog_background.sh 8080
```

### Полная документация

Подробная документация доступна в [docs/git_watchdog.md](../docs/git_watchdog.md)

## Контакты для поддержки

Если проблема не решается:
1. Сохраните логи: `./scripts/manage_server.sh logs > server_logs.txt`
2. Сохраните creation log из VS Code
3. Сохраните вывод: `./scripts/manage_server.sh status > status.txt`
4. Создайте issue с этой информацией

