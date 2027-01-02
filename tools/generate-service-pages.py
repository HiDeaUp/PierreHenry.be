"""Generate the public English and French service pages from reviewed content."""
from html import escape
from pathlib import Path
import json
import re
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.pierrehenry.be/"
PERSON = BASE + "#person"

# Each pair covers the same service or case in both languages.
PAGES = [
    {
        "slug": "contract-engineering",
        "en": {
            "title": "Software Engineering Contractor in New Zealand and the Pacific",
            "summary": "I help teams resolve difficult software and infrastructure problems, deliver changes and build the skills to maintain them. I work from Wellington and can travel for agreed engagements.",
            "sections": [
                ("When to bring me in", "If a release is stuck, a production service is unreliable or your team needs an experienced engineer to own a difficult change, I can investigate the system and agree on a practical plan with your team. I work across TypeScript, PHP, Node.js, AWS and Terraform."),
                ("Where I can work", "I am based in New Zealand and can work remotely with teams in Australia, Fiji, New Caledonia, Singapore and the wider Pacific. Onsite work or relocation can be discussed where the company covers agreed travel, accommodation and related costs. Work authorisation and local contract terms need to be confirmed."),
                ("How an engagement starts", "Send the symptoms, business impact, stack and access constraints. I can propose a focused assessment, a scoped delivery or an embedded contract. I work at a senior consulting level and quote for the scope and responsibility involved."),
            ],
        },
        "fr": {
            "title": "Ingénieur logiciel indépendant en Nouvelle-Zélande et dans le Pacifique",
            "summary": "J’aide les équipes à résoudre des problèmes logiciels et d’infrastructure, à livrer les corrections et à développer les compétences nécessaires pour les maintenir. Je travaille depuis Wellington et peux me déplacer pour une mission convenue.",
            "sections": [
                ("Quand faire appel à moi", "Si une mise en production est bloquée, qu’un service manque de fiabilité ou que votre équipe a besoin d’un ingénieur expérimenté pour piloter un changement difficile, je peux analyser le système et définir un plan avec vous. Je travaille notamment avec TypeScript, PHP, Node.js, AWS et Terraform."),
                ("Où je peux intervenir", "Basé en Nouvelle-Zélande, je peux travailler à distance avec des équipes en Australie, aux Fidji, en Nouvelle-Calédonie, à Singapour et dans le Pacifique. Une intervention sur place ou une installation peut être envisagée si l’entreprise couvre les frais de voyage, de logement et les coûts convenus. Les droits de travail et les conditions locales restent à vérifier."),
                ("Comment démarrer", "Envoyez les symptômes, l’impact métier, les technologies et les contraintes d’accès. Je peux proposer un diagnostic, une mission définie ou un accompagnement intégré à l’équipe. Mes honoraires correspondent à une prestation de conseil senior et aux responsabilités convenues."),
            ],
        },
    },
    {
        "slug": "production-troubleshooting",
        "en": {
            "title": "Production Software Troubleshooting and Recovery",
            "summary": "When a website, API or production workflow fails, I help identify the cause, restore service safely and leave your team with a clear recovery plan.",
            "sections": [
                ("Problems I investigate", "Slow or failing APIs, broken integrations, ordering failures, deployment regressions and legacy code that is hard to change. I work across application code, databases and cloud infrastructure."),
                ("What happens first", "Share the error, when it started and the affected users. I can often form an initial hypothesis quickly once I have useful access to logs and recent changes. The time to confirm and fix a fault depends on the system and available evidence."),
                ("What you receive", "We agree on the safest next action, verify the change against the failure and document the cause, remaining risks and follow-up work. For larger incidents I can scope a production risk sprint."),
            ],
        },
        "fr": {
            "title": "Diagnostic et rétablissement des logiciels en production",
            "summary": "Quand un site, une API ou un processus de production tombe en panne, je vous aide à trouver la cause, à rétablir le service et à préparer la suite.",
            "sections": [
                ("Les problèmes que j’analyse", "API lentes ou indisponibles, intégrations cassées, échecs de commande, régressions après déploiement et code ancien difficile à modifier. J’interviens sur le code, les bases de données et l’infrastructure cloud."),
                ("La première étape", "Partagez l’erreur, sa date d’apparition et les utilisateurs concernés. Avec les journaux et les changements récents, je peux souvent formuler rapidement une hypothèse. Le délai de correction dépend des éléments disponibles."),
                ("Ce que vous obtenez", "Nous choisissons une action sûre, vérifions la correction et documentons la cause, les risques et les suites. Pour un incident complexe, je peux définir une mission de diagnostic."),
            ],
        },
    },
    {
        "slug": "cloud-infrastructure",
        "en": {
            "title": "AWS and Terraform Infrastructure Engineering",
            "summary": "I help teams make cloud infrastructure and deployment workflows easier to operate, review and recover.",
            "sections": [
                ("Cloud and delivery", "I work with AWS services including ECS, Lambda, RDS, S3 and CloudFront, plus Terraform, Docker and GitHub Actions. The right changes depend on your architecture and operating constraints."),
                ("Typical work", "Review infrastructure changes, investigate deployment failures, improve access boundaries and make recovery steps visible. I can also connect application problems to database and infrastructure behaviour."),
                ("Deliverables", "A scoped engagement can include reviewed infrastructure code, deployment checks and a handover with the decisions and recovery steps your team needs."),
            ],
        },
        "fr": {
            "title": "Ingénierie cloud AWS et Terraform",
            "summary": "J’aide les équipes à rendre leur infrastructure cloud et leurs déploiements plus simples à exploiter, à vérifier et à rétablir.",
            "sections": [
                ("Cloud et livraison", "Je travaille avec AWS, notamment ECS, Lambda, RDS, S3 et CloudFront, ainsi qu’avec Terraform, Docker et GitHub Actions. Les changements dépendent de votre architecture et de vos contraintes."),
                ("Interventions courantes", "Examiner les changements d’infrastructure, diagnostiquer les échecs de déploiement, améliorer les droits d’accès et rendre les étapes de reprise explicites. Je peux aussi relier les problèmes applicatifs au comportement des bases de données et du cloud."),
                ("Livrables", "Une mission définie peut inclure du code d’infrastructure revu, des vérifications de déploiement et une transmission des décisions et procédures de reprise."),
            ],
        },
    },
    {
        "slug": "engineering-mentoring",
        "en": {
            "title": "Software Engineering Training and Team Mentoring",
            "summary": "I help engineering teams build practical skills through code reviews, pairing, workshops and hands-on work in their own systems.",
            "sections": [
                ("What we can cover", "TypeScript, PHP, Node.js, React, testing, AWS, Terraform and software design. We can work on a real codebase, from understanding a failing test to reviewing a deployment change."),
                ("Teaching experience", "I have recorded four Udemy courses and hundreds of YouTube screencasts. My public courses and videos show how I explain technical ideas with examples."),
                ("An engagement", "Tell me the team’s experience, the skills they need and the constraints on their time. We can agree on a workshop or ongoing mentoring with practical exercises and a handover."),
            ],
        },
        "fr": {
            "title": "Formation et mentorat des équipes d’ingénierie logicielle",
            "summary": "J’aide les équipes à développer des compétences pratiques grâce à des revues de code, du travail en binôme et des ateliers sur leurs propres systèmes.",
            "sections": [
                ("Sujets possibles", "TypeScript, PHP, Node.js, React, les tests, AWS, Terraform et la conception logicielle. Nous pouvons travailler sur votre code, comprendre un test qui échoue ou examiner un changement de déploiement."),
                ("Expérience pédagogique", "J’ai enregistré quatre cours Udemy et des centaines de tutoriels vidéo sur YouTube. Mes cours et vidéos publics montrent comment j’explique les concepts avec des exemples."),
                ("Organiser une formation", "Indiquez le niveau de l’équipe, les compétences recherchées et le temps disponible. Nous pouvons définir un atelier ou un mentorat régulier avec des exercices pratiques."),
            ],
        },
    },
    {
        "slug": "case-ordering-reliability",
        "en": {
            "title": "Case Study · Improving Online Ordering Reliability",
            "summary": "At Zambrero, I worked on production ordering reliability across application code, AWS, caching and SQL.",
            "sections": [
                ("The problem", "Online ordering incidents interrupted a customer facing workflow. Finding the cause required looking across the application and its supporting systems."),
                ("The work", "I investigated AWS behaviour, caching, SQL queries and indexes alongside the existing Pronto 4GL integration. The work involved changes across those layers."),
                ("The outcome", "The work helped reduce recurring online ordering incidents from about eight a week to zero. A new incident needs its own investigation."),
                ("What to check in a similar incident", "Start with the failing customer journey and the time of the failure. Compare application errors with cache behaviour, database queries and integration responses. Use the evidence to narrow the next check before changing production."),
            ],
        },
        "fr": {
            "title": "Étude de cas · Fiabilité des commandes en ligne",
            "summary": "Chez Zambrero, j’ai travaillé sur la fiabilité des commandes en production, du code applicatif à AWS, au cache et à SQL.",
            "sections": [
                ("Le problème", "Des incidents interrompaient le parcours de commande. Pour en trouver la cause, il fallait examiner l’application et les systèmes qui la soutenaient."),
                ("Le travail", "J’ai étudié le comportement d’AWS, du cache, des requêtes SQL et des index, ainsi que l’intégration Pronto 4GL existante. Les corrections ont concerné plusieurs couches."),
                ("Le résultat", "Les corrections ont contribué à faire passer les incidents récurrents de commande d’environ huit par semaine à zéro. Chaque nouvel incident demande son propre diagnostic."),
                ("Que vérifier lors d’un incident similaire ?", "Partez du parcours en échec et de l’heure de l’incident. Comparez les erreurs applicatives avec le comportement du cache, les requêtes et les réponses de l’intégration. Ces éléments permettent de choisir la prochaine vérification avant de modifier la production."),
            ],
        },
    },
    {
        "slug": "case-cloud-healthcare",
        "en": {
            "title": "Case Study · Building a Healthcare Platform on AWS",
            "summary": "At FIG Health, I worked on a healthcare platform spanning mobile apps, patient portals, backend APIs and cloud infrastructure.",
            "sections": [
                ("The scope", "The platform included clinical records, notes, prescriptions and referrals, with patient permissions and audit history. The work covered architecture through production delivery."),
                ("Engineering decisions", "I used Terraform and AWS services for infrastructure, with GitHub Actions for delivery. The system included access controls and encryption. AI workflows used practitioner review and escalation."),
                ("What this demonstrates", "The work combined product delivery with the operational requirements of healthcare software. The public project summary excludes patient data and internal implementation details."),
                ("Questions for a similar platform", "Which roles can access each record, and how will access be audited? Where a workflow uses AI, define what a practitioner reviews and how an uncertain result is escalated. These questions help set the scope of an architecture review."),
            ],
        },
        "fr": {
            "title": "Étude de cas · Plateforme de santé sur AWS",
            "summary": "Chez FIG Health, j’ai travaillé sur une plateforme de santé comprenant des applications mobiles, des portails patients, des API et une infrastructure cloud.",
            "sections": [
                ("Le périmètre", "La plateforme comprenait les dossiers cliniques, les notes, les prescriptions et les demandes de référence, avec des permissions et un historique d’audit. Le travail allait de l’architecture à la production."),
                ("Les choix techniques", "J’ai utilisé Terraform et AWS pour l’infrastructure, avec GitHub Actions pour la livraison. Le système comprenait des contrôles d’accès et du chiffrement. Les parcours IA prévoyaient une revue par un praticien."),
                ("Ce que ce travail montre", "La mission associait la livraison produit aux contraintes d’exploitation des logiciels de santé. Ce résumé public ne contient aucune donnée de patient."),
                ("Questions pour une plateforme similaire", "Quels rôles peuvent accéder à chaque dossier et comment tracer les accès ? Pour un parcours utilisant l’IA, définissez ce que le praticien vérifie et comment transmettre un résultat incertain. Ces questions aident à cadrer la revue d’architecture."),
            ],
        },
    },
    {
        "slug": "hiring-software-contractor",
        "kind": "guide",
        "en": {
            "title": "Hiring a Senior Software Contractor for a Blocked Release",
            "summary": "A practical guide for engineering managers deciding how to bring in a senior contractor when a release is blocked, an integration is failing or the team needs technical ownership.",
            "sections": [
                ("Start with the impact", "Write down the affected user journey, when it last worked and what is at risk if it stays blocked. Share a redacted error, recent changes and checks already made. Identify who can make decisions and what access can safely be provided."),
                ("Choose the right first step", "If the cause is unclear, a time-boxed investigation can establish evidence and options. If the change and acceptance criteria are clear, a scoped milestone may fit. If priorities will evolve and your team needs ongoing technical ownership, discuss an embedded contract and review capacity regularly."),
                ("Ask for evidence you can inspect", "Ask a contractor to explain a comparable decision, the alternatives considered and how the change was verified. My ordering case describes a production investigation, while the public pH7Builder repository shows how I maintain a long-running PHP platform. ToucanDB shows my work on local search and retrieval. I keep confidential system details private."),
                ("Agree on the working terms", "Set the scope, exclusions, fee, payment schedule, decision owner and handover in writing. For onsite work from New Zealand, agree on travel, accommodation and related expenses in advance. Work authorisation and local contracting requirements need to be checked for the destination."),
                ("Define what good looks like", "For a failing checkout, for example, agree on a test that reproduces the failure and a way to verify the fix without risking live orders. An initial hypothesis can be quick when evidence is available; a safe recovery depends on the system. Ask for a short handover covering what changed, how to verify it and what remains open."),
            ],
        },
        "fr": {
            "title": "Recruter un ingénieur logiciel indépendant pour débloquer une livraison",
            "summary": "Un guide pratique pour les responsables techniques qui cherchent un ingénieur senior lorsqu’une livraison est bloquée, qu’une intégration échoue ou qu’une équipe a besoin de direction technique.",
            "sections": [
                ("Commencer par l’impact", "Notez le parcours utilisateur touché, la dernière date de fonctionnement et les risques si le problème persiste. Partagez une erreur anonymisée, les changements récents et les vérifications déjà faites. Identifiez la personne qui décide et les accès qui peuvent être accordés en sécurité."),
                ("Choisir la première étape", "Si la cause est inconnue, un diagnostic limité dans le temps permet de comparer les options. Si le changement et les critères d’acceptation sont clairs, un jalon défini peut convenir. Si les priorités évoluent et que l’équipe a besoin d’un responsable technique, discutons d’une mission intégrée et de sa capacité."),
                ("Demander des éléments vérifiables", "Demandez à l’ingénieur d’expliquer une décision comparable, les options étudiées et la manière de vérifier le changement. Mon étude sur les commandes présente une investigation en production. Le dépôt public pH7Builder montre la maintenance d’une plateforme PHP sur la durée. ToucanDB présente mon travail sur la recherche locale. Je garde les détails confidentiels privés."),
                ("Convenir des conditions", "Mettez par écrit le périmètre, les exclusions, les honoraires, le calendrier de paiement, le responsable des décisions et la transmission. Pour une intervention sur place depuis la Nouvelle-Zélande, convenez à l’avance des frais de voyage, de logement et des dépenses associées. Vérifiez les droits de travail et les conditions locales."),
                ("Définir un résultat vérifiable", "Pour une commande qui échoue, convenez par exemple d’un test qui reproduit la panne et d’une vérification de la correction sans risquer les commandes réelles. Une première hypothèse peut venir vite si les éléments sont disponibles. Le rétablissement dépend du système. Prévoyez une transmission courte sur les changements, leur vérification et les points ouverts."),
            ],
        },
    },
]

# Questions and evidence are specific to the service a client is evaluating.
SCOPING = {
    "contract-engineering": {
        "en": ("What to share before a contract", "Tell me which system or milestone needs an owner, the team’s availability, the expected duration and any onsite requirements. I’ll confirm responsibilities and capacity before quoting. Travel and accommodation require a separate agreement.", "Ordering reliability shows cross-system investigation. The healthcare case shows delivery across apps, APIs and cloud infrastructure."),
        "fr": ("Informations utiles avant une mission", "Indiquez le système ou le jalon à prendre en charge, la disponibilité de l’équipe, la durée envisagée et les besoins sur place. Je confirme les responsabilités et la capacité avant de chiffrer. Les déplacements et le logement font l’objet d’un accord séparé.", "Le cas des commandes illustre le diagnostic entre plusieurs systèmes. Le cas santé montre la livraison d’applications, d’API et d’infrastructure cloud."),
    },
    "production-troubleshooting": {
        "en": ("What to share for a diagnosis", "Include when the failure started, who is affected, a redacted error or log excerpt and recent changes. I’ll scope the investigation and agree on access before quoting. An initial hypothesis can be quick when evidence is available, but the recovery time depends on the cause.", "The ordering case describes how application, cache, SQL and cloud behaviour were investigated together."),
        "fr": ("Informations utiles pour le diagnostic", "Indiquez le début de la panne, les utilisateurs touchés, un extrait d’erreur anonymisé et les changements récents. Je définis le diagnostic et les accès avant de chiffrer. Une première hypothèse peut être rapide si les éléments sont disponibles. Le délai de rétablissement dépend de la cause.", "Le cas des commandes décrit l’analyse conjointe de l’application, du cache, de SQL et du cloud."),
    },
    "cloud-infrastructure": {
        "en": ("What to share for an infrastructure review", "Describe the environment, deployment process, failure or change you have in mind, and access restrictions. We’ll agree on the environments, checks and handover before I quote. Please share redacted details only at this stage.", "The healthcare case explains the AWS and Terraform delivery decisions and the access controls used in a sensitive workflow."),
        "fr": ("Informations utiles pour une revue cloud", "Décrivez l’environnement, le déploiement, la panne ou le changement envisagé et les restrictions d’accès. Nous conviendrons des environnements, des vérifications et de la transmission avant le devis. Partagez uniquement des éléments anonymisés à ce stade.", "Le cas santé présente les choix AWS et Terraform ainsi que les contrôles d’accès d’un parcours sensible."),
    },
    "engineering-mentoring": {
        "en": ("What to share for team training", "Tell me the team size, current experience, topics and time available. We’ll agree on a practical exercise and whether a workshop or ongoing pairing fits. The quote depends on preparation, session time and follow-up.", "The public courses and tutorials let you review how I explain engineering concepts before arranging a session."),
        "fr": ("Informations utiles pour une formation", "Indiquez la taille de l’équipe, son expérience, les sujets et le temps disponible. Nous choisirons un exercice pratique et un atelier ou du travail en binôme. Le devis dépend de la préparation, des séances et du suivi.", "Les cours et tutoriels publics permettent de voir comment j’explique les concepts avant d’organiser une séance."),
    },
}

def filename(page, lang):
    return page["slug"] + ("-fr" if lang == "fr" else "") + ".html"

def enquiry_link(slug, lang):
    """Keep enquiries specific to the page without collecting data on the site."""
    subjects = {
        "contract-engineering": ("Contract engineering enquiry", "Demande de mission d’ingénierie"),
        "production-troubleshooting": ("Production troubleshooting enquiry", "Demande de diagnostic en production"),
        "cloud-infrastructure": ("AWS and Terraform enquiry", "Demande AWS et Terraform"),
        "engineering-mentoring": ("Team training enquiry", "Demande de formation d’équipe"),
        "case-ordering-reliability": ("Ordering reliability enquiry", "Demande sur la fiabilité des commandes"),
        "case-cloud-healthcare": ("Healthcare architecture enquiry", "Demande sur une architecture de santé"),
        "hiring-software-contractor": ("Senior software contractor enquiry", "Demande de mission d’ingénierie senior"),
    }
    fr = lang == "fr"
    subject = subjects.get(slug, ("Engineering enquiry", "Demande de mission"))[int(fr)]
    questions = {
        "case-ordering-reliability": (
            "Affected ordering journey and symptoms:\nWhen failures occur and who is affected:\nChecks already completed:",
            "Parcours de commande et symptômes :\nFréquence et utilisateurs touchés :\nVérifications déjà effectuées :"),
        "case-cloud-healthcare": (
            "Product and workflow to review:\nAccess or audit requirements:\nDecision needed and timing:",
            "Produit et parcours à examiner :\nContraintes d’accès ou d’audit :\nDécision attendue et échéance :"),
        "contract-engineering": (
            "System or milestone:\nResponsibilities and team capacity:\nExpected duration and location:",
            "Système ou jalon :\nResponsabilités et disponibilité de l’équipe :\nDurée et lieu envisagés :"),
        "production-troubleshooting": (
            "Symptoms and when they started:\nUsers affected and business impact:\nRecent changes or redacted evidence:",
            "Symptômes et date d’apparition :\nUtilisateurs touchés et impact métier :\nChangements récents ou éléments anonymisés :"),
        "cloud-infrastructure": (
            "Environment and deployment process:\nProblem or planned change:\nAccess restrictions:",
            "Environnement et déploiement :\nProblème ou changement prévu :\nRestrictions d’accès :"),
        "engineering-mentoring": (
            "Team size and current experience:\nSkills to develop:\nTime available:",
            "Taille et expérience de l’équipe :\nCompétences à développer :\nTemps disponible :"),
    }
    detail = questions.get(slug, (
        "Problem and impact:\nDesired outcome:\nTiming and constraints:",
        "Problème et impact :\nRésultat souhaité :\nÉchéance et contraintes :",
    ))[int(fr)]
    greeting = "Bonjour Pierre-Henry,\n\nÉquipe ou entreprise :\n" if fr else "Hi Pierre-Henry,\n\nTeam or company:\n"
    body = greeting + detail + "\n"
    return "mailto:pierre@pierrehenry.dev?subject=" + quote(subject) + "&amp;body=" + quote(body)

EVIDENCE = {
    "contract-engineering": ("case-ordering-reliability", "case-cloud-healthcare"),
    "production-troubleshooting": ("case-ordering-reliability",),
    "cloud-infrastructure": ("case-cloud-healthcare",),
    "engineering-mentoring": (),
    "case-ordering-reliability": ("production-troubleshooting",),
    "case-cloud-healthcare": ("cloud-infrastructure",),
    "hiring-software-contractor": ("contract-engineering", "production-troubleshooting", "case-ordering-reliability"),
}

def evidence_links(slug, lang):
    """Connect each offer to the most relevant existing evidence."""
    fr = lang == "fr"
    pages = {p["slug"]: p for p in PAGES}
    items = []
    for target in EVIDENCE[slug]:
        page = pages[target]
        items.append(f'<li><a href="./{filename(page, lang)}">{escape(page[lang]["title"])}</a></li>')
    if slug == "engineering-mentoring":
        items.append('<li><a href="https://www.udemy.com/user/pierresoria/">' +
                     ("Cours de génie logiciel sur Udemy" if fr else "Software engineering courses on Udemy") + '</a></li>')
        items.append('<li><a href="https://www.youtube.com/@pH7Programming/videos">' +
                     ("Tutoriels techniques sur YouTube" if fr else "Technical tutorials on YouTube") + '</a></li>')
    if slug == "hiring-software-contractor":
        items.append('<li><a href="./' + ('projets-ingenierie.html' if fr else 'engineering-assets.html') + '">' +
                     ("Projets publics, dont pH7Builder et ToucanDB" if fr else "Public projects, including pH7Builder and ToucanDB") + '</a></li>')
    return (f'<section><h2>{"Exemples et ressources" if fr else "Relevant work and resources"}</h2>'
            f'<ul class="deliverable-list">{"".join(items)}</ul></section>')

def render(page, lang):
    content = page[lang]
    title = escape(content["title"])
    summary = escape(content["summary"])
    url = BASE + filename(page, lang)
    image = BASE + "static/img/og-pierre-henry-soria-v2.jpg"
    fr = lang == "fr"
    home = "Accueil" if fr else "Home"
    services = "Missions" if fr else "Services"
    contact = "Discuter de votre projet" if fr else "Discuss your project"
    sections = "\n".join(f"<section><h2>{escape(h)}</h2><p>{escape(p)}</p></section>" for h, p in content["sections"])
    evidence = EVIDENCE[page["slug"]]
    related = "\n".join(
        f'<li><a href="./{filename(p, lang)}">{escape(p[lang]["title"])}</a></li>'
        for p in PAGES if p is not page and p["slug"] not in evidence
        and (p.get("kind") != "guide" or page["slug"] in ("contract-engineering", "production-troubleshooting"))
    )
    sources = ""
    if page["slug"].startswith("case-"):
        label = "Voir les projets publics" if fr else "Explore public engineering projects"
        target = "projets-ingenierie.html" if fr else "engineering-assets.html"
        sources = f'<p><a href="./{target}">{label}</a></p>'
    schema = {
        "@context": "https://schema.org",
        "@type": "WebPage" if page.get("kind") == "guide" else "Article" if page["slug"].startswith("case-") else "Service",
        "@id": url + "#page", "url": url, "name": content["title"],
        "description": content["summary"],
    }
    if page["slug"].startswith("case-"):
        schema["@type"] = "Article"
        schema["author"] = {"@id": PERSON, "@type": "Person", "name": "Pierre-Henry Soria",
                            "url": "https://pierrehenry.dev/"}
        schema["inLanguage"] = lang
    elif page.get("kind") == "guide":
        schema["author"] = {"@id": PERSON, "@type": "Person", "name": "Pierre-Henry Soria",
                            "url": "https://pierrehenry.dev/"}
        schema["inLanguage"] = lang
    else:
        schema["provider"] = {"@id": PERSON}
        schema["serviceType"] = content["title"]
        schema["url"] = url
    alternate = "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="{BASE + filename(page, target)}" />'
        for code, target in [("en", "en"), ("fr", "fr"), ("x-default", "en")]
    )
    nav = "\n".join(
        f'<a href="./{filename(p, lang)}">{escape(label)}</a>'
        for p, label in [(PAGES[0], services), (PAGES[1], "Diagnostic" if fr else "Troubleshooting"),
                         (PAGES[3], "Formation" if fr else "Training")]
    )
    scope = SCOPING.get(page["slug"], {}).get(lang)
    scope_section = ""
    if scope:
        heading, description, proof = map(escape, scope)
        targets = EVIDENCE[page["slug"]]
        if page["slug"] == "contract-engineering":
            ordering = "Lire le cas sur la fiabilité des commandes" if fr else "Read the ordering reliability case"
            healthcare = "Lire le cas sur la plateforme de santé" if fr else "Read the healthcare platform case"
            proof = (f'<a href="./case-ordering-reliability{"-fr" if fr else ""}.html">{ordering}</a> · '
                     f'<a href="./case-cloud-healthcare{"-fr" if fr else ""}.html">{healthcare}</a>')
        elif targets:
            first = next(p for p in PAGES if p["slug"] == targets[0])
            proof = f'<a href="./{filename(first, lang)}">{proof}</a>'
        else:
            proof = f'<a href="https://www.udemy.com/user/pierresoria/">{proof}</a>'
        scope_section = (f"<section><h2>{heading}</h2><p>{description}</p>"
                         f"<p>{proof}</p></section>")
    partner_section = ""
    if page["slug"] == "contract-engineering":
        heading = "Pour les agences et cabinets" if fr else "For agencies and consultancies"
        description = ("Pour renforcer une équipe sur une livraison client, consultez les modalités de collaboration."
                       if fr else "If you need extra engineering capacity for a client delivery, see how I work with agencies.")
        label = "Voir la collaboration en agence" if fr else "See agency collaboration details"
        target = "conseil-ingenierie.html#agence-title" if fr else "work-with-me.html#agency-title"
        partner_section = (f'<section><h2>{heading}</h2><p>{description} '
                           f'<a href="./{target}">{label}</a>.</p></section>')
    return f'''<!DOCTYPE html>
<html lang="{"fr" if fr else "en-NZ"}">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{title} | Pierre-Henry Soria</title>
    <meta name="description" content="{summary}" />
    <meta name="author" content="Pierre-Henry Soria" />
    <link rel="canonical" href="{url}" />
    {alternate}
    <link rel="icon" type="image/svg+xml" href="./static/img/favicon-ph-v3.svg" />
    <link rel="icon" type="image/png" sizes="48x48" href="./favicon-ph-v3-48.png" />
    <link rel="stylesheet" href="./static/css/professional.css?v=20261223-bilingual" />
    <meta property="og:type" content="website" />
    <meta property="og:title" content="{title} | Pierre-Henry Soria" />
    <meta property="og:description" content="{summary}" />
    <meta property="og:url" content="{url}" />
    <meta property="og:image" content="{image}" />
    <meta property="og:image:alt" content="Pierre-Henry Soria" />
    <meta property="og:locale" content="{"fr_FR" if fr else "en_NZ"}" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="{title} | Pierre-Henry Soria" />
    <meta name="twitter:description" content="{summary}" />
    <meta name="twitter:image" content="{image}" />
    <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>
</head>
<body>
    <a class="skip-link" href="#main-content">{"Aller au contenu" if fr else "Skip to content"}</a>
    <header class="site-header"><div class="page-width nav-wrap">
        <a class="wordmark" href="./{"index-fr.html" if fr else "index.html"}"><span aria-hidden="true">PH</span><span>Pierre-Henry Soria</span></a>
        <nav aria-label="Navigation">{nav}
            <a href="./{filename(page, "en")}" lang="en" hreflang="en">English</a>
            <a href="./{filename(page, "fr")}" lang="fr" hreflang="fr">Français</a>
        </nav>
    </div></header>
    <main id="main-content">
        <header class="subpage-hero"><div class="page-width">
            <h1>{title}</h1><p class="subpage-summary">{summary}</p>
            {('<p class="byline">Par Pierre-Henry Soria</p>' if fr else '<p class="byline">By Pierre-Henry Soria</p>') if page["slug"].startswith("case-") or page.get("kind") == "guide" else ""}
            <a class="button button-primary" href="{enquiry_link(page['slug'], lang)}">{contact}</a>
        </div></header>
        <div class="page-width service-layout bilingual-content"><article>
            {sections}
            {scope_section}
            {partner_section}
            {sources}
            {evidence_links(page["slug"], lang)}
            <h2>{"Autres missions et études de cas" if fr else "Related services and case studies"}</h2>
            <ul class="deliverable-list">{related}</ul>
            {'' if page['slug'].startswith('case-') else f'<section><h2>{"Préparer le premier échange" if fr else "Prepare the first conversation"}</h2><p>{"Quelques phrases suffisent. Décrivez le problème, son impact et le résultat souhaité. N’envoyez pas d’identifiants ni de données confidentielles. Je pourrai préciser le périmètre et proposer une première étape." if fr else "A few sentences are enough. Describe the problem, its impact and the outcome you need. Please leave out credentials and confidential data. I can then clarify the scope and propose a first step."}</p><a class="button button-primary" href="{enquiry_link(page["slug"], lang)}">{contact}</a></section>'}
            <p><a href="./{"index-fr.html" if fr else "index.html"}">{"Accueil" if fr else "Main website"}</a> · <a href="./{"projets-ingenierie.html" if fr else "engineering-assets.html"}">{"Projets publics" if fr else "Public engineering projects"}</a></p>
        </article></div>
    </main>
    <footer class="site-footer"><div class="page-width"><p>© Pierre-Henry Soria</p></div></footer>
</body>
</html>
'''

def main():
    for page in PAGES:
        for lang in ("en", "fr"):
            content = re.sub(r'(?m)^[ \t]+$', "", render(page, lang))
            (ROOT / filename(page, lang)).write_text(content, encoding="utf-8")

if __name__ == "__main__":
    main()
