# 05 — Aparelhos Wi-Fi e pela internet (nuvem)

Esta casa **não usa Zigbee**. Os aparelhos (tomadas, lâmpadas, interruptores,
ar-condicionado, TVs...) se conectam ao **Wi-Fi** e são controlados **pela
internet**, através da nuvem de cada fabricante.

## Como funciona

```
Home Assistant ──internet──► Nuvem do fabricante ──internet──► Aparelho Wi-Fi
(servidor da casa)           (Tuya, eWeLink, LG...)             (na sua casa)
```

1. Você instala o aparelho pelo **app do fabricante** (ex.: Smart Life), como
   faria normalmente.
2. No Home Assistant, adiciona a **integração** daquele fabricante e faz login
   com a mesma conta do app.
3. Os aparelhos da conta aparecem no HA e podem entrar em painéis e automações.

### Prós e contras

| Prós | Contras |
|---|---|
| Aparelhos baratos e fáceis de achar | **Sem internet, o HA não controla os aparelhos** (o app do fabricante também não) |
| Instalação simples (só o app) | Um pouco mais lento (≈0,5–2 s por comando) |
| Não precisa de nenhum adaptador | O fabricante pode mudar/limitar o acesso da nuvem |

Se no futuro quiser algo que funcione mesmo sem internet, veja
"Controle local" no fim desta página.

## Antes de comprar

- Pesquise `"<marca/modelo>" home assistant`.
- A maioria dos aparelhos Wi-Fi genéricos vendidos no Brasil funciona no app
  **Smart Life** (plataforma Tuya). **Se funciona no app Smart Life, funciona no
  Home Assistant** pela integração Tuya.
- Prefira usar **uma só plataforma** (ex.: tudo Smart Life): menos contas,
  menos integrações para manter.
- Aparelhos Wi-Fi quase sempre usam a rede **2,4 GHz**. Se o roteador separa as
  redes 2,4 e 5 GHz, conecte-os na de 2,4.

## Integrações mais comuns

Todas em *Configurações → Dispositivos e serviços → + Adicionar integração*.

### Tuya / Smart Life (mais comum)

1. No celular, instale o app **Smart Life** e cadastre os aparelhos nele.
2. No HA: adicionar integração **Tuya**.
3. Informe o **código de usuário**: no app Smart Life → *Eu* (Me) → ícone de
   engrenagem → *Conta e segurança* → *Código de usuário*.
4. O HA mostra um **QR code**: leia com o app Smart Life (ícone de leitor no
   canto superior da tela inicial) e confirme o login.
5. Os aparelhos aparecem. Coloque cada um na sua **área** (Sala, Quarto...).

Aparelhos novos adicionados no app aparecem sozinhos no HA (ou depois de
*Tuya → ⋮ → Recarregar*).

### LG ThinQ (ar-condicionado, geladeira, lava-roupas LG...)

Integração oficial **LG ThinQ**, que usa um *token de acesso pessoal* (PAT):

1. No navegador, acesse <https://connect-pat.lgthinq.com> e entre com a
   **mesma conta do app LG ThinQ**.
2. Clique em **ADD NEW TOKEN** (Adicionar novo token), dê um nome (ex.:
   `home-assistant`), **marque todas as permissões** e clique em **CREATE TOKEN**.
3. Copie o token gerado (um código longo).
4. No HA: adicionar integração **LG ThinQ** → cole o token → em país escolha
   **Brasil** → Enviar.
5. Os aparelhos da conta aparecem. Coloque cada um na sua área.

Se um dia trocar a senha da conta LG ou apagar o token, gere outro e
reconfigure a integração (*LG ThinQ → ⋮ → Reconfigurar*).

### Xiaomi Home (Mi Home)

A integração **oficial da Xiaomi** (*Xiaomi Home*) é instalada pelo **HACS**
(ver [03-home-assistant.md](03-home-assistant.md#7-hacs-loja-da-comunidade--opcional)).

1. Instale o HACS (uma vez) e reinicie o HA.
2. HACS → buscar **Xiaomi Home** → **Download** → reinicie o HA
   (*Configurações → Sistema → ⏻ → Reiniciar*).
3. **Ajuste necessário no Windows** — o login da Xiaomi sempre volta para o
   endereço `http://homeassistant.local:8123`, que na nossa instalação não existe
   (o servidor se chama `smarthome`). Faça o PC apontar esse nome para a VM:
   - Abra o **Bloco de Notas como administrador** (menu Iniciar → digite
     "Bloco de Notas" → botão direito → *Executar como administrador*).
   - *Arquivo → Abrir* → `C:\Windows\System32\drivers\etc\hosts`
     (mude o filtro de "Documentos de texto" para **Todos os arquivos**).
   - Acrescente no final a linha (com o IP da VM):
     ```
     192.168.0.130 homeassistant.local
     ```
   - Salve.
4. No HA (aberto **no navegador desse PC**): adicionar integração **Xiaomi Home**
   → aceite os avisos → escolha a **região do servidor** igual à do app
   (no app Xiaomi Home: *Perfil → Configurações → Região*; se os aparelhos não
   aparecerem, tente outra região) → faça login na conta Xiaomi → escolha a
   casa e os aparelhos.

Se no celular/outro PC o login pedir `homeassistant.local`, faça a configuração
pelo PC onde o arquivo `hosts` foi ajustado.

### Alexa

Há duas coisas diferentes:

1. **O HA falar com os Echo** (anunciar "a porta ficou aberta", tocar avisos,
   ver/controlar os Echo): integração **Alexa Devices** (*Amazon Alexa Devices*),
   que já vem no HA. Adicionar integração → **Alexa Devices** → país, e-mail e
   senha da Amazon e o **código de verificação** (a conta Amazon precisa ter a
   verificação em duas etapas ativada; o código vem do app autenticador/SMS).
   Se ela não aparecer ou não funcionar, a alternativa é **Alexa Media Player** (HACS).

   Passo a passo (Echo Dot):
   - **Antes, na Amazon:** ative a verificação em duas etapas com **app
     autenticador** (Google Authenticator / Microsoft Authenticator):
     amazon.com.br → *Sua conta → Login e segurança → Verificação em duas etapas
     → Ativar*. O código de 6 dígitos desse app é o que o HA pede.
   - **No HA:** *+ Adicionar integração → Alexa Devices* → país (Brasil),
     e-mail, senha e o código do app autenticador.
   - **Testar:** *Ferramentas de desenvolvedor → Ações* → **Notificações: Enviar
     mensagem** (`notify.send_message`) → entidade `notify.<nome_do_echo>_speak`
     (fala) ou `..._announce` (anúncio com som) → mensagem "Olá, teste" →
     *Executar ação*.
2. **A Alexa controlar os aparelhos**: como os aparelhos são Smart Life, LG e
   Xiaomi, **continue usando as skills desses fabricantes na Alexa** — já
   funciona e não depende do HA. Só é preciso ligar a Alexa ao HA (Home
   Assistant Cloud, pago) se quiser comandar pela voz coisas que só existem no
   HA (cenas, scripts, "modo férias").

### Gemini (IA do Google)

Usado nesta casa para o **Bom dia inteligente** (A12 do
[11-automacoes-da-casa.md](11-automacoes-da-casa.md)): o Gemini escreve o texto
e o Echo fala. **A Alexa não conversa com o Gemini** — o caminho é só
HA → Gemini → texto → Echo. Para conversar por voz com o Gemini, use o
**Assist** no app do HA.

1. **Chave de API (grátis):** em <https://aistudio.google.com/app/apikey>,
   entre com a conta Google → **Create API key** → copie. Guarde como senha;
   não cole em chats.
2. **No HA:** *Settings → Devices & services → + Add integration* → busque
   **Google Gemini** → cole a chave → **Submit**.
3. **Conferir as entidades criadas:** *Settings → Devices & services →
   Entities* → busque `ai_task.` e `conversation.` e anote os Entity IDs.
   A integração cria "Google AI Task", "Google AI Conversation", "Google AI
   TTS" e "Google AI STT" (nomes padrão no HA 2026.11.3).
4. *(Opcional)* **AI suggestions:** *Settings → System → AI* → escolha a
   entidade `ai_task` do Gemini nos campos e **Save**.
5. *(Opcional)* **Conversar com a casa:** *Settings → Voice assistants* →
   no assistente, em **Conversation agent**, escolha o Gemini. Em **Expose**,
   libere só o que ele pode controlar (**deixe a irrigação de fora**).

Cuidados: o plano gratuito tem limite de uso e o Google pode usar os dados
enviados para melhorar os modelos; a IA pode errar.

**Configurado nesta casa (2026-12-06), assistente "Casa"** (*Settings → Voice
assistants*, preferido): idioma `pt`; conversa `conversation.google_ai_conversation`;
voz→texto `stt.google_ai_stt` (pt-BR); texto→voz `tts.google_ai_tts` (pt-BR, voz
zephyr); **Prefer handling commands locally** ligado. Expostos: as 6 luzes, os 2
ventiladores, `input_boolean.modo_dormir`, `weather.home` (irrigação e canal 3
**não**). Apelidos: "Francisco"/"ventilador do quarto", "luz da sala" etc.

- **2026-12-07 (velocidade):** TTS trocado para **Google Translate**
  (`tts.google_translate_en_com`, pt-br); conversa do Gemini com *Recommended
  model settings* desligado e **Thinking level: Minimal** (modelo
  gemini-3.1-flash-lite). Medição antes: voz→texto 3,6–5,2 s (inclui o tempo
  falando + detecção do fim da fala), Gemini 2–5 s; "Acende luz quarto" **não**
  foi resolvido localmente (nomes como "Luz quarto Switch 1" e áreas em inglês
  — Living Room, Bedroom, Kitchen — atrapalham o reconhecimento local em
  português).
- O HA em Docker **não tem** voz→texto próprio: sem o Gemini (ou Nabu Casa), o
  Assist não entende voz.
- **Microfone só funciona no app do HA** (ou com HTTPS). Pelo navegador em
  `http://192.168.0.126:8123` o Chrome bloqueia o microfone.
- Há entidades duplicadas do Gemini com sufixo `_2` (segunda entrada da
  integração, sem uso) — avaliar remover.
- "Add-ons" (ex.: openWakeWord) só existem no Home Assistant OS; em Docker,
  palavra de ativação exige um container Wyoming separado ou um satélite de voz.

### Google Agenda (só leitura)

Usado no Bom dia inteligente (A12) para lembrar os compromissos do dia.
Caminho simples, sem Google Cloud: integração **Remote Calendar** com o
endereço secreto iCal da agenda (conferido no HA 2026.11.3).

1. **No Google Agenda (computador):** <https://calendar.google.com> → ⚙️ →
   **Configurações** → na esquerda, em *Configurações das minhas agendas*,
   clique na sua agenda → role até **Integrar agenda** → copie o
   **Endereço secreto no formato iCal** (termina em `basic.ics`).
   ⚠️ Quem tiver esse link vê seus eventos: trate como senha, não cole em
   chats. Se vazar, use **Redefinir** na mesma tela.
2. **No HA:** *Settings → Devices & services → + Add integration* →
   **Remote Calendar** → **Calendar name**: `Google` → **Calendar URL**: cole
   o link → **Submit**.
3. Confira o Entity ID em *Entities* (busque `calendar.`) — esperado
   `calendar.google`.

Alternativa: integração oficial **Google Calendar** (precisa criar projeto
e credenciais OAuth "Web application" no Google Cloud). Só vale a pena para
**criar** eventos pelo HA.

### Ordem recomendada para começar

1. **Smart Life** (a mais simples, só QR code).
2. **LG ThinQ** (token).
3. **HACS** → **Xiaomi Home** (precisa do ajuste no `hosts`).
4. **Alexa Devices**.

Depois de cada uma: coloque os aparelhos nas áreas, confira se ligam/desligam
pelo HA e faça um backup (`./scripts/backup.sh`).

### Sonoff (app eWeLink)

A integração mais usada é a **SonoffLAN**, instalada pelo HACS
([03-home-assistant.md](03-home-assistant.md#7-hacs-loja-da-comunidade--opcional)).
Depois de instalar: adicionar integração **Sonoff** → login da conta eWeLink.
Ela usa a nuvem e, quando possível, controla o aparelho direto pela rede (mais rápido).

### Outros

| Aparelhos | Integração |
|---|---|
| Samsung (TVs, ar-condicionado, SmartThings) | **SmartThings** |
| Ar-condicionado Midea (app SmartHome / MSmartHome) | **Midea AC LAN** (HACS) |
| Philips Hue | **Philips Hue** |
| TVs LG / Samsung | **LG webOS TV** / **Samsung Smart TV** |
| Google Home / Chromecast | **Google Cast** |
| Câmeras | Depende da marca; muitas funcionam com **ONVIF** ou **Generic Camera** (RTSP) |

## Falar com Alexa / Google Assistente

Para dizer "Alexa, ligue a luz da sala" controlando pelo HA:

- **Mais fácil**: Home Assistant Cloud (Nabu Casa, pago) — *Configurações →
  Home Assistant Cloud* → ative Alexa e/ou Google Assistente e escolha quais
  entidades expor. Também dá acesso remoto seguro ([09-manutencao.md](09-manutencao.md#acesso-de-fora-de-casa)).
- **Alternativa**: continuar usando a skill do próprio fabricante (ex.: skill
  Smart Life na Alexa). Funciona em paralelo com o HA.

## Quando a internet cai

- Os aparelhos continuam funcionando **manualmente** (botão/interruptor físico).
- O HA não consegue controlá-los até a internet voltar; automações que dependem
  deles falham nesse período.
- Ao voltar, as integrações reconectam sozinhas (pode levar alguns minutos).
  Se um aparelho ficar "Indisponível", *Configurações → Dispositivos e serviços →
  (integração) → ⋮ → Recarregar*.

Uma automação útil — avisar quando um aparelho ficar indisponível por muito tempo:

```yaml
alias: "Sistema - Aparelho offline"
triggers:
  - trigger: state
    entity_id: switch.tomada_sala
    to: "unavailable"
    for: "00:15:00"
actions:
  - action: notify.mobile_app_meu_celular
    data:
      message: "A tomada da sala está offline há 15 minutos."
mode: single
```

## Controle local — Tuya Local (opcional)

**Quando usar:** se a integração **Tuya** (nuvem) estiver lenta mesmo com a
internet boa, ou se quiser que as luzes funcionem sem internet. O **Tuya Local**
faz o HA falar **direto com o aparelho pela rede da casa** (resposta < 1 s). A
nuvem só é usada uma vez, no cadastro, para buscar a "chave local" de cada aparelho.

> **Nesta casa não foi necessário:** a lentidão (> 60 s) era causada por **IPv6
> quebrado** na rede. Depois de desligar o IPv6 no servidor
> ([10-solucao-de-problemas.md](10-solucao-de-problemas.md#downloadsintegrações-de-nuvem-travam-ou-dão-timed-out-ipv6-quebrado)),
> a integração Tuya passou a responder normalmente. Este passo a passo fica
> como alternativa.

### Passo 1 — Instalar o HACS (uma vez)

> ⚠️ **Home Assistant 2026.11 ou mais novo:** o HACS foi substituído pelo
> **Marketplace** nativo (ver [03-home-assistant.md](03-home-assistant.md#7-marketplace-antigo-hacs)).
> O instalador do HACS recusa com `HACS does not work on Home Assistant 2026.11
> and newer`. O comando abaixo só vale para versões anteriores; no 2026.11+
> instale o mesmo repositório pelo Marketplace.

Via `ssh roxo@192.168.0.130`:

```bash
docker exec -it homeassistant bash -c "wget -O - https://get.hacs.xyz | bash -"
cd ~/smarthome && docker compose restart homeassistant
```

No HA (atualize a página após ~1 min): *Configurações → Dispositivos e serviços →
+ Adicionar integração → HACS* → marque as caixas de aviso → aparece um
**código**; abra o link <https://github.com/login/device>, entre com sua conta
do GitHub e digite o código. O HACS aparece no menu da esquerda.

### Passo 2 — Instalar o Tuya Local

1. Menu **HACS** → busque **Tuya Local** (autor *make-all*) → **Download** → Download.
2. Reinicie o HA: *Configurações → Sistema → ⏻ (canto superior direito) → Reiniciar Home Assistant*.

### Passo 3 — Adicionar cada aparelho

*Configurações → Dispositivos e serviços → + Adicionar integração → **Tuya Local***:

1. Escolha a configuração **assistida pela nuvem** (*cloud-assisted* / Smart Life).
2. Informe o **código de usuário** do Smart Life (app → *Eu* → ⚙️ → *Conta e
   segurança* → *Código de usuário*) e leia o **QR code** com o app Smart Life.
3. Escolha o aparelho na lista (ex.: a lâmpada da sala).
4. Na tela de conexão local:
   - **Host/IP**: deixe **Auto** (ele procura o aparelho na rede). Se não achar,
     use o IP do aparelho — veja na lista de dispositivos conectados do roteador.
   - **Versão do protocolo**: **auto**.
5. Escolha o **tipo de aparelho** que ele sugerir (ex.: *Smart bulb*/lâmpada) e dê um nome.
6. Teste ligar/desligar. Repita para cada aparelho.

### Passo 4 — Evitar aparelhos duplicados

Cada aparelho agora existe duas vezes (Tuya nuvem e Tuya Local). Depois que o
Tuya Local funcionar para um aparelho, **desative a versão da nuvem**:
*Configurações → Dispositivos e serviços → Tuya → dispositivos → (aparelho) →
⋮ → Desativar*. Use sempre as entidades do Tuya Local nas automações.

(A integração Tuya pode ficar instalada; ela não atrapalha. Se todos os
aparelhos migrarem, pode removê-la.)

### Cuidados

- **Reserve o IP** de cada aparelho no roteador — se o IP mudar e você tiver
  configurado IP fixo no Tuya Local, o aparelho fica indisponível.
- Se **reparear** um aparelho no app Smart Life (reset), a chave local muda:
  apague-o do Tuya Local e adicione de novo (Passo 3).
- O app Smart Life e a Alexa continuam funcionando normalmente em paralelo.

### Outras opções locais (para compras futuras)

Ao comprar aparelhos novos, prefira os que já são locais: **Shelly**
(interruptores/relés), aparelhos com **ESPHome** ou **Tasmota**. Eles usam o
MQTT (Mosquitto) que já está instalado — ver [04-mqtt.md](04-mqtt.md).

## Boas práticas

- No roteador, **reserve IP** para os aparelhos mais importantes (evita
  reconexões estranhas).
- Dê nomes claros no app do fabricante e no HA: `Tomada Sala TV`, `Luz Quarto`.
- Ative a verificação em duas etapas nas contas dos fabricantes quando existir.
