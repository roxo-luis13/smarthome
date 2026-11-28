# 02b — Servidor no Arduino UNO Q

Desde 2026-11 o Home Assistant roda num **Arduino UNO Q** (substituiu a VM
VirtualBox do [02a](02a-windows-virtualbox.md)). O UNO Q tem um computador
Linux (Debian, ARM 64 bits) + um microcontrolador STM32 na mesma placa.

- **Home Assistant OS não roda nele** → usamos o mesmo esquema Docker do
  [02-instalacao](02-instalacao.md) (Home Assistant Container + Mosquitto).
- O Docker **já vem instalado** (o Arduino App Lab usa) → não precisa
  rodar `scripts/instalar-docker.sh`.

## Esta placa

| Item | Valor |
|---|---|
| Nome da placa (hostname) | `Roxosmarthome` |
| Usuário Linux | `arduino` (senha criada no App Lab) |
| Processador | `aarch64` (ARM 64 bits) |
| RAM | 4 GB (3,6 GB visíveis) + 1,8 GB de swap (zram) |
| Armazenamento interno | 32 GB eMMC: `/` com 9,8 GB, `/home/arduino` com 18 GB |
| Docker / Compose | 26.1 / 2.26 (vieram com o sistema) |
| Rede (por enquanto) | Wi-Fi, `192.168.0.126` |
| Planejado | hub USB-C com PD + Ethernet + HD de 500 GB |

## Passo 1 — Primeira configuração (App Lab)

1. Ligue a placa no PC pelo USB-C (cabo **de dados**, não só de carga).
2. Abra o **Arduino App Lab** no PC; a placa aparece no canto inferior
   esquerdo.
3. Assistente de 3 passos:
   - *Board configuration*: teclado (indiferente, usamos via SSH) e nome da placa.
   - *Network setup*: conecte no Wi-Fi (mesmo que depois vá usar cabo).
   - *Linux credentials*: senha do usuário `arduino` — **anote**.
4. Aceite atualizações do sistema, se oferecidas.

O botão **`>_`** ao lado do nome da placa abre um terminal nela pelo USB.

## Passo 2 — Entrar pelo PowerShell (SSH)

O IP aparece rodando `ip -br addr` no terminal do App Lab (linha `wlan0` ou
`eth0`) ou na lista de dispositivos do roteador.

```powershell
ssh arduino@192.168.0.126
```

Primeira vez: responda `yes`. A senha não aparece ao digitar.

## Passo 3 — Diagnóstico

```bash
uname -m; free -h; df -h | grep -v tmpfs; docker --version; docker compose version
docker info 2>/dev/null | grep "Docker Root Dir"
```

Resultado nesta placa: a partição `/` tinha só **2,4 GB livres** e o Docker
guardava tudo em `/var/lib/docker` (dentro de `/`). A imagem do Home
Assistant tem ~2 GB e cada atualização baixa outra antes de apagar a velha →
**não cabe**. O espaço livre está em `/home/arduino` (17 GB).

## Passo 4 — Mover os dados do Docker para `/home/arduino`

Clone o repositório (na `/home/arduino`, que é a partição grande) e rode o
script:

```bash
cd ~
git clone https://github.com/roxo-luis13/smarthome.git
cd smarthome
./scripts/mover-docker.sh
```

> Enquanto as mudanças não estiverem na `main`, use
> `git clone -b claude/determined-tesla-nsnr5p https://github.com/roxo-luis13/smarthome.git`.

O script [`scripts/mover-docker.sh`](../scripts/mover-docker.sh):

1. confere se o destino é `ext4` e se tem espaço;
2. para o Docker e **copia** `/var/lib/docker` para `/home/arduino/docker`
   (as imagens do App Lab vão junto);
3. acrescenta `"data-root": "/home/arduino/docker"` ao
   `/etc/docker/daemon.json`, **mantendo** o limite de logs que a Arduino já
   configura (`max-size 10m`, `max-file 2`); guarda o original como
   `daemon.json.antes-mover`;
4. renomeia a pasta antiga para `/var/lib/docker.old`, religa o Docker e
   confere. **Se algo falhar, desfaz tudo sozinho.**

**Feito à mão nesta placa (2026-11-27)** — equivalente ao script:

```bash
findmnt -no FSTYPE /home/arduino            # precisa dar ext4
sudo systemctl stop docker.socket docker.service
sudo mkdir -p /home/arduino/docker && sudo cp -a /var/lib/docker/. /home/arduino/docker/
echo '{"data-root": "/home/arduino/docker", "log-driver": "json-file", "log-opts": {"max-size": "10m", "max-file": "2"}}' | sudo tee /etc/docker/daemon.json
sudo mv /var/lib/docker /var/lib/docker.old && sudo systemctl start docker
docker info 2>/dev/null | grep "Docker Root Dir"   # /home/arduino/docker
```

> ⚠️ Não cole blocos `<<EOF` com **tabulações** no terminal SSH: o Tab
> vira autocompletar e o arquivo não é gravado. Use a versão de uma linha
> acima (ou o script).

Resultado: imagens do App Lab preservadas; `/home/arduino` com 14 GB livres.

Depois de conferir que o App Lab continua abrindo os apps:

```bash
sudo rm -rf /var/lib/docker.old   # libera ~2,5 GB em "/"
```

**Como desfazer manualmente:**

```bash
sudo systemctl stop docker.socket docker.service
sudo cp /etc/docker/daemon.json.antes-mover /etc/docker/daemon.json
sudo mv /var/lib/docker.old /var/lib/docker   # se ainda existir
sudo systemctl start docker
```

> ⚠️ Uma atualização do sistema da Arduino poderia, em tese, reescrever o
> `daemon.json`. Se um dia o Docker "perder" as imagens do Home Assistant,
> confira `docker info | grep "Docker Root Dir"` e rode o script de novo.

## Passo 5 — Instalar o Home Assistant

A partir daqui é igual ao [02-instalacao](02-instalacao.md), **pulando a
instalação do Docker**:

```bash
cd ~/smarthome
./scripts/setup.sh        # cria .env; edite e rode de novo
docker compose up -d
```

Acesse `http://192.168.0.126:8123`.

## Pendente / depois

- **IPv6**: testado em 2026-11-28 e **funcionando** na placa (não foi
  preciso desligar). Se voltar a dar lentidão, ver
  [10-solucao-de-problemas](10-solucao-de-problemas.md#downloadsintegrações-de-nuvem-travam-ou-dão-timed-out-ipv6-quebrado)); a placa recebe
  IPv6, então provavelmente será preciso desligá-lo como na VM.
- **Hub + Ethernet**: hub USB-C **com entrada de energia (PD)**, fonte 5 V/3 A
  ou mais, porta RJ45. O IP muda ao trocar Wi-Fi → cabo.
- **HD de 500 GB**: formatar em ext4, montar por UUID em `/mnt/hd` (com
  `nofail`) e mover tudo para lá: `./scripts/mover-docker.sh /mnt/hd/docker`
  + backup/restauração do `smarthome` para `/mnt/hd/smarthome`.
- **Microcontrolador** (STM32): sensores/relés locais falando com o HA via
  MQTT (Mosquitto já está no compose).
