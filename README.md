<p align="right"><strong>English</strong> · <a href="README.pt-BR.md">Português (Brasil)</a></p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/header-dark.svg">
  <img src="assets/editorial/header-light.svg" width="100%" alt="Marlon Santini, Senior Android Engineer. Kotlin, Jetpack Compose and Kotlin Multiplatform.">
</picture>

I'm Marlon Santini, a Senior Android Engineer in Recife, Brazil. I've been building for Android since 2012, these days in Kotlin and Jetpack Compose. At FingerFire, where I build my own products, I make PipocaClub: an app for remembering where you stopped in a show and lining up what to watch next.

**[Portfolio](https://fingerfire.com.br/en/marlon)** · **[Résumé (PDF)](https://fingerfire.com.br/cv/marlon-santini-resume.pdf)** · **[LinkedIn](https://www.linkedin.com/in/marlonsantini/)**

## PipocaClub

**Halfway through three shows, which episode comes next?** PipocaClub keeps a list of what you want to watch and follows each show episode by episode: the next one, how many you've seen, how many are left. It tells you when a new episode is out, and you can follow friends.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/pipocaclub-dark-en.svg">
  <img src="assets/editorial/pipocaclub-light-en.svg" width="100%" alt="PipocaClub illustration: the question “Where did I stop?” over a row of ten episodes of season 2. Five are watched, episode 6 is marked as next.">
</picture>

- **The KMP decision.** A Kotlin Multiplatform module holds only what is really shared: data models, the Ktor HTTP client, cache and repository contracts. The UI stays native, in Jetpack Compose with Material 3.
- **What it buys.** The data layer already compiles for Android and iOS targets, and the Android UI never bends to fit a shared screen layer. Screens read from a reactive Room cache over Firestore and follow changes on their own.
- **What ships today.** The app on Google Play is Android. The iOS targets are compile targets, not a released app. The web version at pipocaclub.com.br is its own JavaScript implementation that shares the account, not the Kotlin code.

**[Google Play](https://play.google.com/store/apps/details?id=br.com.fingerfire.pipocaclub.android)** · **[pipocaclub.com.br](https://pipocaclub.com.br/)** · **[Case study](https://fingerfire.com.br/en/projects/pipocaclub)**

## Selected code

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/views-to-compose-dark-en.svg">
  <img src="assets/editorial/views-to-compose-light-en.svg" width="100%" alt="Comparison between two of my public repositories. OverGuide uses Fragment, RecyclerView adapters and LiveData. ValoGuide, after its 2026 migration, uses composables, collectAsStateWithLifecycle and StateFlow. Both keep Koin, repositories and the same feature packages.">
</picture>

### [ValoGuide](https://github.com/marlonsantini/ValoGuide): from Views to Compose

A Valorant guide for agents, maps and weapons, built on the public Valorant API. It is not on Google Play.

- **Decision.** In 2026 I moved the UI from Fragments, RecyclerView adapters and ViewBinding to Jetpack Compose. MVVM, Koin and the repositories stayed; `LiveData` became `StateFlow`.
- **Proof.** The role filter is a derived property of immutable screen state, so the composable only renders it: [`AgentViewState.kt`](https://github.com/marlonsantini/ValoGuide/blob/717ab331f7ba843119dc5c2960b5043d5a0d7f44/app/src/main/java/fingerfire/com/valoguide/features/agents/ui/viewstate/AgentViewState.kt) · [migration commit](https://github.com/marlonsantini/ValoGuide/commit/e2cc9ef98581e691d807950aa2a651a2a6bc2e41)

### [OverGuide](https://github.com/marlonsantini/OverGuide): the Views baseline

An Overwatch guide for heroes, maps and patch notes. It is not on Google Play either.

- **Decision.** The same feature packages (`data`, `di`, `ui`) and Koin, still on Fragments, adapters and `LiveData`.
- **Proof.** Put [`HeroesViewModel.kt`](https://github.com/marlonsantini/OverGuide/blob/2a5291dab9e494aa8cbe0eda3c54d0b4463a334b/app/src/main/java/fingerfire/com/overguide/features/heroes/ui/HeroesViewModel.kt) next to [`AgentViewModel.kt`](https://github.com/marlonsantini/ValoGuide/blob/717ab331f7ba843119dc5c2960b5043d5a0d7f44/app/src/main/java/fingerfire/com/valoguide/features/agents/ui/AgentViewModel.kt): the repository call is the same; only the way state reaches the screen changes.

**Lab:** [Guilda do Código](https://fingerfire.com.br/en/projects/guilda-do-codigo), experimental. A local dashboard that turns tasks for AI agents into branches and pull requests, with a preview and a confirmation before every run.

## How I work

- **Tests where a mistake costs the most.** PipocaClub has JVM tests for local database migrations, account switching and status sync, and its Firestore security rules run against the emulator before release. [Architecture notes](https://fingerfire.com.br/en/projects/pipocaclub#arquitetura)
- **Releases behind gates.** GitHub Actions runs the unit tests, a lint gate and an R8 release build; Fastlane publishes to Google Play; Crashlytics follows the app in production. [Architecture notes](https://fingerfire.com.br/en/projects/pipocaclub#arquitetura)
- **Least privilege, same output every run.** This profile is drawn by small Python scripts with tests. The daily job collects with a read-only token; a separate step writes only an allowlist of files, and every action is pinned to a commit. [Workflow](.github/workflows/profile-data.yml) · [tests](tests)

<!-- activity:start -->
<!-- activity:end -->

## Contact

**[LinkedIn](https://www.linkedin.com/in/marlonsantini/)** · **[Professional page](https://fingerfire.com.br/en/marlon)** · **[Résumé (PDF, English)](https://fingerfire.com.br/cv/marlon-santini-resume.pdf)**

<sub>Art and charts are generated in this repository by [`scripts/`](scripts). How to update them: [docs/MAINTENANCE.md](docs/MAINTENANCE.md).</sub>
