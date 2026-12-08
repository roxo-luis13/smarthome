# 13 — Painel do quarto (celular Samsung A33)

Painel só para o celular que fica no **quarto**, em pé, com tema escuro. A tela
apaga 30 s depois de apagar a luz do quarto e liga sozinha às 11h se o quarto
estiver claro.

## Peças (tudo grátis)

| Peça | Para quê |
|---|---|
| **App Home Assistant** (Play Store) no A33 | mostra o painel; sensor de luz; recebe os comandos de tela (notificações de comando); voz do botão IA |
| Usuário próprio no HA, **sem ser administrador** | login do celular |

**Como a tela é controlada:** o HA manda ao app *notificações de comando*
(`notify.mobile_app_<celular>`): `command_screen_on` liga a tela e
`command_screen_off_timeout` muda o tempo para a tela apagar sozinha (valor em
`data → command`, em milissegundos). Conferido em 2026-12-06 na
[documentação do app](https://companion.home-assistant.io/docs/notifications/notification-commands).
O Android aplica o mínimo/máximo dele ao tempo de tela; `command_screen_on`
não desbloqueia a tela de bloqueio (por isso o celular fica sem bloqueio).

> Antes era o Fully Kiosk Browser (licença paga) — descartado: nada pago.

## Entidades

| Item | Entity ID | Situação |
|---|---|---|
| Luz quarto | `light.bedroom_luz_quarto_switch_1` | ✅ |
| Francisco (ventilador do quarto) | `switch.bedroom_ventilador_quarto_socket` | ✅ |
| Rotina Boa noite (rotina da Alexa) | `button.alexa_boa_noite` | ✅ renomeado |
| Boa noite do HA (S1 do doc 11) | `script.boa_noite` | proposta 2026-12-08: botão do painel passa a rodar este script |
| Modo dormir | `input_boolean.modo_dormir` | ✅ |
| Horário do Bom dia | `input_datetime.bom_dia_horario` | ✅ (package `rotina_manha.yaml`) |
| Previsão | `weather.home` | ✅ |
| Agenda | `calendar.google` | só aparece se o Google Agenda for adicionado (doc 05) |
| Comandos para o celular | `notify.mobile_app_sm_a336m` | ✅ |
| Luz ambiente (app do HA) | `sensor.sm_a336m_light_sensor` | ✅ (2 lx com o quarto escuro) |

## Passo a passo

1. **Renomear o botão do Boa noite.** O ID original vem da Alexa Devices e
   contém o e-mail da conta — não deve ir para o repositório. *Settings →
   Devices & services → Entities* → busque `boa_noite` → clique → ⚙️ →
   **Entity ID** → `button.alexa_boa_noite` → **Update**.
2. **Na placa:** `cd ~/smarthome && git pull && docker compose restart homeassistant`
   (cria o `input_datetime.bom_dia_horario`).
3. **Usuário do celular:** *Settings → People → Add person* → nome
   `Celular quarto`, **Allow login** ligado, **Administrator** desligado.
4. **App do HA no A33:** instale, entre em `http://192.168.0.126:8123` com o
   usuário do passo 3. Depois, no app:
   - *Settings → Companion app → Manage sensors* → ative **Light sensor**;
   - permita **Modificar configurações do sistema** ao app (pedido pelo
     comando do tempo de tela) e deixe o app **sem restrição de bateria**
     (Samsung: *Configurações → Aplicativos → Home Assistant → Bateria →
     Sem restrições*);
   - defina o painel do quarto como página inicial do app.
5. **Painel:** *Settings → Dashboards → + Add dashboard → New dashboard from
   scratch* → nome **Painel quarto**, URL `painel-quarto`, ícone `mdi:bed` →
   **Create** → abra → ✏️ → **⋮ → Raw configuration editor** → cole o YAML
   abaixo → **Save** → **Done**.
6. **Horário do Bom dia:** no painel, coloque **06:30** (sem isso fica 00:00).
7. **Automações A14/A15** (abaixo) — já com os IDs reais do A33.
8. **Tema escuro:** no app, clique no nome do usuário → **Theme** → **Dark**.
9. **Bateria:** Samsung → *Configurações → Bateria → Proteger bateria*
   (limita a 85%, evita a bateria estufar ligada 24h).

Os passos 1, 3, 5, 6 e 7 podem ser feitos pelo Claude no Chrome; os passos 2
e 4 são na placa e no celular.

## O que tem no painel

- **Tela Quarto:** relógio digital; previsão do tempo; botões grandes de
  **Luz quarto**, **Francisco**, **Boa noite** (pede confirmação) e **IA**
  (abre o Assist já ouvindo); **Ficou algo ligado** (só aparece se houver
  algo aceso fora do quarto).
- **Tela Agenda:** agenda do Google (se disponível) e **Modo dormir**.
- **Tela Luzes:** os 4 cômodos lado a lado (Sala, Quarto, Cozinha, Quintal),
  com o nome em cima e as luzes embaixo; toque liga/desliga. A lavanderia
  mostra o brilho (ex.: 100%) por ser uma luz com dimmer.

> **Botão IA:** dentro do app do HA o microfone funciona (o app pede a
> permissão na primeira vez). Num navegador comum, pelo endereço `http://`,
> o microfone é bloqueado (`window.isSecureContext = false`).

## Trocar de tela deslizando (swipe-navigation)

O HA não troca de tela deslizando por padrão. Usado o complemento da
comunidade **Home Assistant Swipe Navigation**
([zanna-37/hass-swipe-navigation](https://github.com/zanna-37/hass-swipe-navigation)),
grátis, instalado pelo **Marketplace** (o README recomenda o Marketplace para
HA 2026.11+; versão mais recente vista: v1.16.3, de 2026-11-10). É conteúdo da
comunidade, sem suporte oficial.

1. *Settings → Marketplace* → busque **Home Assistant Swipe Navigation**
   (autor zanna-37) → **Install** (tipo *plugin*; o recurso do painel é
   adicionado sozinho).
2. Recarregar o app/navegador.
3. Sem configuração ele já funciona (padrão: `wrap: true` — da última tela
   volta para a primeira). Para mudar, chave `swipe_nav:` no topo do YAML do
   painel, ex.:
   ```yaml
   swipe_nav:
     animate: fade
   views:
     ...
   ```
4. Para remover: *Marketplace* → ⋮ → **Desinstalar**.

## Palavra de ativação (falar sem tocar)

O app do HA para Android tem **detecção de palavra de ativação no próprio
celular** (microWakeWord; marcada como *experimental* na documentação): o áudio
só vai para o HA depois da palavra. Gasta mais bateria (aqui o celular fica na
tomada).

1. **Settings → Companion app → Assist** (no A33) → ligue a detecção de
   palavra de ativação → escolha a palavra (ex.: *"Hey Jarvis"*, *"Okay Nabu"*)
   e o assistente **Casa**.
2. O app pede permissão de microfone e para ficar ativo em segundo plano:
   permita; bateria do app **sem restrições**.
3. Teste: *"Hey Jarvis... liga o Francisco"*.

- Só dá para escolher entre as palavras que o app oferece; um nome próprio
  exigiria treinar um modelo e não há como carregá-lo no app (até onde foi
  verificado).
- Problemas relatados na comunidade: palavra que funciona só uma vez e
  falhas em aparelhos Samsung. Se o app travar ou parar de abrir, a
  documentação manda tirar o HA de **assistente digital padrão**.
- O HA pode ligar/desligar a detecção por notificação de comando
  (`command_wake_word_detection`) — ex.: desligar à noite.

Fontes: [Assist on Android](https://www.home-assistant.io/docs/assist/android),
[Companion app for Android (blog, 2025)](https://home-assistant.io/blog/2025/07/23/companion-app-for-android).

## YAML do painel

Versão **em uso** (lida do HA em 2026-12-06, depois dos ajustes feitos à mão),
mais a tela **Luzes** (2026-12-07, layout ajustado à mão: 4 cômodos lado a
lado, `type: panel`): **Quarto**, **Agenda** e **Luzes**.

```yaml
views:
  - title: Quarto
    path: quarto
    icon: "mdi:bed"
    cards:
      - type: clock
        clock_style: digital
        clock_size: medium
        show_seconds: false
        no_background: false
        face_style: markers
      - type: weather-forecast
        entity: weather.home
        forecast_type: daily
      - type: grid
        columns: 2
        square: false
        cards:
          - type: button
            entity: light.bedroom_luz_quarto_switch_1
            name: Luz quarto
            icon: "mdi:ceiling-light"
            show_state: true
            icon_height: "64px"
            tap_action:
              action: toggle
            hold_action:
              action: more-info
          - type: button
            entity: switch.bedroom_ventilador_quarto_socket
            name: Francisco
            icon: "mdi:fan"
            show_state: true
            icon_height: "64px"
            tap_action:
              action: toggle
            hold_action:
              action: more-info
          - type: button
            entity: button.alexa_boa_noite
            name: Boa noite
            icon: "mdi:weather-night"
            show_state: false
            icon_height: "64px"
            tap_action:
              action: perform-action
              perform_action: button.press
              target:
                entity_id: button.alexa_boa_noite
              confirmation:
                text: "Iniciar a rotina Boa noite?"
          - type: button
            name: IA
            icon: "mdi:microphone-message"
            show_state: false
            icon_height: "64px"
            tap_action:
              action: assist
              start_listening: true
      - type: entity-filter
        state_filter:
          - "on"
        show_empty: false
        card:
          type: entities
          title: Ficou algo ligado
        entities:
          - entity: light.living_room_channel_1_switch
            name: Luz sala
          - entity: light.living_room_corredor_socket
            name: Luz corredor
          - entity: light.kitchen_cozinha_switch_1
            name: Luz cozinha
          - entity: light.quintal_luz_lavanderia
            name: Luz lavanderia
          - entity: light.quintal_channel_2_switch
            name: Luz quintal
          - entity: switch.living_room_ventilador_sala_socket
            name: Ventilador sala
    background:
      opacity: 60
      alignment: center
      size: cover
      repeat: repeat
      attachment: fixed
  - title: Agenda
    path: agenda
    icon: "mdi:calendar-month"
    type: sidebar
    cards:
      - type: conditional
        conditions:
          - condition: state
            entity: calendar.google
            state_not: unavailable
        card:
          type: calendar
          title: Agenda
          initial_view: listWeek
          entities:
            - calendar.google
      - type: tile
        entity: input_boolean.modo_dormir
        name: Modo dormir
        tap_action:
          action: toggle
        view_layout:
          position: sidebar
  - title: Luzes
    path: luzes
    icon: "mdi:lightbulb-group"
    type: panel
    cards:
      - type: horizontal-stack
        cards:
          - type: vertical-stack
            cards:
              - type: heading
                heading: Sala
                icon: "mdi:sofa"
              - type: tile
                entity: light.living_room_channel_1_switch
                name: Luz sala
                icon: "mdi:ceiling-light"
                tap_action:
                  action: toggle
              - type: tile
                entity: light.living_room_corredor_socket
                name: Luz corredor
                icon: "mdi:wall-sconce-flat"
                tap_action:
                  action: toggle
          - type: vertical-stack
            cards:
              - type: heading
                heading: Quarto
                icon: "mdi:bed"
              - type: tile
                entity: light.bedroom_luz_quarto_switch_1
                name: Luz quarto
                icon: "mdi:ceiling-light"
                tap_action:
                  action: toggle
          - type: vertical-stack
            cards:
              - type: heading
                heading: Cozinha
                icon: "mdi:silverware-fork-knife"
              - type: tile
                entity: light.kitchen_cozinha_switch_1
                name: Luz cozinha
                icon: "mdi:ceiling-light"
                tap_action:
                  action: toggle
          - type: vertical-stack
            cards:
              - type: heading
                heading: Quintal
                icon: "mdi:tree"
              - type: tile
                entity: light.quintal_channel_2_switch
                name: Luz quintal
                icon: "mdi:outdoor-lamp"
                tap_action:
                  action: toggle
              - type: tile
                entity: light.quintal_luz_lavanderia
                name: Luz lavanderia
                icon: "mdi:washing-machine"
                tap_action:
                  action: toggle
```

<details><summary>Versão original sugerida (com "Horário do Bom dia" e "Apagar tudo menos o quarto")</summary>

Os cards removidos à mão, caso queira recolocar:

```yaml
- type: entities
  title: Bom dia
  entities:
    - entity: input_datetime.bom_dia_horario
      name: Horário do Bom dia
- type: button
  name: Apagar tudo menos o quarto
  icon: mdi:home-lightbulb-outline
  show_state: false
  tap_action:
    action: perform-action
    perform_action: homeassistant.turn_off
    target:
      entity_id:
        - light.living_room_channel_1_switch
        - light.living_room_corredor_socket
        - light.kitchen_cozinha_switch_1
        - light.quintal_luz_lavanderia
        - light.quintal_channel_2_switch
        - switch.living_room_ventilador_sala_socket
    confirmation:
      text: "Apagar todas as luzes e o ventilador da sala (menos o quarto)?"
```

</details>

## Automações da tela

Criadas em 2026-12-06 (pelo Claude no Chrome) com os IDs reais.

> Efeito colateral: depois da A14, o tempo de tela fica em 30 s até a A15
> voltá-lo para 10 min às 11h (só se estiver claro).

### A14. Tela apaga 30 s depois de apagar a luz do quarto

Muda o tempo de tela do celular para 30 s: sem ninguém tocar, ela apaga.
Vale para a luz apagada de qualquer jeito (painel, Alexa, interruptor).

```yaml
alias: "Quarto - Apaga a tela 30 s após apagar a luz"
description: "Luz do quarto apagou: tempo de tela do celular do quarto vai para 30 s."
triggers:
  - trigger: state
    entity_id: light.bedroom_luz_quarto_switch_1
    from: "on"
    to: "off"
actions:
  - action: notify.mobile_app_sm_a336m
    data:
      message: command_screen_off_timeout
      data:
        command: 30000
mode: single
```

### A15. Tela liga às 11h se o quarto estiver claro

Liga a tela e volta o tempo de tela para 10 min. Se estiver escuro às 11h,
não faz nada. O limite de **50 lx** é um ponto de partida: veja o valor do
sensor com o quarto claro e escuro e ajuste.

```yaml
alias: "Quarto - Liga a tela às 11h se estiver claro"
description: "Às 11h, liga a tela do celular do quarto só se o ambiente estiver claro."
triggers:
  - trigger: time
    at: "11:00:00"
conditions:
  - condition: numeric_state
    entity_id: sensor.sm_a336m_light_sensor
    above: 50
actions:
  - action: notify.mobile_app_sm_a336m
    data:
      message: command_screen_off_timeout
      data:
        command: 600000
  - action: notify.mobile_app_sm_a336m
    data:
      message: command_screen_on
mode: single
```

## Status

- [x] Botão Boa noite renomeado para `button.alexa_boa_noite`
- [x] Usuário próprio do celular (sem administrador)
- [x] App do HA + Light sensor
- [ ] Permissões no A33 (modificar configurações do sistema, bateria sem restrição, Proteger bateria)
- [x] Comandos de tela conferidos na documentação do app
- [x] A14/A15 criadas com os IDs reais
- [x] Painel criado; horário do Bom dia em 06:30
- [x] A14 executou (2026-12-06 20:50, horário local)
- [ ] A15 nunca executou: sensor de luz marcando 0 lx — fazer o teste da lanterna e calibrar
- [ ] ⚠️ A33 aparecia **descarregando, sem carregador** (85%) em 2026-12-06 — conferir cabo/tomada
