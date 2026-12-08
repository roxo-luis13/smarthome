# Histórico e decisões

Registro do que foi feito neste repositório e por quê. Acrescente uma entrada
sempre que mudar algo importante (novo serviço, novo dispositivo, migração).

## 2026-09-23 — Estrutura inicial

**Feito:**
- `docker-compose.yml` com Home Assistant, Mosquitto (MQTT) e Zigbee2MQTT
  (este último opcional, ativado com `COMPOSE_PROFILES=zigbee` no `.env`).
- Configuração inicial do HA (`homeassistant/`): `default_config`, automações,
  scripts, cenas, *packages*, histórico de 10 dias. Uma automação de exemplo
  (notificação quando o HA inicia) e interruptores virtuais "Modo férias" e
  "Modo dormir" (`packages/modo_casa.yaml`).
- Mosquitto com autenticação obrigatória; senha gerada a partir do `.env`.
- Scripts: `instalar-docker`, `setup`, `status`, `backup`, `restaurar`, `atualizar`.
- Documentação completa em `docs/`.

**Testado** (em um Linux x86_64 com Docker 29 / Compose 5):
- `setup.sh` → `docker compose up -d` → HA respondendo na 8123 e MQTT na 1883.
- `check_config` do HA sem erros; exemplos de automação da doc 06 validados.
- MQTT aceita o usuário do `.env` e recusa senha errada e acesso anônimo.
- Zigbee2MQTT aceita a configuração (falha só por falta do adaptador físico, como esperado).
- Migração simulada: backup → cópia limpa do repositório → `restaurar.sh` →
  HA e MQTT funcionando com os mesmos dados e senhas.

**Decisões:**
- **Docker em vez de Home Assistant OS**: mesmo processo no PC e no Raspberry,
  configuração no git, migração = restaurar um arquivo. (Ver [01-visao-geral.md](01-visao-geral.md).)
- **Imagem do HA pelo Docker Hub** (`homeassistant/home-assistant`) — é a mesma
  imagem oficial publicada no `ghcr.io`, e funciona em redes que bloqueiam o ghcr.
- **Backup via container `alpine`**: arquivos criados pelos containers
  pertencem ao root; fazer o `tar` dentro de um container evita precisar de `sudo`.
- **Config do Mosquitto montada como somente leitura**: impede o container de
  mudar o dono dos arquivos versionados no git.
- **Zigbee2MQTT**: modelo versionado (`configuration.example.yaml`) e arquivo real
  fora do git, porque o Z2M grava nele as chaves da rede Zigbee. Usuário/senha
  MQTT injetados por variáveis de ambiente, vindos do `.env`.
- **Zigbee opcional via perfil**: sem adaptador, o `docker compose up -d` não
  tenta subir o Z2M (que falharia sem o dispositivo USB).

**Pendente (fazer na casa):**
- [x] Instalar na máquina atual ([02a-windows-virtualbox.md](02a-windows-virtualbox.md) + [02-instalacao.md](02-instalacao.md)) — feito em 2026-09-24.
- [ ] Onboarding do HA e integrações dos aparelhos ([03-home-assistant.md](03-home-assistant.md)).
- [ ] (Opcional) Integração MQTT no HA ([04-mqtt.md](04-mqtt.md)).
- [ ] Adicionar os aparelhos Wi-Fi ([05-aparelhos-wifi-nuvem.md](05-aparelhos-wifi-nuvem.md)).
- [ ] Primeiro backup + cron diário ([07-backup.md](07-backup.md)).
- [ ] Migrar para o Raspberry Pi ([08-migracao-raspberry.md](08-migracao-raspberry.md)).

## 2026-09-23 — Windows agora, Raspberry Pi 1 depois

**Situação:** a máquina atual é Windows e o destino planejado era um Raspberry Pi 1.

**Feito:**
- Novo guia [02a-windows-virtualbox.md](02a-windows-virtualbox.md): VM Ubuntu
  Server no VirtualBox, rede em bridge, início automático da VM
  com o Windows, PC sem suspender.
- [08-migracao-raspberry.md](08-migracao-raspberry.md): tabela de modelos de
  Raspberry compatíveis e alternativa com mini PC usado.

**Decisões:**
- **VM Ubuntu no VirtualBox em vez de Docker Desktop/WSL2**: no Docker Desktop
  o HA não descobre aparelhos na rede nem acessa USB. Em bridge, a VM é um
  "computador" na rede da casa, igual ao destino final; o repositório e os
  scripts continuam os mesmos.
- **Raspberry Pi 1 não serve**: ARMv6 32 bits e 512 MB de RAM; o Home Assistant
  exige 64 bits e 2 GB+. Destinos viáveis: Raspberry Pi 4 (4 GB+), Pi 5 ou mini
  PC x86 usado com Ubuntu Server. A migração é a mesma nos três casos.

**Pendente:**
- [ ] Decidir e comprar o hardware definitivo (Pi 4/5 ou mini PC).
- [ ] Enquanto isso, rodar na VM do Windows.

## 2026-09-23 — Sem Zigbee: aparelhos Wi-Fi pela internet

**Situação:** a casa não vai usar Zigbee; os aparelhos serão Wi-Fi, controlados
pela internet (nuvem dos fabricantes, ex.: Smart Life/Tuya).

**Feito:**
- Removido o Zigbee2MQTT do `docker-compose.yml`, do `.env.example`, dos scripts
  e da documentação (pasta `zigbee2mqtt/` e `docs/05-zigbee.md` apagados).
- Novo guia [05-aparelhos-wifi-nuvem.md](05-aparelhos-wifi-nuvem.md): como
  integrar Tuya/Smart Life, eWeLink, LG, Samsung, Alexa; o que acontece quando
  a internet cai; opções de controle local para o futuro.
- Guia do Windows sem os passos de USB/Extension Pack.
- MQTT mantido, mas marcado como opcional.

**Por quê:** menos peças para manter; sem adaptador USB, a migração para outra
máquina fica ainda mais simples (só o backup).

**Como desfazer / voltar a usar Zigbee:** a versão com Zigbee2MQTT está no
histórico do git, no commit `065b6bb` (`docker-compose.yml`,
`zigbee2mqtt/configuration.example.yaml` e `docs/05-zigbee.md`):
`git show 065b6bb:docs/05-zigbee.md`.

## 2026-09-24 — Ajustes do guia do Windows durante a instalação real

**Feito:**
- [02a-windows-virtualbox.md](02a-windows-virtualbox.md): nomes da tela do
  VirtualBox 7.2 ("Proceed with Unattended Installation" deve ficar
  **desmarcado**), disco de 25 GB dinâmico com explicação do uso real,
  verificação/expansão do disco após instalar o Ubuntu, ISO Ubuntu 26.04 aceito,
  Extension Pack desnecessário.
- `scripts/instalar-docker.sh`: se o script oficial do Docker não suportar a
  versão do Ubuntu, instala pelos pacotes do Ubuntu (`docker.io` + `docker-compose-v2`).

**Por quê:** o assistente do VirtualBox 7.2 inverteu a opção (antes "pular",
agora "prosseguir com" instalação desassistida) e o ISO baixado foi o 26.04.

## 2026-09-24 — Instalação concluída na VM do Windows

**Feito:**
- VM `smarthome` no VirtualBox 7.2 (Windows), Ubuntu Server 26.04.1 LTS,
  4 GB RAM, 2 CPUs, disco dinâmico de 25 GB (LVM expandido para 23 GB com
  `lvextend`), rede em **bridge pela placa Wi-Fi** (Dell Wireless 1707) — funcionou.
- IP da VM: **192.168.0.130** — MAC `08:00:27:82:b7:66` (usar na reserva DHCP do roteador).
- Usuário do Ubuntu: `roxo`. Acesso: `ssh roxo@192.168.0.130`.
- Docker instalado pelo script oficial (suporta o Ubuntu 26.04).
- `setup.sh` + `docker compose up -d`: Home Assistant no ar em
  <http://192.168.0.130:8123>.

**Pendente:**
- [ ] Onboarding do Home Assistant (usuário, localização) — [03-home-assistant.md](03-home-assistant.md).
- [ ] Reservar o IP 192.168.0.130 no roteador (não urgente; adiado — se o IP mudar, ver `hostname -I` no console da VM).
- [ ] VM iniciar sozinha com o Windows e PC sem suspender — [02a, Passo 6](02a-windows-virtualbox.md#passo-6--deixar-a-vm-sempre-ligada).
- [ ] Primeiro backup — [07-backup.md](07-backup.md).

## 2026-09-24 — Apps/aparelhos da casa

**Apps em uso:** Alexa, Smart Life, LG ThinQ, Xiaomi Home.

**Feito:** [05-aparelhos-wifi-nuvem.md](05-aparelhos-wifi-nuvem.md) ganhou o
passo a passo de cada um: Tuya/Smart Life (QR code), LG ThinQ (token PAT),
Xiaomi Home (HACS + ajuste do `hosts` no Windows para `homeassistant.local`),
Alexa Devices (avisos nos Echo) e a recomendação de manter as skills dos
fabricantes na Alexa para comando de voz.

**Pendente:**
- [x] Smart Life (integração Tuya, nuvem) — funcionando (após corrigir o IPv6).
- [x] LG ThinQ (token PAT) — funcionando.
- [ ] Xiaomi Home (HACS).
- [ ] Alexa Devices (2 Echo Dot) — passo a passo detalhado no doc 05.

## 2026-09-24 — Smart Life lento pela nuvem → Tuya Local

**Situação:** integração Tuya importou os aparelhos, mas comandos pelo HA
levavam > 60 s ou não chegavam (o botão ficava "ligado" e a luz não acendia).
App Smart Life e Alexa normais. No servidor: ping, relógio (`timedatectl`) e
carga OK.

**Decisão:** controlar os aparelhos Smart Life pelo **Tuya Local** (HACS),
direto pela rede local; a nuvem só é usada no cadastro para obter as chaves.
Passo a passo em [05-aparelhos-wifi-nuvem.md](05-aparelhos-wifi-nuvem.md#controle-local--tuya-local-opcional).

**Como desfazer:** remover os aparelhos do Tuya Local e reativar os da
integração Tuya (nuvem).

**Pendente:**
- ~~Instalar HACS + Tuya Local e migrar cada aparelho~~ — **cancelado**: a
  causa real era o IPv6 (ver entrada seguinte). A integração Tuya (nuvem)
  continua em uso.

## 2026-09-24 — IPv6 quebrado na rede de casa

**Situação:** instalação do HACS falhou (`wget: can't connect to remote host:
Operation timed out` num endereço IPv6). Teste no servidor: IPv4 respondeu em
0,5 s; IPv6 deu timeout de 15 s. O roteador anuncia IPv6 (a VM recebe endereços
`2804:...`), mas a saída IPv6 para a internet não funciona.

**Decisão:** desligar o IPv6 na VM via `/etc/sysctl.d/99-sem-ipv6.conf`
(passo a passo em [10-solucao-de-problemas.md](10-solucao-de-problemas.md#downloadsintegrações-de-nuvem-travam-ou-dão-timed-out-ipv6-quebrado)).
Provável causa também da lentidão da integração Tuya (cada conexão tentava
IPv6 primeiro e esperava o timeout).

**Como desfazer:** `sudo rm /etc/sysctl.d/99-sem-ipv6.conf` e reiniciar a VM.

**Pendente:**
- [x] Testar de novo a integração Tuya (nuvem) depois de desligar o IPv6 —
      **ficou rápida**. Tuya Local não é necessário.
- [x] Instalar o HACS (arquivos baixados; falta concluir a ativação com o GitHub, se ainda não feita).

## 2026-09-24 — Automações da casa

**Aparelhos:** sala (TV, ventilador, luz, luz corredor, interruptor livre,
Echo Dot 3), quarto (luz, ventilador), cozinha (luz, Echo Dot 2), quintal
(luz lavanderia, luz quintal, irrigação).

**Feito:**
- [11-automacoes-da-casa.md](11-automacoes-da-casa.md): 11 automações + script
  "Boa noite" prontos para colar (validados com `check_config`), com tabela de
  nomes de entidades a conferir.
- `homeassistant/packages/irrigacao.yaml`: ajustes de horário, duração e
  liga/desliga da irrigação automática (aparecem na interface).
- Interruptor livre da sala passa a ser o "botão boa noite" (A4).

**Pendente:**
- [ ] `git pull` no servidor + reiniciar o HA para carregar o package de irrigação.
- [ ] Conferir nomes das entidades e criar as automações desejadas.

## 2026-11-27 — Recomeço no Arduino UNO Q (VM aposentada)

**Decisão:** a VM do VirtualBox deixou de ser usada. O servidor passa a ser um
**Arduino UNO Q** (4 GB RAM, 32 GB eMMC, Debian aarch64). Avaliado juntos:
**aproveitamos o repositório** (compose, scripts, configuração, automações e
guias de integração valem iguais); só a preparação da máquina é nova
([02b-arduino-uno-q.md](02b-arduino-uno-q.md)). Home Assistant OS não
suporta a placa → continua Home Assistant Container.

**Feito:**
- Placa configurada no App Lab: nome `Roxosmarthome`, Wi-Fi, usuário `arduino`.
- SSH pelo PowerShell funcionando (`192.168.0.126`, Wi-Fi).
- Diagnóstico: Docker 26.1 + Compose 2.26 já instalados; `/` só com 2,4 GB
  livres; `/home/arduino` com 17 GB livres.
- Criado `scripts/mover-docker.sh` (copia os dados do Docker para
  `/home/arduino/docker`, ajusta `daemon.json` mantendo o limite de logs,
  desfaz sozinho se falhar).

**Por quê:** a imagem do HA (~2 GB) e as atualizações não cabem em `/`.

**Pendente:**
- [x] Dados do Docker movidos para `/home/arduino/docker` (feito à mão, mesmos passos do script; imagens do App Lab preservadas).
- [ ] Apagar `/var/lib/docker.old` depois de testar o App Lab.
- [ ] `setup.sh` + `docker compose up -d`; refazer integrações (Smart Life, LG, HACS).
- [x] IPv6 testado na placa (2026-11-28): IPv4 e IPv6 respondem rápido (301 em ~0,2 s) → **não** foi preciso desligar o IPv6. Se Smart Life/HACS ficarem lentos, refazer o teste do doc 10.
- [x] Home Assistant e Mosquitto rodando (`docker compose up -d`); usuário do HA criado.
- [x] Smart Life (Tuya) adicionada e testada.
- [ ] LG ThinQ (token novo); TV LG via integração **LG webOS TV** (não vem pela ThinQ).
- [x] HACS: **não instala mais** no HA 2026.11.3 — substituído pela integração
      nativa **Marketplace** (*Configurações → Marketplace*; resumo verificado da
      documentação oficial em [03-home-assistant.md](03-home-assistant.md#7-marketplace-antigo-hacs)).
      Só é necessário para Xiaomi Home / Tuya Local (adiados). Nada instalado ainda.
- [x] Alexa Devices adicionada: Echo Dot sala (área Sala) e Echo da cozinha aparecem.
      Dica: em `notify.send_message`, escolha a **entidade** (`..._announce` ou
      `..._speak`), não o aparelho inteiro — senão a mensagem vai para as duas.
- [x] `entity_id` dos Echo: `notify.living_room_echo_dot_sala_announce` e
      `notify.kitchen_echo_dot_cozinha_announce` (doc 11 atualizado). HA está em inglês.
- [x] Entity IDs reais coletados (Claude no Chrome, só leitura) e aplicados ao
      doc 11: ventiladores são `switch.` (não há `fan.`), só a lavanderia é
      `light.`, previsão `weather.home`, grupo Alexa `notify.todo_lugar_announce`.
      Validado com `check_config` (11 automações + 1 script, sem erros).
- [x] Interruptor de 3 botões confirmado: canal 1 = luz sala, canal 2 = luz
      quintal, canal 3 = livre (será usado em alguma automação).
- [x] 5 switches que ligam lâmpadas convertidos para luz (*Show as → Light*):
      `light.living_room_channel_1_switch` (sala), `light.living_room_corredor_socket`
      (corredor), `light.bedroom_luz_quarto_switch_1` (quarto),
      `light.kitchen_cozinha_switch_1` (cozinha), `light.quintal_channel_2_switch`
      (quintal). Originais ficam ocultos. Doc 11 atualizado e validado.
- [ ] Renomear os nomes exibidos ("Channel 1 Switch" → "Luz sala" etc.) antes do painel 3D.
- [x] `weather.home` estava "Unavailable": resolvido com **Reload** da integração Met.no (doc 10). A5 agora fala sem temperatura se a previsão faltar.
- [ ] Gemini: configurar integração (doc 05) e criar o **Bom dia inteligente**
      (A12 do doc 11, substitui a A5). Conferir o Entity ID `ai_task.` real.
- [ ] (Opcional) Google Agenda via **Remote Calendar** (endereço secreto iCal) para o
      bom-dia lembrar os compromissos; conferir o ID `calendar.google`.
- [ ] Hub + Ethernet: com o cabo, a placa sumiu da rede (busca na porta 8123 não
      achou). Voltou ao Wi-Fi (`192.168.0.126`). Investigar o adaptador/energia do hub.
- [x] Após reiniciar, integrações em "Failed setup": resolvido com
      `docker compose restart homeassistant` (doc 10). Se repetir, fazer o Docker esperar a rede.
- [ ] Painel **Casa 3D** (doc 12): planta 3D gerada a partir do mapa do robô
      Xiaomi (`tools/casa3d/gerar.py` → `homeassistant/www/casa3d/`), card
      Picture elements. Falta: `git pull` + restart na placa e criar o painel.
      "Room3" do mapa assumido como quintal.
- [ ] Luz da sala ligou sozinha (28/11 12:45): Activity mostra "Other" → veio de
      fora do HA (interruptor, Smart Life, Alexa). Conferir rotinas/agendamentos.
- [x] **Painel do quarto** (doc 13) no Samsung A33 criado (Claude no Chrome):
      Francisco = ventilador do quarto; Boa noite = `button.alexa_boa_noite`
      (rotina da Alexa); tela pelo app grátis do HA (`notify.mobile_app_sm_a336m`,
      sensor `sensor.sm_a336m_light_sensor`); A14/A15 salvas. Fully Kiosk descartado (pago).
- [ ] Testar A14 e dar as permissões no A33.
- [x] Horário do Bom dia agora é `input_datetime.bom_dia_horario`
      (`packages/rotina_manha.yaml`); A5/A12 usam ele — ajustar para 06:30.
- [x] Assist "Casa" configurado com Gemini (STT/conversa/TTS, pt-BR, comandos
      locais primeiro) e exposição revisada (doc 05). Teste por texto OK.
- [ ] Testar o botão IA **no app do HA** do A33 (navegador http bloqueia microfone).
- [ ] Decidir: remover entidades `_2` duplicadas do Gemini; revisar cenas e
      switches "do not disturb" expostos à IA.
- [ ] TV só aparece pela Alexa Devices: testar se o estado muda; se não,
      adicionar **LG webOS TV**.
- [ ] Hub USB-C com PD + Ethernet; depois HD de 500 GB (ext4, `/mnt/hd`).

## 2026-12-07 — Retrato do HA após ajustes manuais

Relatório só de leitura (Claude no Chrome, 2026-12-06 ~21:15). Documentação
alinhada ao que está em uso.

- **Painel quarto:** duas telas (Quarto e Agenda); saíram "Horário do Bom
  dia" e "Apagar tudo menos o quarto" (YAML em uso no doc 13).
- **Automações em uso (4):** aviso ao iniciar; Bom dia inteligente (A12,
  ajustada: 06:45 fixo, sem desligar ventilador, grupo Casa); A14 e A15 da
  tela. Nenhum script.
- **Ajudantes:** irrigação (automática off, 00:00, 1 min), modo férias/dormir,
  Bom dia - horário (06:30, não usado pela A12).
- **Assist "Casa"** (Gemini) preferido; 27 entidades expostas (sem irrigação).
- **Integrações (23):** inclui alexa_devices, tuya, lg_thinq, Google Gemini
  (com entidades `_2` duplicadas), Google Translate TTS, Remote Calendar
  (Google), Met, Marketplace, MCP server, go2rtc, mobile_app (A33 e iPhone),
  switch_as_x (5). Bluetooth em *setup_retry* (Resource Not Ready).

**Pendente:**
- [ ] ⚠️ A33 descarregando sem carregador — conferir cabo/tomada.
- [ ] Sensor de luz do A33 em 0 lx — teste da lanterna; calibrar A15.
- [ ] Decidir: Bom dia no horário fixo (06:45) ou pelo ajudante do painel.
- [ ] Decidir: tirar da exposição à IA cenas, "do not disturb" e media players.
- [ ] Remover entidades `_2` duplicadas do Gemini.
- [ ] Confirmar que `notify.casa_announce` existe (usado no Bom dia).

## 2026-12-07 — Bom dia passa a esperar movimento na sala

- A12 substituída (Claude no Chrome, ~20:15): roda a partir das 6h45 quando
  `binary_sensor.living_room_echo_dot_sala_motion` detecta movimento (até as
  9h), uma vez por dia. YAML no doc 11. Backup da versão anterior: só gatilho
  fixo 06:45 com as mesmas ações.
- ⚠️ O sensor de movimento da Echo da sala mudou **uma única vez** em 24 h
  (06/12 21:15). Se continuar assim, o Bom dia quase nunca vai rodar.

**Pendente:**
- [ ] Testar o sensor de movimento (passar na frente da Echo e ver o History);
      conferir a detecção de presença no app Alexa.
- [ ] Se o sensor não for confiável: voltar ao horário fixo ou criar uma
      rodada de segurança às 9h.

## 2026-12-07 — Assist mais rápido

- TTS do assistente "Casa": Google AI TTS → **Google Translate** (pt-br).
- Gemini (conversa): Thinking level **Minimal**.
- Medido: maior tempo é voz→texto (3,6–5,2 s, inclui a fala); comandos de luz
  iam para o Gemini (2–5 s) em vez de serem resolvidos localmente.

**Pendente:**
- [ ] Nomes das luzes ("Luz quarto Switch 1", "Channel 1 Switch") e áreas em
      português/apelidos (Sala, Quarto, Cozinha, Quintal) para os comandos
      saírem locais (~0,1 s).
- [ ] Medir de novo por voz depois dos ajustes.

## 2026-12-08 — Boa noite do Home Assistant

- Novo S1 (doc 11): frase → desliga a TV → 5 min → apaga tudo menos o quarto.
- A16: "boa noite" por voz no assistente do HA roda o S1.
- Botão Boa noite do painel do quarto passa a rodar `script.boa_noite`
  (a rotina da Alexa continua existindo).

## Modelo para próximas entradas

```
## AAAA-MM-DD — Título curto
**Feito:** ...
**Por quê:** ...
**Como desfazer:** ...
```
