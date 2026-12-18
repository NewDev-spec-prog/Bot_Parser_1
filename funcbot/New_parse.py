from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bs4 import BeautifulSoup
import aiohttp
import asyncio
storage = {}
url = 'https://books.toscrape.com/catalogue/category/books/science-fiction_16/index.html'
async def se():
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            raw_text = response.text()
            rt = await raw_text
            soap = BeautifulSoup(rt, 'html.parser')
            qoute = soap.find('ul', class_='nav nav-list').find_all('li')
            for i in qoute:
                if i.find('a').text.replace('\n', '').strip() == 'Books':
                    continue
                else:
                    storage[i.find('a').text.replace('\n', '').strip()] = i.find('a').get('href').replace('../', '')
async def kb():
    if not storage:
        await se()
    keyboard = InlineKeyboardBuilder()
    for i in storage:
        keyboard.button(text=i, callback_data=storage[i])
    keyboard.button(text='Выгода', callback_data='best')
    keyboard.adjust(4)
    return keyboard.as_markup()