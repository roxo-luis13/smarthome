# 13 — Painel do quarto (celular Samsung A33)

Painel só para o celular que fica no **quarto**, em pé, com tema escuro. A tela
apaga 30 s depois de apagar a luz do quarto e liga sozinha às 11h se o quarto
estiver claro.

## Peças

| Peça | Para quê | Custo |
|---|---|---|
| **App Home Assistant** (Play Store) | sensor de luz do celular; voz pelo botão IA | grátis |
| **Fully Kiosk Browser** (Play Store) + licença **PLUS** | mostra o painel em tela cheia e deixa o HA **ligar/desligar a tela** (integração *Fully Kiosk Browser*, interruptor **Screen**) | licença única por aparelho |
| Usuário próprio no HA, **sem ser administrador** | login do celular | — |

> Conferido no HA 2026.11.3: a integração Fully Kiosk Browser tem o
> interruptor **Screen**, mas **não** tem sensor de luz — por isso o sensor
> vem do app do HA. O controle remoto do Fully exige a licença PLUS; confirme
> o preço no site do Fully antes de comprar.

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
| Tela do celular (Fully) | `switch.CONFIRMAR_tela_quarto` | ❓ criado pela integração Fully Kiosk |
| Luz ambiente (app do HA) | `sensor.CONFIRMAR_luz_quarto` | ❓ criado pelo app do HA |

## Passo a passo

1. **Renomear o botão do Boa noite.** O ID original vem da Alexa Devices e
   contém o e-mail da conta — não deve ir para o repositório. *Settings →
   Devices & services → Entities* → busque `boa_noite` → clique → ⚙️ →
   **Entity ID** → `button.alexa_boa_noite` → **Update**.
2. **Usuário do celular:** *Settings → People → Add person* → nome
   `Celular quarto`, **Allow login** ligado, **Administrator** desligado.
3. **Ajustar o horário do Bom dia:** depois do `git pull` + restart (passo 8),
   abra o painel e coloque **06:30** (sem isso fica 00:00).
4. **App do HA no A33:** instale, entre com o usuário do passo 2. Em
   *Settings → Companion app → Manage sensors* → ative **Light sensor**. Anote
   o Entity ID (ex.: `sensor.galaxy_a33_light_sensor`).
5. **Fully Kiosk Browser:** instale, ative a licença PLUS, e em *Settings*:
   - **Start URL:** `http://192.168.0.126:8123/painel-quarto/quarto`
     (faça o login do usuário do passo 2 na primeira vez);
   - **Remote Administration** ligado, com uma **senha** própria;
   - permissões de **administrador do dispositivo** (necessária para apagar a
     tela) e para iniciar com o Android.
6. **Integração no HA:** *Settings → Devices & services → + Add integration →
   Fully Kiosk Browser* → IP do celular + senha do Remote Administration.
   Anote o Entity ID do interruptor **Screen**.
7. **Me passe os dois IDs** (Screen e Light sensor) para trocar os
   `CONFIRMAR` das automações abaixo.
8. **Na placa:** `cd ~/smarthome && git pull && docker compose restart homeassistant`.
9. **Criar o painel:** *Settings → Dashboards → + Add dashboard → New
   dashboard from scratch* → nome **Painel quarto**, URL `painel-quarto`,
   ícone `mdi:bed` → **Create** → abra → ✏️ → **⋮ → Raw configuration
   editor** → cole o YAML abaixo → **Save** → **Done**.
10. **Tema escuro no celular:** no HA (no celular), clique no nome do usuário
    → **Theme** → **Dark**. Brilho baixo no Fully (*Screen brightness*).
11. **Bateria:** Samsung → *Configurações → Bateria → Proteger bateria*
    (limita a 85%, evita a bateria estufar ligada 24h).

## O que tem no painel

- **Manhã:** relógio, previsão do tempo, agenda (se houver) e horário do Bom dia.
- **Noite:** botões grandes de **Luz quarto**, **Francisco**, **Boa noite**
  (pede confirmação) e **IA** (abre o Assist já ouvindo); **Modo dormir**;
  **Ficou algo ligado** (só aparece se houver algo aceso fora do quarto) e
  **Apagar tudo menos o quarto** (pede confirmação).

> **Botão IA:** a voz no navegador exige HTTPS; pelo endereço `http://` o
> microfone pode ser bloqueado dentro do Fully. Se isso acontecer, o botão
> ainda abre o Assist para **digitar**, e a voz fica pelo app do HA (definido
> como assistente padrão: segurar o botão lateral).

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

### A14. Tela apaga 30 s depois de apagar a luz do quarto

Vale para a luz apagada de qualquer jeito (painel, Alexa, interruptor).

```yaml
alias: "Quarto - Apaga a tela 30 s após apagar a luz"
description: "Luz do quarto apagou: espera 30 s e desliga a tela do celular do quarto."
triggers:
  - trigger: state
    entity_id: light.bedroom_luz_quarto_switch_1
    from: "on"
    to: "off"
actions:
  - delay:
      seconds: 30
  - action: switch.turn_off
    target:
      entity_id: switch.CONFIRMAR_tela_quarto
mode: restart
```

### A15. Tela liga às 11h se o quarto estiver claro

Se estiver escuro às 11h, a tela continua desligada. O limite de **50 lx** é
um ponto de partida: veja o valor do sensor com o quarto claro e escuro e
ajuste.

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
  - action: switch.turn_on
    target:
      entity_id: switch.CONFIRMAR_tela_quarto
mode: single
```

## Status

- [ ] Botão Boa noite renomeado para `button.alexa_boa_noite`
- [ ] Usuário do celular criado
- [ ] App do HA + Light sensor
- [ ] Fully Kiosk PLUS + integração
- [ ] IDs da tela e do sensor trocados nas A14/A15
- [ ] Painel criado e horário do Bom dia ajustado
