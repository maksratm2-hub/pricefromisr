#!/usr/bin/env python3
"""Свой сервер цен для «Где дешевле».

Открывает страницу товара в магазине и возвращает цену, название и фото.
Нужен только Python 3.8+, без библиотек.

  python3 server.py --check          какие магазины пускают этот сервер
  python3 server.py --url ССЫЛКА      разобрать одну страницу
  python3 server.py                   запустить сервер (обычно это делает install.sh)

Сервер представляется честно и не обходит защиту от ботов: если магазин
не пустил, он так и отвечает.
"""
import hmac, html, json, os, re, sys, threading, time, zlib
import urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8787"))
KEY = os.environ.get("PRICE_KEY", "")
ORIGINS = os.environ.get("ORIGINS", "https://maksratm2-hub.github.io").split(",")
STATE = os.environ.get("STATE_DIRECTORY", "")
UA = "PriceFromIsr/1.0 (personal price check; +https://github.com/maksratm2-hub/pricefromisr)"
PAUSE = 1.5            # секунд между запросами к одному магазину
KEEP = 6 * 3600        # сколько помнить цену
KEEP_FAIL = 600        # сколько помнить отказ
LIMIT = 8 * 1024 * 1024

CURRENCY = {"IL": {"ILS"}, "AT": {"EUR"}, "HU": {"HUF", "EUR"}, "IT": {"EUR"}, "GR": {"EUR"}}
# Сервер ходит только сюда. Чужие адреса и адреса внутренней сети он не откроет.
SHOPS = ("zara.com", "massimodutti.com", "pullandbear.com", "bershka.com", "stradivarius.com", "oysho.com",
         "zarahome.com", "hm.com", "nike.com", "mango.com", "levi.com", "levis.co.il", "uniqlo.com", "lacoste.com",
         "adidas.co.il", "adidas.at", "adidas.hu", "adidas.it", "adidas.gr",
         "footlocker.co.il", "footlocker.at", "footlocker.hu", "footlocker.it", "footlocker.gr")
CHECK = [
    ("Zara", "https://www.zara.com/%s/en/-p04365460.html", "il", "at"),
    ("H&M", "https://www2.hm.com/%s/productpage.0685816053.html", "hw_il", "de_at"),
    ("Massimo Dutti", "https://www.massimodutti.com/%s/-l03242407", "il", "at"),
    ("Nike", "https://www.nike.com/%s/en/t/-/CW2288-111", "il", "at"),
    ("adidas", "https://www.adidas.%s/-/B75806.html", "co.il/he", "at/en"),
    ("Mango", "https://shop.mango.com/%s/en/p/women/coats/coats/manteco-wool-coat-with-belt/27031301/43/00", "il", "at"),
    ("Foot Locker", "https://%s", "footlocker.co.il/products/air-force-1-07-wht-wht", "www.footlocker.at/en/product/~/314101996404.html"),
]


class Fail(Exception):
    """blocked, missing, wrong, noprice, slow, down, badurl"""


def allowed(url):
    try:
        u = urllib.parse.urlsplit(url)
        host, port = (u.hostname or "").lower(), u.port
    except ValueError:
        return False
    return (u.scheme == "https" and port in (None, 443) and not u.username and not u.password
            and any(host == s or host.endswith("." + s) for s in SHOPS))


class Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if newurl.startswith("http://"):
            newurl = "https://" + newurl[7:]
        if not allowed(newurl):
            raise Fail("badurl")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(Redirects)
turns, last, guard = {}, {}, threading.Lock()


def download(url):
    host = urllib.parse.urlsplit(url).hostname
    with guard:
        turn = turns.setdefault(host, threading.Lock())
    with turn:                                   # к одному магазину по очереди и с паузой
        wait = last.get(host, 0) + PAUSE - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            safe = urllib.parse.quote(url, safe="%/:=&?~#+!$,;'@()*[]")
            req = urllib.request.Request(safe, headers={
                "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "en,he;q=0.8,de;q=0.7", "Accept-Encoding": "gzip, deflate"})
            with OPENER.open(req, timeout=25) as r:
                body, enc, final = r.read(LIMIT), (r.headers.get("Content-Encoding") or "").lower(), r.geturl()
        except urllib.error.HTTPError as e:
            raise Fail("missing" if e.code in (404, 410) else "blocked" if e.code in (401, 403, 405, 429, 503) else "down")
        except Fail:
            raise
        except (TimeoutError, OSError) as e:
            raise Fail("slow" if "timed out" in str(e).lower() else "down")
        except Exception:
            raise Fail("down")
        finally:
            last[host] = time.time()
    try:
        if enc == "gzip":
            d = zlib.decompressobj(31)
            body = d.decompress(body, LIMIT * 3)
        elif enc == "deflate":
            body = zlib.decompressobj().decompress(body, LIMIT * 3)
    except zlib.error:
        raise Fail("down")
    return body.decode("utf-8", "replace"), final


def number(x, cur=""):
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, (int, float)):
        return float(x) if 0 < x < 1e7 else None
    s = re.sub(r"[^\d.,]", "", str(x)).strip(".,")
    if cur == "HUF" and re.fullmatch(r"\d{1,3}([.,]\d{3})+", s):
        s = re.sub(r"[.,]", "", s)
    elif re.search(r",\d{1,2}$", s):
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        n = float(s)
    except ValueError:
        return None
    return n if 0 < n < 1e7 else None


def many(x):
    return x if isinstance(x, list) else [] if x is None else [x]


def nodes(x):
    if isinstance(x, list):
        for i in x:
            yield from nodes(i)
    elif isinstance(x, dict):
        yield x
        for v in x.values():
            if isinstance(v, (dict, list)):
                yield from nodes(v)


def is_type(n, *names):
    return any(str(t).rsplit("/", 1)[-1] in names for t in many(n.get("@type")))


def squash(s):
    return re.sub(r"[^A-Z0-9]", "", str(s).upper())


def offers_of(p):
    """Пары (цена сейчас, обычная цена, валюта) из разметки schema.org."""
    for o in many(p.get("offers")):
        if not isinstance(o, dict):
            continue
        inner = [x for x in many(o.get("offers")) if isinstance(x, dict)]
        for x in inner or [o]:
            cur = str(x.get("priceCurrency") or o.get("priceCurrency") or "").upper()
            specs = [s for s in many(x.get("priceSpecification")) if isinstance(s, dict)]
            now, was = number(x.get("price"), cur) or number(x.get("lowPrice"), cur), None
            for s in specs:
                cur = cur or str(s.get("priceCurrency") or "").upper()
                v = number(s.get("price"), cur)
                if re.search("Strikethrough|ListPrice|MSRP|SRP|RegularPrice", str(s.get("priceType") or "")):
                    was = was or v
                else:
                    now = now or v
            if now:
                yield now, was, cur


def meta(page, *names):
    for n in names:
        for tag in re.findall(r"<meta\b[^>]*>", page):
            if re.search(r"""(?:property|name|itemprop)\s*=\s*["']%s["']""" % re.escape(n), tag, re.I):
                m = re.search(r"""\bcontent\s*=\s*(?:"([^"]*)"|'([^']*)')""", tag, re.I)
                if m and (m.group(1) or m.group(2)):
                    return html.unescape(m.group(1) or m.group(2))
    return None


WALL = re.compile(r"captcha|access denied|bm-verify|_sec/cp_challenge|are you a (?:human|robot)|unusual traffic|"
                  r"verify you are human|cf-chl|request blocked|enable javascript and cookies", re.I)


def read(page, final, country, code=""):
    """Достаёт товар из страницы. Работает по стандартной разметке, а не по вёрстке."""
    data = []
    for raw in re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", page, re.S | re.I):
        for text in (raw, html.unescape(raw)):
            try:
                data.append(json.loads(text.strip(), strict=False))
                break
            except ValueError:
                pass
    products = [n for n in nodes(data) if is_type(n, "Product", "ProductGroup", "IndividualProduct", "ProductModel")]
    want = squash(code)
    short = want[1:] if re.fullmatch(r"0\d{7}", want) else want     # Zara пишет 4365/460 без первого нуля
    ident = lambda p: squash(" ".join(str(p.get(k, "")) for k in ("sku", "mpn", "productID", "url", "@id", "productGroupID", "gtin13")))
    mine = [p for p in products if short and short in ident(p)]
    found = None
    for p in (mine or []) + products:
        found = next(iter(offers_of(p)), None)
        if found:
            break
    if not found:
        m = meta(page, "product:price:amount", "og:price:amount", "product:sale_price:amount")
        cur = (meta(page, "product:price:currency", "og:price:currency", "priceCurrency") or "").upper()
        if number(m, cur):
            found = (number(m, cur), None, cur)
    if not found:
        if WALL.search(page[:200000]) or len(page) < 2500:
            raise Fail("blocked")
        raise Fail("noprice" if products or short and short in squash(final) else "missing")
    if short and not mine and short not in squash(final):
        raise Fail("wrong")                                          # перекинуло на другую вещь
    now, was, cur = found
    if cur and cur not in CURRENCY[country]:
        raise Fail("wrong")
    cur = cur or sorted(CURRENCY[country])[-1]
    if not was:                                                      # Zara хранит старую цену рядом, в сотых
        for unit in (100, 1):
            v = str(int(round(now * unit)))
            m = re.search(r'"price":%s\b[^{}]{0,120}?"oldPrice":(\d+)' % v, page) or \
                re.search(r'"oldPrice":(\d+)[^{}]{0,120}?"price":%s\b' % v, page)
            if m and 1 < int(m.group(1)) / unit / now < 11:
                was = int(m.group(1)) / unit
                break
    was = was if was and was > now else None
    pick = next((p for p in (mine or []) + products if p.get("name")), {})
    img = pick.get("image")
    while isinstance(img, (list, dict)):
        img = (img[0] if img else None) if isinstance(img, list) else img.get("contentUrl") or img.get("url")
    img = html.unescape(str(img or meta(page, "og:image:secure_url", "og:image", "twitter:image") or ""))
    img = urllib.parse.urljoin(final, img) if img else ""
    name = html.unescape(str(pick.get("name") or meta(page, "og:title") or "")).strip()[:120]
    return {"name": name, "img": img if img.startswith("https://") else "", "now": now, "was": was, "cur": cur}


cache, cache_lock = {}, threading.Lock()


def cache_file():
    return os.path.join(STATE, "cache.json") if STATE else ""


def look(url, country, code="", fresh=False):
    k = country + " " + url
    with cache_lock:
        t, res = cache.get(k, (0, None))
    age = time.time() - t
    if res and age < (KEEP_FAIL if fresh or "error" in res else KEEP):
        return res
    try:
        page, final = download(url)
        res = read(page, final, country, code)
    except Fail as e:
        res = {"error": str(e)}
    except Exception as e:                       # незнакомая страница не должна ронять сервер
        print("не разобрал", url, repr(e), file=sys.stderr, flush=True)
        res = {"error": "noprice"}
    with cache_lock:
        cache[k] = (time.time(), res)
        while len(cache) > 3000:
            cache.pop(next(iter(cache)))
        if STATE:
            try:
                with open(cache_file() + ".tmp", "w") as f:
                    json.dump(cache, f)
                os.replace(cache_file() + ".tmp", cache_file())
            except OSError:
                pass
    return res


hits = {}


def too_many(ip):
    now = time.time()
    with guard:
        h = hits[ip] = [t for t in hits.get(ip, []) if now - t < 60] + [now]
        if len(hits) > 5000:
            hits.clear()
    return len(h) > 60


class Handler(BaseHTTPRequestHandler):
    server_version, sys_version = "pricefromisr", ""

    def send(self, status, data=None):
        body = b"" if data is None else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        origin = self.headers.get("Origin", "")
        if origin in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Headers", "X-Key")
            self.send_header("Access-Control-Max-Age", "86400")
        self.send_header("Vary", "Origin")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send(204)

    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        ip = (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[-1].strip()
        if too_many(ip):
            return self.send(429, {"error": "often"})
        if not KEY or not hmac.compare_digest(self.headers.get("X-Key", "").encode(), KEY.encode()):
            return self.send(401, {"error": "key"})
        if u.path == "/ping":
            return self.send(200, {"ok": True})
        if u.path != "/price":
            return self.send(404, {"error": "path"})
        url, country = q.get("u", ""), q.get("c", "")
        if country not in CURRENCY or len(url) > 1000 or not allowed(url):
            return self.send(400, {"error": "badurl"})
        self.send(200, look(url, country, q.get("code", "")[:20], q.get("fresh") == "1"))

    def log_message(self, fmt, *args):
        print(self.command, urllib.parse.urlsplit(self.path).path, args[1] if len(args) > 1 else "", flush=True)


WORDS = {"blocked": "не пустил", "missing": "товара нет", "wrong": "открылась другая страница", "noprice": "цены в странице нет",
         "slow": "не ответил за 25 секунд", "down": "ошибка связи", "badurl": "перекинул на чужой адрес"}


def show(r):
    if "error" in r:
        return WORDS.get(r["error"], r["error"])
    return "%g %s%s, фото %s" % (r["now"], r["cur"], " (было %g)" % r["was"] if r["was"] else "", "есть" if r["img"] else "нет")


def check():
    print("Проверяю магазины, около минуты.\n")
    good = 0
    for name, tpl, *places in CHECK:
        for c, place in zip(("IL", "AT"), places):
            url = tpl % place
            code = re.search(r"(\d{10}|[A-Z0-9]{6}-\d{3}|\d{8}|[A-Z]\d{5})(?:\.html|/43/00)?$", url)
            r = look(url, c, code.group(1) if code else "")
            good += "error" not in r
            print("%-14s %s  %s" % (name, c, show(r)), flush=True)
    print("\nРаботает %d из %d. Скопируй эту таблицу в чат." % (good, 2 * len(CHECK)))


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        return check()
    if a[:1] == ["--url"] and len(a) > 1:
        if not allowed(a[1]):
            sys.exit("Этого магазина нет в списке.")
        m = re.search(r"[/_.](il|at|hu|it|gr)(?=/|$)", a[1], re.I)
        return print(show(look(a[1], (m.group(1) if m else "IL").upper())))
    if len(KEY) < 16:
        sys.exit("Нужна переменная PRICE_KEY, минимум 16 символов. Её создаёт install.sh.")
    if STATE and os.path.exists(cache_file()):
        try:
            with open(cache_file()) as f:
                cache.update({k: tuple(v) for k, v in json.load(f).items()})
        except (OSError, ValueError, TypeError):
            pass
    print("Слушаю 127.0.0.1:%d" % PORT, flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
