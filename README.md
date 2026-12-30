# Fallout 4: dublagem em português do Brasil

Dublagem do Fallout 4 (2015) para o português do Brasil. O jogo já tem texto oficial em português; este projeto
grava as falas usando essa legenda como roteiro, com vozes sintéticas, para que o áudio e a legenda digam a mesma
coisa. Só a voz muda: textos, menus e os arquivos `.ba2` do jogo ficam como estão.

[![Código: MIT](https://img.shields.io/badge/c%C3%B3digo-MIT-blue)](LICENSE)
[![Conteúdo: CC BY-NC-SA 4.0](https://img.shields.io/badge/conte%C3%BAdo-CC%20BY--NC--SA%204.0-lightgrey)](LICENSE-CONTEUDO.md)

## A dublagem

| | |
|---|---|
| Falas dubladas | 145.783 arquivos, do jogo base e das expansões |
| Vozes do jogo | 617 de 621 tipos de voz com fala |
| Robôs do Automatron | as falas com voz de robô, feitas a partir da voz já dublada com um efeito |
| Tamanho do pacote montado | cerca de 3,7 GB |

Parte das falas continua em inglês: 2.697 delas não passaram na conferência, a maioria grunhidos e interjeições
de uma palavra. A boca dos personagens segue o áudio em inglês, e o resultado não foi conferido dentro
do jogo, fala por fala nem por amostra.

**O áudio não está neste repositório e não é distribuído.** Aqui ficam o código que gera a dublagem, os instaladores,
as fichas de voz e a documentação. Os arquivos de fala levam o movimento de boca tirado do próprio jogo e somam
gigabytes; quem clonar ou baixar o repositório não os recebe.

## Instalação

Para quem já tem os `.fuz` gerados em `dublagem/fuz/Data` (ver [docs/dublagem.md](docs/dublagem.md)):

1. `python pipeline/empacotar.py` (Python 3.11 ou mais novo) monta `pacote/Data` e a lista de arquivos.
2. Feche o jogo. No Windows, dois cliques em `pacote/INSTALAR.bat`. No Linux, `bash pacote/instalar.sh`.
3. Abra o jogo.

O instalador encontra o jogo (Steam e suas bibliotecas, GOG), guarda uma cópia do que já existir no lugar e pode
ser desfeito com `DESINSTALAR.bat` ou `desinstalar.sh`. O detalhe do que muda na pasta do jogo, a instalação
manual e os problemas comuns estão em [docs/instalacao.md](docs/instalacao.md).

É preciso ter o Fallout 4 original para PC.

## Como foi feito

**Roteiro.** Os textos e áudios são lidos dos arquivos do próprio jogo. O roteiro é a legenda oficial em português,
ligada a cada áudio junto com quem fala, a emoção marcada e a nota de direção em inglês.

**Dublagem.** As vozes são sintéticas, do Gemini TTS, e nenhuma foi clonada dos atores originais. Cada tipo de voz
tem uma ficha, e as suas falas vão juntas para o mesmo modelo. A gravação é cortada em falas por reconhecimento de
fala, conferida contra o texto e contra a duração do original, e empacotada no formato de áudio do jogo. As vozes de
mulher e de criança que saíram graves demais têm o tom ajustado antes do empacotamento. O método é o mesmo das
dublagens do Fallout 1, 2 e 3. Detalhes e limites em [docs/dublagem.md](docs/dublagem.md) e no
[mapa das vozes](biblia/vozes.md).

**Ferramentas.** Os arquivos do jogo (`.ba2`, `.esm`, tabelas de texto, `.fuz`) são lidos e escritos por scripts
próprios em Python, descritos em [docs/pipeline-tecnico.md](docs/pipeline-tecnico.md).

## Estrutura do repositório

```
pacote/       instaladores (instalar e desinstalar); Data/ é gerada aqui e não vai para o git
pipeline/     extração, planejamento, voz, corte, conferência, empacotamento e instalação
config/       agenda de pedidos, fichas de voz e decisões da conferência
biblia/       mapa das vozes
docs/         instalação, metodologia da dublagem e detalhes técnicos
```

Os arquivos do jogo, os textos extraídos dele e o áudio gerado não fazem parte do repositório. Para refazer a
dublagem é preciso extraí-los do próprio jogo, como descrito em [docs/pipeline-tecnico.md](docs/pipeline-tecnico.md).

## Contribuições

Relatos de falas com problema e de instalação podem ser enviados pelas
[issues](https://github.com/MaiconVts/fallout4-traducao-ptbr/issues). O repositório não recebe pull requests.

## Licença

O código (scripts e instaladores) está sob a licença [MIT](LICENSE). A dublagem e a documentação estão sob a
[CC BY-NC-SA 4.0](LICENSE-CONTEUDO.md): podem ser compartilhadas e adaptadas com crédito, sem uso comercial e sob
a mesma licença.

Fallout pertence à Bethesda Softworks (ZeniMax Media). Este é um projeto de fã, sem fins lucrativos e sem ligação
com a empresa.
