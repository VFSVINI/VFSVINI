# Documentação do perfil (não aparece no README)

Este repositório é o README do perfil `VFSVINI`. O visual é um "terminal financeiro" feito só com SVG
animado (animação SMIL), sem JavaScript.

## Como funciona
- `scripts/fin/data.py` consulta a API do GitHub (GraphQL e REST) e reúne os dados reais: repositórios
  fixados, calendário de contribuições, commits por semana, totais por período e a arquitetura detectada.
- `scripts/fin/p_a.py`, `p_b.py` e `p_c.py` desenham os 10 painéis. Todo texto vira contorno vetorial
  (o GitHub não carrega fontes dentro de SVG).
- `scripts/fin/build.py` grava `dist/*.svg` e um PNG estático de cada painel (para quem desativa
  animações, via `<picture>`). O workflow `.github/workflows/panels.yml` roda todo dia e publica na
  branch `output`; o README só referencia essas imagens.
- `scripts/fin/readme.py` regenera o `README.md` a partir dos SVGs.

## Projetos novos entram sozinhos
Os cards vêm dos repositórios **fixados** no perfil. Fixou um novo, ele aparece no próximo ciclo.
O mapa de calor e as cotações usam todos os repositórios com atividade nos últimos 12 meses.

## Configuração opcional (`profile.config.json`)
- `ocultar`: nomes de repositórios que não devem aparecer (cursos, testes).
- `arquitetura`: repositório do painel de arquitetura. Sem isso, vale o de maior volume de código.
  Se outro repositório ultrapassar o principal em código e tiver camadas `domain`, `application` e
  `infrastructure`, o painel passa a alternar entre eles.
- `projetos.<repo>.fluxo` e `.tags`: fluxo da stack e etiquetas do card. Sem configuração, o card mostra
  só linguagens, commits e as etiquetas de linguagem. Nenhum diagrama é inventado.

## O que é medido e o que é aproximado
- Peso por linguagem: bytes de código dos repositórios ativos (API de linguagens do GitHub).
- Variação (cotações, mapa de calor, carteira): commits das últimas 13 semanas contra as 13 anteriores
  (`/stats/participation`, só commits do dono). Na carteira, os commits são atribuídos à linguagem
  principal de cada repositório. É uma aproximação e está dita na legenda.
- Radar e totais por período: contagens da API de contribuições do GitHub.
- Regras do ArchUnit e "BUILD SUCCESSFUL": lidas do código do repositório; o selo só aparece se o último
  workflow concluído da branch principal for `success`.

## Como gerar localmente
```
pip install fonttools brotli
cd scripts
GITHUB_TOKEN=<token> python -m fin.build ../dist-fin
python -m fin.readme ../dist-fin meridian-wealth FleetTrack-Realtime
```
Use `FIN_CACHE=arquivo.json` para guardar os dados em cache durante o desenvolvimento.

## Créditos
- Fontes (OFL, em `fonts/`): **IBM Plex Mono** e **Inter**, obtidas do pacote `@fontsource`.
- Biblioteca: **fontTools** (MIT) para converter texto em contornos.
- Ícone do GitHub: **Octicons** (MIT).
- Design do layout: protótipo gerado no Claude Design a partir do briefing do dono do perfil.

## Versão anterior
O tema Star Wars foi preservado na tag `legado-star-wars`.
