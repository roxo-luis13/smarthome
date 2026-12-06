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
`command_screen_off_timeout` muda o tempo para a tela apagar sozinha. Esses
nomes são do app do HA para Android e **devem ser conferidos** em
<https://companion.home-assistant.io/docs/notifications/notification-commands>
antes de usar (não consegui abrir a página daqui).

> Antes era o Fully Kiosk Browser (licença paga) — descartado: nada pago.

## Entidades

| Item | Entity ID | Situação |
|---|---|---|
| Luz quarto | `light.bedroom_luz_quarto_switch_1` | ✅ |
| Francisco (ventilador do quarto) | `switch.bedroom_ventilador_quarto_socket` | ✅ |
| Rotina Boa noite (rotina da Alexa) | `button.alexa_boa_noite` | ⚠️ renomear (ver passo 1) |
| Modo dormir | `input_boolean.modo_dormir` | ✅ |
| Horário do Bom dia | `input_datetime.bom_dia_horario` | ✅ (package `rotina_manha.yaml`) |
| Previsão | `weather.home` | ✅ |
| Agenda | `calendar.google` | só aparece se o Google Agenda for adicionado (doc 05) |
| Comandos para o celular | `notify.mobile_app_CONFIRMAR` | ❓ criado ao logar o app no A33 |
| Luz ambiente (app do HA) | `sensor.CONFIRMAR_luz_quarto` | ❓ ativar o *Light sensor* no app |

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
7. **Automações A14/A15** (abaixo), trocando os `CONFIRMAR` pelos IDs reais.
8. **Tema escuro:** no app, clique no nome do usuário → **Theme** → **Dark**.
9. **Bateria:** Samsung → *Configurações → Bateria → Proteger bateria*
   (limita a 85%, evita a bateria estufar ligada 24h).

Os passos 1, 3, 5, 6 e 7 podem ser feitos pelo Claude no Chrome; os passos 2
e 4 são na placa e no celular.

## O que tem no painel

- **Manhã:** relógio, previsão do tempo, agenda (se houver) e horário do Bom dia.
- **Noite:** botões grandes de **Luz quarto**, **Francisco**, **Boa noite**
  (pede confirmação) e **IA** (abre o Assist já ouvindo); **Modo dormir**;
  **Ficou algo ligado** (só aparece se houver algo aceso fora do quarto) e
  **Apagar tudo menos o quarto** (pede confirmação).

> **Botão IA:** dentro do app do HA o microfone funciona (o app pede a
> permissão na primeira vez). Num navegador comum, pelo endereço `http://`,
> o microfone costuma ser bloqueado.

## YAML do painel

```yaml
views:
  - title: Quarto
    path: quarto
    icon: mdi:bed
    cards:
      # ---------- Manhã ----------
      - type: clock
      - type: weather-forecast
        entity: weather.home
        forecast_type: daily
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
      - type: entities
        title: Bom dia
        entities:
          - entity: input_datetime.bom_dia_horario
            name: Horário do Bom dia
      # ---------- Noite ----------
      - type: grid
        columns: 2
        square: false
        cards:
          - type: button
            entity: light.bedroom_luz_quarto_switch_1
            name: Luz quarto
            icon: mdi:ceiling-light
            show_state: true
            icon_height: 64px
            tap_action:
              action: toggle
            hold_action:
              action: more-info
          - type: button
            entity: switch.bedroom_ventilador_quarto_socket
            name: Francisco
            icon: mdi:fan
            show_state: true
            icon_height: 64px
            tap_action:
              action: toggle
            hold_action:
              action: more-info
          - type: button
            entity: button.alexa_boa_noite
            name: Boa noite
            icon: mdi:weather-night
            show_state: false
            icon_height: 64px
            tap_action:
              action: perform-action
              perform_action: button.press
              target:
                entity_id: button.alexa_boa_noite
              confirmation:
                text: "Iniciar a rotina Boa noite?"
          - type: button
            name: IA
            icon: mdi:microphone-message
            show_state: false
            icon_height: 64px
            tap_action:
              action: assist
              start_listening: true
      - type: tile
        entity: input_boolean.modo_dormir
        name: Modo dormir
        tap_action:
          action: toggle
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

## Automações da tela

> ⚠️ Conferir os nomes dos comandos na documentação do app (link acima) e
> trocar `notify.mobile_app_CONFIRMAR` e `sensor.CONFIRMAR_luz_quarto`.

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
  - action: notify.mobile_app_CONFIRMAR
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
    entity_id: sensor.CONFIRMAR_luz_quarto
    above: 50
actions:
  - action: notify.mobile_app_CONFIRMAR
    data:
      message: command_screen_off_timeout
      data:
        command: 600000
  - action: notify.mobile_app_CONFIRMAR
    data:
      message: command_screen_on
mode: single
```

## Status

- [ ] Botão Boa noite renomeado para `button.alexa_boa_noite`
- [ ] Usuário do celular criado
- [ ] App do HA + Light sensor + permissões
- [ ] Comandos de tela conferidos na documentação do app
- [ ] IDs do notify e do sensor trocados nas A14/A15
- [ ] Painel criado e horário do Bom dia ajustado
