"""Regular expressions for the fixed HTML catalog format."""

import re


CARD = re.compile(
    r'<article\b[^>]*\bclass\s*=\s*["\']product["\'][^>]*>'
    r'(?P<body>.*?)</article\s*>',
    re.IGNORECASE | re.DOTALL,
)
FIELDS = {
    "name": re.compile(r'<h2\b[^>]*>(.*?)</h2\s*>', re.I | re.S),
    "sku": re.compile(r'<span\b[^>]*\bclass\s*=\s*["\']sku["\'][^>]*>(.*?)</span\s*>', re.I | re.S),
    "price": re.compile(r'<span\b[^>]*\bclass\s*=\s*["\']price["\'][^>]*>(.*?)</span\s*>', re.I | re.S),
    "availability": re.compile(r'<span\b[^>]*\bclass\s*=\s*["\']availability["\'][^>]*>(.*?)</span\s*>', re.I | re.S),
}
TAG = re.compile(r'<[^>]+>')
SPACE = re.compile(r'\s+')
VALIDATORS = {
    "name": re.compile(r'[^<>\r\n]{1,120}'),
    "sku": re.compile(r'[A-Z]{2}-[0-9]{4}'),
    "price": re.compile(r'(?P<rubles>[0-9]+|[0-9]{1,3}(?: [0-9]{3})+)(?:,(?P<kopecks>[0-9]{2}))?\s*₽'),
    "availability": re.compile(r'В наличии|Нет в наличии', re.I),
}
