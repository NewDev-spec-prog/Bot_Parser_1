from aiogram import Bot, Dispatcher, F
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from funcbot.New_parse import kb
from funcbot.Parse_Web import final
import asyncio
from secret.tok import token
dp = Dispatcher()

keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='В начало', callback_data='back')]])
user_dict = {}
best_price = []
class Search(StatesGroup):
    category = State()
    search = State()
@dp.callback_query(F.data == 'back')
async def in_start(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(text='Мы вернулись в начало, выберете жанр', reply_markup= await kb())
@dp.callback_query(F.data)
async def call(callback: CallbackQuery, state: FSMContext):
    if callback.data != 'best':
        await state.set_state(Search.search)
        text = callback.data
        url = 'https://books.toscrape.com/catalogue/category/books/'
        url += text
        user_dict[callback.from_user.id] = url
        await callback.message.edit_text(text='Отлично, категория выбрана, теперь напишите название книги', reply_markup=keyboard)
    else:
        if not best_price:
            await callback.message.edit_text(text='На данный момент ничего не нашлось', reply_markup= await kb())
        else:
            text = ''
            for i in best_price:
                text += f'{i['Название']} - {i['Цена']}\n'
            await callback.answer(text = f'Лучшие предложения:\n{text}', show_alert=True)
@dp.message(Search.search)
async def s(message: Message, state: FSMContext):
    result = await final(user_dict[message.from_user.id], message.text)
    if result != 0:
        await message.answer(f'Результат: {result[0]}', reply_markup=keyboard)
        if len(best_price) < 3:
            if result[-1] not in best_price:
                best_price.append(result[-1])
                best_price.sort(key=lambda x: x['Цена'])
        else:
            if result[-1] not in best_price:
                best_price.append(result[-1])
                best_price.sort(key=lambda x: x['Цена'])
                best_price.pop()
    else:
        await message.answer('К сожалению, ничего не найдено', reply_markup=keyboard)
    await state.clear()
@dp.message(CommandStart())
async def start(message: Message):
    await message.answer('Приветстсвую, дорогой читатель, тут ты можешь выбрать жанр и найти нужную книгу', reply_markup= await kb())

@dp.message(F.text)
async def answer_text(message: Message):
    await message.answer('Извините, я Вас не понял')

async def main():
    bot = Bot(token=token())
    await dp.start_polling(bot)
try:
    print('Бот запущен')
    asyncio.run(main())
except KeyboardInterrupt:
    print('Бот остановлен')