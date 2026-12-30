# Instalação

O pacote funciona com o Fallout 4 original para PC (Steam ou GOG). Nenhum `.ba2`, `.esm` ou executável do jogo é
alterado: as falas entram como arquivos soltos, que o jogo lê por cima dos originais, e podem ser retiradas a
qualquer momento.

## O que é instalado

| Onde | O quê |
|---|---|
| `Data/Sound/Voice/<plugin>/<voz>/` | os arquivos de fala `.fuz` |
| `Fallout4Custom.ini`, seção `[Archive]` | `bInvalidateOlderFiles=1` e `sResourceDataDirsFinal=`, para o jogo ler os arquivos soltos |
| `backup-dublagem-ptbr/`, na pasta do jogo | o que já existia antes e a lista do que foi instalado |

O `Fallout4Custom.ini` fica em `Documentos/My Games/Fallout4`. Só essas duas chaves mudam; o resto do arquivo,
inclusive a codificação e as quebras de linha, fica como estava.

## Instalação automática

O áudio não vem no repositório: o pacote é montado na máquina que tem os `.fuz` gerados (ver
[dublagem.md](dublagem.md)).

1. `python pipeline/empacotar.py` monta `pacote/Data` (os `.fuz`, por hardlink, sem ocupar espaço de novo) e
   `pacote/arquivos.tsv` (nome, tamanho e sha256 de cada um). Para instalar em outro computador, copie a pasta
   `pacote/` inteira; ela precisa ficar **fora da pasta do jogo** (dentro dela o instalador recusa).
2. Feche o jogo.
3. Rode o instalador, dentro de `pacote/`:
   - **Windows:** dois cliques em `INSTALAR.bat`.
   - **Linux:** `bash instalar.sh`.

O áudio é copiado para o jogo, então é preciso cerca de 3,7 GB livres no disco do jogo. Para desinstalar, bastam
os instaladores.

### Como o instalador encontra o jogo
Uma pasta é aceita quando tem o `Fallout4.exe`. O instalador procura em:

- a pasta do pacote e a pasta acima dela;
- **Windows:** a Steam (lida do registro) e todas as bibliotecas do `libraryfolders.vdf`; o GOG (registro e pastas
  padrão);
- **Linux:** Steam nativa, Flatpak e Snap, com as bibliotecas do `libraryfolders.vdf`, prefixos do Wine, Lutris e
  garrafas do CrossOver.

Se achar mais de uma instalação, ele lista e pergunta qual usar. Se não achar nenhuma, pede o caminho. Também dá
para indicar as pastas:

```
INSTALAR.bat -Jogo "D:\Jogos\Fallout 4" -Ini "C:\caminho\My Games\Fallout4"
bash instalar.sh --jogo "/caminho/Fallout 4" --ini "/caminho/My Games/Fallout4"
```

No Linux o `Fallout4Custom.ini` fica dentro do prefixo do Proton ou do Wine. O instalador o procura ali; se não
achar, abra o jogo uma vez ou indique a pasta com `--ini`.

### O que o instalador faz
1. Confere o conteúdo do pacote e o espaço livre. Se faltar um arquivo, ou ele for diferente do que está na lista,
   ou não houver espaço, diz o que houve e não altera nada.
2. Recusa continuar com o jogo aberto.
3. Guarda em `backup-dublagem-ptbr/` os arquivos que já existirem nos mesmos caminhos (de outro mod, por exemplo).
4. Anota tudo o que vai fazer antes de copiar, de modo que uma instalação interrompida pode ser retomada ou
   desfeita.
5. Copia as falas e ajusta o `Fallout4Custom.ini`.

Rodar de novo, por exemplo com uma versão nova do pacote, copia só o que mudou e retira o que deixou de existir.

## Desinstalar

- **Windows:** dois cliques em `DESINSTALAR.bat`.
- **Linux:** `bash desinstalar.sh`.

Os arquivos instalados são apagados, o que havia antes volta e as pastas criadas são removidas. Um arquivo que
outro programa tenha alterado depois da instalação é mantido, com aviso, e o backup fica em uma pasta
`backup-dublagem-ptbr-desfeito-1`. Se o `Fallout4Custom.ini` tiver sido editado depois, só as duas chaves voltam. Se a pasta Documentos tiver mudado
de lugar (OneDrive ligado depois, por exemplo), o ini atual também é desfeito.

## Instalação manual

1. Monte o pacote (`python pipeline/empacotar.py`).
2. Copie a pasta `pacote/Data` para dentro da pasta do jogo, a que tem o `Fallout4.exe`. Se já houver arquivos soltos em
   `Data/Sound/Voice`, guarde uma cópia antes.
3. Em `Documentos/My Games/Fallout4/Fallout4Custom.ini` (crie o arquivo se não existir), deixe:

```
[Archive]
bInvalidateOlderFiles=1
sResourceDataDirsFinal=
```

Para desfazer à mão, apague de `Data/Sound/Voice` os arquivos listados em `arquivos.tsv` e retire as duas linhas.

## Problemas comuns

**O Windows avisa que protegeu o computador.** É o aviso para arquivos baixados da internet, como o ZIP do repositório. Clique em *Mais
informações* e *Executar assim mesmo*. O instalador é um script de texto e pode ser lido antes.

**Acesso negado ao copiar.** O jogo está numa pasta protegida. Clique com o botão direito no `INSTALAR.bat` e
escolha *Executar como administrador*.

**"Faltam N arquivos do pacote".** O pacote mudou depois que a lista foi feita, ou foi copiado pela metade. Rode
`python pipeline/empacotar.py` de novo.

**O jogo continua em inglês.** Confira se o `Fallout4Custom.ini` alterado é o que o jogo usa. Parte das falas é
em inglês mesmo (ver [dublagem.md](dublagem.md)).

## Onde foi testado
O ciclo instalar, instalar de novo, atualizar e desinstalar foi testado em pastas de jogo simuladas, no Windows 11
(`instalar.ps1`) e num bash do Windows (`instalar.sh`), com comparação byte a byte. Não foi testado num jogo real,
no Linux nem no macOS, onde a busca automática e a diferença de maiúsculas e minúsculas nos nomes de pasta não
puderam ser reproduzidas. Relatos são bem-vindos nas issues.
