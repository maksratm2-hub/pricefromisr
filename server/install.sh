#!/usr/bin/env bash
# Ставит сервер цен на VPS с Ubuntu или Debian.
# Чужие сайты и настройки не трогает: если порты 80 и 443 заняты, остановится и скажет, кем.
set -euo pipefail
RAW=https://raw.githubusercontent.com/maksratm2-hub/pricefromisr/main/server
DIR=/opt/pricefromisr ENVF=/etc/pricefromisr.env MARK="# pricefromisr"
die(){ echo; echo "Стоп: $*" >&2; exit 1; }
[ "$(id -u)" = 0 ] || die "запусти через sudo."
command -v systemctl >/dev/null || die "нужен systemd."
command -v apt-get >/dev/null || die "скрипт рассчитан на Ubuntu и Debian."
command -v python3 >/dev/null || { apt-get update -qq; apt-get install -y -qq python3; }
python3 -c 'import sys;sys.exit(sys.version_info<(3,8))' || die "нужен Python 3.8 или новее."

echo "1. Ставлю сервер цен"
mkdir -p $DIR
curl -fsSL "$RAW/server.py" -o $DIR/server.py.new
python3 -m py_compile $DIR/server.py.new && mv $DIR/server.py.new $DIR/server.py && chmod 644 $DIR/server.py
rm -rf $DIR/__pycache__
if [ ! -f $ENVF ]; then ( umask 077; echo "PRICE_KEY=$(python3 -c 'import secrets;print(secrets.token_urlsafe(24))')" > $ENVF ); fi
KEY=$(sed -n 's/^PRICE_KEY=//p' $ENVF)
PORT=$(sed -n 's/^PORT=//p' $ENVF); PORT=${PORT:-8787}
cat > /etc/systemd/system/pricefromisr.service <<U
[Unit]
Description=Price server for pricefromisr
After=network-online.target
Wants=network-online.target
[Service]
EnvironmentFile=$ENVF
ExecStart=/usr/bin/env python3 $DIR/server.py
DynamicUser=yes
StateDirectory=pricefromisr
ProtectHome=yes
NoNewPrivileges=yes
MemoryMax=300M
Restart=on-failure
RestartSec=5
[Install]
WantedBy=multi-user.target
U
systemctl daemon-reload
systemctl enable -q pricefromisr
systemctl restart pricefromisr
sleep 2
curl -fsS -H "X-Key: $KEY" "http://127.0.0.1:$PORT/ping" >/dev/null || die "сервер не запустился. Покажи вывод: journalctl -u pricefromisr -n 30"
echo "   работает"

echo "2. Настраиваю https"
IP=$(curl -4fsS https://api.ipify.org) || die "не узнал внешний адрес."
HOST=${DOMAIN:-${IP//./-}.sslip.io}
if ! grep -q "$MARK" /etc/caddy/Caddyfile 2>/dev/null; then
  BUSY=$(ss -Hltnp '( sport = :80 or sport = :443 )' | grep -v '"caddy"' || true)
  FRESH=1   # только что установленный caddy с заводской страницей можно настраивать
  if [ -s /etc/caddy/Caddyfile ] && ! grep -v '^[[:space:]]*#' /etc/caddy/Caddyfile | grep -q 'root \* /usr/share/caddy'; then FRESH=; fi
  if [ -n "$BUSY" ] || [ -z "$FRESH" ]; then
    echo "${BUSY:-В /etc/caddy/Caddyfile уже настроен другой сайт}"
    die "порты 80 и 443 или caddy уже заняты другим сайтом, его я не трогаю.
Сервер цен работает внутри на 127.0.0.1:$PORT. Пришли этот вывод в чат, добавим его к твоему сайту."
  fi
  if ! command -v caddy >/dev/null; then
    apt-get update -qq
    apt-get install -y -qq caddy >/dev/null || die "caddy не поставился. Установи его по инструкции caddyserver.com/docs/install и запусти скрипт ещё раз."
  fi
fi
cat > /etc/caddy/Caddyfile <<C
$MARK
$HOST {
	reverse_proxy 127.0.0.1:$PORT
}
C
if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null; echo "   открыл в ufw порты 80 и 443"; fi
systemctl enable -q caddy; systemctl restart caddy
for i in $(seq 30); do curl -fsS -m 5 -H "X-Key: $KEY" "https://$HOST/ping" >/dev/null 2>&1 && OK=1 && break; sleep 3; done
[ "${OK:-}" ] || die "https пока не отвечает. Проверь, что у хостинга открыты порты 80 и 443, и запусти ещё раз."
echo "   работает"
echo
echo "Готово. Вставь этот адрес на сайте в настройках, в поле «Адрес сервера»."
echo "В нём пароль, никому его не показывай:"
echo
echo "https://$HOST/#$KEY"
