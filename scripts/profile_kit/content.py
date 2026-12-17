"""Bilingual editorial content used inside the SVG art.

Only facts that have a public source belong here. Sources are noted next to
each block so they can be re-checked when something changes:

- Title and stack: fingerfire.com.br/marlon and the public résumé PDFs.
- PipocaClub: fingerfire.com.br/projetos/pipocaclub (case study of 2.1.4).
- ValoGuide / OverGuide: the public repositories on GitHub.

The README files carry the full text. Images repeat only short labels, so the
page still makes sense with images turned off.
"""

from __future__ import annotations

LANGS = ("en", "pt-BR")

NAME = "Marlon Santini"
ROLE = "Senior Android Engineer"
STACK = ("Kotlin", "Jetpack Compose", "Kotlin Multiplatform")

HEADER = {
    "en": {
        "alt": "Marlon Santini, Senior Android Engineer. Kotlin, Jetpack Compose and Kotlin Multiplatform.",
    },
    "pt-BR": {
        "alt": "Marlon Santini, Senior Android Engineer. Kotlin, Jetpack Compose e Kotlin Multiplatform.",
    },
}

# The feature art shows the user's problem, not the app UI: no screenshots,
# no show names, no rating scale that could go stale.
FEATURE = {
    "en": {
        "kicker": "PIPOCACLUB",
        "question": "Where did I stop?",
        "season": "Season 2",
        "next": "next",
        "seen": "5 watched · 5 to go",
        "alt": (
            "PipocaClub illustration: the question “Where did I stop?” over a row of ten "
            "episodes of season 2. Five are watched, episode 6 is marked as next."
        ),
    },
    "pt-BR": {
        "kicker": "PIPOCACLUB",
        "question": "Onde eu parei?",
        "season": "Temporada 2",
        "next": "próximo",
        "seen": "5 vistos · faltam 5",
        "alt": (
            "Ilustração do PipocaClub: a pergunta “Onde eu parei?” sobre uma fileira com dez "
            "episódios da temporada 2. Cinco foram vistos e o episódio 6 aparece como próximo."
        ),
    },
}

# Identifiers are code, so they are not translated. Only the labels are.
COMPARE = {
    "left": {"repo": "OverGuide", "items": ("Fragment", "RecyclerView.Adapter", "LiveData")},
    "right": {"repo": "ValoGuide", "items": ("@Composable", "collectAsStateWithLifecycle", "StateFlow")},
    "shared": ("Koin", "Repository", "feature/{data,di,ui}"),
    "en": {
        "left_tag": "Views",
        "right_tag": "Compose · 2026",
        "shared": "kept",
        "alt": (
            "Comparison between two of my public repositories. OverGuide uses Fragment, "
            "RecyclerView adapters and LiveData. ValoGuide, after its 2026 migration, uses "
            "composables, collectAsStateWithLifecycle and StateFlow. Both keep Koin, "
            "repositories and the same feature packages."
        ),
    },
    "pt-BR": {
        "left_tag": "Views",
        "right_tag": "Compose · 2026",
        "shared": "mantido",
        "alt": (
            "Comparação entre dois repositórios públicos meus. O OverGuide usa Fragment, "
            "adapters de RecyclerView e LiveData. O ValoGuide, depois da migração de 2026, usa "
            "composables, collectAsStateWithLifecycle e StateFlow. Os dois mantêm Koin, "
            "repositórios e os mesmos pacotes por funcionalidade."
        ),
    },
}

# Labels for the data-driven charts.
CHARTS = {
    "en": {
        "months": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
        "weekdays": ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"),
        "calendar_title": "Contributions visible on my GitHub calendar",
        "older": "older",
        "newer": "newer",
        "less": "less",
        "more": "more",
        "peak": "peak",
        "langs_title": "Languages in my public repositories, by bytes of code",
        "langs_note": "Own public repos only; forks and this profile repo excluded.",
        "synthetic": "SYNTHETIC DATA · LOCAL PREVIEW ONLY",
    },
    "pt-BR": {
        "months": ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"),
        "weekdays": ("dom", "seg", "ter", "qua", "qui", "sex", "sáb"),
        "calendar_title": "Contribuições visíveis no meu calendário do GitHub",
        "older": "mais antigo",
        "newer": "mais recente",
        "less": "menos",
        "more": "mais",
        "peak": "pico",
        "langs_title": "Linguagens nos meus repositórios públicos, por bytes de código",
        "langs_note": "Só repositórios públicos próprios; forks e este repositório de perfil ficam fora.",
        "synthetic": "DADOS SINTÉTICOS · SÓ PRÉVIA LOCAL",
    },
}
