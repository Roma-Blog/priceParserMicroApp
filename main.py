from bs4 import BeautifulSoup
import requests, argparse, validators

#Для обработки ошибок
class URLValidationError(Exception):
    pass

class SelectorError(Exception):
    pass

class ResponseError(Exception):
    pass

start_page = 1 #Стартовая страница пагинации
product_data = []
list_proxies = []
proxies = {}

# Обработка обязательных аргументов скрипта ____________
arguments_pars = argparse.ArgumentParser(
    description="Скрипт для парсинга каталога товаров.",
    epilog="Пример использования:\n  python ваш_скрипт.py http://site.com --sel_item .item --sel_link a.link --sel_name .product-name --sel_price .product-price --param_page PAGEN_1= --max_page 10 --proxy http/123.123.123.123:80 http/124.124.124.124:80"
)

arguments_pars.add_argument('url', type=str, help="URL каталога")
arguments_pars.add_argument('--sel_item', type=str, help="Селектор элемента каталога")
arguments_pars.add_argument('--sel_name', type=str, help="Селектор для названия товара")
arguments_pars.add_argument('--sel_link', type=str, help="Селектор для ссылки товара")
arguments_pars.add_argument('--sel_price', type=str, help="Селектор для цены товара")
arguments_pars.add_argument('--param_page', type=str, help="Get парамет пагинации")
arguments_pars.add_argument('--max_page', type=int, help="Количество страниц пагинации")
arguments_pars.add_argument('--start_page', type=int, help="Необязательный аргумент — страница, с которой начинается пагинация")
arguments_pars.add_argument('--proxy', nargs='+', help="Список прокси в виде http/123.123.123.123:80")

args = arguments_pars.parse_args()

for arg, value in vars(args).items():
    if value is None and arg != 'start_page':
        if arg != 'url':
            raise ValueError('Ошибка: --' + arg + ' обязательный аргумент.')
        else:
            raise ValueError('Ошибка: url каталога обязательный аргумент.')
    
    if not validators.url(value) and arg == 'url':
        raise URLValidationError('Ошибка: url не корректный ' + value)

if not args.start_page is None:
    start_page = args.start_page

for item in args.proxy:
    list_proxies.append({
        item.split('/')[0]: item.split('/')[1]
    })

def get_proxies(_list_p:list):
    for _proxy in _list_p:
        yield _proxy 

generator_proxy = get_proxies(list_proxies)
proxies = next(generator_proxy)

# Парсинг товаров
for i in range(start_page, args.max_page):

    is_proxy_good = False

    while not is_proxy_good:
        try:
            response = requests.get(args.url + args.param_page + str(args.max_page), proxies=proxies, timeout=5)
            is_proxy_good = True

            #Проверяем код ответа
            if response.status_code != 200:
                raise ResponseError('Код ошибки: ' + str(response.status_code))
            
            #Парсим цены на товары
            soup = BeautifulSoup(response.content, 'html.parser')
            product_items = soup.select(args.sel_item)

            for item in product_items:
                _url = item.select_one(args.sel_name)
                _name = item.select_one(args.sel_name)
                _price = item.select_one(args.sel_price)

                if not _url:
                    raise SelectorError(f"Селектор для ссылки товара не найден.")
                if not _name:
                    raise SelectorError(f"Селектор для названия товара не найден.")
                if not _price:
                    raise SelectorError(f"Селектор для цены товара не найден.")

                product_data.append({
                    'url' : _url.get('href'),
                    'name' : _name.text.strip(), 
                    'prece' : _price.text.strip()})
            
        except:
            proxies = next(generator_proxy)
        
print(product_data)







        






