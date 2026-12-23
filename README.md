# Ashfall Requiem — 40k overhaul for Soulash 2

> Um planeta fronteiriço cortado do Império por uma tempestade warp. Dez facções disputam
> as cinzas de Ashfall Prime: enclaves, cidades, forjas, tumbas e enxames, tudo dentro de
> uma única simulação de mundo do Soulash 2.

Fan-made, não comercial. Requer **Core 2** (`mods_required: ["core_2"]`).

## O que o mod adiciona

| Conteúdo | Quantidade |
|---|---|
| Facções jogáveis | 10 (Imperium, Mechanicus, Orks, Aeldari, Necrons, Kin/Votann, Genestealer Cult, Chaos Renegades, Tau, Tyranids) |
| Culturas/assentamentos | 9 civilizações × 4 tiers (ruínas → capital) |
| Entidades | 62 (adulto/criança/líder/recruta/rebelde/aventureiro por facção + enxames Tyranid) |
| Prédios + mapas | 220 prédios clonados com 220 `.smap` próprios |
| Eventos de mundo | 20 (2 por facção + enxame Tyranid + tempestade warp) |
| Localidades especiais | 20 localidades Ashfall (10 enclaves + 10 ruínas) |
| Glossário 40k | armas (Lasgun/Bolter/Chainaxe), danos (Kinetic/Promethium/Warp/Sanctic), biomas (Ash Wastes/Dead Forest/Radiant Tundra), dificuldades, casus belli |
| Retratos | herança das partes da raça-base (Imperium=humano, Orks=orc, Necrons=esqueleto, Aeldari=elfo, Mechanicus/Votann=anão, Genestealer=vampiro, Chaos/Tau=humano, Tyranids=gnoll) |
| Kits de facção | 21 habilidades temáticas + 10 passivas (carregam sem erro; são conteúdo aprendível, não concedidas no spawn) |
| Marca própria | ícone 64×64 + thumbnail 800×600 gerados por código (sigilo de caveira) |

## Instalação

1. Copie a pasta `ashfall_requiem` para `Soulash 2/data/mods/`.
2. No jogo, tela **Mods**, ative *Ashfall Requiem*.
3. Crie um **mundo novo** (mods ficam travados por mundo).

## Build

Tudo é gerado a partir do `core_2` instalado — não edite os JSONs à mão:

```bash
python tools/build.py      # gera + valida
```

Etapas: `generate.py` (raças, culturas, prédios, eventos, localidades, nomes) →
`generate_portraits.py` (regras de retrato) → `generate_messages.py` (glossário) →
`validate.py` (referências cruzadas, exit 0 = ok).

Depois de um patch do jogo, rode o build de novo e commite o diff.

## Estrutura

```
ashfall_requiem/
  mod.json  character.json  locations.json  messages.json
  entities/  buildings/  building_maps/  events/  npc/  portraits/
  tools/    build.py  generate.py  generate_portraits.py  generate_messages.py  validate.py
  MODDING_PLAN.md   TESTLOG.md
```

## Limites conhecidos

- Sem scripting: mecânicas novas dependem do vocabulário de efeitos existente.
- Tilesheet de retratos não pode ser estendida por mod (testado); arte exclusiva exigiria
  substituir o arquivo do core.
- `overwrite: true` não é usado — o conteúdo medieval do core continua no mundo.

## Licença / créditos

Conteúdo original gerado para este mod. Warhammer 40.000 é propriedade da Games Workshop;
este é um projeto de fã sem fins comerciais, sem arte ou texto oficial.
