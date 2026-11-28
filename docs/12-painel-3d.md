# 12 — Painel "Casa 3D"

Painel com a planta da casa em 3D e botões por cima para acionar luzes,
ventiladores e irrigação. Usa o card **Picture elements**, que já vem no HA
(nada para instalar).

![Prévia com sala, corredor e quintal acesos](img/casa3d-previa.png)

## Como foi feito

- A planta saiu do **mapa do robô aspirador Xiaomi** (cômodos: Cozinha, Sala
  de estar, Banheiro, Quarto e "Room3", que é o **quintal**).
- [`tools/casa3d/gerar.py`](../tools/casa3d/gerar.py) desenha a planta em 3D
  (paredes extrudadas, móveis simples) e gera, em
  `homeassistant/www/casa3d/`:
  - `base.svg` — a casa;
  - `luz_<cômodo>.svg` — um "brilho" amarelo por luz, que aparece por cima
    quando a luz está ligada;
  - `vazio.svg` — imagem transparente (luz desligada).
- O HA serve a pasta `homeassistant/www/` em `/local/`.
- Para mudar formato dos cômodos, cores ou posição dos ícones: edite o
  `gerar.py`, rode `python3 tools/casa3d/gerar.py` (ele imprime as posições
  em %) e ajuste o YAML abaixo.

**Posições assumidas (conferir):** lavanderia no lado esquerdo do quintal;
corredor na entrada da sala, perto do quintal; TV e ventilador na parte de
baixo da sala.

## Instalar

1. **Na placa** (PowerShell → `ssh arduino@192.168.0.126`):
   ```bash
   cd ~/smarthome && git pull && docker compose restart homeassistant
   ```
   O restart é necessário **na primeira vez**: o HA só passa a servir
   `/local/` se a pasta `www` existir quando ele liga.
2. Teste no navegador: `http://192.168.0.126:8123/local/casa3d/base.svg`
   deve mostrar a casa.
3. **Criar o painel:** *Settings → Dashboards → + Add dashboard → New
   dashboard from scratch* → nome **Casa 3D**, ícone `mdi:home-floor-3` →
   **Create**.
4. Abra o painel → ✏️ (canto superior direito) → **⋮ → Raw configuration
   editor** → apague tudo, cole o YAML abaixo → **Save** → **Done**.

## Como usar

- **Toque** no ícone: liga/desliga (luzes e ventiladores).
- **Toque longo**: abre os detalhes do aparelho.
- **Irrigação**: pede confirmação antes de ligar/desligar.
- **TV**: abre os detalhes (a entidade vem da Alexa da TV; ver doc 11).
- Canto superior direito: temperatura atual (`weather.home`).
- No celular, o painel aparece no app do HA (menu lateral).

## YAML do painel

```yaml
views:
- title: Casa 3D
  path: casa-3d
  type: panel
  cards:
  - type: picture-elements
    image: /local/casa3d/base.svg
    elements:
    - type: image
      entity: light.living_room_channel_1_switch
      image: /local/casa3d/vazio.svg
      state_image:
        'on': /local/casa3d/luz_sala.svg
        'off': /local/casa3d/vazio.svg
      tap_action:
        action: none
      hold_action:
        action: none
      style:
        left: 50%
        top: 50%
        width: 100%
        pointer-events: none
    - type: image
      entity: light.living_room_corredor_socket
      image: /local/casa3d/vazio.svg
      state_image:
        'on': /local/casa3d/luz_corredor.svg
        'off': /local/casa3d/vazio.svg
      tap_action:
        action: none
      hold_action:
        action: none
      style:
        left: 50%
        top: 50%
        width: 100%
        pointer-events: none
    - type: image
      entity: light.kitchen_cozinha_switch_1
      image: /local/casa3d/vazio.svg
      state_image:
        'on': /local/casa3d/luz_cozinha.svg
        'off': /local/casa3d/vazio.svg
      tap_action:
        action: none
      hold_action:
        action: none
      style:
        left: 50%
        top: 50%
        width: 100%
        pointer-events: none
    - type: image
      entity: light.bedroom_luz_quarto_switch_1
      image: /local/casa3d/vazio.svg
      state_image:
        'on': /local/casa3d/luz_quarto.svg
        'off': /local/casa3d/vazio.svg
      tap_action:
        action: none
      hold_action:
        action: none
      style:
        left: 50%
        top: 50%
        width: 100%
        pointer-events: none
    - type: image
      entity: light.quintal_channel_2_switch
      image: /local/casa3d/vazio.svg
      state_image:
        'on': /local/casa3d/luz_quintal.svg
        'off': /local/casa3d/vazio.svg
      tap_action:
        action: none
      hold_action:
        action: none
      style:
        left: 50%
        top: 50%
        width: 100%
        pointer-events: none
    - type: image
      entity: light.quintal_luz_lavanderia
      image: /local/casa3d/vazio.svg
      state_image:
        'on': /local/casa3d/luz_lavanderia.svg
        'off': /local/casa3d/vazio.svg
      tap_action:
        action: none
      hold_action:
        action: none
      style:
        left: 50%
        top: 50%
        width: 100%
        pointer-events: none
    - type: state-icon
      entity: light.living_room_channel_1_switch
      tap_action:
        action: toggle
      hold_action:
        action: more-info
      style:
        left: 40.7%
        top: 71.0%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-icon
      entity: light.living_room_corredor_socket
      tap_action:
        action: toggle
      hold_action:
        action: more-info
      style:
        left: 44.3%
        top: 58.1%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-icon
      entity: light.kitchen_cozinha_switch_1
      tap_action:
        action: toggle
      hold_action:
        action: more-info
      style:
        left: 15.4%
        top: 75.8%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-icon
      entity: light.bedroom_luz_quarto_switch_1
      tap_action:
        action: toggle
      hold_action:
        action: more-info
      style:
        left: 82.4%
        top: 67.2%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-icon
      entity: light.quintal_channel_2_switch
      tap_action:
        action: toggle
      hold_action:
        action: more-info
      style:
        left: 58.8%
        top: 40.5%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-icon
      entity: light.quintal_luz_lavanderia
      tap_action:
        action: toggle
      hold_action:
        action: more-info
      style:
        left: 15.4%
        top: 37.6%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-icon
      entity: switch.living_room_ventilador_sala_socket
      icon: mdi:fan
      tap_action:
        action: toggle
      hold_action:
        action: more-info
      style:
        left: 57.0%
        top: 90.1%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-icon
      entity: switch.bedroom_ventilador_quarto_socket
      icon: mdi:fan
      tap_action:
        action: toggle
      hold_action:
        action: more-info
      style:
        left: 82.8%
        top: 84.4%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-icon
      entity: media_player.living_room_luis_s_lg_webos_2023_tv
      icon: mdi:television
      tap_action:
        action: more-info
      style:
        left: 32.6%
        top: 90.1%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-icon
      entity: switch.irrigador_switch_1
      icon: mdi:sprinkler-variant
      tap_action:
        action: toggle
        confirmation:
          text: Ligar/desligar a irrigação?
      hold_action:
        action: more-info
      style:
        left: 77.8%
        top: 34.8%
        --mdc-icon-size: 30px
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 50%
        padding: 6px
    - type: state-label
      entity: weather.home
      attribute: temperature
      suffix: ' °C'
      style:
        left: 92%
        top: 7%
        font-size: 22px
        font-weight: bold
        color: white
        background-color: rgba(0, 0, 0, 0.55)
        border-radius: 12px
        padding: 4px 10px
```
