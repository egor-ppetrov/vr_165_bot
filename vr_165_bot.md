# vr_165_bot — school schedule bot (grades 5–11)

<a href="https://github.com/egor-ppetrov/vr_165_bot"><img src="https://img.shields.io/badge/Code-0B100D?style=flat-square&logo=github&logoColor=white" alt="Code"></a>
<a href="https://t.me/egor_ppetrov"><img src="https://img.shields.io/badge/Telegram-@egor_ppetrov-0B100D?style=flat-square&logo=telegram&logoColor=00FF41" alt="Telegram"></a>

A Telegram bot for a school schedule: students register by class and receive
tomorrow's event plan every day.

## Commands

| Command | What it does |
| :--- | :--- |
| `/start` | Register: pick your grade (5–11) |
| `/ras` | Tomorrow's plan for your grade — on demand |
| `/new` | Create an event (admin only, step-by-step form: name, grade, date, time, place, responsible person) |
| `/stop` | Unsubscribe from the mailing |

On top of that, the bot broadcasts tomorrow's plan to all active users every
day at 13:03 (`aioschedule`).

## Stack

`Python` `aiogram 2` `SQLite` `aioschedule`

- `main.py` — bot logic and the FSM event-creation form;
- `db.py` — the SQLite data layer;
- `Procfile` — worker entry point: `python main.py`.

## Running it

```bash
pip install -r requirements.txt
export BOT_TOKEN=...   # token from @BotFather — never commit it to the code
python main.py
```

> The bot token must come from the `BOT_TOKEN` environment variable, never from the source code.

---

## Русская версия

# vr_165_bot — бот расписания для классов 5–11

Telegram-бот школьного расписания: ученики регистрируются по классу и каждый
день получают план мероприятий на завтра.

### Команды

| Команда | Что делает |
| :--- | :--- |
| `/start` | Регистрация: указать класс (5–11) |
| `/ras` | План на завтра для вашего класса — по запросу |
| `/new` | Создать событие (только админ, пошаговая форма: название, класс, дата, время, место, ответственный) |
| `/stop` | Отписаться от рассылки |

Дополнительно бот сам рассылает план на завтра каждый день в 13:03
(`aioschedule`) всем активным пользователям.

### Стек

`Python` `aiogram 2` `SQLite` `aioschedule`

- `main.py` — логика бота и FSM-форма создания события;
- `db.py` — слой доступа к SQLite;
- `Procfile` — запуск воркера: `python main.py`.

### Запуск

```bash
pip install -r requirements.txt
export BOT_TOKEN=...   # токен от @BotFather — не коммитить в код
python main.py
```

> Токен бота должен задаваться переменной окружения (`BOT_TOKEN`), а не храниться в коде.
