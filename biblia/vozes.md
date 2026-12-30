# Bíblia: mapa das vozes

Cada tipo de voz do jogo (`voice type`) tem uma ficha, com uma voz do Gemini TTS e um modelo, usados em todas
as suas falas. A ficha completa (tom, timbre, ritmo, personalidade e diferencial) está em
[`config/vozes.json`](../config/vozes.json).

As vozes são as vozes prontas do Gemini TTS; nenhuma foi clonada dos atores originais. Como há muito mais tipos de
voz no jogo do que vozes no modelo, várias dividem a mesma voz base, e quem as separa é a ficha. Tipos de voz
genéricos (`maleboston`, `femalerough`) são divididos por muitos NPCs: a ficha descreve o tipo, não uma pessoa.

Na coluna Modelo, `flash` é `gemini-3.8-flash-tts` e `lite` é `gemini-3.8-flash-lite-tts`.

As vozes `dlc01robotcompanionmaleprocessed` e `dlc01robotcompanionfemaleprocessed` (robôs do Automatron) não têm
ficha: saem da voz humana correspondente, com efeito (ver [dublagem](../docs/dublagem.md)).

## Direção comum a todas

- **Ritmo:** ritmo que acompanha o sentido de cada fala: natural, com respiro antes das viradas; nunca arrastado e nunca acelerado para caber no tempo; sempre voz plena falada.
- **Pronúncia:** nomes próprios em inglês (Diamond City, Goodneighbor, Sanctuary, Vault-Tec, Nuka-Cola, Far Harbor, Nuka-World, Mass Fusion e outros) pronunciados em inglês; siglas como no português.

## Elenco principal

| Personagem | Voz do jogo | Voz (Gemini) | Idade | Timbre | Modelo |
|---|---|---|---|---|---|
| Nora (Única Sobrevivente) | `playervoicefemale01` | Kore | adulta, cerca de 30 anos | médio, limpo, sem rouquidão | flash |
| Nate (Único Sobrevivente) | `playervoicemale01` | Orus | adulto, cerca de 30 anos | médio-grave, limpo | flash |
| Codsworth e os robôs Mister Handy | `robotmrhandy` | Rasalgethi | sem idade, robô mordomo | médio-agudo, nasal e um pouco metálico | flash |
| Nick Valentine | `npcmnickvalentine` | Algenib | maduro, soa como um homem de 50 anos | grave e rouco, de fumante, com leve aspereza | flash |
| Preston Garvey | `npcmprestongarvey` | Iapetus | adulto, cerca de 35 anos | médio, caloroso e limpo | flash |
| Paladino Danse | `npcmpaladindanse` | Alnilam | adulto, cerca de 35 anos | grave e firme | flash |
| John Hancock | `npcmhancock` | Enceladus | adulto, soa como 40 anos | rouco, soprado e arranhado, de necrótico | flash |
| Deacon | `npcmdeacon` | Zubenelgenubi | adulto, cerca de 35 anos | médio, leve e descontraído | flash |
| Piper Wright | `npcfpiper` | Autonoe | jovem adulta, cerca de 27 anos | médio-agudo, vivo e brilhante | flash |
| Cait | `npcfcait` | Pulcherrima | jovem adulta, cerca de 25 anos | médio, um pouco áspero | flash |
| Robert Joseph MacCready | `npcmmaccready` | Puck | jovem, cerca de 20 anos | médio-agudo, um pouco nasal e jovem | flash |
| Curie (corpo sintético) | `npcfcurie` | Erinome | jovem adulta, cerca de 25 anos | médio-agudo, suave e claro | flash |
| Curie (robô Miss Nanny) | `robotcurie` | Erinome | sem idade, robô | médio-agudo, suave, um pouco metálico | flash |
| X6-88 | `npcmx6-88` | Charon | adulto, soa como 35 anos | grave e liso, sem emoção | flash |
| Strong | `npcmstrong` | Fenrir | adulto, supermutante | muito grave e gutural, áspero | flash |
| Travis Miles | `npcmtravismiles` | Sadachbia | jovem adulto, cerca de 25 anos | médio, um pouco agudo | flash |
| Desdemona | `npcfdesdemona` | Gacrux | adulta madura, cerca de 45 anos | médio-grave, sóbrio | flash |
| Pai (Shaun adulto) | `npcmshaun60` | Sadaltager | idoso, cerca de 60 anos | médio, envelhecido, limpo | flash |
| Ancião Arthur Maxson | `npcmeldermaxson` | Schedar | jovem adulto, cerca de 25 anos | médio-grave, firme e cheio | flash |
| DiMA | `dlc03maledima` | Achird | soa como 50 anos | médio-grave, suave, um pouco metálico | flash |
| Velho Longfellow | `dlc03maleoldlongfellow` | Umbriel | idoso, cerca de 65 anos | grave, rouco e envelhecido | flash |
| Velho Longfellow (gravações do jogo base) | `npcmoldlongfellow` | Umbriel | idoso, cerca de 65 anos | grave, rouco e envelhecido | flash |
| Intendente Ingram | `npcfproctoringram` | Zephyr | adulta, cerca de 35 anos | médio, firme | flash |
| Capitão-Lanceiro Kells | `npcmlancercaptainkells` | Algieba | adulto maduro, cerca de 45 anos | médio-grave, seco | flash |
| Ada | `dlc01robotcompanionfemaledefault` | Despina | sem idade, robô | médio, liso e sintético | flash |
| Jack Cabot | `npcmjackcabot` | Iapetus | soa como 40 anos (tem séculos) | médio, refinado | flash |
| Porter Gage | `dlc04npcmgage` | Algenib | adulto, cerca de 40 anos | grave e áspero | flash |

## Vozes base

Quantos tipos de voz partem de cada voz do Gemini.

| Voz (Gemini) | Masculinos | Femininos | Total |
|---|---|---|---|
| Charon | 26 | — | 26 |
| Fenrir | 26 | — | 26 |
| Orus | 26 | — | 26 |
| Puck | 26 | — | 26 |
| Achird | 25 | — | 25 |
| Algenib | 25 | — | 25 |
| Algieba | 25 | — | 25 |
| Alnilam | 25 | — | 25 |
| Rasalgethi | 25 | — | 25 |
| Sadachbia | 25 | — | 25 |
| Sadaltager | 25 | — | 25 |
| Schedar | 25 | — | 25 |
| Zubenelgenubi | 25 | — | 25 |
| Enceladus | 24 | — | 24 |
| Iapetus | 24 | — | 24 |
| Umbriel | 24 | — | 24 |
| Kore | — | 17 | 17 |
| Despina | — | 16 | 16 |
| Leda | — | 16 | 16 |
| Zephyr | — | 16 | 16 |
| Achernar | — | 15 | 15 |
| Aoede | — | 15 | 15 |
| Autonoe | — | 15 | 15 |
| Callirrhoe | — | 15 | 15 |
| Erinome | — | 15 | 15 |
| Gacrux | — | 15 | 15 |
| Laomedeia | — | 15 | 15 |
| Pulcherrima | — | 15 | 15 |
| Sulafat | — | 15 | 15 |
| Vindemiatrix | — | 15 | 15 |

## Todas as fichas (616)

Em ordem do nome do tipo de voz.

| Voz do jogo | Personagem ou tipo | Voz (Gemini) | Sexo e idade | Modelo |
|---|---|---|---|---|
| `announcer_airportvoice` | Locutor do aeroporto | Algieba | masculino, adulto, cerca de 40 anos | lite |
| `announcer_dn035easycitydowns` | Locutor da pista de corrida de Easy City | Fenrir | masculino, adulto, cerca de 40 anos | lite |
| `announcer_elevatorvoice` | Voz do elevador | Charon | masculino, adulto, cerca de 40 anos | lite |
| `announcer_hallucigendemo` | Voz genérica announcer_hallucigendemo (Demo. de Produto HalluciGen) | Zubenelgenubi | masculino, adulto | lite |
| `announcer_hallucigenmainframe` | Mainframe da HalluciGen | Sadachbia | masculino, sem idade (sistema) | lite |
| `announcer_jamaicaplainvoicef` | Sistema de segurança de Jamaica Plain | Charon | masculino, adulta, cerca de 35 anos | lite |
| `announcer_libraryvoice` | Voz automática da biblioteca | Schedar | masculino, adulto, cerca de 40 anos | lite |
| `announcer_massfusionmainframevoicef` | Mainframe da Mass Fusion | Enceladus | masculino, sem idade (sistema) | lite |
| `announcer_prydwenairtrafficcontrol` | Controle de tráfego aéreo do Prydwen | Umbriel | masculino, adulto, cerca de 35 anos | lite |
| `announcer_pulowskivoice` | Voz do Pulowski | Iapetus | masculino, adulto, cerca de 40 anos (sintético) | lite |
| `announcer_sbostoncheckpoint` | Aviso militar de South Boston | Algieba | masculino, adulto, cerca de 45 anos | lite |
| `announcer_subwayvoice` | Voz do metrô | Charon | masculino, adulto, cerca de 40 anos | lite |
| `announcer_waldenpond` | Passeio automatizado de Walden Pond | Sulafat | feminino, adulta, cerca de 35 anos | lite |
| `bosfemale01` | Voz genérica bosfemale01 (Escriba Naceri, Cavaleiro da Irmandade) | Vindemiatrix | feminino, adulta, entre 25 e 40 anos | lite |
| `bosfemale02` | Voz genérica bosfemale02 (Iniciante Dresden, Cavaleiro da Irmandade) | Sulafat | feminino, adulta, entre 22 e 35 anos | lite |
| `bosmale01` | Voz genérica bosmale01 (Oficial do Refeitório da Irmandade, Cavaleiro da Irmandade) | Algieba | masculino, adulto, entre 25 e 40 anos | lite |
| `bosmale02` | Voz genérica bosmale02 (Cavaleiro Wagner, Cavaleiro da Irmandade) | Rasalgethi | masculino, adulto, entre 25 e 45 anos | lite |
| `bossquirefemale01` | Alferes Padrão da Irmandade | Laomedeia | feminino, adolescente, cerca de 14 anos | flash |
| `bossquiremale01` | Alferes Padrão da Irmandade | Sadachbia | masculino, adolescente, cerca de 14 anos | flash |
| `childrenofatomfemale01` | Voz genérica childrenofatomfemale01 (Fanático da Prole do Átomo, Prole do Átomo, Irmã Layla, Irmã Verena) | Zephyr | feminino, adulta, entre 25 e 45 anos | lite |
| `childrenofatommale01` | Voz genérica childrenofatommale01 (Irmão Ogden, Fanático da Prole do Átomo, Prole do Átomo, Irmão Foster, Irmão Ward) | Charon | masculino, adulto, entre 25 e 50 anos | lite |
| `childrenofatommale02` | Voz genérica childrenofatommale02 (Irmão Griffith) | Orus | masculino, adulto, entre 30 e 50 anos | lite |
| `crcat` | Voz genérica crcat (Gato Doméstico, Gato da Matilha, Gato, Dora, Emmett, Toro) | Umbriel | masculino, adulto | lite |
| `crsupermutant` | Voz genérica crsupermutant (Supermutante, Fist) | Alnilam | masculino, adulto, físico imenso (supermutante) | lite |
| `crsupermutant02` | Voz genérica crsupermutant02 | Zubenelgenubi | masculino, adulto, físico imenso (supermutante) | lite |
| `crsupermutant03` | Voz genérica crsupermutant03 | Sadachbia | masculino, adulto, físico imenso (supermutante) | lite |
| `crswan` | Swan | Fenrir | masculino, adulto (supermutante) | lite |
| `dlc01_announcer_facilitymainframevoicef` | Computador da instalação (feminino) | Laomedeia | feminino, sem idade (sistema) | lite |
| `dlc01_npcfaniseciroletti` | Anise Ciroletti | Gacrux | feminino, adulta, cerca de 45 anos | lite |
| `dlc01_npcmjagger` | Jagger | Rasalgethi | masculino, adulto, cerca de 35 anos | lite |
| `dlc01_npcmthomasharkin` | Thomas Harkin | Rasalgethi | masculino, adulto, cerca de 45 anos | lite |
| `dlc01_npcmtonydelano` | Tony Delano | Orus | masculino, adulto, cerca de 40 anos | lite |
| `dlc01mechanisteyebot` | Voz genérica dlc01mechanisteyebot (A Mecanista) | Kore | feminino (voz de transmissão, via robô), adulta, cerca de 35 anos | lite |
| `dlc01npcfmechanist` | Isabel Cruz | Achernar | feminino, adulto | flash |
| `dlc01npcmjackson` | Jackson | Iapetus | masculino, adulto | flash |
| `dlc01robotcompanionfemaledefault` | Ada | Despina | feminino (robô), sem idade, robô | flash |
| `dlc01robotcompanionmaledefault` | Voz genérica dlc01robotcompanionmaledefault (Autômato, Robô com Voz Masculina Falsa) | Alnilam | masculino, sem idade (robô) | lite |
| `dlc01robotrobobrain` | Voz genérica dlc01robotrobobrain (Voz de Jezebel, Jezebel) | Zubenelgenubi | masculino, sem idade (robô), soa como um cientista orgulhoso | lite |
| `dlc03coafemalearchemist` | A Arquímica | Gacrux | feminino, adulta madura, cerca de 55 anos | flash |
| `dlc03coafemalemotheroffog` | Imagem Fantasmagórica | Gacrux | feminino, adulta, indefinida | lite |
| `dlc03coafemalesisteraubert` | Irmã Aubert | Callirrhoe | feminino, adulta, cerca de 45 anos | flash |
| `dlc03coafemalesistermai` | Irmã Mai | Leda | feminino, adulta, cerca de 40 anos | flash |
| `dlc03coafemalezealottheil` | Fanática Theil | Autonoe | feminino, adulta, cerca de 40 anos | flash |
| `dlc03coamalebrotherdevin` | Irmão Devin | Sadaltager | masculino, adulto, cerca de 35 anos | flash |
| `dlc03coamalebrotherkane` | Irmão Kane | Algenib | masculino, adulto, cerca de 40 anos | flash |
| `dlc03coamalegrandzealotrichter` | Grande Fanático Richter | Algenib | masculino, adulto maduro, cerca de 50 anos | flash |
| `dlc03coamalehighconfessortektus` | Sumo-Confessor Tektus | Iapetus | masculino, adulto maduro, cerca de 55 anos | flash |
| `dlc03coamalehighconfessortektussynth` | Voz genérica dlc03coamalehighconfessortektussynth (Sumo-Confessor Tektus) | Algieba | masculino, adulto, cerca de 55 anos | lite |
| `dlc03coamalezealotware` | Fanático Ware | Achird | masculino, adulto, cerca de 35 anos | flash |
| `dlc03computerfemalecyberspace` | Computador do ciberespaço | Despina | feminino, sem idade (sistema) | lite |
| `dlc03computerfemalenucleuscountdown` | Voz do Sistema do Núcleo | Kore | feminino, sem idade (sistema) | flash |
| `dlc03computerkyebunker` | KYE 1.1 | Algieba | masculino, adulto | lite |
| `dlc03farharborff01holotapemale` | Pessoa não identificada | Alnilam | masculino, adulto, cerca de 40 anos | lite |
| `dlc03femaleaster` | Aster | Kore | feminino, adulto | flash |
| `dlc03femalebertha` | Pequena Bertha | Aoede | feminino, criança, cerca de 10 anos | flash |
| `dlc03femalecaptainavery` | Capitã Avery | Despina | feminino, adulta, cerca de 50 anos | flash |
| `dlc03femalecassiedalton` | Cassie Dalton | Aoede | feminino, adulta, cerca de 45 anos | flash |
| `dlc03femalechase` | Chase | Kore | feminino, adulto | flash |
| `dlc03femaledebby` | Debby | Vindemiatrix | feminino, adulto | lite |
| `dlc03femalegildabroscoe` | Gilda Broscoe | Achernar | feminino, adulto | flash |
| `dlc03femalejule` | Jule | Despina | feminino, adulto | flash |
| `dlc03femalejuliannariggs` | Julianna Riggs | Callirrhoe | feminino, adulto | lite |
| `dlc03femalekasuminakano` | Kasumi Nakano | Laomedeia | feminino, jovem adulta, cerca de 20 anos (sintética) | flash |
| `dlc03femalemaineaccent` | Moradora de Far Harbor (feminino) | Vindemiatrix | feminino, adulta, cerca de 40 anos | flash |
| `dlc03femalemariner` | A Marinheira | Vindemiatrix | feminino, adulta, cerca de 40 anos | flash |
| `dlc03femalemiranda` | Miranda | Laomedeia | feminino, adulto | lite |
| `dlc03femalemq04system` | Voz do Sistema | Vindemiatrix | feminino, adulta, sintética | flash |
| `dlc03femalemrsnakano` | Rei Nakano | Autonoe | feminino, adulta madura, cerca de 55 anos | flash |
| `dlc03femalerrcontact` | Boxeador | Kore | feminino, adulto | lite |
| `dlc03femalesandralee` | Sandra Lee | Despina | feminino, adulta, cerca de 45 anos | flash |
| `dlc03femalesistergwyneth` | Irmã Gwyneth | Aoede | feminino, adulto | flash |
| `dlc03holotapefemalefranny` | Franny | Pulcherrima | feminino, adulta, cerca de 40 anos | lite |
| `dlc03holotapemaleadmiralwabash` | Almirante Wabash | Algieba | masculino, adulto, cerca de 55 anos | lite |
| `dlc03holotapemalecaptainwabash` | Capitão Arnold Wabash | Algenib | masculino, adulto, cerca de 55 anos | lite |
| `dlc03holotapemaleconfessormartin` | Confessor Martin | Algenib | masculino, adulto | lite |
| `dlc03maleallenlee` | Allen Lee | Puck | masculino, adulto maduro, cerca de 50 anos | flash |
| `dlc03maleandremichaud` | Andre Michaud | Alnilam | masculino, adulto maduro, cerca de 50 anos | flash |
| `dlc03malebertriggs` | Bert Riggs | Rasalgethi | masculino, adulto | flash |
| `dlc03maleboslarsen` | Capitão-cavaleiro Larsen | Alnilam | masculino, adulto | lite |
| `dlc03malebrooks` | Brooks | Orus | masculino, adulto, cerca de 40 anos | flash |
| `dlc03malecog` | Cog | Algenib | masculino, adulto, cerca de 35 anos | flash |
| `dlc03malecole` | Cole | Orus | masculino, adulto, cerca de 35 anos | flash |
| `dlc03maledejen` | Dejen | Achird | masculino, adulto | flash |
| `dlc03maledima` | DiMA | Achird | masculino (sintético), soa como 50 anos | flash |
| `dlc03maleezraparker` | Ezra Parker | Algenib | masculino, adulto | lite |
| `dlc03malefaraday` | Faraday | Iapetus | masculino, adulto, cerca de 35 anos | flash |
| `dlc03malekeithmckinney` | Keith McKinney | Fenrir | masculino, adulto | lite |
| `dlc03malekye` | Pescador de Far Harbor | Charon | masculino, adulto maduro, cerca de 45 anos | lite |
| `dlc03malelevi_adv014` | Levi | Sadaltager | masculino, adulto, cerca de 30 anos (sintético) | lite |
| `dlc03malemachetemike` | Mike Machete | Alnilam | masculino, adulto, cerca de 45 anos | lite |
| `dlc03malemaineaccent` | Morador de Far Harbor (masculino) | Rasalgethi | masculino, adulto, cerca de 40 anos | flash |
| `dlc03malemarkwilson_adv019` | Mark | Zubenelgenubi | masculino, adulto, cerca de 30 anos (sintético) | lite |
| `dlc03malemitch` | Mitch | Achird | masculino, adulto, cerca de 45 anos | flash |
| `dlc03malemoseley` | William Moseley | Rasalgethi | masculino, adulto, cerca de 40 anos | flash |
| `dlc03malemrnakano` | Kenji Nakano | Algieba | masculino, adulto maduro, cerca de 55 anos | flash |
| `dlc03malenaveen` | Naveen | Iapetus | masculino, adulto | lite |
| `dlc03maleoldlongfellow` | Velho Longfellow | Umbriel | masculino, idoso, cerca de 65 anos | flash |
| `dlc03malesantiagoavida` | Santiago Avida | Achird | masculino, adulto | flash |
| `dlc03maleteddywright` | Teddy Wright | Sadachbia | masculino, adulto, cerca de 35 anos | flash |
| `dlc03maleuncleken` | Tio Ken | Algieba | masculino, adulto maduro, cerca de 55 anos | flash |
| `dlc03malezachary` | Zachary | Orus | masculino, adulto, cerca de 35 anos | flash |
| `dlc03robotpearl` | Voz genérica dlc03robotpearl (Pearl) | Fenrir | masculino, sem idade (robô) | lite |
| `dlc03supermutanterikson` | Voz genérica dlc03supermutanterikson (Erickson) | Fenrir | masculino, adulto (supermutante) | lite |
| `dlc03trapperfemale01` | Voz genérica dlc03trapperfemale01 | Achernar | feminino, adulto | lite |
| `dlc03trappermale01` | Voz genérica dlc03trappermale01 (Bray Husky, Malcolm) | Iapetus | masculino, adulto (sintético) | lite |
| `dlc03trappermale02` | Voz genérica dlc03trappermale02 (Luke) | Achird | masculino, adulto | lite |
| `dlc03v118_robotgeneric` | Concierge da Vault 118 | Enceladus | masculino, sem idade (robô) | lite |
| `dlc04_announcer_bottlingplant_npcf` | Anúncio | Erinome | feminino, adulto | lite |
| `dlc04_announcer_elevatorvoice` | Voz do elevador do Nuka-World | Pulcherrima | feminino, adulta, cerca de 35 anos | lite |
| `dlc04_announcer_grandchester` | Voz genérica dlc04_announcer_grandchester | Charon | masculino, adulto | flash |
| `dlc04_announcer_mq00_npcmradio` | Voz genérica dlc04_announcer_mq00_npcmradio (Locutor) | Zubenelgenubi | masculino, adulto, cerca de 40 anos | lite |
| `dlc04_announcer_mq00_npcmradiobottle` | Voz genérica dlc04_announcer_mq00_npcmradiobottle (Garrafa) | Umbriel | masculino, adulto, sem idade definida (mascote) | lite |
| `dlc04_announcer_nukagalaxy_npcf` | Locutora da Nuka-Galaxy | Laomedeia | feminino, adulta, cerca de 30 anos | lite |
| `dlc04_announcer_nukagalaxy_npcfnukagirl` | Nuka-Girl | Laomedeia | feminino, jovem adulta, cerca de 28 anos | lite |
| `dlc04_announcer_nukagalaxy_npcfnukagirlwithstatic_do_not_record` | Nuka-Girl com estática | Callirrhoe | feminino, jovem adulta, cerca de 28 anos | lite |
| `dlc04_announcer_nukagalaxy_npcm` | Locutor da Nuka-Galaxy (masculino) | Enceladus | masculino, adulto, cerca de 40 anos | lite |
| `dlc04_announcer_nukagalaxy_npcmwithstatic_do_not_record` | Locutor da Nuka-Galaxy com estática | Sadaltager | masculino, adulto, cerca de 40 anos | lite |
| `dlc04_announcer_nukapark` | Locutor | Aoede | feminino, adulta, cerca de 30 anos | flash |
| `dlc04_announcer_raiderradio_npcm` | Voz genérica dlc04_announcer_raiderradio_npcm (Olho-Vermelho) | Alnilam | masculino, adulto, cerca de 40 anos | lite |
| `dlc04_announcer_robcobattlezone_npcm` | Locutor da arena RobCo | Charon | masculino, adulto, cerca de 40 anos | lite |
| `dlc04_announcer_vaulttec_npcm` | Narrador da exposição Vault-Tec | Enceladus | masculino, adulto, cerca de 40 anos | lite |
| `dlc04gangdisciplefemale01` | Voz genérica dlc04gangdisciplefemale01 (Discípulo) | Aoede | feminino, adulta, entre 22 e 35 anos | lite |
| `dlc04gangdisciplefemale02` | Voz genérica dlc04gangdisciplefemale02 (Cobaia) | Pulcherrima | feminino, adulta, entre 22 e 35 anos | lite |
| `dlc04gangdisciplemale01` | Voz genérica dlc04gangdisciplemale01 (Invasor, Discípulo) | Schedar | masculino, adulto, entre 22 e 35 anos | lite |
| `dlc04gangoperatorfemale01` | Voz genérica dlc04gangoperatorfemale01 (Invasora) | Sulafat | feminino, adulta, entre 25 e 40 anos | lite |
| `dlc04gangoperatormale01` | Voz genérica dlc04gangoperatormale01 (Invasor) | Algenib | masculino, adulto, entre 25 e 40 anos | lite |
| `dlc04gangoperatormale02` | Voz genérica dlc04gangoperatormale02 (Operador, Operadores) | Charon | masculino, adulto, entre 30 e 45 anos | lite |
| `dlc04gangpackfemale01` | Voz genérica dlc04gangpackfemale01 (Invasor) | Kore | feminino, adulta, entre 22 e 40 anos | lite |
| `dlc04gangpackmale01` | Voz genérica dlc04gangpackmale01 (Invasor) | Charon | masculino, adulto, entre 25 e 40 anos | lite |
| `dlc04gangpackmale02` | Voz genérica dlc04gangpackmale02 (Invasor) | Enceladus | masculino, adulto, entre 25 e 40 anos | lite |
| `dlc04npc_crowd` | Público da arena | Charon | masculino, adultos variados | flash |
| `dlc04npcfdarahubbell` | Dara Hubbell | Erinome | feminino, adulta, cerca de 35 anos | flash |
| `dlc04npcfdixie` | Dixie | Despina | feminino, jovem adulta, cerca de 30 anos | flash |
| `dlc04npcfemersongatesholotape` | Emerson Gates | Vindemiatrix | feminino, adulta, cerca de 40 anos | lite |
| `dlc04npcfevelynblack_holotape` | Evelyn Black | Zephyr | feminino, adulta madura, cerca de 55 anos | lite |
| `dlc04npcfkateholotape` | Kate | Autonoe | feminino, jovem adulta, cerca de 25 anos | lite |
| `dlc04npcfkatelynalden` | Katelyn Alden | Leda | feminino, adulto | lite |
| `dlc04npcfkaylor` | Comandante Kaylor | Leda | feminino, adulta, cerca de 40 anos | flash |
| `dlc04npcfkristygreenholotape` | Kristy Green | Sulafat | feminino, jovem adulta, cerca de 25 anos | lite |
| `dlc04npcflaurenplummer` | Lauren Plummer | Pulcherrima | feminino, adulto | lite |
| `dlc04npcfleavittholotape` | Kate Leavitt | Achernar | feminino, adulto | lite |
| `dlc04npcflizziewyath` | Lizzie Wyath | Kore | feminino, adulto | flash |
| `dlc04npcfmackenziebridgeman` | Mackenzie Bridgeman | Laomedeia | feminino, adulta, cerca de 35 anos | flash |
| `dlc04npcfmagsblack` | Mags Black | Gacrux | feminino, adulta, cerca de 45 anos | flash |
| `dlc04npcfmagsblackyoungholotape` | Mags Black (jovem) | Autonoe | feminino, jovem adulta, cerca de 25 anos | lite |
| `dlc04npcfmajaadamsholotape` | Maja Adams | Gacrux | feminino, adulta, cerca de 45 anos | lite |
| `dlc04npcfnisha` | Nisha | Callirrhoe | feminino, jovem adulta, cerca de 30 anos | flash |
| `dlc04npcfrachelholotape` | Rachel | Leda | feminino, indefinida (necrótica) | lite |
| `dlc04npcfrobinholotape` | Robin | Gacrux | feminino, adulta, cerca de 35 anos | lite |
| `dlc04npcfsergeantlanierholotape` | Sargento Lanier | Aoede | feminino, adulta, cerca de 35 anos | lite |
| `dlc04npcfsergeantmarcksholotape` | Sargento Marcks | Achernar | feminino, adulta, cerca de 35 anos | lite |
| `dlc04npcfshelbiechase` | Shelbie Chase | Autonoe | feminino, adulto | lite |
| `dlc04npcfsierrapetrovita` | Sierra Petrovita | Callirrhoe | feminino, jovem adulta, cerca de 30 anos | flash |
| `dlc04npcftraveler01` | Viajante dos Ermos | Leda | feminino, adulto | lite |
| `dlc04npcftraveler02` | Viajante dos Ermos | Callirrhoe | feminino, adulto | lite |
| `dlc04npcmaaroncorbett` | Aaron Corbett | Umbriel | masculino, adulto | lite |
| `dlc04npcmbennellholotape` | Bennell | Fenrir | masculino, adulto, cerca de 40 anos | lite |
| `dlc04npcmbraxtonholotape` | General Braxton | Sadachbia | masculino, adulto maduro, cerca de 55 anos | lite |
| `dlc04npcmcalebholotape` | Caleb | Achird | masculino, adulto, cerca de 35 anos | lite |
| `dlc04npcmchipmorse` | Chip Morse | Sadaltager | masculino, adulto | flash |
| `dlc04npcmchipmunkholotape` | Tâmia | Charon | masculino, adulto | lite |
| `dlc04npcmcito` | Cito | Alnilam | masculino, adulto, sem idade definida | flash |
| `dlc04npcmclarkholotape` | Clark | Algenib | masculino, adulto, cerca de 40 anos | lite |
| `dlc04npcmcolter` | Suprachefe Colter | Puck | masculino, adulto, cerca de 45 anos | flash |
| `dlc04npcmcorporaldowneyholotape` | Cabo Downey | Rasalgethi | masculino, adulto, cerca de 30 anos | lite |
| `dlc04npcmdelwalshholotape` | Del Walsh | Umbriel | masculino, adulto, cerca de 45 anos | lite |
| `dlc04npcmdrhein_holotape` | Dr. Hein | Fenrir | masculino, adulto maduro, cerca de 50 anos | lite |
| `dlc04npcmdustypolanskiholotape` | Dustin Polanski | Fenrir | masculino, adulto, cerca de 35 anos | lite |
| `dlc04npcmevan` | Evan | Iapetus | masculino, adulto, cerca de 35 anos | lite |
| `dlc04npcmfritsch` | Fritsch | Puck | masculino, adulto, cerca de 40 anos | flash |
| `dlc04npcmgage` | Porter Gage | Algenib | masculino, adulto, cerca de 40 anos | flash |
| `dlc04npcmharvey` | Harvey | Charon | masculino, adulto, cerca de 40 anos | flash |
| `dlc04npcmianholotape` | Ian | Algenib | masculino, adulto, cerca de 30 anos | lite |
| `dlc04npcmjessemcdanielholotape` | Jesse McDaniel | Umbriel | masculino, adulto, cerca de 35 anos | lite |
| `dlc04npcmjohncalebbradberton` | John-Caleb Bradberton | Algieba | masculino, adulto | flash |
| `dlc04npcmkeithdawkins` | Keith Dawkins | Orus | masculino, adulto, cerca de 35 anos | lite |
| `dlc04npcmluisbatemenholotape` | Luis Bateman | Fenrir | masculino, adulto, cerca de 40 anos | lite |
| `dlc04npcmmaddox` | Maddox | Alnilam | masculino, adulto | flash |
| `dlc04npcmmarkfalconeholotape` | Mark Falcone | Alnilam | masculino, adulto, cerca de 40 anos | lite |
| `dlc04npcmmason` | Mason | Umbriel | masculino, adulto, cerca de 40 anos | flash |
| `dlc04npcmmcdermotghoulholotape` | Voz genérica dlc04npcmmcdermotghoulholotape (McDermot) | Sadaltager | masculino, indefinida (necrótico) | lite |
| `dlc04npcmmeachamholotape` | Meacham | Sadachbia | masculino, adulto | lite |
| `dlc04npcmmedfordholotape` | Medford | Sadaltager | masculino, adulto, cerca de 45 anos | lite |
| `dlc04npcmmq04sinner` | Pecador | Umbriel | masculino, adulto, cerca de 35 anos | flash |
| `dlc04npcmoswald` | Oswald o Escandaloso | Enceladus | masculino, indefinida, necrótico, soa como um homem de meia-idade | flash |
| `dlc04npcmrabbitholotape` | Coelho | Zubenelgenubi | masculino, adulto, cerca de 25 anos | lite |
| `dlc04npcmsamholotape` | Sam | Schedar | masculino, adulto, cerca de 35 anos | lite |
| `dlc04npcmsanchezholotape` | Sanchez | Puck | masculino, adulto, cerca de 35 anos | lite |
| `dlc04npcmsavoy` | Savoy | Schedar | masculino, adulto | lite |
| `dlc04npcmshank` | Shank | Achird | masculino, adulto, cerca de 35 anos | flash |
| `dlc04npcmtraveler01` | Viajante dos Ermos | Umbriel | masculino, adulto | lite |
| `dlc04npcmtraveler02` | Viajante dos Ermos | Puck | masculino, adulto | lite |
| `dlc04npcmvictorholotape` | Victor | Achird | masculino, adulto, cerca de 35 anos | lite |
| `dlc04npcmweylanholotape` | Weylan | Iapetus | masculino, jovem adulto, cerca de 25 anos | lite |
| `dlc04npcmwilliamblack` | William Black | Alnilam | masculino, adulto maduro, cerca de 50 anos | flash |
| `dlc04poisc07npcfkalidunmore` | Kali Dunmore | Achernar | feminino, jovem adulta, cerca de 22 anos | lite |
| `dlc04poisc07npcfmoniquedunmore` | Monique Dunmore | Despina | feminino, adulta, cerca de 45 anos | lite |
| `dlc04poisc07npcmbrettdunmore` | Brett Dunmore | Orus | masculino, adulto, cerca de 45 anos | lite |
| `dlc04robotnira` | Voz genérica dlc04robotnira (enc01) | Schedar | masculino, sem idade (robô) | lite |
| `dlc04robotnukatron` | Voz genérica dlc04robotnukatron (enc01) | Schedar | masculino, sem idade (robô) | lite |
| `dlc04robotprotectroncowboy` | Voz genérica dlc04robotprotectroncowboy (Xerife Águia, Xerife Falcão, Dr. Fosfato, A Criança Giddyup, Ike Caolho, Predefinido) | Iapetus | masculino, sem idade (robô), soa como um caubói animado de parque | lite |
| `dlc04traderfemale` | Comerciante | Zephyr | feminino, adulto | lite |
| `dlc04tradermale` | Comerciante de assentamento | Achird | masculino, adulto, cerca de 40 anos | lite |
| `dlc06femaleoverseer` | Supervisora Barstow | Achernar | feminino, indefinida (necrótica) | flash |
| `dlc06maleclem` | Camponês | Rasalgethi | masculino, adulto, cerca de 35 anos | flash |
| `dn010_guard` | Guarda-costas do Prefeito | Algieba | masculino, adulto maduro, cerca de 45 anos | lite |
| `dn010_mayor` | Prefeito de Boston | Enceladus | masculino, idoso, cerca de 68 anos | lite |
| `dn010_mayorwife` | Esposa do Prefeito | Despina | feminino, adulta, cerca de 45 anos | lite |
| `dn028_paannouncerteenagemale` | Locutor adolescente do sistema de som da escola | Rasalgethi | masculino, adolescente, cerca de 16 anos | lite |
| `dn041_npcmholotape01actor` | Buzensky | Orus | masculino, adulto, cerca de 45 anos | lite |
| `dn088_npcfjacquelinespencer` | Jacqueline Spencer | Callirrhoe | feminino, adulta, cerca de 30 anos | lite |
| `dn088_npcfsylviacooper` | Sylvia Cooper | Pulcherrima | feminino, idosa, cerca de 70 anos | lite |
| `dn088_npcmbertstrickland` | Bert Strickland | Sadachbia | masculino, adulto, cerca de 50 anos | lite |
| `dn088_npcmgeraldspencer` | Gerald Spencer | Achird | masculino, adulto maduro, cerca de 55 anos | lite |
| `dn088_npcmpeteowens` | Perry | Umbriel | masculino, adulto, cerca de 45 anos | lite |
| `dn154_npcmmarcwilson` | Marc Wilson | Schedar | masculino, adulto, cerca de 45 anos | lite |
| `dn157norwegianghoulmale01` | Necrótico norueguês (Farrapos) | Orus | masculino, indefinida (necrótico) | lite |
| `dn157norwegianghoulmale02` | Necrótico norueguês (segundo marujo) | Enceladus | masculino, indefinida (necrótico) | lite |
| `femaleboston` | Voz genérica femaleboston (June Warwick, Chelsea, Connie Abernathy, Cuidadora, Deb, Abigail Finch) | Callirrhoe | feminino, adulta, entre 25 e 50 anos | lite |
| `femalechild` | Voz genérica femalechild (Meg) | Sulafat | feminino, criança, cerca de 10 anos | lite |
| `femaleeventoned` | Voz genérica femaleeventoned (Roxy, Kay, Mulher de Far Harbor, Sobrevivente, Kimberly, Simone) | Leda | feminino, adulta, entre 25 e 40 anos | lite |
| `femaleghoul` | Voz genérica femaleghoul (Carol Peabody, Deirdre.) | Laomedeia | feminino, indefinida (necrótico) | lite |
| `femalemainer` | Voz genérica femalemainer | Zephyr | feminino, adulto | flash |
| `femaleold` | Voz genérica femaleold (Diretor Hudson, Carla Lixeira) | Achernar | feminino, idosa, entre 60 e 75 anos | lite |
| `femalerough` | Voz genérica femalerough (Camponês, Trudy, Kessler, Opala) | Aoede | feminino, adulta, entre 30 e 50 anos | lite |
| `guardfemalevault81` | Voz genérica guardfemalevault81 | Erinome | feminino, adulto | lite |
| `guardmalediamondcity01` | Voz genérica guardmalediamondcity01 (Pescador, Segurança de Diamond City) | Puck | masculino, adulto | lite |
| `guardmalediamondcity02` | Voz genérica guardmalediamondcity02 (Pescador) | Fenrir | masculino, adulto | lite |
| `guardmalevault81` | Voz genérica guardmalevault81 (Interfone, Segurança do Refúgio) | Achird | masculino, adulto | lite |
| `gunnersfemale01` | Voz genérica gunnersfemale01 (Capitão Bridget) | Pulcherrima | feminino, adulta, entre 30 e 40 anos | lite |
| `gunnersfemalems05pvthart` | Soldado Hart | Despina | feminino, jovem adulta, cerca de 25 anos | lite |
| `gunnersmale01` | Voz genérica gunnersmale01 (Cruz, Baker, Mercenário) | Alnilam | masculino, adulto (sintético) | lite |
| `gunnersmale02` | Voz genérica gunnersmale02 (Ryder, Capitão Wes) | Schedar | masculino, adulto, entre 30 e 45 anos | lite |
| `gunnersmalems05majorjefferies` | Major Jefferies | Alnilam | masculino, adulto maduro, cerca de 50 anos | lite |
| `gunnersmalems05sgtlee` | Sargento Lee | Umbriel | masculino, adulto, cerca de 40 anos | lite |
| `holofladiesauxbecka` | Becka | Sulafat | feminino, adulto | lite |
| `holofladiesauxgemma` | Gemma | Aoede | feminino, idosa, cerca de 70 anos | lite |
| `holofladiesauxjennie` | Jennie | Zephyr | feminino, criança, cerca de 10 anos | lite |
| `holofladiesauxsue` | Sue | Kore | feminino, jovem adulta, cerca de 25 anos | lite |
| `holofthecontrolpeters` | Peters | Despina | feminino, adulto | lite |
| `holotapecitadminvoice01` | Administrador do Instituto de Tecnologia | Fenrir | masculino, adulto maduro, cerca de 55 anos | lite |
| `holotapecitarcjetexecvoice01` | Executivo da ArcJet | Algenib | masculino, adulto maduro, cerca de 55 anos | lite |
| `holotapecitprofvoice01` | Professor do Instituto de Tecnologia | Umbriel | masculino, adulto maduro, cerca de 55 anos | lite |
| `holotapecitstudentvoice01` | Estudante do Instituto (feminino) | Autonoe | feminino, jovem adulta, cerca de 20 anos | lite |
| `holotapecitstudentvoice02` | Estudante do Instituto (masculino) | Enceladus | masculino, jovem adulto, cerca de 20 anos | lite |
| `holotapecitstudentvoice03` | Estudante do Instituto (masculino 2) | Zubenelgenubi | masculino, jovem adulto, cerca de 20 anos | lite |
| `holotapecommongroundskeeper` | Zelador do Parque Central | Algieba | masculino, adulto maduro, cerca de 55 anos | lite |
| `holotapeinstitutevoicefemale01` | Cientista do Instituto (feminino) | Achernar | feminino, adulta, cerca de 50 anos | lite |
| `holotapeinstitutevoicemale01` | Voz genérica holotapeinstitutevoicemale01 | Alnilam | masculino, adulto | lite |
| `holotapeinstitutevoicemale02` | Cientista do Instituto (masculino) | Algieba | masculino, adulto, cerca de 50 anos | lite |
| `holotapejunkjettechnician` | Técnico da JunkJet | Orus | masculino, adulto, cerca de 40 anos | lite |
| `institutecoursermalevoice` | Voz genérica institutecoursermalevoice (Caçador do Instituto) | Alnilam | masculino, adulto (sintético) | lite |
| `institutescientistfemalevoice` | Voz genérica institutescientistfemalevoice (Cientista do Instituto) | Achernar | feminino, adulta, entre 30 e 45 anos | lite |
| `institutescientistmalevoice` | Voz genérica institutescientistmalevoice (Cientista do Instituto) | Algieba | masculino, adulto, entre 30 e 50 anos | lite |
| `maleboston` | Voz genérica maleboston (Joe Savoldi, Senhor Tims, Blake Abernathy, Harry Sopa-enlatada, Manta Man, Camponês) | Charon | masculino, adulto, entre 30 e 55 anos | lite |
| `malechild` | Voz genérica malechild (Rusty, Wally Warwick) | Schedar | masculino, criança, cerca de 10 anos | lite |
| `maleeventoned` | Voz genérica maleeventoned (Bluejay, Tamborista, Duque, Johnny D., Entrevistador, Paciente 12) | Puck | masculino, adulto, sem idade definida | lite |
| `maleghoul` | Voz genérica maleghoul (Wiseman, Matt Peabody, Esguio) | Orus | masculino, indefinida, necrótico, soa como um homem de meia-idade | lite |
| `maleghoulcombatant01` | Voz genérica maleghoulcombatant01 (Dedo no Gatilho) | Sadachbia | masculino, indefinida, necrótico, soa como um homem de meia-idade | lite |
| `malemainer` | Voz genérica malemainer | Charon | masculino, adulto | flash |
| `maleold` | Voz genérica maleold (Cientista do Instituto, Benjamin, Pescador, O Escriba) | Enceladus | masculino, idoso, entre 60 e 75 anos | lite |
| `malerough` | Voz genérica malerough (Wolfgang, Mercenário, Jerry, Wayne Delancy, Camponês, Daniel Finch) | Fenrir | masculino, adulto, entre 30 e 50 anos | lite |
| `maletriggerman01` | Voz genérica maletriggerman01 (Dedo no Gatilho, Dedo no Gatilho Lendário, Vigilância da Vizinhança, Guarda-Costas, Dino, Ernie Boa-Praça) | Sadaltager | masculino, adulto, entre 30 e 50 anos | lite |
| `mq101emergbroadcastvoice` | Voz genérica mq101emergbroadcastvoice | Achird | masculino, adulto, sem idade definida | flash |
| `mq101instagentfemalevoice` | Figura Misteriosa | Vindemiatrix | feminino, adulta, cerca de 40 anos | flash |
| `mq101instagentmalevoice` | Figura Misteriosa | Fenrir | masculino, adulto, cerca de 40 anos | flash |
| `mq101neighborfemale01voice` | Vizinho | Sulafat | feminino, adulta, cerca de 35 anos | flash |
| `mq101neighborfemale02voice` | Vizinho | Autonoe | feminino, adulta, cerca de 40 anos | flash |
| `mq101neighborfemalebostonvoice` | Voz genérica mq101neighborfemalebostonvoice (Vizinho) | Gacrux | feminino, adulta, cerca de 35 anos | lite |
| `mq101neighbormale01voice` | Vizinho | Orus | masculino, adulto, cerca de 40 anos | flash |
| `mq101neighbormale02voice` | Vizinho | Charon | masculino, adulto, cerca de 45 anos | flash |
| `mq101neighbormalebostonvoice` | Voz genérica mq101neighbormalebostonvoice (Vizinho) | Alnilam | masculino, adulto, cerca de 40 anos | lite |
| `mq101prewarsoldier01` | Voz genérica mq101prewarsoldier01 (Soldado, Piloto, Oficial) | Sadaltager | masculino, adulto, cerca de 35 anos | lite |
| `mq101prewarsoldier02` | Voz genérica mq101prewarsoldier02 (Oficial) | Rasalgethi | masculino, adulto, cerca de 50 anos | lite |
| `mq203memorya_dadvoice` | Papai | Sadachbia | masculino, adulto | flash |
| `mq203memorya_kelloggchildvoice` | Voz genérica mq203memorya_kelloggchildvoice (Eu) | Sadaltager | masculino, criança, cerca de 10 anos | lite |
| `mq203memorya_momvoice` | Mãe | Gacrux | feminino, adulto | flash |
| `mq203memorya_radiovoice` | Voz genérica mq203memorya_radiovoice (Rádio) | Sadaltager | masculino, adulto, cerca de 40 anos | lite |
| `mq203memoryb_sarahvoice` | Sarah | Aoede | feminino, adulto | flash |
| `mq203memoryc_enemyvoice` | Voz | Enceladus | masculino, adulto | flash |
| `museumvoice1` | Voz do museu da liberdade (masculino 1) | Schedar | masculino, adulto, cerca de 40 anos (sintético) | lite |
| `museumvoice2` | Voz do museu da liberdade (masculino 2) | Alnilam | masculino, adulto, cerca de 40 anos (sintético) | lite |
| `museumvoicebritish1` | Voz do museu da liberdade (soldado britânico) | Sadaltager | masculino, adulto, cerca de 40 anos (sintético) | lite |
| `museumvoicef1` | Voz do museu da liberdade (feminino) | Zephyr | feminino, adulta, cerca de 35 anos (sintética) | lite |
| `npcfalanasecord` | Alana Secord | Kore | feminino, adulta, cerca de 40 anos | flash |
| `npcfalexiscombes` | Alexis Combes | Achernar | feminino, adulto | flash |
| `npcfalliefilmore` | Allie Fillmore | Leda | feminino, jovem adulta, cerca de 28 anos | flash |
| `npcfalyssapark` | Prefeita Alyssa Park | Kore | feminino, adulta madura, cerca de 50 anos | lite |
| `npcfameliastockton` | Amelia Stockton | Pulcherrima | feminino, adulta, cerca de 40 anos | lite |
| `npcfanncodman` | Ann Codman | Autonoe | feminino, adulta madura, cerca de 50 anos | lite |
| `npcfannehargraves` | Anne Hargraves | Erinome | feminino, adulto | lite |
| `npcfarcjettech01` | Técnico Rand | Kore | feminino, adulta, cerca de 35 anos | lite |
| `npcfarcjettech02` | Técnico Janowski | Achernar | feminino, adulta, cerca de 35 anos | lite |
| `npcfavery` | Avery | Laomedeia | feminino, jovem adulta, cerca de 25 anos | lite |
| `npcfbeckyfallon` | Becky Fallon | Zephyr | feminino, adulto | lite |
| `npcfbobbinonose` | Bobbi Sem-Nariz | Gacrux | feminino, indefinida (necrótica) | flash |
| `npcfbonnietournquist` | Bonnie | Zephyr | feminino, adulta, cerca de 35 anos | lite |
| `npcfbosknightastlin` | Cavaleiro Astlin | Zephyr | feminino, adulta, cerca de 30 anos | lite |
| `npcfbosknightlucia` | Cavaleiro Lucia | Zephyr | feminino, adulta, cerca de 30 anos | flash |
| `npcfcait` | Cait | Pulcherrima | feminino, jovem adulta, cerca de 25 anos | flash |
| `npcfcathy` | Cathy | Aoede | feminino, adulto | lite |
| `npcfcherylglass` | Cheryl Glass | Kore | feminino, adulta, cerca de 35 anos | lite |
| `npcfclairhutchins` | Clair Hutchins | Achernar | feminino, adulto | flash |
| `npcfcolette` | Colette | Callirrhoe | feminino, adulto | flash |
| `npcfcricket` | Grilo | Zephyr | feminino, adulto | lite |
| `npcfcurie` | Curie (corpo sintético) | Erinome | feminino (sintética), jovem adulta, cerca de 25 anos | flash |
| `npcfdaisy` | Daisy | Leda | feminino, indefinida, necrótica, soa como uma mulher madura | flash |
| `npcfdarcypembroke` | Darcy Pembroke | Callirrhoe | feminino, adulta, cerca de 35 anos | flash |
| `npcfdarla` | Darla | Despina | feminino, adulta, cerca de 25 anos | flash |
| `npcfdesdemona` | Desdemona | Gacrux | feminino, adulta madura, cerca de 45 anos | flash |
| `npcfdlc03_dimamemoryvoicetype` | Voz do arquivo de memória de Dima | Achernar | feminino, adulta, sintética | lite |
| `npcfdlc03_nucleuscountdownvoice` | Contagem do Núcleo | Erinome | feminino, sem idade (sistema) | flash |
| `npcfdlc03_sistergwyneth` | Voz genérica npcfdlc03_sistergwyneth | Gacrux | feminino, adulto | flash |
| `npcfdn068emma` | Emma | Sulafat | feminino, adulta, cerca de 35 anos | lite |
| `npcfdoctoramari` | Doutora Amari | Autonoe | feminino, adulto | flash |
| `npcfdoctorduff` | Doutora Duff | Callirrhoe | feminino, adulta, cerca de 45 anos | flash |
| `npcfdoctorpatricia` | Doutora Patricia | Erinome | feminino, adulto | flash |
| `npcfellieperkins` | Ellie Perkins | Despina | feminino, adulta, cerca de 45 anos | flash |
| `npcfemogenecabot` | Emogene Cabot | Vindemiatrix | feminino, adulta, aparência de 60, mas é a irmã mais nova | flash |
| `npcferincombes` | Erin Combes | Sulafat | feminino, criança, cerca de 10 anos | flash |
| `npcfeustace` | Eustace | Autonoe | feminino, idosa, cerca de 75 anos | lite |
| `npcffahrenheit` | Fahrenheit | Kore | feminino, adulto | lite |
| `npcfg9-81` | G9-81 | Pulcherrima | feminino, adulta, cerca de 35 anos (sintética) | lite |
| `npcfgeneva` | Geneva | Laomedeia | feminino, adulta, cerca de 35 anos | flash |
| `npcfgibson` | Trish | Pulcherrima | feminino, indefinida (necrótico) | flash |
| `npcfglory` | Glory | Autonoe | feminino, adulta, cerca de 35 anos | flash |
| `npcfgwenmcnamara` | Supervisora Gwen McNamara | Zephyr | feminino, adulta, cerca de 50 anos | flash |
| `npcfirma` | Irma | Zephyr | feminino, adulta, cerca de 40 anos | flash |
| `npcfjuliathompsonchild` | Julia Thompson | Aoede | feminino, criança, cerca de 10 anos | lite |
| `npcfk1-98` | K1-98 | Pulcherrima | feminino, adulto | lite |
| `npcfkatherinepinn` | Katy | Gacrux | feminino, adulto | flash |
| `npcfkendra` | Kendra | Vindemiatrix | feminino, adulta, cerca de 35 anos | lite |
| `npcfmadisonli` | Madison Li | Leda | feminino, adulta, cerca de 45 anos | flash |
| `npcfmagnolia` | Magnolia | Autonoe | feminino, adulta, cerca de 35 anos | flash |
| `npcfmamamurphy` | Mama Murphy | Pulcherrima | feminino, idosa, cerca de 75 anos | flash |
| `npcfmandystiles` | Mandy Stiles | Despina | feminino, adulta, cerca de 30 anos | flash |
| `npcfmarcylong` | Marcy Long | Leda | feminino, adulta, cerca de 40 anos | flash |
| `npcfmariasummerset` | Maria Summerset | Vindemiatrix | feminino, adulto | flash |
| `npcfmarleneglass` | Marlene Glass | Zephyr | feminino, criança, cerca de 10 anos | lite |
| `npcfmirandasong` | Miranda | Sulafat | feminino, adulto | lite |
| `npcfmrsable` | Sra. Able | Vindemiatrix | feminino, adulta, cerca de 40 anos | flash |
| `npcfmrscallahan` | Sra. Callahan | Vindemiatrix | feminino, adulta, cerca de 40 anos | flash |
| `npcfmrsdonoghue` | Sra. Donoghue | Leda | feminino, adulta, cerca de 45 anos | flash |
| `npcfmrsparker` | Vizinho | Erinome | feminino, adulta, cerca de 40 anos | flash |
| `npcfmrssumner` | Vizinho | Leda | feminino, adulta, cerca de 40 anos | flash |
| `npcfmrswashington` | Vizinho | Aoede | feminino, adulta, cerca de 40 anos | flash |
| `npcfmrswhitfield` | Sra. Whitfield | Despina | feminino, adulta, cerca de 45 anos | flash |
| `npcfms07ckeypadvoice` | Voz do teclado | Leda | feminino, adulta, sintética | lite |
| `npcfmsrosa` | Vizinho | Callirrhoe | feminino, adulta, cerca de 35 anos | flash |
| `npcfmyrna` | Myrna | Laomedeia | feminino, adulto | flash |
| `npcfnat` | Nat | Erinome | feminino, criança, cerca de 10 anos | flash |
| `npcfness` | Ness | Erinome | feminino, adulto | flash |
| `npcfninarodriguez` | Nina Rodriguez | Laomedeia | feminino, criança, cerca de 10 anos | lite |
| `npcfparsonsguardcaptain` | Maria | Gacrux | feminino, adulto | lite |
| `npcfpennyfitzgerald` | Penny Fitzgerald | Leda | feminino, adulto | flash |
| `npcfphyllisdaily` | Phyllis Daily | Despina | feminino, adulta, cerca de 55 anos | flash |
| `npcfpiper` | Piper Wright | Autonoe | feminino, jovem adulta, cerca de 27 anos | flash |
| `npcfpolly` | Polly | Kore | feminino, adulto | lite |
| `npcfpriscillapenske` | Dra. Penske | Laomedeia | feminino, adulta, cerca de 50 anos | flash |
| `npcfproctoringram` | Intendente Ingram | Zephyr | feminino, adulta, cerca de 35 anos | flash |
| `npcfprofessorscara` | Professora Scara | Gacrux | feminino, adulta, cerca de 55 anos | flash |
| `npcfrachel` | Rachel | Vindemiatrix | feminino, adulto | flash |
| `npcfronnieshaw` | Ronnie Shaw | Zephyr | feminino, adulta, cerca de 40 anos | flash |
| `npcfrosalindorman` | Rosalind Orman | Leda | feminino, adulta, cerca de 40 anos | flash |
| `npcfroslynchambers` | Dra. Roslyn Chambers | Sulafat | feminino, adulto | flash |
| `npcfrowdy` | Rowdy | Pulcherrima | feminino, adulto | flash |
| `npcfrunawaygirl` | Garota Fugitiva | Erinome | feminino, jovem, cerca de 17 anos | lite |
| `npcfsal` | Sal | Kore | feminino, adulta, cerca de 40 anos | lite |
| `npcfscarlett` | Scarlett | Vindemiatrix | feminino, adulto | flash |
| `npcfscribecollins` | Escriba da Irmandade | Sulafat | feminino, adulta, cerca de 35 anos | lite |
| `npcfscribehaylen` | Escriba Haylen | Kore | feminino, jovem adulta, cerca de 28 anos | flash |
| `npcfscribeneriah` | Escriba Sênior Neriah | Sulafat | feminino, adulta, cerca de 40 anos | flash |
| `npcfsheila` | Sheila | Leda | feminino, indefinida (necrótica) | lite |
| `npcfsmilingkate` | Kate Sorridente | Erinome | feminino, jovem adulta, cerca de 25 anos | lite |
| `npcftaliamcgovern` | Talia McGovern | Autonoe | feminino, adulto | lite |
| `npcftinadeluca` | Tina De Luca | Autonoe | feminino, adulta, cerca de 30 anos | flash |
| `npcftraderrylee` | Comerciante Rylee | Aoede | feminino, adulto | lite |
| `npcfvaulttecscientist01` | Voz genérica npcfvaulttecscientist01 (Doutor da Vault-Tec) | Laomedeia | feminino, adulta, cerca de 40 anos | lite |
| `npcfvaulttecscientist02` | Voz genérica npcfvaulttecscientist02 (Doutor da Vault-Tec, Equipe da Vault-Tec) | Sulafat | feminino, adulta, cerca de 40 anos | lite |
| `npcfwilhelminacabot` | Wilhelmina Cabot | Pulcherrima | feminino, adulto | flash |
| `npcma951` | A9-51 | Puck | masculino, adulto, cerca de 30 anos (sintético) | lite |
| `npcmabbot` | Abade | Puck | masculino, adulto maduro, cerca de 55 anos | flash |
| `npcmaj` | AJ | Sadachbia | masculino, adulto | lite |
| `npcmalanbinet` | Alan Binet | Sadaltager | masculino, adulto maduro, cerca de 55 anos | flash |
| `npcmarlenglass` | Arlen Glass | Algenib | masculino, indefinida, necrótico, soa como um homem idoso | flash |
| `npcmarturo` | Arturo Rodriguez | Puck | masculino, adulto | flash |
| `npcmaustinengill` | Austin Engill | Rasalgethi | masculino, criança, cerca de 10 anos | flash |
| `npcmbarnes` | Barnes | Sadaltager | masculino, adulto, cerca de 35 anos | lite |
| `npcmbarneyrook` | Barney Rook | Zubenelgenubi | masculino, adulto, cerca de 45 anos | flash |
| `npcmbilly` | Billy | Sadaltager | masculino, criança, cerca de 10 anos | flash |
| `npcmblythe` | Blythe | Achird | masculino, adulto, cerca de 45 anos | lite |
| `npcmbobbydeluca` | Bobby De Luca | Algieba | masculino, adulto, cerca de 30 anos | flash |
| `npcmbosinitiateclarke` | Iniciante Clarke | Rasalgethi | masculino, adulto, cerca de 22 anos | flash |
| `npcmbosknightgavil` | Sargento-Cavaleiro Gavil | Sadachbia | masculino, adulto | flash |
| `npcmbosknightvarham` | Cavaleiro Varham | Achird | masculino, adulto, cerca de 30 anos | lite |
| `npcmbospaladinbrandis` | Paladino Brandis | Enceladus | masculino, adulto | flash |
| `npcmbosscribefaris` | Escriba Faris | Puck | masculino, adulto, cerca de 30 anos | lite |
| `npcmbradford` | Richard Bradford | Fenrir | masculino, adulto maduro, cerca de 55 anos | lite |
| `npcmbrendanvolkert` | Brendan Volkert | Sadachbia | masculino, adulto, cerca de 35 anos | lite |
| `npcmbrianfitzgerald` | Brian Fitzgerald | Achird | masculino, adulto | lite |
| `npcmbull` | Bull | Orus | masculino, adulto, cerca de 40 anos | lite |
| `npcmbullet` | Bullet | Enceladus | masculino, adulto | lite |
| `npcmcalvinwhitaker` | Calvin | Achird | masculino, adulto | flash |
| `npcmcaptainwidmark` | Capitão Widmark | Achird | masculino, adulto | lite |
| `npcmcaptainzao` | Capitão Zao | Orus | masculino, indefinida, necrótico, soa como um capitão mais velho | flash |
| `npcmcaretaker` | Cuidadora | Schedar | masculino, adulto | lite |
| `npcmcarl` | Carl Everett | Puck | masculino, adulto, cerca de 40 anos | lite |
| `npcmchrisrosa` | Vizinho | Rasalgethi | masculino, criança, cerca de 8 anos | flash |
| `npcmclarencecodman` | Clarence Codman | Rasalgethi | masculino, adulto | lite |
| `npcmclaytonholdren` | Clayton Holdren | Sadachbia | masculino, idoso, cerca de 65 anos | flash |
| `npcmcolonelsmith` | Coronel Smith | Schedar | masculino, adulto, cerca de 45 anos | lite |
| `npcmdale` | Dale | Fenrir | masculino, adulto, cerca de 40 anos | lite |
| `npcmdannysullivan` | Danny Sullivan | Sadaltager | masculino, adulto | flash |
| `npcmdavidtournquist` | David | Rasalgethi | masculino, criança, cerca de 10 anos | lite |
| `npcmdavies` | Davies | Umbriel | masculino, adulto | lite |
| `npcmdeacon` | Deacon | Zubenelgenubi | masculino, adulto, cerca de 35 anos | flash |
| `npcmdeanvolkert` | Dean Volkert | Enceladus | masculino, adulto | flash |
| `npcmdlc03mq06_admiralwabashvoicetype` | Almirante Wabash | Iapetus | masculino, adulto, cerca de 55 anos | lite |
| `npcmdn019cultleader` | Irmão Simon | Sadaltager | masculino, adulto, cerca de 40 anos | flash |
| `npcmdn033hugo` | Hugo | Enceladus | masculino, adulto, cerca de 35 anos | lite |
| `npcmdn033management` | Gerência | Schedar | masculino, adulto maduro, cerca de 65 anos | lite |
| `npcmdn033timshoots` | Tim Shoots | Puck | masculino, adulto, cerca de 30 anos | lite |
| `npcmdn068josh` | Josh | Algenib | masculino, adulto, cerca de 35 anos | lite |
| `npcmdoccrocker` | Doutor Crocker | Enceladus | masculino, adulto, cerca de 45 anos | flash |
| `npcmdoctorcarrington` | Doutor Carrington | Achird | masculino, adulto | flash |
| `npcmdoctorchandrich` | Doutor Chandrich | Callirrhoe | feminino, adulta madura, cerca de 55 anos | lite |
| `npcmdoctorsun` | Doutor Sun | Zubenelgenubi | masculino, adulto, cerca de 45 anos | flash |
| `npcmdocweathers` | Doutor Weathers | Zubenelgenubi | masculino, adulto | flash |
| `npcmdonnykowalsky` | Donny Kowalski | Charon | masculino, criança, cerca de 10 anos | lite |
| `npcmdutchman` | Holandês | Alnilam | masculino, adulto, cerca de 45 anos | lite |
| `npcmeddiewinter` | Eddie Winter | Orus | masculino, indefinida, necrótico, soa como um homem mais velho | flash |
| `npcmedwarddeegan` | Edward Deegan | Fenrir | masculino, indefinida (necrótico) | flash |
| `npcmeldermaxson` | Ancião Arthur Maxson | Schedar | masculino, jovem adulto, cerca de 25 anos | flash |
| `npcmenricothompson` | Enrico Thompson | Puck | masculino, adulto | flash |
| `npcmevanwatson` | Evan Watson | Algieba | masculino, adulto, cerca de 40 anos | flash |
| `npcmfensphantom` | Fantasma de Fens | Algenib | masculino, adulto, cerca de 40 anos | lite |
| `npcmfinn` | Finn | Charon | masculino, adulto | lite |
| `npcmfortstrongsoldier` | Capitão Dunleavy | Pulcherrima | feminino, idoso, cerca de 65 anos (voz feminina) | lite |
| `npcmfredallen` | Fred Allen | Algieba | masculino, adulto | flash |
| `npcmgeneralgage` | General Gage | Zubenelgenubi | masculino, adulto maduro, cerca de 55 anos | lite |
| `npcmgeorgecooper` | George Cooper | Sadaltager | masculino, adulto | lite |
| `npcmgerald` | Voz Masculina (líder de fraternidade) | Achird | masculino, jovem adulto, cerca de 22 anos | lite |
| `npcmglowingseapoidb01pilot01` | Piloto (Mar Radiante) | Iapetus | masculino, adulto, cerca de 40 anos | lite |
| `npcmgouger` | Formão | Algenib | masculino, adulto, cerca de 35 anos | lite |
| `npcmh2-22` | H2-22 | Umbriel | masculino, adulto | flash |
| `npcmham` | Ham | Fenrir | masculino, indefinida (necrótico) | lite |
| `npcmhancock` | John Hancock | Enceladus | masculino (necrótico), adulto, soa como 40 anos | flash |
| `npcmhawthorne` | Hawthorne | Fenrir | masculino, adulto | lite |
| `npcmhenri` | Irmão Henri | Iapetus | masculino, adulto | flash |
| `npcmhenrycooke` | Henry Cooke | Orus | masculino, adulto, cerca de 45 anos | flash |
| `npcmholtcombes` | Holt Combes | Zubenelgenubi | masculino, adulto | lite |
| `npcmhonestdan` | Dan Honesto | Zubenelgenubi | masculino, adulto, cerca de 50 anos | flash |
| `npcmhoratio` | Horatio | Schedar | masculino, adulto | flash |
| `npcmisaackarlin` | Isaac Karlin | Fenrir | masculino, adulto | flash |
| `npcmjackcabot` | Jack Cabot | Iapetus | masculino, soa como 40 anos (tem séculos) | flash |
| `npcmjacobforsythe` | Dr. Jacob Forsythe | Fenrir | masculino, adulto maduro, cerca de 55 anos | flash |
| `npcmjacoborden` | Jacob Orden | Sadachbia | masculino, adulto | flash |
| `npcmjohn` | John | Fenrir | masculino, adulto | flash |
| `npcmjunlong` | Jun Long | Orus | masculino, adulto, cerca de 45 anos | flash |
| `npcmjustinayo` | Justin Ayo | Alnilam | masculino, adulto, cerca de 45 anos | flash |
| `npcmkarloslow` | Karl Oslow | Callirrhoe | feminino, adulta, cerca de 50 anos | lite |
| `npcmkellogg` | Kellogg | Sadaltager | masculino, adulto, cerca de 45 anos | flash |
| `npcmkentconnolly` | Kent Connolly | Orus | masculino, indefinida (necrótico) | flash |
| `npcmknightcaptaincade` | Capitão-Cavaleiro Cade | Achird | masculino, adulto maduro, cerca de 50 anos | flash |
| `npcmknightrhys` | Cavaleiro Rhys | Sadachbia | masculino, adulto, cerca de 35 anos | flash |
| `npcmlancercaptainkells` | Capitão-Lanceiro Kells | Algieba | masculino, adulto maduro, cerca de 45 anos | flash |
| `npcmlawrencehiggs` | Lawrence Higgs | Orus | masculino, adulto | flash |
| `npcmliambinet` | Liam Binet | Schedar | masculino, adulto, cerca de 45 anos | flash |
| `npcmlorenzocabot` | Lorenzo Cabot | Fenrir | masculino, idoso, cerca de 70 anos | flash |
| `npcmlowroadfranklin` | High Rise | Schedar | masculino, adulto | lite |
| `npcmlucasmiller` | Lucas Miller | Achird | masculino, adulto | lite |
| `npcmmaccready` | Robert Joseph MacCready | Puck | masculino, jovem, cerca de 20 anos | flash |
| `npcmmalcolmlatimer` | Malcom Latimer | Enceladus | masculino, adulto, cerca de 60 anos | flash |
| `npcmmanny` | Manny | Enceladus | masculino, adulto | lite |
| `npcmmarksummerset` | Mark Summerset | Puck | masculino, adulto | flash |
| `npcmmarowski` | Marowski | Schedar | masculino, adulto, cerca de 50 anos | flash |
| `npcmmaxloken` | Max Loken | Orus | masculino, adulto | flash |
| `npcmmayormcdonough` | Prefeito McDonough | Fenrir | masculino, adulto, cerca de 55 anos | flash |
| `npcmmcdonnell` | McDonnell | Sadachbia | masculino, adulto, cerca de 40 anos | lite |
| `npcmmel` | Mel | Umbriel | masculino, adulto, entre 25 e 35 anos | flash |
| `npcmmichaeltournquist` | Michael | Algieba | masculino, adolescente, cerca de 15 anos | lite |
| `npcmminutemenradiovoice` | Voz genérica npcmminutemenradiovoice (Minuteman) | Rasalgethi | masculino, adulto | lite |
| `npcmmisterzwicky` | Sr. Zwicky | Sadachbia | masculino, adulto | lite |
| `npcmmoecronin` | Moe Cronin | Algenib | masculino, adulto, cerca de 45 anos | flash |
| `npcmmrable` | Sr. Able | Achird | masculino, adulto, cerca de 40 anos | flash |
| `npcmmrcallahan` | Sr. Callahan | Algenib | masculino, adulto, cerca de 40 anos | flash |
| `npcmmrdonoghue` | Sr. Donoghue | Iapetus | masculino, adulto, cerca de 50 anos | flash |
| `npcmmrparker` | Vizinho | Umbriel | masculino, adulto, cerca de 40 anos | flash |
| `npcmmrrussell` | Sr. Russell | Charon | masculino, adulto, cerca de 45 anos | flash |
| `npcmmrsmith` | Sr. Smith | Puck | masculino, adulto, cerca de 40 anos | flash |
| `npcmmrsumner` | Vizinho | Sadachbia | masculino, adulto, cerca de 40 anos | flash |
| `npcmmrwashington` | Vizinho | Rasalgethi | masculino, adulto, cerca de 40 anos | flash |
| `npcmmrwhitfield` | Sr. Whitfield | Sadaltager | masculino, adulto, cerca de 45 anos | flash |
| `npcmms07bmartybullfinch` | Marty Bullfinch | Schedar | masculino, adulto, cerca de 45 anos | lite |
| `npcmneilfreund` | Neil | Iapetus | masculino, adulto | lite |
| `npcmnelsonlatimer` | Nelson Latimer | Rasalgethi | masculino, adulto | lite |
| `npcmnewtonoberly` | Newton Oberly | Orus | masculino, adulto | flash |
| `npcmnickvalentine` | Nick Valentine | Algenib | masculino (sintético), maduro, soa como um homem de 50 anos | flash |
| `npcmnorthy` | Nortenho | Schedar | masculino, adulto, cerca de 35 anos | lite |
| `npcmoldlongfellow` | Velho Longfellow (gravações do jogo base) | Umbriel | masculino, idoso, cerca de 65 anos | flash |
| `npcmoldmanstockton` | Velho Stockton | Algenib | masculino, idoso | flash |
| `npcmpaladindanse` | Paladino Danse | Alnilam | masculino, adulto, cerca de 35 anos | flash |
| `npcmparkerquinn` | Parker Quinn | Umbriel | masculino, adulto, cerca de 40 anos | flash |
| `npcmpastorclements` | Pastor Clements | Schedar | masculino, adulto, cerca de 55 anos | flash |
| `npcmpaulpembroke` | Paul Pembroke | Zubenelgenubi | masculino, adulto, cerca de 45 anos | flash |
| `npcmperry` | Perry (detetive corrupto) | Zubenelgenubi | masculino, adulto, cerca de 45 anos | lite |
| `npcmpetepembroke` | Pete Pembroke | Alnilam | masculino, criança, cerca de 10 anos | lite |
| `npcmpickman` | Pickman | Charon | masculino, adulto | flash |
| `npcmprescottsoldier` | Soldado da SS Prescott | Erinome | feminino, idoso, cerca de 65 anos (voz feminina) | lite |
| `npcmprestongarvey` | Preston Garvey | Iapetus | masculino, adulto, cerca de 35 anos | flash |
| `npcmprestongarveyimpersonator` | Preston Garvey Impostor | Sadachbia | masculino, adulto | lite |
| `npcmprewarsoldier1` | Mike Daly | Alnilam | masculino, idoso, cerca de 70 anos | lite |
| `npcmproctorquinlan` | Intendente Quinlan | Algenib | masculino, adulto maduro, cerca de 50 anos | flash |
| `npcmproctorteagan` | Intendente Teagan | Umbriel | masculino, adulto, cerca de 40 anos | flash |
| `npcmprydwenannounce` | Anúncio do Prydwen | Iapetus | masculino, adulto, cerca de 40 anos | lite |
| `npcmreise` | Reise | Alnilam | masculino, adulto, cerca de 45 anos | lite |
| `npcmrexgoodman` | Rex Goodman | Alnilam | masculino, adulto | flash |
| `npcmrickydalton` | Ricky Dalton | Sadaltager | masculino, adulto | flash |
| `npcmroryrigwell` | Rory Rigwell | Iapetus | masculino, adulto, cerca de 40 anos | lite |
| `npcmscottedwards` | Agente Edwards | Algieba | masculino, adulto | flash |
| `npcmshaun10` | Shaun | Enceladus | masculino, criança, cerca de 10 anos | flash |
| `npcmshaun60` | Pai (Shaun adulto) | Sadaltager | masculino, idoso, cerca de 60 anos | flash |
| `npcmsheffield` | Sheffield | Zubenelgenubi | masculino, adulto, cerca de 45 anos | lite |
| `npcmshengkawolski` | Sheng Kawolski | Charon | masculino, criança, cerca de 10 anos | flash |
| `npcmsinjin` | Sinjin | Algenib | masculino, indefinida (necrótico) | flash |
| `npcmskinnymalone` | Magrão Malone | Iapetus | masculino, adulto, cerca de 45 anos | flash |
| `npcmskylanespilot01` | Piloto (Skylanes 1981) | Orus | masculino, adulto, cerca de 45 anos | lite |
| `npcmskylanespilot02` | Copiloto (Skylanes) | Puck | masculino, adulto, cerca de 35 anos | lite |
| `npcmsolomon` | Solomon | Algieba | masculino, adulto | flash |
| `npcmstanslavin` | Stan Slavin | Algenib | masculino, adulto, cerca de 35 anos | lite |
| `npcmstorytimesimon` | Simon da Hora do Conto | Zubenelgenubi | masculino, adulto | lite |
| `npcmstrong` | Strong | Fenrir | masculino (supermutante), adulto, supermutante | flash |
| `npcmsturges` | Sturges | Algieba | masculino, adulto, cerca de 45 anos | flash |
| `npcmswanson` | Swanson | Rasalgethi | masculino, adulto | flash |
| `npcmtedhuntley` | Ted Huntley | Puck | masculino, adulto, cerca de 40 anos | lite |
| `npcmtheodorecollins` | Theodore Collins | Enceladus | masculino, adulto | flash |
| `npcmtinkertom` | Tom | Enceladus | masculino, adulto | flash |
| `npcmtommylonegan` | Tommy Lonegan | Sadaltager | masculino, indefinida (necrótico) | flash |
| `npcmtravismiles` | Travis Miles | Sadachbia | masculino, jovem adulto, cerca de 25 anos | flash |
| `npcmtswallace` | T. S. Wallace | Sadaltager | masculino, adulto | lite |
| `npcmtvanchorman` | TV | Sadaltager | masculino, adulto, cerca de 50 anos | flash |
| `npcmvadimbobrov` | Vadim Bobrov | Sadachbia | masculino, adulto, cerca de 45 anos | flash |
| `npcmvault111security` | Voz genérica npcmvault111security (Segurança da Vault-Tec) | Algieba | masculino, adulto, entre 30 e 45 anos | lite |
| `npcmvaulttecrep` | Voz genérica npcmvaulttecrep (Representante da Vault-Tec) | Sadachbia | masculino, adulto, cerca de 40 anos | lite |
| `npcmvaulttecrepghoul` | Voz genérica npcmvaulttecrepghoul (Rep. da Vault-Tec) | Algenib | masculino, indefinida (necrótico) | lite |
| `npcmvaulttecscientist01` | Voz genérica npcmvaulttecscientist01 (Supervisor) | Sadachbia | masculino, adulto, cerca de 50 anos | lite |
| `npcmvaulttecscientist02` | Voz genérica npcmvaulttecscientist02 (Equipe da Vault-Tec) | Rasalgethi | masculino, adulto, cerca de 40 anos | lite |
| `npcmvaulttecscientist03` | Voz genérica npcmvaulttecscientist03 (Equipe da Vault-Tec) | Vindemiatrix | feminino, adulta, cerca de 35 anos | lite |
| `npcmvaulttecscientist04` | Voz genérica npcmvaulttecscientist04 (Doutor da Vault-Tec, Cientista da Vault-Tec) | Sadaltager | masculino, adulto, cerca de 40 anos | lite |
| `npcmvaulttecscientist05` | Voz genérica npcmvaulttecscientist05 (Doutor da Vault-Tec, Equipe da Vault-Tec) | Achird | masculino, adulto, cerca de 45 anos | lite |
| `npcmvaulttecscientist06` | Voz genérica npcmvaulttecscientist06 (Doutor da Vault-Tec) | Schedar | masculino, adulto, cerca de 45 anos | lite |
| `npcmvaulttecscientist07` | Voz genérica npcmvaulttecscientist07 (Equipe da Vault-Tec) | Puck | masculino, adulto, cerca de 35 anos | lite |
| `npcmvirgil` | Virgil | Iapetus | masculino, adulto (supermutante) | flash |
| `npcmvirgilhuman` | Virgil | Zubenelgenubi | masculino, adulto | flash |
| `npcmwaynetournquist` | Wayne | Charon | masculino, adulto, cerca de 40 anos | lite |
| `npcmwickedtimvoice` | Tim Flynn | Charon | masculino, adulto, cerca de 35 anos | lite |
| `npcmwinlock` | Winlock | Schedar | masculino, adulto, cerca de 40 anos | lite |
| `npcmx6-88` | X6-88 | Charon | masculino (sintético), adulto, soa como 35 anos | flash |
| `npcmyefimbobrov` | Yefim Bobrov | Enceladus | masculino, adulto | flash |
| `npcmz114` | Z1-14 | Umbriel | masculino, adulto, cerca de 35 anos | flash |
| `npcmz2-47` | Z2-47 | Puck | masculino, adulto, cerca de 40 anos (sintético) | lite |
| `npcmzeke` | Zeke | Rasalgethi | masculino, adulto | flash |
| `playervoicefemale01` | Nora (Única Sobrevivente) | Kore | feminino, adulta, cerca de 30 anos | flash |
| `playervoicemale01` | Nate (Único Sobrevivente) | Orus | masculino, adulto, cerca de 30 anos | flash |
| `radiofatfahey` | Voz genérica radiofatfahey (Gordo Fahey) | Algieba | masculino, adulto | lite |
| `radiofemalethug` | Bandida | Achernar | feminino, adulta, cerca de 30 anos | lite |
| `radiomalethug` | Voz genérica radiomalethug (Bandido) | Zubenelgenubi | masculino, adulto | lite |
| `radiomayormurphy` | Voz genérica radiomayormurphy (Prefeito Murphy) | Fenrir | masculino, adulto | lite |
| `radiomistressmysterious` | Voz genérica radiomistressmysterious (Senhora do Mistério) | Sulafat | feminino, adulto | lite |
| `radiopolicechief` | Chefe de Polícia | Enceladus | masculino, adulto maduro, cerca de 50 anos | lite |
| `radiopoliceofficer` | Policial de rádio | Sadachbia | masculino, adulto, cerca de 35 anos | lite |
| `radioshroudannouncer` | Voz genérica radioshroudannouncer (Locutor do Silver Shroud) | Orus | masculino, adulto | lite |
| `radiosilvershroud` | Voz genérica radiosilvershroud (Silver Shroud) | Schedar | masculino, adulto | lite |
| `radiovoiceeyebotannouncer` | Locutor da Rádio Eyebot | Charon | masculino, adulto, cerca de 40 anos | lite |
| `raiderfemale01` | Voz genérica raiderfemale01 (Invasor, Tessa) | Aoede | feminino, indefinida (necrótico) | lite |
| `raidermale01` | Voz genérica raidermale01 (Guarda do complexo, Invasor) | Schedar | masculino, indefinida (necrótico) | lite |
| `raidermale02` | Voz genérica raidermale02 (Invasor) | Zubenelgenubi | masculino, indefinida (necrótico) | lite |
| `railroadagentmale01` | Agente da Ferrovia | Zubenelgenubi | masculino, adulto, cerca de 40 anos | lite |
| `relaytowerannouncervoice` | Voz de alerta da torre de retransmissão | Erinome | feminino, sem idade (sistema) | lite |
| `relaytowerautomatedvoice` | Alerta automático da torre | Rasalgethi | masculino, adulto, cerca de 40 anos | lite |
| `relaytowerhumanfemalevoice` | Voz genérica relaytowerhumanfemalevoice | Aoede | feminino, adulto | lite |
| `relaytowerhumanmalevoice` | Voz genérica relaytowerhumanmalevoice | Orus | masculino, adulto | flash |
| `relaytowersupermutantvoice` | Supermutante da torre de retransmissão | Zubenelgenubi | masculino, adulto (supermutante) | lite |
| `robotarcjetcomputer` | Mainframe da ArcJet | Sadachbia | masculino, sem idade (sistema) | lite |
| `robotassaultron` | Voz genérica robotassaultron (Assaltron, KL-E-0) | Puck | masculino, sem idade (robô), soa como uma mulher fria e letal | lite |
| `robotcurie` | Curie (robô Miss Nanny) | Erinome | feminino (robô), sem idade, robô | flash |
| `robotdeezer` | Voz genérica robotdeezer (Deezer) | Algieba | masculino, sem idade (robô) | lite |
| `robotdrfeelgood` | Mr. Handy (Dr. Feelgood) | Rasalgethi | masculino, sem idade (robô) | lite |
| `roboteyebot` | Eyebot e robôs genéricos | Zubenelgenubi | masculino, sem idade (robô) | lite |
| `robotfirstmate` | Robô imediato do navio | Algieba | masculino, sem idade (robô) | lite |
| `robotironsides` | Voz genérica robotironsides (Ironsides) | Iapetus | masculino, sem idade (robô) | lite |
| `robotlibertyprime` | Voz genérica robotlibertyprime (Liberty Prime) | Puck | masculino, sem idade (robô) | lite |
| `robotlookout` | Vigia robô | Iapetus | masculino, sem idade (robô) | lite |
| `robotmolly` | Voz genérica robotmolly (Default_MrHandy) | Algenib | masculino, sem idade (robô) | lite |
| `robotmrgutsy` | Voz genérica robotmrgutsy (Predefinido, Coronel Gutsy Lendário, Major Gutsy Lendário, Tenente Gutsy Lendário, Mr. Gutsy Lendário, Atirador Coronel Gutsy) | Alnilam | masculino, sem idade (robô), soa como um sargento de instrução | lite |
| `robotmrhandy` | Codsworth e os robôs Mister Handy | Rasalgethi | masculino (robô), sem idade, robô mordomo | flash |
| `robotms11bosun` | Voz genérica robotms11bosun (Comandante) | Umbriel | masculino, sem idade (robô) | lite |
| `robotmsnanny` | Voz genérica robotmsnanny (Srta. Edna) | Despina | feminino (robô), sem idade (robô) | lite |
| `robotnavigator` | Voz genérica robotnavigator (Sr. Navegador) | Iapetus | masculino, sem idade (robô) | lite |
| `robotpam` | Voz genérica robotpam (PAM) | Umbriel | masculino, sem idade (robô) | lite |
| `robotprotectron` | Voz genérica robotprotectron (Predefinido, Robô de passeio, Protectron) | Puck | masculino, sem idade (robô), soa como um robô antigo de serviço | lite |
| `robotsentrybot` | Voz genérica robotsentrybot (Robô Sentinela, Robô Sentinela Aniquilador Mk.II Lendário, Robô Sentinela Aniquilador Lendário, Robô Sentinela Desmonta-Cerco Lendário, Robô Sentinela Lendário, Sentinela Espacial Aniquilador) | Charon | masculino, sem idade (robô), soa como uma máquina pesada de guerra | lite |
| `robotsupervisorbrown` | Voz genérica robotsupervisorbrown (Supervisor Brown) | Puck | masculino, sem idade (robô) | lite |
| `robotsupervisorgreene` | Voz genérica robotsupervisorgreene (Supervisor Greene) | Fenrir | masculino, sem idade (robô) | lite |
| `robotsupervisorwhite` | Voz genérica robotsupervisorwhite (Supervisor White) | Charon | masculino, sem idade (robô), soa como um mordomo de alta sociedade | lite |
| `robottakahashi` | Takahashi (robô) | Orus | masculino, sem idade (robô) | lite |
| `robotturretlowtech` | Torreta robótica | Algenib | masculino, sem idade (robô) | lite |
| `robotwhitechapelcharlie` | Voz genérica robotwhitechapelcharlie (Whitechapel Charlie) | Achird | masculino, sem idade (robô), soa como um mordomo antigo de Boston | lite |
| `synthgen1male01` | Voz genérica synthgen1male01 (Sintético) | Iapetus | masculino, adulto, sem idade definida (sintético de primeira geração) | lite |
| `synthgen1male02` | Voz genérica synthgen1male02 (Sintético Andarilho, Sintético Perdido 1, Sintético) | Rasalgethi | masculino, adulto (sintético) | lite |
| `synthgen1male03` | Voz genérica synthgen1male03 (Sintético Andarilho, Sintético Perdido 1, Sintético) | Zubenelgenubi | masculino, adulto (sintético) | lite |
| `synthgen3female01` | Voz genérica synthgen3female01 (Sintético, Computador do Instituto) | Callirrhoe | feminino, adulta, cerca de 30 anos | lite |
| `synthgen3female02` | Voz genérica synthgen3female02 (Sintético) | Laomedeia | feminino, adulta, cerca de 30 anos | lite |
| `synthgen3male01` | Voz genérica synthgen3male01 (Sintético) | Umbriel | masculino, adulto, cerca de 30 anos | lite |
| `synthgen3male02` | Voz genérica synthgen3male02 (Sintético, X9-27) | Puck | masculino, adulto, cerca de 35 anos | lite |
| `vault111voice` | Voz genérica vault111voice (Computador do Refúgio) | Gacrux | feminino, adulta, sem idade definida (computador) | lite |
