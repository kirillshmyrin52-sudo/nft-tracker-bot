# NFT Tracker Bot

Telegram-бот для отслеживания NFT-холдеров на **TON** и **Ethereum**.

## Возможности

- Список холдеров коллекции
- Проверка NFT на любом кошельке
- Поддержка TON + Ethereum
- Готовность к мониторингу и поиску связанных Telegram-аккаунтов

## Деплой через GitHub + Railway (с телефона)

### 1. Создай репозиторий на GitHub

1. Открой github.com в браузере
2. Нажми **+** → **New repository**
3. Название: `nft-tracker-bot`
4. Сделай **Public**
5. Нажми **Create repository**

### 2. Загрузи файлы

Самый простой способ с телефона:

- Используй GitHub веб-интерфейс: **Add file** → **Upload files**
- Загрузи все файлы из папки проекта

### 3. Деплой на Railway

1. Зайди на railway.app
2. Войди через GitHub
3. **New Project** → **Deploy from GitHub repo**
4. Выбери репозиторий `nft-tracker-bot`
5. Railway сам подхватит Python

### 4. Добавь переменные окружения

В Railway → Variables добавь:

```
BOT_TOKEN=твой_токен_бота
ADMIN_IDS=твой_telegram_id
ALCHEMY_API_KEY=ключ_от_alchemy
TONAPI_KEY=ключ_от_tonapi
```

### 5. Start Command

В настройках сервиса укажи:

```
python -m bot.main
```

После деплоя бот должен заработать.

## Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Справка |
| `/holders ton <адрес>` | Холдеры TON-коллекции |
| `/holders eth <контракт>` | Холдеры Ethereum-коллекции |
| `/check ton <кошелёк>` | NFT на TON-кошельке |
| `/check eth <адрес>` | NFT на Ethereum-адресе |
| `/add ton <адрес> <имя>` | Добавить коллекцию (админ) |

## Получение ключей

- **Bot Token** → @BotFather
- **Alchemy** → alchemy.com (бесплатный аккаунт)
- **TON API** → tonapi.io (необязательно)
