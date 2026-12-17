<p align="right"><strong>English</strong> · <a href="README.pt-BR.md">Português (Brasil)</a></p>

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/editorial/header-dark-static.svg">
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: light)" srcset="assets/editorial/header-light-static.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/header-dark.svg">
  <img src="assets/editorial/header-light.svg" width="100%" alt="Illustration: the name Marlon Santini beside a fingerprint whose ridges rise into a flame.">
</picture>

I'm Marlon Santini, a **Senior Android Engineer** based in Recife, Brazil. I've been building Android apps since 2012. At FingerFire, I build PipocaClub with **Kotlin, Jetpack Compose and Kotlin Multiplatform**.

**[Portfolio](https://fingerfire.com.br/en/marlon)** · **[Résumé (PDF)](https://fingerfire.com.br/cv/marlon-santini-resume.pdf)** · **[LinkedIn](https://www.linkedin.com/in/marlonsantini/)**

## PipocaClub

Watching three shows at once? PipocaClub keeps track of your next episode and lets you know when a new one comes out.

**[Google Play](https://play.google.com/store/apps/details?id=br.com.fingerfire.pipocaclub.android)** · **[Web](https://pipocaclub.com.br/)** · **[Case study](https://fingerfire.com.br/en/projects/pipocaclub)**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/pipocaclub-dark-en.svg">
  <img src="assets/editorial/pipocaclub-light-en.svg" width="640" alt="Illustration: up next, season 2 episode 6. Five of ten episodes are watched.">
</picture>

**Architecture.** I use Kotlin Multiplatform for data models, networking with Ktor, caching and repository contracts. On Android, the Compose UI reads from Room as the local cache syncs with Firestore. [Architecture notes](https://fingerfire.com.br/en/projects/pipocaclub#arquitetura)

## Selected code

### [ValoGuide](https://github.com/marlonsantini/ValoGuide)

I migrated this Valorant guide from Views to Compose in 2026. Tap the selected role again to clear the filter. The ViewModel stores the selected role, and the screen state derives the visible agents from the full list.

- **2023:** Fragments, ViewBinding and LiveData.
- **2026:** Compose and StateFlow.
- **Kept:** MVVM, Koin and the repositories.

[Filter state](https://github.com/marlonsantini/ValoGuide/blob/717ab331f7ba843119dc5c2960b5043d5a0d7f44/app/src/main/java/fingerfire/com/valoguide/features/agents/ui/viewstate/AgentViewState.kt) · [ViewModel](https://github.com/marlonsantini/ValoGuide/blob/717ab331f7ba843119dc5c2960b5043d5a0d7f44/app/src/main/java/fingerfire/com/valoguide/features/agents/ui/AgentViewModel.kt) · [Migration](https://github.com/marlonsantini/ValoGuide/commit/e2cc9ef98581e691d807950aa2a651a2a6bc2e41)

### [OverGuide](https://github.com/marlonsantini/OverGuide)

In this Overwatch guide, a Fragment observes LiveData from the ViewModel. The code shows how the hero list and request failures reach the UI.

[ViewModel](https://github.com/marlonsantini/OverGuide/blob/2a5291dab9e494aa8cbe0eda3c54d0b4463a334b/app/src/main/java/fingerfire/com/overguide/features/heroes/ui/HeroesViewModel.kt) · [View state](https://github.com/marlonsantini/OverGuide/blob/2a5291dab9e494aa8cbe0eda3c54d0b4463a334b/app/src/main/java/fingerfire/com/overguide/features/heroes/ui/viewstate/HeroesViewState.kt)

**Lab:** [Guilda do Código](https://fingerfire.com.br/en/projects/guilda-do-codigo), an experimental local dashboard that turns tasks for AI agents into branches and pull requests.

## How I work

- **Data integrity.** I test database migrations, account switching and watch progress sync in PipocaClub.
- **Release checks.** I use automated tests, lint and an R8 release build before publishing with Fastlane.
- **Profile automation.** Python scripts generate the artwork. The workflow separates data collection from publishing. [Workflow](.github/workflows/profile-data.yml) · [Tests](tests)

<!-- activity:start -->
## GitHub activity

From Dec 14, 2025 to Dec 12, 2026: 1,481 contributions visible on the calendar, on 89 of 364 days; busiest day Dec 8, 2026 with 183; longest run of active days: 12.

<sub>Counted by GitHub: commits, pull requests, issues and reviews. Updated daily.</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dynamic/contributions-3d-dark-en.svg">
  <img src="assets/dynamic/contributions-3d-light-en.svg" width="100%" alt="Contributions visible on my GitHub calendar, 3D view: Dec 14, 2025 – Dec 12, 2026.">
</picture>

<sub>Full-size chart: [dark theme](assets/dynamic/contributions-3d-dark-en.svg) · [light theme](assets/dynamic/contributions-3d-light-en.svg)</sub>

<details>
<summary>How it is counted, flat calendar and languages</summary>

<sub>The total covers everything my public GitHub calendar shows, not commits alone. The period is 52 complete weeks, Sunday to Saturday, so it can differ from GitHub's last-year figure. When private contributions are enabled in the profile settings, GitHub includes them as anonymous counts. The data comes from GitHub's official API.</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dynamic/contributions-2d-dark-en.svg">
  <img src="assets/dynamic/contributions-2d-light-en.svg" width="100%" alt="Contributions visible on my GitHub calendar, flat view: Dec 14, 2025 – Dec 12, 2026.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dynamic/languages-dark-en.svg">
  <img src="assets/dynamic/languages-light-en.svg" width="100%" alt="Languages in my public repositories, by bytes of code">
</picture>

<sub>Bytes of code in my own public repositories as reported by GitHub. It describes public code, not experience or time spent.</sub>

</details>
<!-- activity:end -->

## Contact

**[LinkedIn](https://www.linkedin.com/in/marlonsantini/)** · **[Portfolio](https://fingerfire.com.br/en/marlon)**

<sub>Art and charts are generated in this repository by [`scripts/`](scripts). How to update them: [docs/MAINTENANCE.md](docs/MAINTENANCE.md).</sub>
