# ASHFALL REQUIEM — MODDING_PLAN

> Overhaul grimdark para Soulash 2: o planeta fronteiriço **Ashfall Prime**, cortado do
> resto da galáxia por uma tempestade warp. Um único mapa-múndi com enclaves das facções,
> como manda o motor do jogo (um `worldgen.json`, uma simulação histórica).

- **Mod id / pasta:** `ashfall_requiem` (prefixo de entidades `ashfall_`)
- **Requer:** `core_2` (aditivo na POC/MVP — sem `overwrite`; conteúdo medieval base continua no mundo)
- **Arte do MVP:** glifos (`draw_all_glyphs`), sem retratos novos
- **Jogador:** qualquer raça das 10 é jogável (default do motor)

## Roster — 10 facções

| # | Facção | Raça-base clonada | Papel |
|---|--------|-------------------|-------|
| 1 | Imperium | Humano (0) | civilização principal |
| 2 | Adeptus Mechanicus | Anão (1), tag `mechanical` | forjas subterrâneas, augméticos |
| 3 | Orks | Ork (8) | civilização expansiva |
| 4 | Aeldari | Elfo (2) | enclaves raros e fortes |
| 5 | Necrons | Esqueleto (17) | mortos-vivos: `ritual_birth`, colapso sem líder |
| 6 | Leagues of Votann | Anão (1) | holds mineiros/comerciais |
| 7 | Genestealer Cult | Vampiro (6) | oculta: `spread_vampirism` = infecção |
| 8 | Chaos Renegados | Humano (0) + `mutant` | agressivos, guerra santa |
| 9 | T'au | Humano (0) | expansivos e pacíficos por padrão |
| 10 | Tyranids | sem cidades (camada evento/localidade) | enxames: eventos `roaming_spawn` |

Camadas 2/3 (pós-MVP): Drukhari, Custodes, Inquisição e Harlequins como NPCs únicos/raros
e companhias de aventureiros ("kill teams"), não como civilizações.

## Arquitetura

Tudo é **gerado** por `tools/generate.py` a partir do `core_2` instalado — nada de editar
cópias à mão. O gerador clona e traduz IDs:

- `character.json` → 10 raças novas (`ashfall_*`): entidades base (adulto/criança/líder/
  recruta/rebelde/aventureiro), `settlement` clonado do perfil da raça-fonte
  (`carve`/`inside_hill`/`single_family`/`birth_cost`/`aggression_*`/`war_causes`),
  arquivos de nomes/sobrenomes/estados/assentamentos em `npc/`.
- `locations.json` → 9 culturas + 4 tiers de assentamento por civilização
  (ruínas → tier 3) + 1 localidade especial `simple_spawn` por facção.
- `entities/` → clones das entidades base com `humanoid.race` novo, tags próprias,
  cor de glifo/minimapa por facção e ajustes de vida/atributos.
- `buildings/` + `building_maps/` → clones dos prédios da raça-fonte (1 mapa `.smap`
  por prédio na POC; header do `.smap` reescrito com o novo id de prédio),
  `occupation` = adulto clonado.
- `events/` → 1 evento de assentamento por civilização (`spawn_group` de recrutas)
  + eventos wilderness (enxame Tyranid, Tempestade Warp).

`tools/validate.py` confere referências cruzadas (raças ↔ entidades ↔ culturas ↔
prédios ↔ `.smap` ↔ eventos ↔ arquivos de nome) contra o `core_2`.

## Marcos (commits)

- **M1** scaffold: este plano, `mod.json`, `.gitignore`
- **M2** ferramentas: `tools/generate.py` + `tools/validate.py`
- **M3** dados gerados: as 10 facções (jogável)
- **M4** teste em jogo: log, prints e correções (prédios `<id>.json`)
- **M5** regras de retrato (clonagem por raça-base)
- **M6** glossário 40k via `messages.json` (armas, danos, biomas, dificuldades)
- **M7** retratos funcionando: `portrait_parts.json` idêntico ao core + ids Ashfall
  anexados in-place nas entradas de `restrictions.json` (1.439 partes)
- **M8** teste de tilesheet própria: **negativo** (engine ignora override de retratos)
- **M9** build reproduzível `tools/build.py` + TESTLOG final
- **M10** E2E verificado: personagem Tau criado e no mundo; fluxo de criação documentado
- **M11** v0.2.0: README, versão e limpeza

## Checklist de teste — status

1. Jogo abre com o mod ativo — **OK** (`Loading mods: - core_2 / - ashfall_requiem`)
2. Criação de personagem lista as 10 raças novas — **OK** (grade paginada, retratos e tooltips)
3. Novo mundo com enclaves Ashfall — **OK** (save com 8 civilizações e 9 localidades especiais (das 20 geradas, 9 instanciadas no save))
4. Assentamentos com prédios e NPCs da facção — **OK** (prédios `ashfall_*_bld_*` no save)
5. Console de debug — **parcial**: `debug.enabled` foi ativado e o jogo reiniciado; o console
   não abriu via automação (tecla backtick depende do layout ABNT2 do teclado; `key 0xC0`
   e `type` com backtick não abriram). Teste manual: pressionar a tecla **`** (ao lado do 1,
   acima do Tab) após carregar o save.
6. Guerra entre facções Ashfall — **configurada, não observada**: a matriz `aggression_per_race`
   e `war_causes` está coerente (Orks/Necrons/Chaos agressivos por padrão; Imperial/Mechanicus/
   Aeldari/Votann/Tau com hostilidade direcionada), mas nenhuma guerra foi confirmada no save.

## Evidência de conteúdo rodando no mundo (save `ashfal_poc_1c`)

Extraído de `history_events.sav` (3,3 MB) — os eventos Ashfall dispararam e encerraram:

| Texto no histórico | Ocorrências | Origem |
|---|---|---|
| "A Waaagh! warband assembles in the settlement." | 24 | evento Ork |
| "An Aeldari seer rallies defenders in the settlement." | 51 | evento Aeldari |
| "A tithe muster gathers volunteers in the settlement." | 35 | evento Imperial |
| "The gathering disperses and the settlement returns to its grim routine." | 170 | fim de evento (texto do mod) |

Também há guerra em ação no mundo ("A war-party from a nearby dungeon has launched a brutal
raid on ...", "has been repelled"), e o save contém 8 civilizações Ashfall e 9 localidades
especiais Ashfall instanciadas.

## Entregue além do MVP original

- Glossário 40k em `messages.json` (armas Lasgun/Bolter/Chainaxe, danos Kinetic/Promethium/
  Warp/Sanctic, biomas Ash Wastes/Dead Forest/Radiant Tundra, dificuldades, casus belli)
- Retratos por herança de partes (visual da raça-base por facção, com tooltips próprios)

## Fora de escopo (deliberado)

Skills novas (Psykana/Fé/Tecnologia), veículos/naves, arte de retrato exclusiva (bloqueada:
a engine não aceita tilesheet de retratos de mod — testado em M8), reescrita total de
diálogos, `overwrite: true` (remoção do conteúdo medieval base), PTBR do mod.

## Riscos conhecidos

- `overwrite` não é documentado — testar isolado antes de virar TC puro.
- Prédios compartilhados do `core_2` (`race` vazio) podem gerar trabalhadores da raça
  errada em cidades Ashfall (fallback de `occupation_per_race`).
- Patches do jogo a cada 2–4 semanas quebram clones — por isso o gerador re-roda sobre
  o `core_2` novo em vez de manter arquivos editados à mão.
- Fan project sem fins comerciais, arte/texto próprios.
