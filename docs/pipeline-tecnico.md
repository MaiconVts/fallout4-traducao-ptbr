# Detalhes técnicos

Como refazer a dublagem a partir do próprio jogo e o que cada script faz. O método, os números e os limites estão
em [dublagem.md](dublagem.md).

## O que é preciso

- O Fallout 4 original para PC (pasta em `FALLOUT4_DIR`, ou a instalação padrão da Steam).
- Python 3.11 ou mais novo e, para o corte e a conferência, as dependências de `requirements.txt`.
- `ffmpeg` no PATH.
- `xWMAEncode.exe`, do DirectX SDK June 2010, em `ferramentas-locais/` (ou na variável `XWMAENCODE`).
- Para gerar voz, uma chave da API do Gemini em `GEMINI_API_KEY` ou em `~/.config/gemini/`, nunca no repositório.

O texto do jogo, o áudio e os roteiros gerados ficam em `extraido/` e `dublagem/`, fora do git.

## Do jogo ao pacote

```
python pipeline/mapear.py                   # liga cada áudio à voz, ao texto e à direção
python pipeline/personagens.py              # dossiê de cada voz
python pipeline/falas.py --todas            # roteiro em blocos
python pipeline/planejar.py                 # agenda de pedidos
python pipeline/dublar_fila.py --seco       # monta os pedidos, sem gastar cota
python pipeline/dublar_fila.py --executar   # chama a API e gasta cota
python pipeline/cortar.py                   # um arquivo por fala
python pipeline/triar.py --ouvir            # segunda transcrição das falas suspeitas
python pipeline/triar.py                    # decide
python pipeline/tom.py medir                # tom de cada fala, dublada e original
python pipeline/tom.py planejar             # quanto cada fala de mulher e de criança sobe
python pipeline/tom.py aplicar              # gera os wav ajustados em dublagem/tom/, sem tocar no corte
python pipeline/fuz.py empacotar            # monta os .fuz em dublagem/fuz/Data
python pipeline/fuz.py conferir             # reabre os .fuz e confere lip, áudio e duração
python pipeline/empacotar.py                # monta pacote/Data e a lista do instalador
```

A fila e o corte retomam de onde pararam: rodar de novo não repete pedido já gravado.

## Scripts

| Script | Função |
|---|---|
| `pipeline/ba2.py`, `esm.py`, `strings.py`, `jogo.py` | leem os pacotes, plugins e textos do jogo |
| `pipeline/mapear.py` | liga cada áudio à voz, ao texto e à direção |
| `pipeline/personagens.py`, `fichas.py`, `juntar_fichas.py` | dossiê e ficha de cada voz |
| `pipeline/falas.py`, `planejar.py` | roteiro em blocos e agenda de pedidos |
| `pipeline/dublar_fila.py`, `gerar_voz.py` | enviam os pedidos; só chamam a API com `--executar` |
| `pipeline/cortar.py`, `audio.py`, `conferir_curtos.py` | cortam a gravação em um arquivo por fala e listam os cortes curtos |
| `pipeline/triar.py`, `sanidade.py`, `conferir_duas.py` | decidem sobre falas divergentes ou anômalas e conferem emendas |
| `pipeline/regravar.py` | regrava as falas reprovadas |
| `pipeline/tom.py` | mede o tom das falas e sobe o das vozes de mulher e de criança que saíram graves (`conferir`, `desfazer`) |
| `pipeline/grupo_dlc.py`, `nisha.py` | falas de expansão fora da agenda, inclusive as seis da Nisha |
| `pipeline/fuz.py` | monta e confere os `.fuz`, inclusive os de robô e as cópias |
| `pipeline/pendentes.py`, `nomes.py` | o que falta; os nomes do Codsworth |
| `pipeline/pente.py` | lista, sem jogar, falas sem áudio, mudas ou com duração muito diferente |
| `pipeline/empacotar.py` | monta `pacote/Data` e a lista que o instalador confere |
| `pipeline/instalar.py` | instala a partir do repositório (uso no desenvolvimento) |

## Formato das falas

- `.fuz` = `FUZE` + versão 1 (u32) + tamanho do lip (u32) + lip + áudio. O lip pode ter tamanho 0.
- Áudio: xWMA (`RIFF XWMA`), WMAv2, 44,1 kHz, mono, 32 kbps, bloco de 1487 bytes.
- `pipeline/fuz.py testar` reempacota falas originais e exige bytes idênticos.

### Codificador

O `xWMAEncode.exe` gera o mesmo formato do áudio original; o `ffmpeg` não serve para codificar, porque o WMAv2 dele
não tem o formato do xWMA. Só essa ferramenta precisa ser extraída do DirectX SDK. O `tar` do Windows extrai o
arquivo corrompido do instalador do SDK; o `expand.exe` sobre o `.cab` interno extrai certo.

### Empacotamento

`fuz.py empacotar` pode rodar de novo a cada corte novo. Empacotar por voz ou com `--so` leva junto as derivadas das
origens escolhidas, e `conferir` falha se algum `.fuz` for mais velho que a origem. Os áudios derivados (robô) ficam
em `derivadas/<efeito>`; um filtro ou volume diferente do registrado vai para `derivadas/<efeito>-<chave>`.

O mapeamento (`extraido/mapa/falas.tsv`) não é editado: a fila e os blocos vêm dele. `pendentes.py`, chamado pelo
`empacotar`, grava ao lado `pendentes.tsv` e `pendentes-vozes.tsv`, com o que ainda não tem `.fuz`.

Entra no pacote a fala de pedido aceito pela API e já cortada. Ficam em inglês as que o corte marcou para revisar
(negação sumida ou três ou mais palavras faltando), as menores que 0,3 s e as sem palavra reconhecida. Com uma ou
duas palavras não reconhecidas a fala entra: sem ouvir, não dá para separar erro do reconhecimento de palavra cortada.

## Instalação a partir do repositório

O instalador do pacote está em [instalacao.md](instalacao.md). No desenvolvimento há o `pipeline/instalar.py`, que
sem `--executar` só mostra o que faria:

```
python pipeline/instalar.py instalar
python pipeline/instalar.py instalar --executar
python pipeline/instalar.py desinstalar --executar
```

Ele copia as falas como arquivos soltos em `Data/Sound/Voice/<plugin>/<voz>/`, sem alterar nenhum `.ba2`, e põe
`bInvalidateOlderFiles=1` e `sResourceDataDirsFinal=` em `[Archive]` no `Fallout4Custom.ini`. O manifesto, os arquivos
que já existiam e o ini original ficam em `backup/mod-voz/`.

## Sincronia labial em português (não gerada)

Cada fala leva o lip da fala original: a boca acompanha o inglês. Um `<nome>.lip` ao lado do `.wav` tem prioridade e
entra no próximo `empacotar`.

- Falta o `FonixData.cdf`, que vem com o Creation Kit (gratuito na Steam).
- Com ele, o [FaceFXWrapper](https://github.com/Nukem9/FaceFXWrapper) gera o lip por linha de comando, sem abrir o
  Creation Kit:
  `FaceFXWrapper Fallout4 USEnglish FonixData.cdf entrada.wav reamostrado.wav saida.lip "texto da fala"`
- O único idioma é o inglês; a qualidade com texto em português só se sabe testando.
