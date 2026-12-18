from bs4 import BeautifulSoup
import aiohttp
import asyncio

async def signal(user_url: str, book_search: str):
    book = ''
    async with aiohttp.ClientSession() as session:
        async with session.get(user_url) as response:
            raw_text = await response.text()
            soap = BeautifulSoup(raw_text, 'html.parser')
            qoute = soap.find('section').find_all('li', class_='col-xs-6 col-sm-4 col-md-3 col-lg-3')
            for i in qoute:
                name = i.find('h3').find('a').get('title')
                u_b = i.find('h3').find('a').get('href').replace('../', '')
                if name == book_search:
                    book = name
                    url_book = u_b
            if book == book_search:
                return book, f'https://books.toscrape.com/catalogue/{url_book}'
            else:
                return None, raw_text
async def search(user_url: str, book_search: str):
    next_step = 'index.html'
    url = user_url
    book = ''
    while next_step:
        res = await signal(url, book_search)
        if res[0] == None:
            raw_text = res[-1]
            soap = BeautifulSoup(raw_text, 'html.parser')
            qoute = soap.find_all('ul', class_='pager')
            page = None
            for i in qoute:
                if i.find('li', class_='next') == None:
                    page = None
                    break
                page = i.find('li', class_='next').find('a').get('href')
                break
            if page != None:
                url = url.replace(next_step, page)
                next_step = page
            elif page == None and book == '':
                return 'Ничего не найдено'
        else:
            return res[0], res[-1]
async def final(user_url: str, book_search: str):
    res = await search(user_url, book_search)
    if res != 'Ничего не найдено':
        async with aiohttp.ClientSession() as session:
            async with session.get(url = res[-1]) as response:
                raw_text = await response.text()
                soap = BeautifulSoup(raw_text, 'html.parser')
                qoute = soap.find_all('div', class_='row')
                rate_sys = {'One': '★', 'Two': '★★', 'Three': '★★★', 'Four': '★★★★', 'Five': '★★★★★'}
                for i in qoute:
                    name = i.find('h1')
                    if name != None:
                        price = i.find('p', class_='price_color').text
                        price = float(price[1:])
                        status = i.find('p', class_='instock availability').get('class')
                        if status[0] == 'instock':
                            status = 'В наличии'
                        else:
                            status = 'Отсутствует'
                        rate = i.find('p', class_='star-rating').get('class')[-1]
                        rate = rate_sys[rate]
                        result = f'Книга: {res[0]}\nОценка: {rate}\nСтатус: {status}\nЦена: {price}\nСсылка: {res[-1]}'
                        dict_result = {'Название': res[0], 'Цена': price}
                        return result, dict_result
    else:
        return 0
                    

print(asyncio.run(final('https://books.toscrape.com/catalogue/category/books/travel_2/index.html', "It's Only the Himalayas")))