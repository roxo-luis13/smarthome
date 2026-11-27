#!/usr/bin/env bash
# Move a pasta de dados do Docker (imagens, containers, volumes) para outro
# lugar com mais espaço. Feito para o Arduino UNO Q, cuja partição "/" tem
# só ~10 GB, mas serve para qualquer Linux.
#
# Uso:
#   ./scripts/mover-docker.sh                 # destino padrão: /home/arduino/docker
#   ./scripts/mover-docker.sh /mnt/hd/docker  # ex.: depois de ligar o HD
#
# O que faz (ver docs/02b-arduino-uno-q.md):
#   1. Confere sistema de arquivos e espaço livre no destino.
#   2. Para o Docker, COPIA os dados atuais para o destino.
#   3. Grava "data-root" no /etc/docker/daemon.json (mantendo o resto).
#   4. Religa o Docker e confere. Se falhar, desfaz tudo sozinho.
# A pasta antiga fica guardada como <pasta>.old até você apagar.
set -euo pipefail

DESTINO="${1:-/home/arduino/docker}"
CONF=/etc/docker/daemon.json

info() { printf '\n==> %s\n' "$*"; }
erro() { printf '\nERRO: %s\n' "$*" >&2; exit 1; }

command -v docker >/dev/null || erro "Docker não encontrado."

ORIGEM="$(sudo docker info --format '{{.DockerRootDir}}' 2>/dev/null || true)"
[ -n "$ORIGEM" ] || erro "Não consegui falar com o Docker (ele está ligado?)."

if [ "$(readlink -f "$ORIGEM")" = "$(readlink -m "$DESTINO")" ]; then
  info "O Docker já usa $DESTINO. Nada a fazer."
  exit 0
fi

# Destino precisa estar num sistema de arquivos compatível com overlay2.
PAI="$DESTINO"
while [ ! -e "$PAI" ]; do PAI="$(dirname "$PAI")"; done
FS="$(findmnt -no FSTYPE -T "$PAI")"
case "$FS" in
  ext4|xfs|btrfs) ;;
  *) erro "O destino está em '$FS'. Use uma partição ext4 (formate o HD em ext4)." ;;
esac

# Espaço: tamanho atual + 3 GB de folga (imagem do Home Assistant).
USADO_KB="$(sudo du -sk "$ORIGEM" | cut -f1)"
LIVRE_KB="$(df -Pk "$PAI" | awk 'NR==2 {print $4}')"
PRECISA_KB=$((USADO_KB + 3 * 1024 * 1024))
[ "$LIVRE_KB" -ge "$PRECISA_KB" ] || \
  erro "Pouco espaço em $PAI: livre $((LIVRE_KB/1024)) MB, precisa $((PRECISA_KB/1024)) MB."

if sudo test -e "$DESTINO" && [ -n "$(sudo ls -A "$DESTINO" 2>/dev/null)" ]; then
  erro "$DESTINO já existe e não está vazio. Confira e apague/renomeie antes."
fi
if sudo test -e "$ORIGEM.old"; then
  erro "$ORIGEM.old já existe (de uma mudança anterior). Apague antes: sudo rm -rf $ORIGEM.old"
fi

info "Origem: $ORIGEM ($((USADO_KB/1024)) MB)  ->  Destino: $DESTINO ($FS)"

info "Parando o Docker..."
sudo systemctl stop docker.socket docker.service

desfazer() {
  printf '\n!!! Algo deu errado. Desfazendo...\n' >&2
  sudo systemctl stop docker.socket docker.service 2>/dev/null || true
  if sudo test -f "$CONF.antes-mover"; then sudo cp -a "$CONF.antes-mover" "$CONF"
  else sudo rm -f "$CONF"; fi
  if sudo test -e "$ORIGEM.old" && ! sudo test -e "$ORIGEM"; then sudo mv "$ORIGEM.old" "$ORIGEM"; fi
  sudo systemctl start docker || true
  printf 'Desfeito: o Docker voltou a usar %s. Os dados copiados ficaram em %s (pode apagar).\n' "$ORIGEM" "$DESTINO" >&2
  exit 1
}
trap desfazer ERR

info "Copiando os dados (pode levar alguns minutos)..."
sudo mkdir -p "$DESTINO"
sudo cp -a "$ORIGEM/." "$DESTINO/"

info "Gravando $CONF..."
if sudo test -f "$CONF"; then sudo cp -a "$CONF" "$CONF.antes-mover"; fi
if command -v python3 >/dev/null; then
  sudo python3 - "$CONF" "$DESTINO" <<'PY'
import json, os, sys
caminho, destino = sys.argv[1], sys.argv[2]
dados = {}
if os.path.exists(caminho):
    with open(caminho) as f:
        texto = f.read().strip()
        dados = json.loads(texto) if texto else {}
dados["data-root"] = destino
with open(caminho, "w") as f:
    json.dump(dados, f, indent=2)
    f.write("\n")
PY
else
  # Sem python3: grava a configuração conhecida do UNO Q (limite de logs).
  sudo mkdir -p "$(dirname "$CONF")"
  sudo tee "$CONF" >/dev/null <<EOF
{
  "data-root": "$DESTINO",
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "2"
  }
}
EOF
fi

info "Guardando a pasta antiga como $ORIGEM.old e religando o Docker..."
sudo mv "$ORIGEM" "$ORIGEM.old"
sudo systemctl start docker

NOVO="$(sudo docker info --format '{{.DockerRootDir}}')"
[ "$(readlink -f "$NOVO")" = "$(readlink -f "$DESTINO")" ] || false
trap - ERR

info "Pronto! O Docker agora usa: $NOVO"
sudo docker images
df -h / "$PAI"
cat <<EOF

Confira se o App Lab continua funcionando. Depois, para liberar espaço em "/":
  sudo rm -rf $ORIGEM.old
EOF
