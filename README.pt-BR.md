<p align="right"><a href="README.md">English</a> · <strong>Português (Brasil)</strong></p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/header-dark.svg">
  <img src="assets/editorial/header-light.svg" width="100%" alt="Marlon Santini, Senior Android Engineer. Kotlin, Jetpack Compose e Kotlin Multiplatform.">
</picture>

Sou Marlon Santini, Senior Android Engineer, em Recife. Trabalho com Android desde 2012, hoje em Kotlin e Jetpack Compose. Na FingerFire, onde desenvolvo produtos próprios, faço o PipocaClub: um app para quem quer lembrar onde parou numa série e organizar o que vai assistir depois.

**[Portfólio](https://fingerfire.com.br/marlon)** · **[Currículo (PDF)](https://fingerfire.com.br/cv/marlon-santini-curriculo.pdf)** · **[LinkedIn](https://www.linkedin.com/in/marlonsantini/)**

## PipocaClub

**Três séries pela metade: qual episódio vem agora?** O PipocaClub guarda a lista do que você quer ver e acompanha cada série episódio a episódio: o próximo, quantos você já viu e quantos faltam. Ele avisa quando sai episódio novo, e dá para seguir amigos.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/pipocaclub-dark-pt-BR.svg">
  <img src="assets/editorial/pipocaclub-light-pt-BR.svg" width="100%" alt="Ilustração do PipocaClub: a pergunta “Onde eu parei?” sobre uma fileira com dez episódios da temporada 2. Cinco foram vistos e o episódio 6 aparece como próximo.">
</picture>

- **A decisão de KMP.** Um módulo Kotlin Multiplatform guarda só o que é de fato compartilhado: modelos de dados, o cliente HTTP em Ktor, cache e contratos de repositório. A interface continua nativa, em Jetpack Compose com Material 3.
- **O que isso rende.** A camada de dados já compila para alvos Android e iOS, e a interface Android não precisa se dobrar a uma camada de telas compartilhada. As telas leem de um cache reativo em Room sobre o Firestore e acompanham as mudanças sozinhas.
- **O que está publicado hoje.** O app na Google Play é Android. Os alvos iOS são alvos de compilação, não um app lançado. A versão web, em pipocaclub.com.br, tem implementação própria em JavaScript e compartilha a conta, não o código Kotlin.

**[Google Play](https://play.google.com/store/apps/details?id=br.com.fingerfire.pipocaclub.android)** · **[pipocaclub.com.br](https://pipocaclub.com.br/)** · **[Estudo de caso](https://fingerfire.com.br/projetos/pipocaclub)**

## Código selecionado

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/views-to-compose-dark-pt-BR.svg">
  <img src="assets/editorial/views-to-compose-light-pt-BR.svg" width="100%" alt="Comparação entre dois repositórios públicos meus. O OverGuide usa Fragment, adapters de RecyclerView e LiveData. O ValoGuide, depois da migração de 2026, usa composables, collectAsStateWithLifecycle e StateFlow. Os dois mantêm Koin, repositórios e os mesmos pacotes por funcionalidade.">
</picture>

### [ValoGuide](https://github.com/marlonsantini/ValoGuide): de Views para Compose

Guia de Valorant com agentes, mapas e armas, feito sobre a API pública do Valorant. Não está na Google Play.

- **Decisão.** Em 2026 migrei a interface de Fragments, adapters de RecyclerView e ViewBinding para Jetpack Compose. MVVM, Koin e os repositórios ficaram; `LiveData` virou `StateFlow`.
- **Prova.** O filtro por função é uma propriedade derivada do estado imutável da tela, e o composable só desenha: [`AgentViewState.kt`](https://github.com/marlonsantini/ValoGuide/blob/717ab331f7ba843119dc5c2960b5043d5a0d7f44/app/src/main/java/fingerfire/com/valoguide/features/agents/ui/viewstate/AgentViewState.kt) · [commit da migração](https://github.com/marlonsantini/ValoGuide/commit/e2cc9ef98581e691d807950aa2a651a2a6bc2e41)

### [OverGuide](https://github.com/marlonsantini/OverGuide): a base em Views

Guia de Overwatch com heróis, mapas e notas de atualização. Também não está na Google Play.

- **Decisão.** Os mesmos pacotes por funcionalidade (`data`, `di`, `ui`) e Koin, ainda com Fragments, adapters e `LiveData`.
- **Prova.** Compare [`HeroesViewModel.kt`](https://github.com/marlonsantini/OverGuide/blob/2a5291dab9e494aa8cbe0eda3c54d0b4463a334b/app/src/main/java/fingerfire/com/overguide/features/heroes/ui/HeroesViewModel.kt) com [`AgentViewModel.kt`](https://github.com/marlonsantini/ValoGuide/blob/717ab331f7ba843119dc5c2960b5043d5a0d7f44/app/src/main/java/fingerfire/com/valoguide/features/agents/ui/AgentViewModel.kt): a chamada ao repositório é a mesma; muda só o caminho do estado até a tela.

**Laboratório:** [Guilda do Código](https://fingerfire.com.br/projetos/guilda-do-codigo), experimental. Um painel local que transforma tarefas para agentes de IA em branches e pull requests, com prévia e confirmação antes de cada execução.

## Como trabalho

- **Testes onde o erro custa mais.** O PipocaClub tem testes na JVM para migrações do banco local, troca de conta e sincronização de status, e as regras de segurança do Firestore rodam no emulador antes de cada publicação. [Notas de arquitetura](https://fingerfire.com.br/projetos/pipocaclub#arquitetura)
- **Publicação com portões.** O GitHub Actions roda os testes unitários, um gate de lint e o build de release com R8; o Fastlane publica na Google Play; o Crashlytics acompanha o app em produção. [Notas de arquitetura](https://fingerfire.com.br/projetos/pipocaclub#arquitetura)
- **Menor privilégio, mesmo resultado a cada execução.** Este perfil é desenhado por scripts Python pequenos e testados. O job diário coleta com um token só de leitura; uma etapa separada grava apenas uma lista fechada de arquivos, e cada action fica fixada num commit. [Workflow](.github/workflows/profile-data.yml) · [testes](tests)

<!-- activity:start -->
<!-- activity:end -->

## Contato

**[LinkedIn](https://www.linkedin.com/in/marlonsantini/)** · **[Página profissional](https://fingerfire.com.br/marlon)** · **[Currículo (PDF, português)](https://fingerfire.com.br/cv/marlon-santini-curriculo.pdf)**

<sub>A arte e os gráficos são gerados neste repositório pelos [`scripts/`](scripts). Como atualizar: [docs/MAINTENANCE.md](docs/MAINTENANCE.md).</sub>
