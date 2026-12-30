# Dublagem como mod: empacotar, instalar, desfazer (item 218)

## Formato (conferido nas falas originais do jogo)
- `.fuz` = `FUZE` + versão 1 (u32) + tamanho do lip (u32) + lip + áudio. O lip pode ter tamanho 0.
- Áudio: xWMA (`RIFF XWMA`), WMAv2, 44,1 kHz, mono, 32 kbps, bloco de 1487 bytes.
- `pipeline/fuz.py testar` reempacota falas originais e exige bytes idênticos (300 de 157.421 passaram em 23/12).

## Codificador
`xWMAEncode.exe` do DirectX SDK June 2010, baixado de download.microsoft.com (assinatura da Microsoft válida), em
`ferramentas-locais/` (fora do git). Só a ferramenta foi extraída; o SDK não foi instalado. A saída dele tem o mesmo
formato do áudio original. O `tar` do Windows extrai o arquivo corrompido desse pacote; o `expand.exe` sobre o `.cab`
interno extrai certo. O ffmpeg não serve para codificar (o WMAv2 dele não tem o formato do xWMA).

## Passos
```
python pipeline/fuz.py empacotar            # tudo o que está pronto, para dublagem/fuz/Data
python pipeline/fuz.py conferir --n 0       # reabre todos e confere lip, áudio e duração
python pipeline/instalar.py instalar        # simulação
python pipeline/instalar.py instalar --executar
python pipeline/instalar.py desinstalar --executar
```
`empacotar` pode rodar de novo a cada corte novo; depois, `instalar --executar` acrescenta só o que mudou.
Empacotar por voz ou `--so` leva junto as derivadas das origens escolhidas, e `conferir` falha se algum `.fuz` for
mais velho que a origem. Os wav derivados ficam em `derivadas/<efeito>`; filtro ou volume diferente do registrado em
`FILTRO_DA_PASTA` vai para `derivadas/<efeito>-<chave>`.

## O que sai das pendências
O mapeamento (`extraido/mapa/falas.tsv`) não é editado: a fila e os blocos vêm dele. `pipeline/pendentes.py`, chamado
pelo `empacotar`, grava ao lado `pendentes.tsv` (o que falta, com o estado de cada fala) e `pendentes-vozes.tsv`,
descontando o que tem `.fuz`.

## O que entra no pacote
Fala de pedido aceito pela API e já cortada. Ficam em inglês no jogo as marcadas "revisar" pelo corte (negação sumida
ou 3+ palavras faltando), as menores que 0,3 s e as sem palavra reconhecida. Com 1 ou 2 palavras não reconhecidas a fala
entra: sem ouvir, não dá para separar erro do reconhecimento de palavra cortada.

## Instalação
O instalador do pacote está em `docs/instalacao.md`; abaixo, o `pipeline/instalar.py` do desenvolvimento.

Arquivos soltos em `Data/Sound/Voice/<plugin>/<voz>/<nome>.fuz`; nenhum `.ba2` do jogo muda. O script põe
`bInvalidateOlderFiles=1` e `sResourceDataDirsFinal=` em `[Archive]` do `Fallout4Custom.ini`. Manifesto, arquivos que já
existiam e ini original ficam em `backup/mod-voz/`. BA2 próprio exigiria o Archive2, que vem com o Creation Kit.

## Lip em PT-BR (ainda não gerado)
Hoje cada fala leva o lip da fala original: a boca acompanha o inglês. Um `<nome>.lip` ao lado do `.wav` tem prioridade
e entra no próximo `empacotar`.
- Falta o `FonixData.cdf`, que vem com o Creation Kit (grátis na Steam, não instalado neste PC). O FaceFXWrapper não o
  traz.
- Com ele, o FaceFXWrapper (https://github.com/Nukem9/FaceFXWrapper, versão 0.41) gera o lip por linha de comando, sem
  abrir o Creation Kit:
  `FaceFXWrapper Fallout4 USEnglish FonixData.cdf entrada.wav reamostrado.wav saida.lip "texto da fala"`
- O único idioma é inglês; a qualidade com texto em português só se sabe testando.

## Não testado
Nada foi instalado no jogo real: falta ver o jogo tocar os arquivos soltos, o volume, o sincronismo da boca e se o
Fallout 4 aceita as duas linhas do ini sem problema.
