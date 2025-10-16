import asyncio

import config
import pytz
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.utils import formatting
from aiogram.utils.keyboard import InlineKeyboardBuilder
from api import APIError, get_task, get_user_tasks, set_task_as_succeeded
from models import Task

bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def start_handler(message: types.Message):
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Мои задачи")]
        ],
        resize_keyboard=True
    )
    await message.answer("Привет! 👋 Нажми кнопку ниже, чтобы посмотреть задачи.", reply_markup=keyboard)


@dp.message(lambda msg: msg.text == "Мои задачи")
async def show_tasks(message: types.Message):
    builder = InlineKeyboardBuilder()

    try:
        tasks = await get_user_tasks(message.from_user.id)
    except APIError:
        return message.answer("Что-то пошло не так, вернитесь позднее")
    tasks_validated = [Task.model_validate(t) for t in tasks]

    for t in tasks_validated:
        builder.button(text=t.title, callback_data=f"task_{t.id}")

    builder.adjust(1)

    await message.answer("Вот список твоих задач:", reply_markup=builder.as_markup())


@dp.callback_query(lambda c: c.data.startswith("task_"))
async def task_callback(callback: types.CallbackQuery):
    task_id = callback.data.split("_")[1]
    try:
        task_raw = await get_task(task_id)
    except APIError:
        return callback.answer("Что-то пошло не так, вернитесь позднее")
    task = Task.model_validate(task_raw)

    builder = InlineKeyboardBuilder()
    builder.button(text="Отметить как выполненную", callback_data=f"task:ack:{task_id}")

    deadline_tz = task.deadline_at.astimezone(pytz.timezone("Europe/Moscow"))
    deadline = f"{deadline_tz.strftime('%d.%m.%Y %H:%M')!s} (MSK)"

    task_text = formatting.as_list(
        formatting.as_key_value(formatting.Bold("Название"), task.title),
        formatting. as_key_value(formatting.Bold("Проект"), task.project_name),
        formatting. as_key_value(formatting.Bold("Описание"), task.description),
        formatting.as_key_value(formatting.Bold("Статус"), task.status),
        formatting.as_key_value(formatting.Bold("Дедлайн"), deadline),
    )

    await callback.message.answer(**task_text.as_kwargs(), reply_markup=builder.as_markup())
    await callback.answer()


@dp.callback_query(lambda c: c.data.startswith("task:ack"))
async def task_ack_callback(callback: types.CallbackQuery):
    task_id = callback.data.split(":")[2]
    try:
        await set_task_as_succeeded(task_id)
    except APIError:
        return callback.answer("Что-то пошло не так, вернитесь позднее")

    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Выполнено", callback_data="empty_call")
    await callback.message.edit_reply_markup(reply_markup=builder.as_markup())
    await callback.answer("Выполено")


@dp.callback_query(lambda c: c.data == "empty_call")
async def empty_call_handler(callback: types.CallbackQuery):
    """If using buttons for info only, this callback will help"""
    config.log.debug("empty call")
    await callback.answer()


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
