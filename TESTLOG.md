# ASHFALL REQUIEM — TESTLOG

## Build reproduzível

`python tools/build.py` roda tudo em ordem e termina com `VALIDATION PASS` / `BUILD OK`:

1. `generate.py` — 10 raças, 9 culturas, 36 tiers, 62 entidades, 220 prédios + 220 `.smap`,
   11 eventos, 20 localidades especiais, 50 arquivos de nome
2. `generate_portraits.py` — 3.011 ids de raça anexados in-place em 1.439 partes de retrato
3. `generate_messages.py` — glossário 40k (armas, danos, biomas, dificuldades, casus belli)
4. `validate.py` — referências cruzadas contra o `core_2`

## Retratos — resultado e limites (testado em jogo)

**Funciona (M7):** o mod envia `portraits/portrait_parts.json` idêntico ao core (necessário
para a engine carregar a pasta `portraits/` do mod) e um `restrictions.json` onde os ids
`ashfall_*` são **acrescentados dentro das entradas existentes** (`"face1": [{"races":["0","ashfall_imperium"]...}]`),
exatamente como a doc oficial (8.1.4) manda. Resultado verificado no mundo `ashfal_poc_1c`:

- grade de raças com retratos reais (16 na página 1, 7 na página 2, sem cenários)
- seleção "Imperial" mostra preview composto + tooltip com a descrição da facção
- sliders com contagem herdada: Face 9/10, Hair 92/152, Eyes 33/48, Mouth 8/8, Clothes 71/243

**Limite descoberto por teste (definitivo, 2 testes):** a engine **não aplica** override da
tilesheet de retratos via `assets.json` do mod. Teste 1: pintei `body1` de vermelho na cópia
da tilesheet do mod + `assets.json` mínimo → preview com pele normal. Teste 2 (após reiniciar
o jogo): pintei `face1` (rosto do preview) de verde → preview continuou com rosto normal.
O log não mostra "Portrait parts tilesheet unavailable", mas a PNG usada é a do `core_2`
(caminho resolvido internamente, não pelo `assets.json` do mod). Tentativas de estender a
tilesheet (frames+layers novos) faziam as miniaturas virarem cenários — a engine mapeia as
partes pela ordem e ignora frames extras. Conclusão: arte 100% nova por facção exigiria
substituir a tilesheet do core (inaceitável num mod distribuível); a herança de partes por
raça-base é a via correta e está entregue — Imperium=humano, Orks=ork, Necrons=esqueleto,
Aeldari=elfo, Votann/Mechanicus=anão, Genestealer=vampiro, Chaos/Tau=humano, Tyranids=gnoll.

## Fluxo de criação de personagem (regras observadas — automação)

Ordem exata na tela "Define Your Character", com os pré-requisitos que travam o botão **Continue**:

1. **Name**: clicar no campo em ~(455,187) e digitar (type/key/hold funcionam aqui; o clique
   tem que ser na caixa, 14 px abaixo dela não pega).
2. **Race**: grade de raças; a seta direita (~593,412) pagina para as raças Ashfall.
   Selecionar a raça preenche os sliders (Face/Body/Hair/Eyes/...).
3. **Starting Skills: exatamente 3/3** — o contador no topo ("Choose Starting Skills N/3")
   precisa marcar **3/3**. Clicar em 2 skills deixa "2/3" e o Continue **não avança**
   (o jogo volta para a mesma tela). Sempre conferir o contador por screenshot antes do Continue.
   Skills ficam na coluna do meio (~x=909); linhas em y≈480, 548, 610, 672...
4. **Starting Items**: opcional, aparece quando as skills fecham.
5. **Continue** (~1748,1025) → escolha de assentamento ("Choose Your Settlement") → Continue
   → personagem entra no mundo.

Armadilhas já pagas: clicar em (1572,1025) acerta **Back** (o Continue real fica em ~1748);
o menu de pausa tem "Retire/Options/Exit to Main Menu/Exit Game" e o Exit to Main Menu fica
em ~(960,498); o jogo retoma automaticamente a última run ao abrir (para testar criação de
personagem é preciso sair para o menu ou usar um mundo com "New Character").

## Resolução da tela e coordenadas (descoberta importante)

O monitor é **1440×900** (não 1920×1080). O jogo roda em borderless com `viewport.resolution`
1920×1080 nas settings, mas a janela real e a captura ficam em 1440×900. Todas as coordenadas
de clique da automação devem ser calculadas para 1440×900 (fator 0.75 em relação a 1920×1080).

Mapa de coordenadas verificado em 1440×900:
- To Adventure! ~(188,77) · Mods ~(188,168) · Quit ~(188,260)
- "+" novo mundo ~(345,62) · campo Name (create world) ~(280,565) · Create ~(115,515) · Save ~(200,615)
- linha de mundo ~(150, y) · Continue (world) ~(190,510)
- Continue (modo de jogo) ~(1060,856) · Continue (criação/settlement) ~(1310,856) · Back ~(1179,854)
- seta de paginação de raças ~(437,295) · slot de raça linha1 ~(75..350, 295) · linha2 ~(75..350, 345)
- campo Name (personagem) ~(341,156)
- skills: clicar na linha em x≈600; Adventuring y≈140, Agriculture y≈195, Athletics y≈360

Regra de ouro: **sempre confirmar o contador "Choose Starting Skills N/3" por screenshot antes
do Continue** — com 2/3 o botão não avança.

## E2E da v0.2.0 (conteúdo expandido + marca nova) — verificado em jogo

Mundo novo `ashfal_v020` criado com o mod ativo (Medium/Handful):

1. **Tela Mods**: Ashfall Requiem com o **ícone novo de caveira** (substituiu o "S" do
   template) e toggle ativado.
2. **Carregamento**: mundo gerado e salvo sem crash; log sem erros novos de parse.
3. **Conteúdo expandido no save** (`general.json` → `required_mods: [core_2, ashfall_requiem]`):
   - **10 civilizações Ashfall** presentes (Orks 80 refs, Mechanicus 60, Imperium 60,
     Aeldari 60, Tau 40, Votann 20, Chaos 20, Genestealer 18, Necrons 13)
   - **5 localidades especiais instanciadas**, incluindo as **ruínas novas** (`_special_1`)
     de Mechanicus e Votann — prova de que a expansão de 20 localidades carrega
4. **Retratos**: grade com 16 raças na página 1 e 7 na página 2, todas com rostos reais;
   tooltip "Imperial" com a descrição da facção; sliders herdados (Face 9/20, Hair 749/1059,
   Eyes 103/192, Clothes 740/846)
5. **E2E personagem**: "Ashfall Guard" (Imperial) criado com **3/3 skills** → escolha de
   assentamento → **entrou no mundo** ("Ashfall Guard of Ashfall, age 17", HUD ativo,
   minimapa, NPCs, hotbar)

## Teste em jogo (sessões de 23/12/2026)

- Menu, tela Mods (toggle ativado, `mods: ["core_2","ashfall_requiem"]`), criação de mundo
  (Medium/Handful) e save `ashfal_poc_1c` gerado com o mod — OK
- Save do mundo contém 128 ids Ashfall distintos (367× `ashfall_aeldari_adult`, prédios
  `ashfall_*_bld_*`, eventos `ashfall_*_event`) — civilizações, prédios e eventos rodaram
- Criação de personagem: as 10 raças Ashfall aparecem na grade com retratos e tooltips
- **E2E completo (personagem Tau):** raça Tau selecionada (tooltip "A colony fleet of the
  T'au Empire..."), sliders herdados (Face 16/20, Hair 269, Eyes 89/192, Clothes 397/846),
  nome + **3/3 skills** + itens iniciais → Continue → escolha de assentamento (Rankeer
  Village) → **entrou no mundo**: HUD ativo ("Grass, age 18"), barras de vida/fome/sede,
  minimapa, NPCs com diálogo ("Dayton Werrman: You need something?") — OK
- Personagem Imperial em sessão anterior ("Harvest of Ashfall, age 100") — OK

## Evidência de conteúdo rodando no mundo (save `ashfal_poc_1c`)

Extraído de `history_events.sav` — os eventos Ashfall dispararam e encerraram:

| Texto no histórico | Ocorrências | Origem |
|---|---|---|
| "A Waaagh! warband assembles in the settlement." | 24 | evento Ork |
| "An Aeldari seer rallies defenders in the settlement." | 51 | evento Aeldari |
| "A tithe muster gathers volunteers in the settlement." | 35 | evento Imperial |
| "The gathering disperses and the settlement returns to its grim routine." | 170 | texto de encerramento do mod |

Além disso: guerra em ação ("A war-party from a nearby dungeon has launched a brutal raid
on ..." / "has been repelled"), 8 civilizações Ashfall e 9 localidades especiais Ashfall
instanciadas no save.

## Kits de facção (habilidades + passivas) — status real

Adicionados em M20/M21: **21 habilidades temáticas** (Lasgun Shot, Bolter Burst, Warp Blast,
Gauss Flayer, Choppa Fury, Pulse Rifle, Shuriken Volley...) e **10 passivas** (uma por facção),
todas usando apenas efeitos/tipos que existem no `core_2`.

Verificação em jogo:
- **Carregamento**: 0 erros de `Unable to load ability/passive` no log após corrigir os tipos
  (efeitos como `bleed`/`fear`/`vulnerable` são `int` no core, não lista; `heal` é `[min,max]`).
- **Aplicação automática**: **não ocorre**. O `core_2` não tem campo `base_abilities` por raça
  (está vazio `[]` no core) e o campo `passives` por raça não aplica efeitos automaticamente no
  spawn — verificado inspecionando o `player.sav` de um personagem Aeldari criado com o mod:
  `Humanoid;ashfall_aeldari` está correto, mas não há seção de passivas nem ids `ashfall_*`.
- As habilidades ficam disponíveis como **conteúdo aprendível** ligado às skills existentes
  (stormthrowing, pyromancy, necromancy...), e as passivas existem em `passives.json` do mod
  (carregado pela engine), mas não são concedidas automaticamente ao criar o personagem.

Para concessção automática seria necessário um mecanismo que o core não expõe via dados
(ex.: editar milestones de skill ou usar passivas com gatilho), fora do escopo atual.

## Pendências conhecidas

- Arte de retrato exclusiva por facção: bloqueada pela engine (ver acima); herança entregue
- Erros `Unable to find building/special location` nos primeiros segundos do boot: scan
  precoce antes da ativação assíncrona do mod; não impedem o jogo
- Console de debug: `debug.enabled` ativado e jogo reiniciado, mas a automação não abriu o
  console (tecla backtick depende do layout ABNT2; `key 0xC0` e `type` não funcionaram).
  Teste manual: tecla **`** acima do Tab após carregar o save.
- Guerra entre facções: matriz `aggression_per_race`/`war_causes` coerente (Orks/Necrons/Chaos
  agressivos por padrão; Imperial/Mechanicus/Aeldari/Votann/Tau com hostilidade direcionada),
  mas nenhuma guerra foi confirmada no save.
- PTBR do mod: não traduzido

