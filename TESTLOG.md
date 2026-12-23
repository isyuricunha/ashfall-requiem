# ASHFALL REQUIEM — TESTLOG

## Validação automatizada (offline)

`python tools/validate.py` → **PASS**

- 10 raças (`ashfall_*`), 9 culturas, 36 tiers de assentamento (4 por civilização)
- 62 entidades (60 papéis-base clonados + 2 criaturas de enxame Tyranid)
- 220 prédios clonados, 220 `.smap` com header reescrito, 11 eventos de mundo
- Referências cruzadas conferidas contra o `core_2`: entidades base, `center_id`
  (prédio), `birth_cost`, passivas raciais, arquivos de nome, spawns de localidades
  especiais, ocupações de prédio e entidades de eventos

Correção aplicada após o primeiro teste em jogo: arquivos de prédio renomeados para
`<id>.json` (mesmo padrão do template) em vez de `<Nome>_<id>.json`.

## Teste em jogo (sessões automatizadas, 23/12/2026)

- Menu principal e tela **Mods** abrem sem crash; o Ashfall Requiem aparece na lista
  (autor Yuri Cunha, descrição completa) com **toggle verde/ativado**;
  `user_settings.json` → `"mods": ["core_2", "ashfall_requiem"]`
  (backup pré-teste em `%LOCALAPPDATA%\Temp\opencode\user_settings.backup.json`).
- Tela **Choose World / Create World**: geração de mundo (Medium/Handful, seed)
  conclui com o mod na lista, sem crash (simulação histórica de 25 anos).
- `logs/errors.log`: nos boots automatizados, os scans globais precoces de
  `building_maps`/`locations` rodam antes da ativação assíncrona do mod e registram
  `Unable to find building/special location id ashfall_*` para os assets do mod.
  Fora isso, nenhum erro de parse de entidades/raças/eventos do mod no log completo.
- Criação de personagem testada apenas num mundo antigo copiado (mods travados por
  mundo): a grade mostrou as 13 raças do core, como esperado para um mundo gerado
  sem o mod. A confirmação das 23 raças (13 + 10) exige **mundo novo** criado com o
  mod ativo — a automação não conseguiu digitar o nome do mundo no campo Name
  (seed aceita teclado; Name não respondeu a type/key/hold/paste), então essa etapa
  fica para teste manual.

## Próximo teste manual (recomendado)

1. Reiniciar o jogo (mod já ativado na tela Mods).
2. `To Adventure! → + → Create World` (Medium) → digitar nome → Save.
3. `Continue` na criação de personagem: a grade de raças deve paginar até as
   raças Ashfall (Imperium, Mechanicus Adept, Ork, Aeldari, Necron, Kin (Votann),
   Genestealer Hybrid, Chaos Renegade, Tau, Tyranid).
4. Entrar num assentamento Ashfall e conferir prédios/NPCs; usar o console de debug
   (`debug.enabled`): `spawn ashfall_imperium_adult`, `world_event`, `poi`.
5. Se os erros `Unable to find building` persistirem após a ativação completa,
   investigar o loader de prédios (provável ordem de carga) — os dados em si
   passaram em todas as referências cruzadas offline.
