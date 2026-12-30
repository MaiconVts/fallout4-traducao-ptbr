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

Os textos e áudios são lidos dos arquivos do próprio jogo. Cada tipo de voz tem uma ficha descritiva, e as suas
falas vão juntas para o modelo de voz (Gemini TTS), com a direção de cada uma: situação, emoção e nota do roteiro.
A gravação é cortada em falas por reconhecimento de fala, conferida contra o texto e contra a duração do original,
e empacotada no formato de áudio do jogo. O método é o mesmo das dublagens do Fallout 1, 2 e 3. Detalhes, limites
e a lista de ferramentas em [docs/dublagem.md](docs/dublagem.md).

## Estrutura do repositório

```
pacote/       instaladores (instalar e desinstalar); Data/ é gerada aqui e não vai para o git
pipeline/     extração, planejamento, voz, corte, conferência, empacotamento e instalação
config/       agenda de pedidos, fichas de voz e decisões da conferência
docs/         instalação, dublagem e formato dos arquivos
```

Os arquivos do jogo, os textos extraídos dele e o áudio gerado não fazem parte do repositório.

## Contribuições

Relatos de falas com problema e de instalação podem ser enviados pelas [issues](../../issues).

## Licença

O código (scripts e instaladores) está sob a licença [MIT](LICENSE). A dublagem e a documentação estão sob a
[CC BY-NC-SA 4.0](LICENSE-CONTEUDO.md): podem ser compartilhadas e adaptadas com crédito, sem uso comercial e sob
a mesma licença.

Fallout pertence à Bethesda Softworks (ZeniMax Media). Este é um projeto de fã, sem fins lucrativos e sem ligação
com a empresa.
