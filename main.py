import logging
from aiogram import Bot, Dispatcher, types, executor
from db import Database
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Text
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.contrib.fsm_storage.memory import MemoryStorage
import asyncio
import aioschedule
from datetime import datetime
from datetime import timedelta

logging.basicConfig(level=logging.INFO)
bot = Bot(token="6968042178:AAEo0iaZl1vPRZ3GFjQubZvJloDH_4oY4sM") 
dp = Dispatcher(bot, storage=MemoryStorage())
db = Database('db.sql')

class reg(StatesGroup):
    user_id = State()
    clas = State()
@dp.message_handler(commands=['start'])
async def start_command(message: types.Message):
    if message.chat.type == 'private':
        if not db.user_exists(message.from_user.id):
            await bot.send_message(message.from_user.id, "Добро пожаловать! Введите класс:")
        else:
            await bot.send_message(message.from_user.id, f"Добро пожаловать")
@dp.message_handler(text=['5'])
async def five(message: types.Message):
    if not db.user_exists(message.from_user.id):
        db.add_user(message.from_user.id, message.from_user.username, 5)
        await bot.send_message(message.from_user.id, "Вы зарегистрированны!")
@dp.message_handler(text=['6'])
async def six(message: types.Message):
    if not db.user_exists(message.from_user.id):
        db.add_user(message.from_user.id, message.from_user.username, 6)
        await bot.send_message(message.from_user.id, "Вы зарегистрированны!")
@dp.message_handler(text=['7'])
async def seven(message: types.Message):
    if not db.user_exists(message.from_user.id):
        db.add_user(message.from_user.id, message.from_user.username, 7)
        await bot.send_message(message.from_user.id, "Вы зарегистрированны!")
@dp.message_handler(text=['8'])
async def eigth(message: types.Message):
    if not db.user_exists(message.from_user.id):
        db.add_user(message.from_user.id, message.from_user.username, 8)
        await bot.send_message(message.from_user.id, "Вы зарегистрированны!")
@dp.message_handler(text=['9'])
async def nine(message: types.Message):
    if not db.user_exists(message.from_user.id):
        db.add_user(message.from_user.id, message.from_user.username, 9)
        await bot.send_message(message.from_user.id, "Вы зарегистрированны!")

@dp.message_handler(commands=['stop'])
async def start_command(message: types.Message):
    db.del_user(message.from_user.id)
    await bot.send_message(message.from_user.id, "Вы удалены из базы!")

@dp.message_handler(commands=['ras'])
async def ras(message: types.Message):
    tomorrow = datetime.now().date() + timedelta(days=1)
    users_id = db.select_all_id()
    for us in users_id:
        clas = db.get_user_clas(us[0])
        schedule = db.check_schedule(tomorrow, str(clas[0])[1])
        if len(schedule) == 0:
            await bot.send_message(us[0], f"На завтра нет мероприятий для вашего класса")
        else:
            await bot.send_message(us[0], f"Планы на завтра для вашего класса:")
            for row in schedule:
                await bot.send_message(us[0], f"{row[4]} - {row[2]}\nМесто - {row[5]}\nОтветственный - {row[6]}")




class Form(StatesGroup):
    name = State()
    clas = State()
    date = State()
    time = State()
    locate = State()
    person = State()


@dp.message_handler(commands=['new'])
async def start_command(message: types.Message):
    if message.chat.type == 'private':
        role = db.select_user_id_role(message.from_user.id)
        for us in role:
            if us[0] == 1:
                await Form.name.set()
                await bot.send_message(message.from_user.id, "Введите название:\nЕсли передумали, введите /cancel")
            else:
                await bot.send_message(message.from_user.id, "Вы не админ(")

@dp.message_handler(state='*', commands='cancel')
@dp.message_handler(Text(equals='отмена', ignore_case=True), state='*')
async def cancel_handler(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        return
    await state.finish()
    await message.reply('Создание отменено!')

@dp.message_handler(state=Form.name)
async def name(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data['name'] = message.text
    await Form.next()
    await bot.send_message(message.from_user.id, "Введите класс\nЕсли передумали, введите /cancel:")

@dp.message_handler(lambda message: not message.text.isdigit(), state=Form.clas)
async def process_clas_invalid(message: types.Message):
    await bot.send_message(message.from_user.id, "Введите число!")

@dp.message_handler(state=Form.clas)
async def clas(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data['clas'] = message.text
    await Form.next()
    await bot.send_message(message.from_user.id, "Введите дату\nФормат: ГОД-МЕСЯЦ-ЧИСЛО\nНапример: 2024-04-07\nЕсли передумали, введите /cancel:")

@dp.message_handler(state=Form.date)
async def clas(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data['date'] = message.text
    await Form.next()
    await bot.send_message(message.from_user.id, "Введите время\nЕсли передумали, введите /cancel:")

@dp.message_handler(state=Form.time)
async def clas(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data['time'] = message.text
    await Form.next()
    await bot.send_message(message.from_user.id, "Введите место проведения\nЕсли передумали, введите /cancel:")

@dp.message_handler(state=Form.locate)
async def clas(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data['locate'] = message.text
    await Form.next()
    await bot.send_message(message.from_user.id, "Введите ответственного за мероприятие\nВы можете также указать ссылку на профиль в телеграм по примеру: @имя пользовантеля\nЕсли передумали, введите /cancel:")

@dp.message_handler(state=Form.person)
async def time(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data['person'] = message.text
    db.new_schedule(data['clas'], data['name'], data['date'], data['time'], data['locate'], data['person'])
    await bot.send_message(message.from_user.id, f"Событие создано!\n{data['date']} - {data['time']}\n{data['name']}\nМесто - {data['locate']}\nОтветственный - {data['person']}")
    await state.finish()


@dp.message_handler()
async def do_sched():
    tomorrow = datetime.now().date() + timedelta(days=1)
    users_id = db.select_all_id()
    for us in users_id:
        clas = db.get_user_clas(us[0])
        schedule = db.check_schedule(tomorrow, str(clas[0])[1])
        if len(schedule) == 0:
            await bot.send_message(us[0], f"На завтра нет мероприятий для вашего класса")
        else:
            await bot.send_message(us[0], f"Планы на завтра для вашего класса:")
            for row in schedule:
                await bot.send_message(us[0], f"{row[4]} - {row[2]}\nМесто - {row[5]}\nОтветственный - {row[6]}")

async def scheduler():
    aioschedule.every().day.at("13:03").do(do_sched)
    while True:
        await aioschedule.run_pending()
        await asyncio.sleep(1)


async def on_startup(dp):
    asyncio.create_task(scheduler())



if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=False, on_startup=on_startup)
