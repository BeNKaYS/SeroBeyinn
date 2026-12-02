#!/bin/sh
# SeroBeyinn Web arayuzunu TEK TIKLA acar. Her calistirmada:
#   1) depodaki guncel web dosyalarini kurulu vault'a kopyalar,
#   2) eski calisan sunucuyu kapatir (takildiysa zorla),
#   3) sunucuyu sifirdan baslatir ve tarayicida acar.
# Kurulu vault uzerinden calisir; token girmene gerek kalmaz.
PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
VAULT="$HOME/.serobeyinn"
REPO="/Users/benkays/Desktop/Dev_Folder/SeroBeyinn/template/.claude/scripts"
PORT_ARALIGI="7373-7393"   # serobeyinn_v3_web.py PORTS ile ayni

dur() {
  printf "\nKapatmak icin Enter. "
  read -r _
  exit 1
}

if [ ! -f "$VAULT/serobeyinn.py" ]; then
  echo "Kurulu SeroBeyinn vault bulunamadi: $VAULT"
  echo "Once SETUP.md adimlarini izleyip kurulumu tamamla."
  dur
fi

PY=""
for candidate in python3.15 python3.14 python3.13 python3.12 python3.11 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then PY="$candidate"; break; fi
done
if [ -z "$PY" ]; then
  echo "Python 3.11+ bulunamadi."
  dur
fi

cd "$VAULT" || exit 1

# 1) Depodaki guncel dosyalari vault'a al (degismis olanlari).
for f in serobeyinn_v3_web.py serobeyinn_v3_web_ui.py; do
  if [ -f "$REPO/$f" ] && ! cmp -s "$REPO/$f" "$VAULT/.claude/scripts/$f"; then
    cp "$REPO/$f" "$VAULT/.claude/scripts/$f" && echo "Guncellendi: $f"
  fi
done

# 2) Eski sunucuyu kapat: once nazikce, sonra port hala doluysa SeroBeyinn surecini zorla.
echo "Eski sunucu kapatiliyor..."
"$PY" serobeyinn.py web durdur >/dev/null 2>&1 || true

serobeyinn_pidleri() {
  # Sadece komut satirinda "serobeyinn" gecen dinleyiciler; baska programlara dokunulmaz.
  for pid in $(lsof -nP -iTCP:"$PORT_ARALIGI" -sTCP:LISTEN -t 2>/dev/null | sort -u); do
    case "$(ps -p "$pid" -o command= 2>/dev/null)" in
      *serobeyinn*) echo "$pid" ;;
    esac
  done
}

for _ in 1 2 3 4 5 6; do
  [ -z "$(serobeyinn_pidleri)" ] && break
  sleep 0.5
done
KALAN="$(serobeyinn_pidleri)"
if [ -n "$KALAN" ]; then
  echo "Sunucu yanit vermedi, zorla kapatiliyor: $KALAN"
  # shellcheck disable=SC2086
  kill $KALAN 2>/dev/null
  sleep 1
  KALAN="$(serobeyinn_pidleri)"
  # shellcheck disable=SC2086
  [ -n "$KALAN" ] && kill -9 $KALAN 2>/dev/null
  sleep 0.5
fi

# 3) Sifirdan baslat; bu pencere acik kaldigi surece sunucu calisir.
echo "Sunucu baslatiliyor..."
exec "$PY" serobeyinn.py web ac
