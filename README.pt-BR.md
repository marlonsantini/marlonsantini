<p align="right"><a href="README.md">English</a> · <strong>Português (Brasil)</strong></p>

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/editorial/header-dark-static.svg">
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: light)" srcset="assets/editorial/header-light-static.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/header-dark.svg">
  <img src="assets/editorial/header-light.svg" width="100%" alt="Ilustração: o nome Marlon Santini ao lado de uma digital cujos sulcos sobem como uma chama.">
</picture>

Sou Marlon Santini, **engenheiro Android sênior** em Recife. Desenvolvo apps Android desde 2012. Na FingerFire, criei o PipocaClub e hoje trabalho nele com **Kotlin, Jetpack Compose e Kotlin Multiplatform**.

**[Portfólio](https://fingerfire.com.br/marlon)** · **[Currículo (PDF)](https://fingerfire.com.br/cv/marlon-santini-curriculo.pdf)** · **[LinkedIn](https://www.linkedin.com/in/marlonsantini/)**

## PipocaClub

Está acompanhando três séries ao mesmo tempo? O PipocaClub mostra qual episódio vem a seguir e avisa quando sai um novo.

**[Google Play](https://play.google.com/store/apps/details?id=br.com.fingerfire.pipocaclub.android)** · **[Web](https://pipocaclub.com.br/)** · **[Estudo de caso](https://fingerfire.com.br/projetos/pipocaclub)**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/pipocaclub-dark-pt-BR.svg">
  <img src="assets/editorial/pipocaclub-light-pt-BR.svg" width="640" alt="Ilustração: próximo episódio, temporada 2, episódio 6. Cinco de dez episódios foram vistos.">
</picture>

**Arquitetura.** Uso Kotlin Multiplatform para modelos de dados, comunicação com a API via Ktor, cache e contratos de repositório. No Android, a interface em Compose lê os dados do Room, que funciona como cache local dos dados do Firestore. [Notas de arquitetura](https://fingerfire.com.br/projetos/pipocaclub#arquitetura)

## Código em destaque

### [ValoGuide](https://github.com/marlonsantini/ValoGuide)

Em 2026, migrei este guia de Valorant de Views para Compose. Toque novamente na função selecionada para limpar o filtro. O ViewModel guarda a função selecionada e o estado da tela calcula quais agentes exibir a partir da lista completa.

- **2023:** Fragments, ViewBinding e LiveData.
- **2026:** Compose e StateFlow.
- **O que permaneceu:** MVVM, Koin e a separação dos repositórios.

[Estado do filtro](https://github.com/marlonsantini/ValoGuide/blob/717ab331f7ba843119dc5c2960b5043d5a0d7f44/app/src/main/java/fingerfire/com/valoguide/features/agents/ui/viewstate/AgentViewState.kt) · [ViewModel](https://github.com/marlonsantini/ValoGuide/blob/717ab331f7ba843119dc5c2960b5043d5a0d7f44/app/src/main/java/fingerfire/com/valoguide/features/agents/ui/AgentViewModel.kt) · [Migração](https://github.com/marlonsantini/ValoGuide/commit/e2cc9ef98581e691d807950aa2a651a2a6bc2e41)

### [OverGuide](https://github.com/marlonsantini/OverGuide)

Neste guia de Overwatch, um Fragment observa o LiveData do ViewModel. O código mostra como a lista de heróis e as falhas de requisição chegam à tela.

[ViewModel](https://github.com/marlonsantini/OverGuide/blob/2a5291dab9e494aa8cbe0eda3c54d0b4463a334b/app/src/main/java/fingerfire/com/overguide/features/heroes/ui/HeroesViewModel.kt) · [Estado da tela](https://github.com/marlonsantini/OverGuide/blob/2a5291dab9e494aa8cbe0eda3c54d0b4463a334b/app/src/main/java/fingerfire/com/overguide/features/heroes/ui/viewstate/HeroesViewState.kt)

**Laboratório:** [Guilda do Código](https://fingerfire.com.br/projetos/guilda-do-codigo), um painel local experimental que transforma tarefas para agentes de IA em branches e pull requests.

## Como trabalho

- **Integridade dos dados.** No PipocaClub, testo migrações do banco, troca de conta e sincronização do progresso.
- **Verificações de release.** Rodo testes automatizados, lint e a compilação de release com R8 antes de publicar com Fastlane.
- **Automação do perfil.** Scripts em Python geram as artes. O workflow separa a coleta de dados da publicação. [Workflow](.github/workflows/profile-data.yml) · [Testes](tests)

<!-- activity:start -->
## Atividade no GitHub

De 14 dez 2025 a 12 dez 2026: 1.481 contribuições visíveis no calendário, em 89 de 364 dias; dia mais ativo em 8 dez 2026, com 183; maior sequência de dias com atividade: 12.

<sub>Contadas pelo GitHub: commits, pull requests, issues e revisões. Atualizadas diariamente.</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dynamic/contributions-3d-dark-pt-BR.svg">
  <img src="assets/dynamic/contributions-3d-light-pt-BR.svg" width="100%" alt="Contribuições visíveis no meu calendário do GitHub, vista 3D: 14 dez 2025 – 12 dez 2026.">
</picture>

<sub>Gráfico em tamanho original: [tema escuro](assets/dynamic/contributions-3d-dark-pt-BR.svg) · [tema claro](assets/dynamic/contributions-3d-light-pt-BR.svg)</sub>

<details>
<summary>Como é contado, calendário plano e linguagens</summary>

<sub>O total cobre tudo o que o meu calendário público do GitHub mostra, não só commits. O período tem 52 semanas completas, de domingo a sábado, por isso pode diferir do número do último ano mostrado pelo GitHub. Quando as contribuições privadas estão ativadas nas configurações do perfil, o GitHub as inclui como contagem anônima. Os dados vêm da API oficial do GitHub.</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dynamic/contributions-2d-dark-pt-BR.svg">
  <img src="assets/dynamic/contributions-2d-light-pt-BR.svg" width="100%" alt="Contribuições visíveis no meu calendário do GitHub, vista plana: 14 dez 2025 – 12 dez 2026.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dynamic/languages-dark-pt-BR.svg">
  <img src="assets/dynamic/languages-light-pt-BR.svg" width="100%" alt="Linguagens nos meus repositórios públicos, por bytes de código">
</picture>

<sub>Bytes de código nos meus repositórios públicos próprios, como o GitHub informa. Descreve código público, não experiência nem tempo de trabalho.</sub>

</details>
<!-- activity:end -->

## Contato

**[LinkedIn](https://www.linkedin.com/in/marlonsantini/)** · **[Portfólio](https://fingerfire.com.br/marlon)**

<sub>As artes e os gráficos são gerados neste repositório pelos [`scripts/`](scripts). Como atualizar: [docs/MAINTENANCE.md](docs/MAINTENANCE.md).</sub>
