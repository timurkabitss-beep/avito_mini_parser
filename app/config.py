"""Конфигурация приложения."""

ARTICLES = {
    "223112R020": "Прокладка головки блока цилиндра",
    "233002F700": "Балансирный вал в сборе",
}

REGION_PATH = "moskva_i_mo"

# Дополнительные параметры поискового URL можно задать здесь.
# Например, если в браузере выбран фильтр "Новое", можно скопировать параметр вида f=...
# Важно: не копируйте cookies, токены, логины и другие секреты.
EXTRA_QUERY = ""

TOP_N = 5

REQUEST_TIMEOUT = 15.0
DELAY_SECONDS = 1.0

DEFAULT_FIXTURES_DIR = "fixtures"
DEFAULT_OUTPUT = "result.xlsx"

SEARCH_URL_TEMPLATE = "https://www.avito.ru/{region}?q={query}"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,*/*;q=0.8"
    ),
    "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
}

OUTPUT_COLUMNS = [
    "Артикул",
    "Поисковый запрос",
    "Заголовок",
    "Цена",
    "Город/регион",
    "Состояние",
    "Ссылка",
    "Место по цене",
    "Дата и время проверки",
    "Статус",
]

CARD_SELECTORS = [
    '[data-marker="snippet-list-item"]',
    '[data-testid="item-card"]',
    "article.item-card",
    "div.item-card",
    "div.serp-item",
    'div[class*="item-card"]',
]

TITLE_SELECTORS = [
    '[data-marker="snippet-link"]',
    '[data-testid="snippet-link"]',
    "h3",
    "a[href]",
    ".title",
]

PRICE_SELECTORS = [
    '[data-marker="snippet-price"]',
    '[data-testid="snippet-price"]',
    ".price",
    '[class*="price"]',
    'meta[itemprop="price"]',
]

LOCATION_SELECTORS = [
    '[data-marker="snippet-location"]',
    '[data-testid="location"]',
    ".location",
    '[class*="location"]',
]

CONDITION_SELECTORS = [
    '[data-testid="condition"]',
    ".condition",
    '[itemprop="itemCondition"]',
]

LINK_SELECTORS = [
    '[data-marker="snippet-link"]',
    '[data-testid="snippet-link"]',
    "a[href]",
]

ALLOWED_LOCATION_PATTERNS = [
    r"москва",
    r"московская\s+область",
    r"московская\s+обл",
]

NEW_CONDITION_PATTERNS = [
    r"\bновое\b",
    r"\bновый\b",
    r"\bновая\b",
    r"\bновые\b",
    r"\bnew\b",
]

BAD_CONDITION_PATTERNS = [
    r"б/у",
    r"б\.у",
    r"\bused\b",
    r"\bне\s+нов",
    r"восстановлен",
    r"после\s+ремонта",
]