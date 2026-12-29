# Где дешевле

Цены Zara, H&M, Massimo Dutti, Foot Locker, Nike, adidas и других магазинов в Израиле против Австрии (в настройках включаются Венгрия, Италия и Греция): разница в процентах и шекелях.

- **Каталог**: израильские цены, нажатие открывает сравнение по странам.
- **Ссылка**: ссылка на товар или артикул с бирки.
- **Сканер**: штрихкод камерой или с фото. Незнакомый код один раз привязывается к артикулу и запоминается в браузере.
- **Сохранённые**: список для поездки со ссылками на вещь в местном магазине, отметкой «Куплено» и суммой экономии по странам.
- **Автозагрузка**: цены и фото по ссылке. Сначала через свой сервер из папки `server`, а если магазин его не пустил, через Apify (Zara, Massimo Dutti, Pull&Bear, Bershka, Stradivarius) или ReefAPI (H&M, Nike). Адрес сервера и ключи вводятся на странице и хранятся только в браузере, в репозиторий их класть нельзя.

Сайт статический, сборка не нужна. Каталог и курс лежат в `prices.js`, вписанные руками цены хранятся в браузере.
Штрихкоды читает [ZXing](https://github.com/zxing-js/library) (`zxing.js`, лицензия в `zxing-LICENSE.txt`).

## Свой сервер

Один файл на Python без библиотек. Сначала проверь, какие магазины пускают твой VPS, это ничего не устанавливает:

```
curl -fsSL https://raw.githubusercontent.com/maksratm2-hub/pricefromisr/main/server/server.py -o /tmp/pfi.py && python3 /tmp/pfi.py --check
```

Установка на Ubuntu или Debian, в конце выдаст адрес для сайта:

```
curl -fsSL https://raw.githubusercontent.com/maksratm2-hub/pricefromisr/main/server/install.sh -o /tmp/pfi.sh && sudo bash /tmp/pfi.sh
```

Скрипт ставит службу `pricefromisr` и Caddy для https. Если порты 80 и 443 заняты, он останавливается и ничего чужого не меняет. Сервер открывает только магазины из списка, требует пароль и не обходит защиту от ботов.

Удалить: `sudo systemctl disable --now pricefromisr && sudo rm -r /opt/pricefromisr /etc/pricefromisr.env /etc/systemd/system/pricefromisr.service`. Если Caddy больше ни для чего не нужен: `sudo apt remove caddy`.
