# Como a dublagem foi feita

## O que há para dublar

| Item | Quantidade |
|---|---|
| Arquivos de fala no jogo (`.fuz`) | 155.282 |
| Tipos de voz com fala | 621 |
| Áudio original | cerca de 155 horas |
| Palavras em português | cerca de 1,4 milhão |

O roteiro é o texto oficial em português do Brasil que vem no jogo, ligado a cada arquivo de áudio pelos plugins
`.esm`, junto com quem fala, a emoção marcada e a nota de direção em inglês.

## Vozes

As vozes são sintéticas, do Gemini TTS (`gemini-3.8-flash-tts` para as de maior peso e
`gemini-3.8-flash-lite-tts` para as demais). Nenhuma voz foi clonada dos atores originais. Cada tipo de voz tem uma
ficha (nome, sexo, idade, tom, timbre, ritmo) e usa um único modelo em todas as suas falas. O modelo oferece 30
vozes prontas para 621 tipos de voz, então várias personagens dividem a mesma voz base, diferenciadas pela ficha.

A gravação foi feita em 895 pedidos, cada um com um bloco de falas de uma voz. Um pedido que não cabia inteiro foi
enviado em duas metades, depois juntadas.

## Corte e conferência

Cada gravação é cortada em um arquivo por fala com reconhecimento de fala local (Whisper). As falas que divergem da
legenda passam por um segundo reconhecimento e por regras de decisão: aceitar, ajustar o corte ou refazer. Outra
passagem compara a duração com a do áudio em inglês e procura trechos desandados (ruído, grunhidos, texto
estranho). O que precisava ser refeito foi regravado uma vez; o que não passou ficou em inglês.

A conferência é automática. As falas não foram ouvidas uma a uma nem testadas dentro do jogo.

## Robôs do Automatron

As falas com voz de robô (`processed`) não foram geradas de novo: partem da fala já dublada na voz humana
correspondente e recebem um efeito em `ffmpeg`, cada uma com o movimento de boca da sua fala original. A variante
padrão é a leve. `config/projeto.json` (`efeito_robo`) ou `pipeline/fuz.py empacotar --efeito` trocam para
`metalico` ou `nenhum`.

Algumas falas do jogo repetem outra, no mesmo ou em outro arquivo; essas são cópias da fala já dublada
(`config/grupo-dlc.json`). O mesmo vale para uma fala sem áudio próprio que tem uma gêmea dublada: mesma voz e
mesmo texto, em inglês e em português.

## O que fica em inglês

- falas marcadas "refazer" que não passaram na segunda gravação, e cortes reprovados;
- falas com negação sumida ou várias palavras faltando, as menores que 0,3 s e as sem palavra reconhecida;
- sons não verbais e arquivos de áudio que o jogo não liga a nenhuma fala;
- o nome do jogador dito pelo Codsworth ("Mr." ou "Miss" e o nome), que fica na voz do ator original.

Quantidade: 2.697 falas cortadas na conferência, das quais cerca de 2.300 são grunhidos e interjeições e cerca de 390
têm palavra ou frase. Os bipes dos robôs companheiros (99) também ficam no áudio original.

Em cerca de 20 falas, quase todas do Codsworth, a legenda oficial em português não corresponde ao áudio em inglês; a
dublagem segue a legenda.

## Sincronia labial

Cada fala usa o arquivo de lip da fala original: a boca acompanha o inglês. Gerar o lip em português exige um
arquivo que acompanha o Creation Kit (`FonixData.cdf`) e ainda não foi feito (ver [fuz.md](fuz.md)).

## Ferramentas

| Script | Função |
|---|---|
| `pipeline/ba2.py`, `esm.py`, `strings.py` | leem os pacotes, plugins e textos do jogo |
| `pipeline/mapear.py` | liga cada áudio à voz, ao texto e à direção |
| `pipeline/personagens.py`, `fichas.py` | dossiê e ficha de cada voz |
| `pipeline/falas.py`, `planejar.py` | roteiro em blocos e agenda de pedidos |
| `pipeline/dublar_fila.py`, `gerar_voz.py` | enviam os pedidos; só chamam a API com `--executar` |
| `pipeline/cortar.py`, `conferir_curtos.py` | cortam a gravação em um arquivo por fala e listam os cortes curtos |
| `pipeline/triar.py`, `sanidade.py`, `conferir_duas.py` | decidem sobre falas divergentes ou anômalas e conferem emendas |
| `pipeline/regravar.py` | regrava as falas reprovadas |
| `pipeline/grupo_dlc.py` | levanta as falas de expansão fora da agenda |
| `pipeline/fuz.py` | monta e confere os `.fuz`, inclusive os de robô e as cópias |
| `pipeline/pendentes.py`, `nomes.py` | o que falta; os nomes do Codsworth |
| `pipeline/empacotar.py` | monta `pacote/Data` e a lista que o instalador confere |
| `pipeline/instalar.py` | instala a partir do repositório (uso no desenvolvimento) |

Para refazer etapas é preciso ter o jogo (pasta em `FALLOUT4_DIR`, ou a instalação padrão da Steam), as
dependências de `requirements.txt`, o `ffmpeg` e o `xWMAEncode.exe` do DirectX SDK em `ferramentas-locais/`. A
chave da API vem de `GEMINI_API_KEY` ou de `~/.config/gemini/`, nunca do repositório.

```
python pipeline/mapear.py
python pipeline/personagens.py
python pipeline/falas.py --todas
python pipeline/planejar.py
python pipeline/dublar_fila.py --seco       # monta os pedidos, sem gastar cota
python pipeline/dublar_fila.py --executar   # chama a API e gasta cota
python pipeline/cortar.py
python pipeline/triar.py --ouvir            # segunda transcrição das falas suspeitas
python pipeline/triar.py                    # decide
python pipeline/fuz.py empacotar
python pipeline/fuz.py conferir
python pipeline/empacotar.py
```
