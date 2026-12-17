"""Bilingual editorial content used inside the SVG art.

Only facts that have a public source belong here. Sources are noted next to
each block so they can be re-checked when something changes:

- Title and stack: fingerfire.com.br/marlon and the public résumé PDFs.
- PipocaClub: fingerfire.com.br/projetos/pipocaclub (case study of 2.1.4).

The README files carry the full text. Images repeat only short labels, so the
page still makes sense with images turned off.
"""

from __future__ import annotations

LANGS = ("en", "pt-BR")

NAME = "Marlon Santini"
ROLE = "Senior Android Engineer"
STACK = ("Kotlin", "Jetpack Compose", "Kotlin Multiplatform")

# The header shows only the name next to the fingerprint flame; role and stack
# are real text in the README, so they survive with images off and are read
# once by screen readers. The README alt text describes the illustration.
HEADER = {
    "title": NAME,
    "desc": "A fingerprint whose ridges rise into a flame, the FingerFire mark.",
    "en": {"alt": "Illustration: the name Marlon Santini beside a fingerprint whose ridges rise into a flame."},
    "pt-BR": {"alt": "Ilustração: o nome Marlon Santini ao lado de uma digital cujos sulcos sobem como uma chama."},
}

# The feature art answers the question asked in the README text: which episode
# is next. No screenshots, show names or ratings that could go stale.
FEATURE = {
    "en": {
        "kicker": "UP NEXT",
        "episode": "S2 E6",
        "progress": "5 of 10 watched",
        "alt": "Illustration: up next, season 2 episode 6. Five of ten episodes are watched.",
    },
    "pt-BR": {
        "kicker": "PRÓXIMO EPISÓDIO",
        "episode": "T2 E6",
        "progress": "5 de 10 vistos",
        "alt": "Ilustração: próximo episódio, temporada 2, episódio 6. Cinco de dez episódios foram vistos.",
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
