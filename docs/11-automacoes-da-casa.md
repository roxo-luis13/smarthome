# 11 — Automações desta casa (prontas para colar)

Automações pensadas para os aparelhos desta casa, já com os **Entity IDs
reais** (lidos em 2026-11-28 no HA do Arduino UNO Q). Cada uma está em YAML
pronto: crie pela interface e cole.

O HA desta casa está em **inglês**:

- **Automação:** *Settings → Automations & scenes → + Create automation →
  Create new automation → ⋮ → Edit in YAML* → apague o conteúdo, cole → **Save**.
- **Script:** *Settings → Automations & scenes → aba Scripts → + Add script →
  Create new script → ⋮ → Edit in YAML* → cole → **Save**.

(Em português: *Configurações → Automações e cenas → + Criar automação → Criar
nova automação → ⋮ → Editar em YAML*.)

Depois de salvar, tudo pode ser ajustado pelo editor visual.

## 0. Nomes dos aparelhos (Entity IDs)

Para conferir: *Settings → Devices & services → Entities* → clique na
entidade → ⚙️ → campo **Entity ID**.

| Aparelho | Entity ID | Situação |
|---|---|---|
| Luz sala | `light.living_room_channel_1_switch` | ✅ canal 1 do interruptor de 3 botões (convertido para luz) |
| Luz corredor | `light.living_room_corredor_socket` |✅ (convertido para luz) |
| Luz quarto | `light.bedroom_luz_quarto_switch_1` |✅ (convertido para luz) |
| Luz cozinha | `light.kitchen_cozinha_switch_1` |✅ (convertido para luz) |
| Luz lavanderia | `light.quintal_luz_lavanderia` | ✅ (já era luz) |
| Luz quintal | `light.quintal_channel_2_switch` | ✅ canal 2 do interruptor de 3 botões (convertido para luz) |
| Ventilador sala | `switch.living_room_ventilador_sala_socket` | ✅ (tomada) |
| Ventilador quarto | `switch.bedroom_ventilador_quarto_socket` | ✅ (tomada) |
| Irrigação | `switch.irrigador_switch_1` | ✅ |
| Interruptor livre | `switch.interruptor_sala_channel_3_switch` | ✅ canal 3 (sem carga; livre para automações) |
| TV (Alexa da TV) | `media_player.living_room_luis_s_lg_webos_2023_tv` | ⚠️ vem da Alexa Devices — ver nota |
| Echo Dot sala | `notify.living_room_echo_dot_sala_announce` | ✅ |
| Echo Dot cozinha | `notify.kitchen_echo_dot_cozinha_announce` | ✅ |
| Todos os Echo ("Todo lugar") | `notify.todo_lugar_announce` | ✅ |
| Previsão do tempo | `weather.home` | ✅ |

Notas:

- **Não existe `fan.`**: os ventiladores são tomadas (`switch.`).
- **Todas as luzes são `light.`**: em 2026-11-28 os 5 switches que ligam
  lâmpadas foram convertidos (*entidade → ⚙️ Settings → Show as → Light →
  Update*). O HA cria uma entidade `light.` nova e oculta o `switch.`
  original (que antes estava como *Outlet*). Para desfazer: voltar o
  **Show as** para *Switch/Outlet* na entidade oculta.
- Onde uma lista mistura luzes e tomadas (script Boa noite), usa-se
  `homeassistant.turn_off`, que serve para os dois.
- **TV:** a entidade vem da **Alexa embutida na TV**, não do controle da TV.
  Provavelmente **não informa se a TV está ligada nem consegue desligá-la**.
  As partes com TV (S1 e A7) estão marcadas como "testar". Para controle de
  verdade, adicionar a integração **LG webOS TV** (TV ligada → *Add
  integration → LG webOS TV* → aceitar na tela da TV) e trocar o ID.
- Entidades extras que existem mas não são usadas aqui:
  `switch.living_room_corredor_child_lock` (trava infantil da tomada),
  `switch.living_room_luis_s_lg_webos_2023_tv_do_not_disturb`.

---

## Iluminação

### A1. Quintal acende no pôr do sol e apaga às 23h

```yaml
alias: "Quintal - Liga no pôr do sol, desliga às 23h"
description: "Acende a luz do quintal no pôr do sol e apaga às 23h."
triggers:
  - trigger: sun
    event: sunset
    id: ligar
  - trigger: time
    at: "23:00:00"
    id: desligar
actions:
  - choose:
      - conditions:
          - condition: trigger
            id: ligar
        sequence:
          - action: light.turn_on
            target:
              entity_id: light.quintal_channel_2_switch
    default:
      - action: light.turn_off
        target:
          entity_id: light.quintal_channel_2_switch
mode: single
```

### A2. Luz esquecida acesa na lavanderia/corredor apaga sozinha (15 min)

```yaml
alias: "Casa - Apaga lavanderia/corredor esquecidas"
description: "Se a luz da lavanderia ou do corredor ficar 15 min acesa, apaga."
triggers:
  - trigger: state
    entity_id:
      - light.quintal_luz_lavanderia
      - light.living_room_corredor_socket
    to: "on"
    for: "00:15:00"
actions:
  - action: light.turn_off
    target:
      entity_id: "{{ trigger.entity_id }}"
mode: parallel
```

### A3. Luz do quintal acesa de dia: apaga

```yaml
alias: "Quintal - Apaga se ficar acesa de dia"
description: "Às 8h, se a luz do quintal ainda estiver acesa, apaga."
triggers:
  - trigger: time
    at: "08:00:00"
conditions:
  - condition: state
    entity_id: light.quintal_channel_2_switch
    state: "on"
actions:
  - action: light.turn_off
    target:
      entity_id: light.quintal_channel_2_switch
mode: single
```

---

## Rotinas

### S1. Script "Boa noite" (versão da casa, 2026-12-08)

Igual à rotina da Alexa: **fala a frase → desliga a TV → espera 5 min →
apaga tudo menos o quarto** (luzes da sala, corredor, cozinha, quintal e
lavanderia + ventilador da sala). Não mexe na luz do quarto, no Francisco nem
na irrigação. `mode: restart`: dizer "boa noite" de novo recomeça a contagem.

- A frase sai no grupo **Casa** (`notify.casa_announce`), a não ser que o
  pedido tenha vindo por voz (A16), quando o próprio assistente responde.
- Desligar a TV usa a entidade da **Alexa da TV** — testar; se não desligar,
  o resto do script continua.
- Entity ID esperado: `script.boa_noite` (confira ao salvar).

```yaml
alias: "Boa noite"
description: "Fala a frase, desliga a TV e, 5 min depois, apaga tudo menos o quarto."
icon: mdi:weather-night
mode: restart
fields:
  anunciar:
    name: Anunciar nas Echo
    description: "Fala a frase no grupo Casa (desligado quando o pedido veio por voz, porque o próprio assistente responde)."
    default: true
    selector:
      boolean: {}
sequence:
  - if:
      - condition: template
        value_template: "{{ anunciar | default(true) }}"
    then:
      - action: notify.send_message
        target:
          entity_id: notify.casa_announce
        data:
          message: "Boa noite! Vou desligar a TV e apagar a casa em 5 minutos."
        continue_on_error: true
  - delay:
      seconds: 5
  - action: media_player.turn_off
    target:
      entity_id: media_player.living_room_luis_s_lg_webos_2023_tv
    continue_on_error: true
  - delay:
      minutes: 5
  - action: homeassistant.turn_off
    target:
      entity_id:
        - light.living_room_channel_1_switch
        - light.living_room_corredor_socket
        - light.kitchen_cozinha_switch_1
        - light.quintal_channel_2_switch
        - light.quintal_luz_lavanderia
        - switch.living_room_ventilador_sala_socket
```

### A16. "Boa noite" por voz no assistente do HA

Frases: "boa noite", "inicia a rotina de boa noite" (e variações). O
assistente responde a frase e roda o S1 sem anunciar nas Echo. Frases de uma
automação de conversa têm prioridade sobre os comandos padrão do HA.

```yaml
alias: "Voz - Boa noite"
description: "Ao dizer 'boa noite' para o assistente: responde a frase e roda o script Boa noite."
triggers:
  - trigger: conversation
    command:
      - "boa noite"
      - "[inicia | iniciar | começa | começar] [a] rotina [de] boa noite"
actions:
  - action: script.turn_on
    target:
      entity_id: script.boa_noite
    data:
      variables:
        anunciar: false
  - set_conversation_response: "Boa noite! Vou desligar a TV e apagar a casa em 5 minutos."
mode: single
```

### A4. Interruptor livre vira o "botão boa noite"

O canal 3 do interruptor (sem nada ligado) vira um botão. É uma sugestão —
o canal pode ser usado em qualquer outra automação, trocando a ação. Aqui, **qualquer
toque** nele roda o script "Boa noite". (Crie o script S1 antes.)

```yaml
alias: "Sala - Interruptor livre roda Boa noite"
description: "Qualquer mudança no interruptor livre dispara o script Boa noite."
triggers:
  - trigger: state
    entity_id: switch.interruptor_sala_channel_3_switch
    not_from:
      - unavailable
      - unknown
    not_to:
      - unavailable
      - unknown
actions:
  - action: script.boa_noite
mode: single
```

### A5. Bom dia (dias de semana)

O horário vem de `input_datetime.bom_dia_horario` (package
`homeassistant/packages/rotina_manha.yaml`), ajustável no painel do quarto
([13-painel-quarto.md](13-painel-quarto.md)). **Na primeira vez ajuste para
06:30** — sem isso fica 00:00. (Vale também para a A12.)

Desliga o modo dormir e o ventilador do quarto, acende a cozinha e a Alexa
da cozinha diz a temperatura.

```yaml
alias: "Casa - Bom dia (seg a sex)"
description: "Rotina da manhã nos dias úteis."
triggers:
  - trigger: time
    at: input_datetime.bom_dia_horario
conditions:
  - condition: time
    weekday: [mon, tue, wed, thu, fri]
  - condition: state
    entity_id: input_boolean.modo_ferias
    state: "off"
actions:
  - action: input_boolean.turn_off
    target:
      entity_id: input_boolean.modo_dormir
  - action: switch.turn_off
    target:
      entity_id: switch.bedroom_ventilador_quarto_socket
  - action: light.turn_on
    target:
      entity_id: light.kitchen_cozinha_switch_1
  - action: notify.send_message
    target:
      entity_id: notify.kitchen_echo_dot_cozinha_announce
    data:
      message: >-
        Bom dia!{% if state_attr('weather.home', 'temperature') is number %}
        Agora está fazendo
        {{ state_attr('weather.home', 'temperature') | round(0) | int }} graus.{% endif %}
    continue_on_error: true
mode: single
```

### A12. Bom dia inteligente (Gemini escreve, Alexa fala)

**Substitui a A5** — use uma ou outra, não as duas. Faz o mesmo que a A5
(desliga modo dormir e ventilador do quarto, acende a cozinha) e, em vez de
uma frase fixa, o **Gemini** escreve um bom-dia com a previsão do dia, luzes
esquecidas acesas e a irrigação; o Echo da cozinha fala.

Pré-requisitos:

- Integração do Gemini configurada (ver
  [05-aparelhos-wifi-nuvem.md](05-aparelhos-wifi-nuvem.md#gemini-ia-do-google)).
- *(Opcional)* Google Agenda pela integração **Remote Calendar** (ver
  [05-aparelhos-wifi-nuvem.md](05-aparelhos-wifi-nuvem.md#google-agenda-só-leitura)).
  O YAML usa `calendar.google`; confira o ID real. Sem a agenda, o bom-dia
  funciona igual, só não fala dos compromissos.

> ⚠️ **Confira antes de colar:** a integração **Google Gemini** cria a
> entidade "Google AI Task" (conferido no código do HA 2026.11.3), então o ID
> deve ser `ai_task.google_ai_task` — mas confirme em *Settings → Devices &
> services → Entities* (busque `ai_task.`) e troque se for diferente.

Se o Gemini falhar (internet, limite da chave), o Echo diz só "Bom dia!" e o
resto da rotina roda normalmente.

```yaml
alias: "Casa - Bom dia inteligente (Gemini)"
description: "Rotina da manhã nos dias úteis; o Gemini escreve o bom-dia e o Echo da cozinha fala."
triggers:
  - trigger: time
    at: input_datetime.bom_dia_horario
conditions:
  - condition: time
    weekday: [mon, tue, wed, thu, fri]
  - condition: state
    entity_id: input_boolean.modo_ferias
    state: "off"
actions:
  - action: input_boolean.turn_off
    target:
      entity_id: input_boolean.modo_dormir
  - action: switch.turn_off
    target:
      entity_id: switch.bedroom_ventilador_quarto_socket
  - action: light.turn_on
    target:
      entity_id: light.kitchen_cozinha_switch_1
  - action: weather.get_forecasts
    target:
      entity_id: weather.home
    data:
      type: daily
    response_variable: previsao
    continue_on_error: true
  - action: calendar.get_events
    target:
      entity_id: calendar.google
    data:
      duration:
        hours: 18
    response_variable: agenda
    continue_on_error: true
  - action: ai_task.generate_data
    data:
      entity_id: ai_task.google_ai_task
      task_name: "Bom dia"
      instructions: >-
        Você é a assistente da casa. Escreva um bom-dia em português do Brasil
        para ser FALADO por uma Alexa: no máximo 4 frases curtas e 350
        caracteres, tom simpático, sem emojis, sem markdown, números inteiros,
        horários falados como "às 14h30". Fale da temperatura agora e da
        previsão de hoje (máxima, mínima e se vai chover). Lembre os
        compromissos de hoje da agenda (até 3, com horário; se não houver,
        não fale da agenda). Se houver luzes acesas, avise quais. Se a irrigação
        automática estiver ligada, diga o horário dela; se a previsão indicar
        chuva, sugira desligá-la hoje. Não invente nada além destes dados.

        Agora: {{ states('weather.home') }},
        {{ state_attr('weather.home', 'temperature') }} graus.
        Previsão de hoje:
        {% if previsao is defined and previsao['weather.home'] is defined
              and previsao['weather.home'].forecast %}
        {{ previsao['weather.home'].forecast[0] | tojson }}
        {% else %}indisponível{% endif %}
        Agenda de hoje:
        {% if agenda is defined and agenda['calendar.google'] is defined %}
        {% for e in agenda['calendar.google'].events %}
        - {{ e.start }}: {{ e.summary }}
        {% else %}nenhum compromisso{% endfor %}
        {% else %}indisponível{% endif %}
        Luzes acesas:
        {{ states.light | selectattr('state', 'eq', 'on')
           | map(attribute='name') | list | join(', ') or 'nenhuma' }}.
        Irrigação automática:
        {{ 'ligada' if is_state('input_boolean.irrigacao_automatica', 'on') else 'desligada' }},
        às {{ states('input_datetime.irrigacao_horario')[:5] }}, por
        {{ states('input_number.irrigacao_minutos') | int(0) }} minutos.
    response_variable: resposta
    continue_on_error: true
  - action: notify.send_message
    target:
      entity_id: notify.kitchen_echo_dot_cozinha_announce
    data:
      message: >-
        {% if resposta is defined and resposta.data %}{{ resposta.data }}{% else %}Bom dia!{% endif %}
    continue_on_error: true
mode: single
```

**Testar sem esperar as 6h30:** depois de salvar, abra a automação → ⋮ →
**Run actions** (executa as ações ignorando horário e condições). Atenção:
isso também desliga o ventilador do quarto e acende a cozinha.

### A6. Ventilador do quarto desliga de madrugada

```yaml
alias: "Quarto - Desliga ventilador às 5h"
description: "Evita o ventilador ligado a noite toda."
triggers:
  - trigger: time
    at: "05:00:00"
conditions:
  - condition: state
    entity_id: switch.bedroom_ventilador_quarto_socket
    state: "on"
actions:
  - action: switch.turn_off
    target:
      entity_id: switch.bedroom_ventilador_quarto_socket
mode: single
```

### A7. "Modo cinema": TV ligada à noite apaga corredor e cozinha

> ⚠️ **Testar antes:** depende de a entidade da TV mudar de `off` para outro
> estado quando a TV liga. Com a entidade da Alexa isso pode não acontecer.
> Ligue a TV e veja o estado em *Settings → Developer tools → States*
> (`media_player.living_room_luis_s_lg_webos_2023_tv`). Se não mudar, use a
> integração **LG webOS TV** e troque o ID.

```yaml
alias: "Sala - Modo cinema"
description: "Ao ligar a TV depois do pôr do sol, apaga corredor e cozinha."
triggers:
  - trigger: state
    entity_id: media_player.living_room_luis_s_lg_webos_2023_tv
    from: "off"
conditions:
  - condition: sun
    after: sunset
actions:
  - action: light.turn_off
    target:
      entity_id:
        - light.living_room_corredor_socket
        - light.kitchen_cozinha_switch_1
mode: single
```

---

## Irrigação

Usa três ajustes criados em `homeassistant/packages/irrigacao.yaml`, que
aparecem como entidades na interface:

- **Irrigação automática** (`input_boolean.irrigacao_automatica`) — liga/desliga a rega programada.
- **Irrigação - horário** (`input_datetime.irrigacao_horario`) — ex.: 06:00.
- **Irrigação - duração** (`input_number.irrigacao_minutos`) — ex.: 15 min.

Na primeira vez, ajuste o horário e a duração (em *Settings → Devices &
services → Entities*, ou colocando-os num painel) e ligue a "Irrigação
automática".

### A8. Rega programada (pula se estiver chovendo)

```yaml
alias: "Quintal - Irrigação programada"
description: "Rega no horário escolhido pela duração escolhida; não rega se estiver chovendo."
triggers:
  - trigger: time
    at: input_datetime.irrigacao_horario
conditions:
  - condition: state
    entity_id: input_boolean.irrigacao_automatica
    state: "on"
  - condition: not
    conditions:
      - condition: state
        entity_id: weather.home
        state:
          - rainy
          - pouring
          - lightning-rainy
actions:
  - action: switch.turn_on
    target:
      entity_id: switch.irrigador_switch_1
  - delay:
      minutes: "{{ states('input_number.irrigacao_minutos') | int(15) }}"
  - action: switch.turn_off
    target:
      entity_id: switch.irrigador_switch_1
mode: single
```

### A9. Segurança: irrigação nunca fica ligada mais de 60 min

Protege contra esquecer a irrigação ligada (manual ou por falha). Avisa em
**todos os Echo**.

```yaml
alias: "Quintal - Irrigação: desliga após 60 min"
description: "Se a irrigação ficar ligada 60 min seguidos, desliga e avisa em todos os Echo."
triggers:
  - trigger: state
    entity_id: switch.irrigador_switch_1
    to: "on"
    for: "01:00:00"
actions:
  - action: switch.turn_off
    target:
      entity_id: switch.irrigador_switch_1
  - action: notify.send_message
    target:
      entity_id: notify.todo_lugar_announce
    data:
      message: "Atenção: a irrigação ficou ligada uma hora e foi desligada."
    continue_on_error: true
mode: single
```

---

## Avisos e segurança

### A10. Aparelho importante ficou offline

```yaml
alias: "Sistema - Aparelho offline"
description: "Avisa na sala se a irrigação ou a luz do quintal ficarem indisponíveis por 30 min."
triggers:
  - trigger: state
    entity_id:
      - switch.irrigador_switch_1
      - light.quintal_channel_2_switch
    to: "unavailable"
    for: "00:30:00"
actions:
  - action: notify.send_message
    target:
      entity_id: notify.living_room_echo_dot_sala_announce
    data:
      message: "{{ state_attr(trigger.entity_id, 'friendly_name') }} está offline."
    continue_on_error: true
mode: parallel
```

### A11. Modo férias: simula presença

(Mesma ideia do [06-automacoes.md](06-automacoes.md), com as luzes desta casa.)

```yaml
alias: "Férias - Simular presença"
description: "Com o modo férias ligado, acende sala e quintal à noite em horários variados."
triggers:
  - trigger: sun
    event: sunset
conditions:
  - condition: state
    entity_id: input_boolean.modo_ferias
    state: "on"
actions:
  - delay:
      minutes: "{{ range(5, 40) | random }}"
  - action: light.turn_on
    target:
      entity_id:
        - light.living_room_channel_1_switch
        - light.quintal_channel_2_switch
  - delay:
      hours: 3
      minutes: "{{ range(0, 50) | random }}"
  - action: light.turn_off
    target:
      entity_id:
        - light.living_room_channel_1_switch
        - light.quintal_channel_2_switch
mode: single
```

---

## Ideias para depois

- **Presença pelo celular** (com o app do HA instalado): apagar tudo quando
  todos saírem; acender o quintal ao chegar à noite.
- **Ar-condicionado LG**: ligar o do quarto 15 min antes de dormir; desligar
  quando ativar o modo dormir + 3 horas.
- **Painel da casa**: um painel com botões para "Boa noite", irrigação manual e
  modos, para usar no celular.
- **Sensores baratos** (porta, movimento, temperatura — Wi-Fi/Smart Life):
  luz do corredor por movimento, aviso de portão aberto.

## Status nesta casa

**Em uso no HA (lido em 2026-12-06):**

| Automação | Entity ID | Observação |
|---|---|---|
| Sistema - Aviso quando o Home Assistant inicia | `automation.sistema_aviso_quando_o_home_assistant_inicia` | do repositório (`homeassistant/automations.yaml`) + aviso no celular |
| Casa - Bom dia inteligente (Gemini) — A12 | `automation.casa_bom_dia_inteligente_gemini` | **ajustada à mão:** horário **fixo 06:45** (não usa `input_datetime.bom_dia_horario`), **não desliga o ventilador do quarto**, fala no grupo **Casa** (`notify.casa_announce`); **desde 2026-12-07 ~20:15: versão que espera movimento na sala (abaixo)** |
| Quarto - Apaga a tela 30 s após apagar a luz — A14 | `automation.quarto_apaga_a_tela_30_s_apos_apagar_a_luz` | doc 13 |
| Quarto - Liga a tela às 11h se estiver claro — A15 | `automation.quarto_liga_a_tela_as_11h_se_estiver_claro` | doc 13; nunca executou (sensor 0 lx) |

**Bom dia esperando movimento na sala** (**em uso desde 2026-12-07**,
substituiu a A12 anterior — mesmas ações dela; a anterior só tinha o
gatilho fixo das 06:45): dias úteis, a partir das 6h45, roda quando a
Echo da sala detecta movimento (agora ou nos últimos 5 min); se ninguém passar,
espera o primeiro movimento **até as 9h**. Roda **no máximo uma vez por dia**
(compara com a última execução). Sem movimento até as 9h, não roda naquele dia.
Exige a detecção de presença da Echo ligada no app Alexa.

```yaml
alias: "Casa - Bom dia inteligente (Gemini)"
description: "Dias úteis, a partir das 6h45: roda quando a Echo da sala detecta movimento (até as 9h), uma vez por dia; o Gemini escreve o bom-dia e as Echo do grupo Casa falam."
triggers:
  - trigger: time
    at: "06:45:00"
  - trigger: state
    entity_id: binary_sensor.living_room_echo_dot_sala_motion
    to: "on"
conditions:
  - condition: time
    after: "06:44:00"
    before: "09:00:00"
    weekday: [mon, tue, wed, thu, fri]
  - condition: state
    entity_id: input_boolean.modo_ferias
    state: "off"
  - condition: template
    value_template: >-
      {% set m = states.binary_sensor.living_room_echo_dot_sala_motion %}
      {{ m is not none and (m.state == 'on'
         or (m.state == 'off' and now() - m.last_changed < timedelta(minutes=5))) }}
  - condition: template
    value_template: >-
      {{ this.attributes.last_triggered is none
         or as_local(this.attributes.last_triggered).date() < now().date() }}
actions:
  - action: input_boolean.turn_off
    target:
      entity_id: input_boolean.modo_dormir
  - action: light.turn_on
    target:
      entity_id: light.kitchen_cozinha_switch_1
  - action: weather.get_forecasts
    target:
      entity_id: weather.home
    data:
      type: daily
    response_variable: previsao
    continue_on_error: true
  - action: calendar.get_events
    target:
      entity_id: calendar.google
    data:
      duration:
        hours: 18
    response_variable: agenda
    continue_on_error: true
  - action: ai_task.generate_data
    data:
      entity_id: ai_task.google_ai_task
      task_name: "Bom dia"
      instructions: >-
        Você é a assistente da casa. Escreva um bom-dia em português do Brasil
        para ser FALADO por uma Alexa: no máximo 4 frases curtas e 350
        caracteres, tom simpático, sem emojis, sem markdown, números inteiros,
        horários falados como "às 14h30". Fale da temperatura agora e da
        previsão de hoje (máxima, mínima e se vai chover). Lembre os
        compromissos de hoje da agenda (até 3, com horário; se não houver,
        não fale da agenda). Se houver luzes acesas, avise quais. Se a irrigação
        automática estiver ligada, diga o horário dela; se a previsão indicar
        chuva, sugira desligá-la hoje. Não invente nada além destes dados.

        Agora: {{ states('weather.home') }},
        {{ state_attr('weather.home', 'temperature') }} graus.
        Previsão de hoje:
        {% if previsao is defined and previsao['weather.home'] is defined
              and previsao['weather.home'].forecast %}
        {{ previsao['weather.home'].forecast[0] | tojson }}
        {% else %}indisponível{% endif %}
        Agenda de hoje:
        {% if agenda is defined and agenda['calendar.google'] is defined %}
        {% for e in agenda['calendar.google'].events %}
        - {{ e.start }}: {{ e.summary }}
        {% else %}nenhum compromisso{% endfor %}
        {% else %}indisponível{% endif %}
        Luzes acesas:
        {{ states.light | selectattr('state', 'eq', 'on')
           | map(attribute='name') | list | join(', ') or 'nenhuma' }}.
        Irrigação automática:
        {{ 'ligada' if is_state('input_boolean.irrigacao_automatica', 'on') else 'desligada' }},
        às {{ states('input_datetime.irrigacao_horario')[:5] }}, por
        {{ states('input_number.irrigacao_minutos') | int(0) }} minutos.
    response_variable: resposta
    continue_on_error: true
  - action: notify.send_message
    target:
      entity_id: notify.casa_announce
    data:
      message: >-
        {% if resposta is defined and resposta.data %}{{ resposta.data }}{% else %}Bom dia!{% endif %}
    continue_on_error: true
mode: single
```

Nenhum script criado no HA (o "Boa noite" usado é a **rotina da Alexa**,
`button.alexa_boa_noite`). Cenas existentes (vindas de integrações):
`scene.1`, `scene.bedroom_ventilador_quarto`, `scene.desligar_entrada`,
`scene.ligar_entrada`.

Modelos deste documento ainda não criados:

- [ ] A1 Quintal pôr do sol / 23h
- [ ] A2 Lavanderia/corredor esquecidas
- [ ] A3 Quintal acesa de dia
- [ ] S1 Script Boa noite (versão 2026-12-08: frase → TV → 5 min → apaga tudo menos o quarto)
- [ ] A16 "Boa noite" por voz
- [ ] A4 Interruptor livre → Boa noite
- [ ] A5 Bom dia (não necessária: A12 em uso)
- [ ] A6 Ventilador quarto às 5h
- [ ] A7 Modo cinema *(testar a entidade da TV)*
- [ ] A8 Irrigação programada
- [ ] A9 Irrigação limite 60 min
- [ ] A10 Aparelho offline
- [ ] A11 Modo férias
- [x] A12 Bom dia inteligente (Gemini) — criada, com ajustes (ver tabela)
