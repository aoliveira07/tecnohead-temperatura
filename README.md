[![GitHub Release](https://img.shields.io/github/release/aoliveira07/tecnohead-temperatura.svg?style=flat-square)](https://github.com/aoliveira07/tecnohead-temperatura/releases)
[![License](https://img.shields.io/github/license/aoliveira07/tecnohead-temperatura.svg?style=flat-square)](https://github.com/aoliveira07/tecnohead-temperatura/blob/main/LICENSE)
[![HACS](https://img.shields.io/badge/HACS-custom-orange.svg?style=flat-square)](https://hacs.xyz)

# Tecnohead Temperatura

Integração local para controladores THOLZ SmartHeat/Smart Pool no Home
Assistant. O projeto é um fork independente de
[`felippepuhle/tholz-hass-integration`](https://github.com/felippepuhle/tholz-hass-integration),
mantendo o domínio interno `tholz` para aproveitar o protocolo e preservar a
compatibilidade das entidades já existentes.

## O que ela faz

- lê temperaturas, setpoints, firmware, erros e estado do controlador;
- controla o modo de operação e a temperatura-alvo da água;
- separa a meta do Boiler do setpoint/limite Solar, como no aplicativo THOLZ;
- publica sensores para canais de apoio elétrico e a gás;
- conversa diretamente com o equipamento pela rede local usando TCP/JSON;
- continua funcionando sem internet: o aplicativo em nuvem da THOLZ não é
  necessário para a comunicação do Home Assistant;
- apresenta o controlador principal com o ícone `mdi:air-conditioner`, como
  solicitado para o painel Tecnohead. A entidade continua sendo um
  `water_heater` e não oferece refrigeração.

O controlador usado no ambiente Tecnohead foi detectado na rede local com o
protocolo do projeto original. A porta padrão é `4000` e o comando de leitura é
`{"command":"getDevice"}`; comandos de alteração usam `setDevice`.

## Instalação pelo HACS

1. Abra o HACS no Home Assistant.
2. Em **Integrações**, abra o menu de repositórios personalizados.
3. Adicione `aoliveira07/tecnohead-temperatura` como categoria **Integration**.
4. Instale **Tecnohead Temperatura** e reinicie o Home Assistant.
5. Vá para **Configurações → Dispositivos e serviços → Adicionar integração**
   e selecione **Tecnohead Temperatura**.

## Configuração do controlador

Para o equipamento configurado neste projeto, use:

| Campo | Valor |
| --- | --- |
| Nome | `Tecnohead Temperatura` |
| IP/host | `192.168.0.45` |
| Porta TCP | `4000` |
| Intervalo de leitura | `5` segundos |

O host, a porta e o intervalo também podem ser alterados depois em **Opções**
da integração. O IP deve permanecer reservado no roteador para evitar que o
controlador mude de endereço.

## Entidades esperadas

Em um SmartHeat com o canal principal configurado como aquecimento residencial,
a integração cria, entre outras entidades:

- um controle `water_heater` para o boiler/aquecimento, com temperatura atual,
  meta da água e modos desligado, ligado, automático e econômico;
- um controle numérico **Limite Solar** para o setpoint Solar independente;
- sensores de temperatura dos canais disponíveis;
- sensor de temperatura-alvo do apoio elétrico, quando esse canal existir;
- estado, firmware, identificador e erros do controlador;
- switches auxiliares quando o modelo expuser esses canais.

O nome final das entidades é derivado do nome escolhido no fluxo de
configuração. A entidade principal pode continuar aparecendo como `Boiler` no
nome, mas terá o ícone de ar-condicionado no Home Assistant.

No equipamento usado pelo Tecnohead, a leitura do aplicativo fica assim:

| Informação | Canal THOLZ | Exemplo |
| --- | --- | --- |
| Meta do Boiler/água | Apoio elétrico (`type: 5`) | `45 °C` |
| Condição atual da água | `T2` do Boiler | `35 °C` |
| Limite/setpoint Solar | Solar residencial (`type: 3`) | `62 °C` |

Assim, alterar a temperatura no cartão **Boiler** altera a meta da água; alterar
**Limite Solar** altera somente o setpoint permitido para o Solar. Os dois
comandos são enviados localmente ao controlador e permanecem independentes da
internet.

## Instalação manual

Copie a pasta `custom_components/tholz` para a pasta
`config/custom_components` do Home Assistant, reinicie o Home Assistant e
adicione a integração pela interface. O método recomendado continua sendo o
HACS, pois ele facilita atualizações.

## Desenvolvimento e testes

```sh
python -m pip install -r requirements-test.txt
python -m pytest -p no:cacheprovider -q
python -m ruff check --no-cache .
python -m ruff format --no-cache --check .
```

Os testes não acionam o aquecedor: eles usam respostas simuladas do
controlador. Alterações de modo ou setpoint devem ser feitas somente quando o
sistema hidráulico e a bomba estiverem em condições seguras.
