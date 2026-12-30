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
ficha (nome, sexo, idade, tom, timbre, ritmo; ver o [mapa das vozes](../biblia/vozes.md)) e usa um único modelo em todas as suas falas. O modelo oferece 30
vozes prontas para 621 tipos de voz, então várias personagens dividem a mesma voz base, diferenciadas pela ficha.

A gravação foi feita em 895 pedidos, cada um com um bloco de falas de uma voz. Um pedido que não cabia inteiro foi
enviado em duas metades, depois juntadas.

## Corte e conferência

Cada gravação é cortada em um arquivo por fala com reconhecimento de fala local (Whisper). As falas que divergem da
legenda passam por um segundo reconhecimento e por regras de decisão: aceitar, ajustar o corte ou refazer. Outra
passagem compara a duração com a do áudio em inglês e procura trechos desandados (ruído, grunhidos, texto
estranho). O que precisava ser refeito foi regravado uma vez; o que não passou ficou em inglês.

A conferência é automática. As falas não foram ouvidas uma a uma nem testadas dentro do jogo.

## Tom das vozes de mulher e de criança

Parte das vozes sintéticas saiu muito mais grave que a original: várias mulheres e crianças soavam como homem adulto.
Todas as falas foram medidas (frequência fundamental) contra a fala em inglês correspondente, e as das vozes de mulher
e de criança que ficaram graves tiveram o tom subido por processamento, sem gravar de novo. O método é o PSOLA do
Praat, que preserva a duração e, portanto, a sincronia de boca; nas gravações que precisaram subir muito, o timbre
(formantes) também sobe até 10%.

| | Antes | Depois |
|---|---|---|
| Falas de mulher e de criança com tom de homem adulto (abaixo de 145 Hz, original acima de 170) | 3.799 | 1.117 |

Foram ajustadas 7.630 falas de 89 vozes, de 48.274 comparadas. O que resta é sobretudo variação natural de fala para
fala. Em amostras de 60 falas por faixa de ajuste, o reconhecimento de fala acertou antes e depois a mesma proporção
de palavras (diferença de até 0,5 ponto). O resultado não foi conferido de ouvido fala por fala, e as vozes que
subiram muito podem soar menos naturais. As vozes de homem adulto não foram alteradas.

O corte original não é modificado: `python pipeline/tom.py desfazer`, seguido de `pipeline/fuz.py empacotar --refazer`,
volta a ele.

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
arquivo que acompanha o Creation Kit (`FonixData.cdf`) e ainda não foi feito (ver [pipeline-tecnico.md](pipeline-tecnico.md)).

## Como refazer

Os scripts, a sequência de comandos e o formato dos arquivos estão em [pipeline-tecnico.md](pipeline-tecnico.md).
