# Manutenção do perfil

Este repositório gera o perfil do GitHub com scripts Python pequenos, só com a biblioteca padrão (Python 3.12 ou mais novo). Nada aqui baixa fontes, chama serviços de badges ou embute imagens remotas.

## Estrutura

| Caminho | Papel |
| --- | --- |
| `README.md`, `README.pt-BR.md` | Texto do perfil, escrito à mão. Entre `<!-- activity:start -->` e `<!-- activity:end -->` fica o bloco gerado. |
| `scripts/profile_kit/content.py` | Textos curtos das imagens e textos alternativos, nos dois idiomas, com as fontes de cada fato. |
| `scripts/profile_kit/theme.py` | Paleta, fontes de sistema, tamanhos e duração da animação. |
| `scripts/profile_kit/art.py` | Desenho do cabeçalho (animado e estático, para movimento reduzido) e da peça do PipocaClub. Nenhum texto das artes fica abaixo de `MIN_TYPE` (58 unidades, cerca de 14 px numa tela de 360 px). |
| `scripts/profile_kit/charts.py` | Calendário 3D, calendário plano, linguagens e o resumo em texto. |
| `scripts/profile_kit/collect.py` | Leitura da API oficial do GitHub (somente leitura). |
| `scripts/profile_kit/data.py` | Tipos, validação, janela de datas e resumo. |
| `scripts/profile_kit/dynamic.py` | Renderização e troca segura dos arquivos dinâmicos e do bloco do README. |
| `scripts/profile_kit/validate.py` | Regras de segurança dos SVGs, links e paridade EN/PT-BR. |
| `assets/editorial/` | Arte editorial, gerada localmente e versionada. |
| `assets/dynamic/` | Dados e gráficos gerados pelo workflow. Só o workflow escreve aqui. |
| `tests/` | Testes `unittest`. As fixtures são sintéticas e marcadas como tal. |

## Comandos

```sh
python scripts/build_editorial.py          # regenera assets/editorial depois de mudar texto, tema ou arte
python scripts/build_editorial.py --check  # falha se alguma arte estiver desatualizada
python scripts/check.py                    # todas as verificações offline
python scripts/check.py --online           # também confere cada link público
python -m unittest discover -s tests -t .  # testes
```

Dados dinâmicos, para ensaio local (a pasta de staging fica fora do repositório):

```sh
python scripts/build_dynamic.py collect --staging ../profile-staging
python scripts/build_dynamic.py apply --staging ../profile-staging
```

Sem token, a coleta local só obtém as linguagens (REST público). O calendário vem do GraphQL, que exige autenticação; o caminho previsto é o workflow com o `GITHUB_TOKEN`. Não use um token pessoal com acesso a repositórios privados para isso.

Prévia com dados sintéticos, sempre fora do repositório e com o aviso “DADOS SINTÉTICOS” dentro de cada imagem:

```sh
python scripts/build_dynamic.py preview --out ../profile-preview --languages tests/fixtures/languages_sample.json
```

## Paleta

Tirada das referências públicas da FingerFire: os sulcos do favicon e a escala neutra do site.

| Token | Escuro | Claro | Origem |
| --- | --- | --- | --- |
| texto | `#eef0f4` | `#171b22` | branco suave e grafite da escala neutra (matiz 265) |
| secundário | `#b4bac6` | `#4b5363` | idem |
| sulco | `#2f3542` / `#4a5262` | `#d9dce2` / `#b7bcc6` | grafite |
| laranja | `#f65d22` | `#e4541c` | sulco do meio do favicon |
| laranja para texto pequeno | `#ff8a4c` | `#b23d0c` | ajustado para contraste 4,5:1 |
| âmbar (a luz) | `#fda520` | `#d98400` | sulco interno do favicon |
| vermelho | `#e3242b` | `#c81e25` | sulco externo do favicon, só no aviso de dados sintéticos |

Os testes conferem o contraste de cada token de texto com o fundo do GitHub.

## Workflow `Profile data`

- Roda todo dia às 07:41 UTC e também manualmente (`workflow_dispatch`). Não roda em push, então o próprio commit não dispara outra execução.
- `collect`: `contents: read`, checkout sem credenciais persistidas, roda os testes, coleta e valida. Sobe só JSON como artefato.
- `publish`: só na branch padrão, `contents: write`. Valida de novo, renderiza com o código do repositório, roda `scripts/check.py` e adiciona apenas os caminhos de `scripts/check.py --print-allowlist`. Qualquer alteração fora dessa lista interrompe o job. Sem `git add .`, sem force push, sem commit vazio.
- Actions oficiais fixadas por SHA completo: `actions/checkout` v7.0.1, `actions/upload-artifact` v7.0.2, `actions/download-artifact` v8.0.2. Para atualizar, confira o SHA da tag no repositório oficial e troque o comentário junto.
- Se a branch padrão tiver proteção que bloqueie o push do `github-actions[bot]`, o job falha e nada é contornado. Nesse caso, rode o fluxo manualmente ou ajuste a regra conscientemente.

### O que o `GITHUB_TOKEN` alcança

- REST público (`/users/{login}/repos`, `/repos/{owner}/{repo}/languages`): funciona com qualquer token, inclusive sem token.
- GraphQL `contributionCalendar`: a API exige autenticação. Com o token de instalação do Actions, a resposta é a visão pública do calendário. Isso ainda precisa ser confirmado na primeira execução real. Se o GitHub recusar a consulta, o job registra o aviso, mantém o último calendário válido e não pede permissões maiores.

### Ensaio somente leitura no PR (`Profile data check`)

O workflow `profile-data-check.yml` roda em pull requests que mexem em `scripts/`, `tests/` ou nos workflows, e também manualmente. Tem só `contents: read`, não envia artefato, não faz commit e termina conferindo que o checkout não mudou. Ele:

1. roda os testes;
2. busca o calendário pelo GraphQL com o `GITHUB_TOKEN`;
3. lê a página pública `https://github.com/users/<login>/contributions`, a mesma que um visitante sem login vê, e compara dia a dia;
4. renderiza os SVGs numa pasta temporária e valida;
5. escreve o resultado no resumo do job.

Se o GraphQL recusar o token do workflow, o job falha com a mensagem e nada é gravado. A decisão de usar outra fonte ou outra permissão fica com o dono do perfil; o workflow nunca amplia permissões sozinho. A página pública serve só para conferência; os gráficos publicados vêm da API.

### Contribuições privadas

O gerador usa só a agregação diária que o próprio GitHub publica no calendário do perfil. Se a opção “Private contributions” estiver ligada nas configurações, essa agregação já inclui contribuições privadas como contagem anônima; se estiver desligada, não inclui. O gerador não tenta separar públicas de privadas, não estima uma a partir da outra e não busca nomes, repositórios ou detalhes privados.

A API de eventos públicos (`/users/<login>/events/public`) **não** serve para isso e não é usada em nenhum cálculo. Pela [documentação](https://docs.github.com/en/rest/activity/events), ela traz no máximo 300 eventos dos últimos 30 dias, não é feita para uso em tempo real e pode atrasar de 30 s a 6 h. Também não corresponde às regras de contagem do calendário: commits feitos por outra pessoa, commits fora da branch padrão e repositórios bifurcados seguem regras próprias.

### Janela do calendário

São 52 semanas completas, de domingo a sábado, terminando no último sábado encerrado (UTC). O dia corrente nunca entra, então duas execuções na mesma semana com os mesmos dados geram bytes idênticos e nenhum commit. O número exibido é o de contribuições visíveis no calendário, como o GitHub conta: commits, pull requests, issues e revisões. Não são só commits.

## Primeira ativação

O README entregue não tem seção de atividade: o bloco entre os marcadores está vazio. Na primeira execução com calendário válido, o `publish` grava `assets/dynamic/` e preenche o bloco nos dois idiomas. Dados sintéticos nunca são aceitos pelo `apply` nem pelo `check`.

Ordem do bloco: o resumo em texto vem antes do gráfico 3D, logo abaixo há links para abrir o SVG em tamanho original (tema escuro e claro) e a explicação de como o total é contado fica no `<details>`, junto do calendário plano e das linguagens. Em telas de 360 a 390 px os rótulos internos do gráfico ficam com cerca de 5 px; por isso tudo o que importa (período, total, dia mais ativo e sequência) está no texto, e o link de tamanho original permite ampliar.

## Recuperar o último estado bom

1. Falha de coleta ou dado inválido: nada é trocado. Os arquivos atuais continuam valendo; veja o aviso no log do job.
2. Commit ruim já publicado: `git revert <sha>` do commit `chore(profile): refresh public activity data`. Não use reset nem force push.
3. Desativar a seção: esvazie o bloco entre os marcadores e apague `assets/dynamic/calendar.json`; o `check` passa a exigir o bloco vazio. Para parar as execuções, desative o workflow na aba Actions.

## Atualizar projetos

1. Confira o fato na fonte pública (repositório, loja ou estudo de caso).
2. Edite o texto nos dois READMEs e, se a imagem mudar, `scripts/profile_kit/content.py`.
3. Rode `python scripts/build_editorial.py`, `python scripts/check.py --online` e os testes.
4. Links para código usam permalink com SHA completo, para continuar provando o mesmo ponto depois de novos commits.
