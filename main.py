import asyncio
import logging
import os
import re
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher, types, executor
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Text
from aiogram.dispatcher.filters.state import State, StatesGroup

from db import Database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Токен хранится только в переменной окружения, в коде он не записан.
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit(
        "Не задана переменная окружения BOT_TOKEN.\n"
        "Получите токен у @BotFather и запустите бота так:\n"
        "  export BOT_TOKEN=123456789:AA...\n"
        "  python main.py"
    )

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot, storage=MemoryStorage())
db = Database("db.sql")


class Form(StatesGroup):
    name = State()
    clas = State()
    date = State()
    time = State()
    locate = State()
    person = State()


def is_private(message: types.Message) -> bool:
    return message.chat.type == "private"


def valid_date(text) -> bool:
    try:
        datetime.strptime((text or "").strip(), "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


def valid_time(text) -> bool:
    return bool(re.fullmatch(r"\d{1,2}:[0-5]\d", (text or "").strip()))


# ---------------------------------------------------------------------------
# Регистрация пользователя
# ---------------------------------------------------------------------------

@dp.message_handler(commands=["start"])
async def start_command(message: types.Message):
    if not is_private(message):
        return
    if not db.user_exists(message.from_user.id):
        await bot.send_message(message.from_user.id, "Добро пожаловать! Введите класс (5-11):")
    else:
        await bot.send_message(
            message.from_user.id,
            "Добро пожаловать!\n"
            "Команды: /ras — планы на завтра, /stop — отписаться от рассылки.",
        )


@dp.message_handler(
    lambda m: m.text and m.text.strip().isdigit() and 5 <= int(m.text.strip()) <= 11
)
async def register_class(message: types.Message):
    if not is_private(message):
        return
    if db.user_exists(message.from_user.id):
        await bot.send_message(
            message.from_user.id,
            "Вы уже зарегистрированы. Сменить класс: /stop, затем /start.",
        )
        return
    clas = int(message.text.strip())
    db.add_user(message.from_user.id, message.from_user.username, clas)
    await bot.send_message(message.from_user.id, f"Вы зарегистрированы! Класс: {clas}.")


@dp.message_handler(commands=["stop"])
async def stop_command(message: types.Message):
    if not is_private(message):
        return
    db.del_user(message.from_user.id)
    await bot.send_message(message.from_user.id, "Вы отключены от рассылки.")


# ---------------------------------------------------------------------------
# Рассылка расписания на завтра
# ---------------------------------------------------------------------------

async def send_tomorrow_plans():
    """Отправить всем активным пользователям планы мероприятий на завтра."""
    tomorrow = (datetime.now() + timedelta(days=1)).date().isoformat()
    for (user_id,) in db.select_all_id():
        clas = db.get_user_clas(user_id)
        if not clas:
            continue
        schedule = db.check_schedule(tomorrow, clas[0][0])
        try:
            if not schedule:
                await bot.send_message(user_id, "На завтра нет мероприятий для вашего класса")
            else:
                await bot.send_message(user_id, "Планы на завтра для вашего класса:")
                for row in schedule:
                    await bot.send_message(
                        user_id,
                        f"{row[4]} - {row[2]}\n"
                        f"Место - {row[5] or 'не указано'}\n"
                        f"Ответственный - {row[6] or 'не указан'}",
                    )
        except Exception:
            # один недоступный пользователь (заблокировал бота) не должен
            # останавливать рассылку остальным
            logger.warning("Не удалось отправить расписание пользователю %s", user_id, exc_info=True)


@dp.message_handler(commands=["ras"])
async def ras_command(message: types.Message):
    if not is_private(message):
        return
    await send_tomorrow_plans()


# ---------------------------------------------------------------------------
# Создание мероприятия (только для админа, роль = 1)
# ---------------------------------------------------------------------------

@dp.message_handler(commands=["new"])
async def new_event(message: types.Message):
    if not is_private(message):
        return
    roles = db.select_user_id_role(message.from_user.id)
    if roles and roles[0][0] == 1:
        await Form.name.set()
        await bot.send_message(
            message.from_user.id,
            "Введите название:\nЕсли передумали, введите /cancel",
        )
    else:
        await bot.send_message(message.from_user.id, "Вы не админ(")


@dp.message_handler(state="*", commands="cancel")
@dp.message_handler(Text(equals="отмена", ignore_case=True), state="*")
async def cancel_handler(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        return
    await state.finish()
    await message.reply("Создание отменено!")


@dp.message_handler(state=Form.name)
async def form_name(message: types.Message, state: FSMContext):
    if not message.text or not message.text.strip():
        await bot.send_message(message.from_user.id, "Отправьте название текстом:")
        return
    async with state.proxy() as data:
        data["name"] = message.text.strip()
    await Form.next()
    await bot.send_message(
        message.from_user.id,
        "Введите класс (например: 8)\nЕсли передумали, введите /cancel:",
    )


@dp.message_handler(
    lambda m: not (m.text and m.text.strip().isdigit() and 1 <= int(m.text.strip()) <= 11),
    state=Form.clas,
)
async def form_clas_invalid(message: types.Message):
    await bot.send_message(message.from_user.id, "Введите число от 1 до 11!")


@dp.message_handler(state=Form.clas)
async def form_clas(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data["clas"] = message.text.strip()
    await Form.next()
    await bot.send_message(
        message.from_user.id,
        "Введите дату\nФормат: ГОД-МЕСЯЦ-ЧИСЛО\nНапример: 2024-04-07\n"
        "Если передумали, введите /cancel:",
    )


@dp.message_handler(lambda m: not valid_date(m.text), state=Form.date)
async def form_date_invalid(message: types.Message):
    await bot.send_message(
        message.from_user.id,
        "Неверный формат даты! Пример: 2024-04-07",
    )


@dp.message_handler(state=Form.date)
async def form_date(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data["date"] = message.text.strip()
    await Form.next()
    await bot.send_message(
        message.from_user.id,
        "Введите время\nФормат: ЧЧ:ММ, например: 14:30\n"
        "Если передумали, введите /cancel:",
    )


@dp.message_handler(lambda m: not valid_time(m.text), state=Form.time)
async def form_time_invalid(message: types.Message):
    await bot.send_message(
        message.from_user.id,
        "Неверный формат времени! Пример: 14:30",
    )


@dp.message_handler(state=Form.time)
async def form_time(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data["time"] = message.text.strip()
    await Form.next()
    await bot.send_message(
        message.from_user.id,
        "Введите место проведения\nЕсли передумали, введите /cancel:",
    )


@dp.message_handler(state=Form.locate)
async def form_locate(message: types.Message, state: FSMContext):
    if not message.text or not message.text.strip():
        await bot.send_message(message.from_user.id, "Отправьте место текстом:")
        return
    async with state.proxy() as data:
        data["locate"] = message.text.strip()
    await Form.next()
    await bot.send_message(
        message.from_user.id,
        "Введите ответственного за мероприятие.\n"
        "Вы можете также указать ссылку на профиль в телеграм по примеру: @имя_пользователя\n"
        "Если передумали, введите /cancel:",
    )


@dp.message_handler(state=Form.person)
async def form_person(message: types.Message, state: FSMContext):
    if not message.text or not message.text.strip():
        await bot.send_message(message.from_user.id, "Отправьте имя текстом:")
        return
    async with state.proxy() as data:
        data["person"] = message.text.strip()
        db.new_schedule(
            data["clas"], data["name"], data["date"], data["time"],
            data["locate"], data["person"],
        )
        await bot.send_message(
            message.from_user.id,
            f"Событие создано!\n"
            f"{data['date']} - {data['time']}\n"
            f"{data['name']}\n"
            f"Место - {data['locate']}\n"
            f"Ответственный - {data['person']}",
        )
    await state.finish()


# ---------------------------------------------------------------------------
# Ответ на непонятные сообщения (вместо старого catch-all do_sched,
# который падал с TypeError и при этом слал рассылку всем пользователям)
# ---------------------------------------------------------------------------

@dp.message_handler()
async def fallback(message: types.Message):
    await message.answer(
        "Не понял команду. Доступно:\n"
        "/start — регистрация\n"
        "/ras — планы мероприятий на завтра\n"
        "/stop — отписаться от рассылки\n"
        "/new — создать событие (только админ)"
    )


# ---------------------------------------------------------------------------
# Ежедневная автоматическая рассылка в 13:03.
# Вместо aioschedule, который падает на Python 3.11+ — простой цикл asyncio.
# ---------------------------------------------------------------------------

async def scheduler(check_interval: float = 20.0):
    last_sent_date = None
    while True:
        now = datetime.now()
        if (now.hour, now.minute) == (13, 3) and last_sent_date != now.date():
            last_sent_date = now.date()
            logger.info("Ежедневная рассылка планов на завтра")
            try:
                await send_tomorrow_plans()
            except Exception:
                logger.exception("Ошибка ежедневной рассылки")
        await asyncio.sleep(check_interval)


async def on_startup(dp):
    asyncio.create_task(scheduler())


if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=False, on_startup=on_startup)
