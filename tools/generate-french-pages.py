"""Build reviewed French landing pages alongside their English counterparts."""
from html import escape
from pathlib import Path
import json
import re
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.pierrehenry.be/"

PAGES = {
    "index": ("index-fr", "Conseil en ingénierie logicielle à Wellington et dans le Pacifique",
        "Ingénieur logiciel senior à Wellington, j’aide les équipes à résoudre des incidents, à livrer des produits et à former leurs ingénieurs.", [
        ("Résoudre un problème de production", "Une API ne répond plus, une commande échoue ou un déploiement bloque l’équipe ? Je commence par les symptômes, les journaux et les changements récents. Je peux formuler rapidement une première hypothèse si les accès sont prêts. Le délai de correction dépend du système et des preuves disponibles."),
        ("Missions et déplacements", "Basé à Wellington, je suis disponible pour des missions à distance en Nouvelle-Zélande, en Australie, en Nouvelle-Calédonie, aux Fidji, à Singapour et dans le Pacifique. Une intervention sur place peut être convenue si l’entreprise prend en charge les frais de voyage, de logement et les autres frais convenus. Les droits de travail et les conditions locales sont à vérifier."),
        ("Ingénierie et transmission", "Je travaille notamment avec TypeScript, PHP, AWS, Terraform, Node.js et les bases de données. Je peux aussi accompagner une équipe par des revues de code, des ateliers et du mentorat sur ses propres systèmes."),
        ("Expérience et preuves publiques", "J’ai travaillé sur les commandes en ligne, les logiciels de santé et l’automatisation dans les services financiers. Mes dépôts publics, articles, vidéos et quatre cours de génie logiciel permettent d’examiner mon travail et ma façon d’enseigner.")]),
    "work-with-me": ("conseil-ingenierie", "Conseil et missions d’ingénierie logicielle",
        "Je propose des missions ciblées de diagnostic, de réalisation et de direction technique pour les équipes produit.", [
        ("Diagnostic des risques en production", "Quand une décision bloque la suite, je peux examiner le parcours utilisateur, les données et les risques. Le sprint prévoit cinq jours ouvrés et jusqu’à 15 heures, avec des priorités écrites et une transmission. Un petit prototype peut être convenu dans le périmètre."),
        ("Réalisation définie", "Pour une mise en production, une intégration ou une correction, nous convenons des critères d’acceptation et des étapes. Je livre le code, les vérifications et les notes de transmission. Le forfait dépend du périmètre convenu."),
        ("Accompagnement de l’équipe", "Pour piloter l’architecture et la livraison sur une période définie, nous convenons des priorités et du temps disponible. Je documente les décisions et accompagne l’équipe dans son travail."),
        ("Conditions de travail", "Je travaille depuis la Nouvelle-Zélande avec des équipes du Pacifique et à distance. Les interventions sur place nécessitent un accord sur les frais de déplacement et les conditions de travail. Le périmètre, les livrables et les honoraires sont convenus par écrit."),
        ("Préparer le premier échange", "Décrivez le produit, le problème, son impact et les contraintes. Ne transmettez pas d’identifiants ni de données confidentielles. Je pourrai préciser les accès nécessaires et proposer une première étape.")]),
    "ai-engineer": ("ingenierie-ia", "Ingénierie des produits et systèmes d’IA",
        "Je conçois des fonctions d’IA intégrées aux produits, avec des sources vérifiables, des droits d’accès et des procédures de reprise.", [
        ("Partir du besoin", "Identifions qui utilise le résultat, ce qui doit s’améliorer et le coût d’une erreur. Les règles déterministes restent utiles lorsque le modèle ne dispose pas de preuves suffisantes."),
        ("Évaluer et limiter les actions", "Je travaille sur les applications utilisant des modèles de langage, la recherche documentaire et les agents. Les évaluations couvrent les erreurs, les coûts et la latence. Les outils ont des permissions explicites et les décisions importantes peuvent être soumises à une revue humaine."),
        ("Exemples publics", "ToucanDB illustre la recherche locale et l’attribution des sources. pH7Console explore l’exécution locale et SucceedAI le contrôle des transformations de texte par l’utilisateur. Les dépôts décrivent leurs limites.")]),
    "automation": ("automatisation-technique", "Automatisation des processus et intégration des systèmes",
        "Je repère les tâches répétitives, simplifie le processus et réalise une automatisation au périmètre et au prix convenus.", [
        ("Comprendre le processus", "Je relève les étapes manuelles, les exceptions et les applications concernées. Nous définissons un résultat mesurable avant de choisir les étapes à automatiser."),
        ("Relier les systèmes", "Pour le tri des demandes, un système peut extraire les données, retrouver le client et mettre à jour le CRM une seule fois. Une personne approuve les décisions qui le nécessitent. Les erreurs doivent pouvoir être reprises sans créer de doublons."),
        ("Mesurer et transmettre", "Une mission peut inclure une évaluation, un sprint sur un processus ou un système couvrant plusieurs processus. Les gains se calculent à partir de vos volumes et temps réels. Vous pouvez commencer par l’évaluation interactive ci-dessous.")]),
    "engineering-assets": ("projets-ingenierie", "Projets publics et études de cas en ingénierie",
        "Explorez des logiciels publics, leurs décisions techniques et des études de cas de Pierre-Henry Soria.", [
        ("Logiciels publics", "pH7Builder montre les décisions prises sur une plateforme open source maintenue sur la durée. ToucanDB présente une approche de recherche locale avec SQLite et FAISS. pH7Console et SucceedAI explorent des outils privés et contrôlés par l’utilisateur."),
        ("Études de cas", "Les études sur les commandes et les plateformes de santé décrivent le contexte, les choix techniques et les limites des informations publiques."),
        ("Formation et publication", "Mes cours Udemy et tutoriels YouTube présentent des exemples de programmation et de conception. Les articles techniques expliquent aussi des décisions de maintenance et d’intégration.")]),
    "production-risk-sprint": ("mission-risque-production", "Diagnostic des risques de production",
        "En cinq jours ouvrés et jusqu’à quinze heures, j’examine un risque technique et livre des priorités écrites.", [
        ("Périmètre", "Choisissons un problème de fiabilité, d’architecture ou d’intégration. Nous convenons par écrit des accès, du prix et du résultat attendu avant de commencer."),
        ("Déroulement", "J’examine les éléments disponibles, les dépendances et les modes de défaillance. Un petit prototype peut être convenu dans le temps prévu."),
        ("Livrables", "Vous recevez une synthèse écrite, des priorités et les risques restants, avec un échange facultatif de soixante minutes. Une réalisation plus importante fait l’objet d’un périmètre séparé.")]),
    "healthtech-ai-product-engineer": ("ingenierie-sante", "Ingénierie des produits numériques de santé",
        "J’aide les équipes de santé à livrer des applications et des API fiables, avec des accès et des responsabilités explicites.", [
        ("Applications et API", "Dans des missions en santé, j’ai travaillé sur des applications mobiles et web, des portails patients et des API de santé. Les parcours cliniques demandent des permissions claires et une traçabilité adaptée."),
        ("IA et revue humaine", "Une fonctionnalité d’IA doit préciser ses sources, ses limites et les situations qui nécessitent une revue par un praticien. Je peux aider à concevoir et vérifier ces parcours."),
        ("Commencer une mission", "Nous pouvons partir d’une intégration bloquée ou d’un risque de production, puis convenir de critères de livraison vérifiables.")]),
    "foodtech-product-engineer": ("ingenierie-alimentaire", "Ingénierie des commandes et produits alimentaires",
        "Je travaille sur les commandes en ligne, les intégrations et les données qui soutiennent les produits alimentaires.", [
        ("Commandes et opérations", "Dans une mission précédente, j’ai travaillé sur la fiabilité des commandes et les intégrations de livraison. Les incidents demandaient d’examiner l’application, les données et le cloud."),
        ("Produits et données", "Avec Lifyzer, j’ai développé des services de données alimentaires et des applications mobiles. L’accès hors ligne et la qualité des données influencent les décisions produit."),
        ("Démarrer", "Partagez le parcours concerné, les erreurs observées et l’impact sur les opérations. Nous pouvons définir un diagnostic ou une réalisation ciblée.")]),
    "now": ("maintenant", "Ce que je fais en ce moment",
        "Mes activités du moment, mes projets techniques et les missions qui m’intéressent.", [
        ("Apprendre et construire", "Je continue à explorer les méthodes de programmation, l’IA et la science des données. Je crée et maintiens aussi des bibliothèques open source."),
        ("Enseigner et publier", "Je prépare des vidéos techniques et j’écris sur mes projets et mes apprentissages. Retrouvez mes vidéos sur YouTube et mes articles sur mon blog."),
        ("Missions", "Je reste sélectif sur les nouveaux engagements. Les missions de conseil et d’ingénierie senior peuvent être réalisées à distance depuis la Nouvelle-Zélande ou sur place selon les conditions convenues.")]),
    "realtime-github-activity": ("activite-github", "Activité publique sur GitHub",
        "Retrouvez les contributions publiques récentes et les projets de Pierre-Henry Soria sur GitHub.", [
        ("Contributions récentes", "GitHub publie une partie des événements publics de ses utilisateurs. Cette activité ne représente pas l’ensemble des contributions ni le travail privé. Le profil GitHub donne accès aux dépôts et à leur historique."),
        ("Examiner les projets", "Les projets sélectionnés présentent le code disponible, les décisions d’architecture et les limites de chaque système.")]),
}

def url(slug):
    return BASE + ("" if slug == "index" else slug + ".html")

def assessment():
    return '''<section class="assessment-section" id="assessment" aria-labelledby="assessment-title">
      <div class="page-width assessment-intro"><h2 id="assessment-title">Évaluer un processus à automatiser</h2>
      <p>Vos réponses sont analysées dans ce navigateur. Elles ne sont ni envoyées ni enregistrées. Le résultat reste indicatif.</p></div>
      <div class="page-width assessment-shell">
      <form id="automationAssessment" novalidate>
        <div class="assessment-progress" aria-label="Progression">
          <span class="is-active" data-progress="1">1 · Processus</span><span data-progress="2">2 · Volume</span><span data-progress="3">3 · Décisions</span>
        </div>
        <fieldset data-step="1"><legend>Décrivez le travail.</legend>
          <p class="field-note">N’incluez pas de données confidentielles, de dossiers clients ni d’identifiants.</p>
          <label>Que fait votre entreprise ?<textarea name="business" rows="3" minlength="10" required></textarea></label>
          <label>Quel processus répétitif souhaitez-vous améliorer ?<textarea name="process" rows="4" minlength="20" required></textarea></label>
          <label>Quelles sont les étapes actuelles ?<textarea name="steps" rows="5" minlength="20" required></textarea></label>
          <label>Quelles applications interviennent ?<input name="applications" required placeholder="Gmail, HubSpot, Stripe…" /></label>
        </fieldset>
        <fieldset data-step="2" hidden><legend>Mesurez l’effort actuel.</legend>
          <p class="field-note">Laissez le coût vide si vous ne le connaissez pas.</p>
          <div class="assessment-grid">
            <label>Fréquence mensuelle<input name="frequency" type="number" min="1" max="1000000" required /></label>
            <label>Minutes par occurrence<input name="minutes" type="number" min="1" max="100000" required /></label>
            <label>Personnes concernées<input name="people" type="number" min="1" max="10000" value="1" required /></label>
            <label>Coût horaire en NZD (facultatif)<input name="hourlyCost" type="number" min="0" max="100000" /></label>
          </div>
          <label>Que se passe-t-il en cas d’erreur ?<textarea name="failures" rows="4" minlength="10" required></textarea></label>
        </fieldset>
        <fieldset data-step="3" hidden><legend>Identifiez les décisions humaines.</legend>
          <label>Quelles décisions demandent du jugement ?<textarea name="judgement" rows="4" minlength="10" required></textarea></label>
          <label>Quel résultat attendez-vous ?<textarea name="outcome" rows="3" minlength="10" required></textarea></label>
          <fieldset class="nested-fieldset"><legend>Quelles données sensibles sont concernées ?</legend>
          <div class="checkbox-grid">
            <label><input type="checkbox" name="sensitive" value="personal" /> Personnelles</label>
            <label><input type="checkbox" name="sensitive" value="financial" /> Financières</label>
            <label><input type="checkbox" name="sensitive" value="health" /> Santé</label>
            <label><input type="checkbox" name="sensitive" value="credentials" /> Identifiants</label>
            <label><input type="checkbox" name="sensitive" value="commercial" /> Commerciales</label>
            <label><input type="checkbox" name="sensitive" value="none" /> Aucune</label>
          </div></fieldset>
        </fieldset>
        <div id="assessmentError" class="assessment-error" role="alert" hidden></div>
        <div class="assessment-actions">
          <button class="button button-secondary" type="button" id="assessmentBack" hidden>Retour</button>
          <button class="button button-primary" type="button" id="assessmentNext">Continuer</button>
          <button class="button button-primary" type="submit" id="assessmentSubmit" hidden>Analyser le processus</button>
        </div>
      </form>
      <div id="assessmentResult" class="page-width assessment-result" tabindex="-1" hidden aria-live="polite"></div>
      </div>
    </section>'''

def render(source, page):
    slug, title, summary, sections = page
    address = url(slug)
    image = BASE + "static/img/og-pierre-henry-soria-v2.jpg"
    schema = {"@context": "https://schema.org", "@type": "WebPage",
              "@id": address + "#page", "url": address, "name": title,
              "description": summary, "inLanguage": "fr",
              "about": {"@id": BASE + "#person"}, "isPartOf": {"@id": BASE + "#website"}}
    body = "\n".join(f"<section><h2>{escape(h)}</h2><p>{escape(p)}</p></section>" for h, p in sections)
    if source == "work-with-me":
        # Keep the consulting page's problem-to-evidence navigation when regenerating.
        body = '''<section>
        <h2>Quel problème cherchez-vous à résoudre ?</h2>
        <p>Choisissez la situation la plus proche de la vôtre. Je pourrai vous proposer une première étape en fonction de l’impact sur vos utilisateurs et votre équipe.</p>
        <ul class="deliverable-list">
          <li><strong>Une livraison est bloquée.</strong> Je peux suivre le parcours utilisateur, repérer les obstacles et préparer un plan de livraison. <a href="./mission-risque-production.html">Voir le périmètre du diagnostic</a>.</li>
          <li><strong>Un service tombe régulièrement en panne.</strong> Je peux rechercher les causes et classer les corrections selon leur impact. <a href="./case-ordering-reliability-fr.html">Lire l’étude de cas sur les commandes</a>.</li>
          <li><strong>Un prototype IA doit passer en production.</strong> Nous pouvons définir le parcours, les contrôles humains et les critères de réussite. <a href="./ingenierie-ia.html">Découvrir l’ingénierie de l’IA</a>.</li>
          <li><strong>Une décision technique ralentit l’équipe.</strong> Je peux comparer les options selon vos contraintes et documenter la prochaine étape. <a href="./case-cloud-healthcare-fr.html">Voir un exemple de travail sur AWS</a>.</li>
        </ul>
      </section>\n      ''' + body
    links = [("contract-engineering-fr", "Missions dans le Pacifique"),
             ("production-troubleshooting-fr", "Diagnostic en production"),
             ("cloud-infrastructure-fr", "AWS et Terraform"),
             ("engineering-mentoring-fr", "Formation et mentorat"),
             ("case-ordering-reliability-fr", "Étude de cas sur les commandes"),
             ("case-cloud-healthcare-fr", "Étude de cas sur la santé")]
    related = "\n".join(f'<li><a href="./{s}.html">{escape(label)}</a></li>' for s, label in links)
    extra = ""
    if source == "work-with-me":
        extra = '''<section><h2>Voir le diagnostic des risques</h2>
          <p><a href="./mission-risque-production.html">Consulter le périmètre du sprint et ses livrables</a>. Pour une application iOS ou Android existante, le <a href="./mission-risque-production.html#mobile">diagnostic mobile</a> suit un parcours jusqu’aux API et au déploiement.</p></section>
          <section><h2>Examiner des exemples</h2>
          <p>Les études de cas présentent le contexte et les choix techniques pour <a href="./case-ordering-reliability-fr.html">la fiabilité des commandes</a> et <a href="./case-cloud-healthcare-fr.html">une plateforme de santé sur AWS</a>. Vous pouvez aussi examiner <a href="./projets-ingenierie.html">mes projets publics</a>.</p></section>
          <section><h2>Choisir une première étape</h2>
          <p>Si le livrable est défini, indiquez le jalon et les critères d’acceptation. Si la cause ou le périmètre reste incertain, consultez le <a href="./mission-risque-production.html">diagnostic de cinq jours</a>. Pour un incident en cours, décrivez son impact sur la page de <a href="./production-troubleshooting-fr.html">diagnostic en production</a>.</p>
          <p>Pour une mission plus longue, indiquez les décisions ou systèmes à prendre en charge et la capacité souhaitée. Pour une formation, précisez les compétences et le temps disponible. Je proposerai le format adapté et préciserai ce que couvre le devis.</p></section>
          <section aria-labelledby="suivi-title">
          <h2 id="suivi-title">À quoi ressemble un point d’avancement ?</h2>
          <p>Nous convenons du rythme des points et des personnes qui prennent les décisions avant de commencer. Je garde les messages courts et utiles. Voici un exemple fictif pour une intégration :</p>
          <ul class="deliverable-list">
            <li><strong>Vérifié :</strong> L’environnement de test reproduit la requête en échec.</li>
            <li><strong>Suite :</strong> Vérifier les tentatives automatiques avant de modifier le comportement en production.</li>
            <li><strong>Décision attendue :</strong> Confirmer qui peut approuver la politique de nouvelle tentative et à quelle date.</li>
          </ul>
          <p>Je signale les blocages au fur et à mesure et je documente les changements de périmètre convenus avant de réaliser le travail supplémentaire.</p>
          </section>
          <section><h2>Après votre demande</h2><p>Je vous poserai les questions utiles sur l’impact, les accès et les personnes qui prennent les décisions. Si la mission convient, nous conviendrons par écrit du périmètre, des livrables, des critères d’acceptation et des honoraires avant de commencer.</p></section>'''
    if source == "work-with-me":
        extra += '''<section aria-labelledby="agence-title"><h2 id="agence-title">Renfort technique pour les agences</h2>
          <p>Si votre agence ou cabinet de conseil manque de capacité sur une livraison, je peux prendre en charge un périmètre backend, cloud ou intégration IA. Nous convenons du responsable de la relation client et du circuit de décision avant de commencer.</p>
          <p>Indiquez le jalon, les technologies, le temps disponible et les contraintes de transmission. Je pourrai proposer un plan avec critères d’acceptation, points d’avancement écrits et transmission.</p>
          <p><a class="button button-primary" href="mailto:pierre@pierrehenry.dev?subject=Partenariat%20technique%20agence">Discuter d’une mission en agence</a></p></section>'''
        extra += '''\n          <section aria-labelledby="mise-en-relation-title"><h2 id="mise-en-relation-title">Une équipe a besoin de renfort ?</h2>
          <p>Si vous connaissez une équipe dont la livraison est bloquée ou qui rencontre un incident en production, vous pouvez transmettre cette page à la personne responsable. Le <a href="./hiring-software-contractor-fr.html">guide de recrutement</a> explique quoi préparer et <a href="./case-ordering-reliability-fr.html">l’étude sur les commandes</a> présente une investigation concrète.</p>
          <p><a href="mailto:?subject=Conseil%20en%20ing%C3%A9nierie&amp;body=https%3A%2F%2Fwww.pierrehenry.be%2Fconseil-ingenierie.html">Partager la page par e-mail</a></p></section>'''
        extra += '''\n          <section><h2>Préparer une mission d’ingénierie</h2>
          <p>Vous cherchez un renfort pour une livraison bloquée ? <a href="./hiring-software-contractor-fr.html">Ce guide explique comment cadrer le besoin et vérifier les éléments techniques</a>.</p></section>'''
    if source == "production-risk-sprint":
        extra = '''<section id="mobile"><h2>Diagnostic d’une application mobile</h2>
          <p>Pour une application iOS ou Android existante, choisissons un parcours important, comme l’inscription, la réservation ou le paiement. Je le suis depuis l’application jusqu’aux API et au déploiement.</p>
          <h3>Ce que j’examine</h3><p>Les erreurs et ralentissements observés, les dépendances, les tests et les contraintes de livraison sur les plateformes convenues.</p>
          <h3>Ce que vous recevez</h3><p>Une synthèse des éléments vérifiés, une carte du parcours et des corrections classées par impact et effort. Un petit correctif peut être convenu dans la limite des quinze heures.</p>
          <p>Le diagnostic prévoit cinq jours ouvrés après mise à disposition des accès convenus. Le devis fixe le périmètre et le prix. Pour commencer, indiquez le lien public de l’application, le parcours concerné et le résultat souhaité.</p>
          <p><a class="button button-primary" href="mailto:pierre@pierrehenry.dev?subject=Diagnostic%20application%20mobile">Demander un devis pour le diagnostic mobile</a></p></section>'''
    if source == "ai-engineer":
        extra = '''<section id="diagnostic-rag"><h2>Diagnostic de recherche documentaire pour une application IA</h2>
          <p>Si votre prototype retrouve des passages peu pertinents, je peux examiner un parcours de recherche, les sources disponibles et les règles d’accès. Nous choisissons ensemble des exemples de questions pour vérifier les résultats.</p>
          <p>Dans le cadre du <a href="./mission-risque-production.html">diagnostic de cinq jours</a>, jusqu’à quinze heures, vous recevez les observations, les risques et un plan d’évaluation priorisé. Une intégration complète fait l’objet d’un devis séparé.</p>
          <p><a href="https://github.com/ToucanDB/ToucanDB/blob/main/docs/rag.md">Examiner l’exemple public ToucanDB</a> · <a class="button button-primary" href="mailto:pierre@pierrehenry.dev?subject=Diagnostic%20recherche%20IA">Demander un devis</a></p></section>'''
    if source == "index":
        extra = '''<section><h2>Expérience en production</h2>
          <p>Chez Zambrero, j’ai contribué à réduire les incidents de commande en ligne d’environ huit par semaine à zéro. Le travail portait sur AWS, le cache, SQL et l’intégration Pronto 4GL. <a href="./case-ordering-reliability-fr.html">Lire l’étude de cas</a>.</p>
          <p>Chez FIG Health, j’ai travaillé sur les applications mobiles, les portails patients et les API, avec Terraform et AWS. <a href="./case-cloud-healthcare-fr.html">Voir les décisions techniques</a>.</p>
          <p>Chez Updoc, j’ai développé des fonctionnalités web et mobiles de télésanté. Chez Sine / Honeywell, j’ai travaillé sur des fonctionnalités full-stack et contribué à améliorer les tests Cypress.</p>
          <p>Chez Eyemagnet, j’ai développé des applications web et des API avec PHP, Symfony, JavaScript et PostgreSQL. Chez ANZ, j’ai créé des outils internes et automatisé des tâches pour les équipes de sécurité.</p></section>
          <section><h2>Projets et enseignement</h2>
          <p>Mes projets publics montrent comment je travaille sur la maintenance, les données et les outils pour développeurs. Mes quatre cours de génie logiciel totalisent plus de 225 000 inscriptions.</p>
          <p><a href="./projets-ingenierie.html">Examiner mes projets publics</a> · <a href="https://www.udemy.com/user/pierresoria/">Cours Udemy</a> · <a href="https://www.youtube.com/@pH7Programming/videos">Vidéos techniques</a> · <a href="https://blog.pierrehenry.be/">Blog technique</a></p></section>'''
    interactive = assessment() if source == "automation" else ""
    scripts = ('<script src="./static/js/automation-assessment-fr.js"></script>'
               '<script src="./static/js/automation-assessment.js?v=20261223-fr" defer></script>') if interactive else ""
    if source == "engineering-assets":
        extra = '<p><a href="https://github.com/pH7Software">pH7 Software</a> · <a href="https://github.com/ToucanDB/ToucanDB">ToucanDB</a> · <a href="https://github.com/EfficientTools/pH7Console">pH7Console</a> · <a href="https://github.com/SucceedAI/macOS-Desktop-App">SucceedAI</a></p>'
    if source == "now":
        extra = '<p><a href="https://www.youtube.com/@pH7Programming/videos">Vidéos techniques</a> · <a href="https://blog.pierrehenry.be/">Articles</a></p>'
    if source == "realtime-github-activity":
        extra = '<p><a href="https://github.com/pH-7">Profil GitHub et activité publique</a></p><h2>Événements récents</h2><div id="public-github-feed" aria-live="polite">Chargement de l’activité publique…</div>'
        scripts = '<script src="./static/js/github-activity-fr.js" defer></script>'
    enquiry = "mailto:pierre@pierrehenry.dev?subject=" + quote("Demande de mission d’ingénierie")
    enquiry += "&amp;body=" + quote("Bonjour Pierre-Henry,\n\nÉquipe ou entreprise :\nProblème et impact :\nRésultat souhaité :\nÉchéance et contraintes :\n")
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(title)} | Pierre-Henry Soria</title>
  <meta name="description" content="{escape(summary)}" />
  <meta name="author" content="Pierre-Henry Soria" />
  <link rel="canonical" href="{address}" />
  <link rel="alternate" hreflang="en" href="{url(source)}" />
  <link rel="alternate" hreflang="fr" href="{address}" />
  <link rel="alternate" hreflang="x-default" href="{url(source)}" />
  <link rel="icon" type="image/svg+xml" href="./static/img/favicon-ph-v3.svg" />
  <link rel="icon" type="image/png" sizes="48x48" href="./favicon-ph-v3-48.png" />
  <link rel="stylesheet" href="./static/css/professional.css?v=20261223-bilingual" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Pierre-Henry Soria" />
  <meta property="og:title" content="{escape(title)} | Pierre-Henry Soria" />
  <meta property="og:description" content="{escape(summary)}" />
  <meta property="og:url" content="{address}" />
  <meta property="og:image" content="{image}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="Pierre-Henry Soria, ingénieur logiciel senior" />
  <meta property="og:locale" content="fr_FR" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{escape(title)} | Pierre-Henry Soria" />
  <meta name="twitter:description" content="{escape(summary)}" />
  <meta name="twitter:image" content="{image}" />
  <meta name="twitter:image:alt" content="Pierre-Henry Soria, ingénieur logiciel senior" />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
  <a class="skip-link" href="#main-content">Aller au contenu</a>
  <header class="site-header"><div class="page-width nav-wrap">
    <a class="wordmark" href="./index-fr.html"><span aria-hidden="true">PH</span><span>Pierre-Henry Soria</span></a>
    <nav aria-label="Navigation principale">
      <a href="./conseil-ingenierie.html">Conseil</a>
      <a href="./projets-ingenierie.html">Projets</a>
      <a href="./engineering-mentoring-fr.html">Formation</a>
      <a href="./{source}.html" lang="en" hreflang="en">English</a>
    </nav>
  </div></header>
  <main id="main-content">
    <header class="subpage-hero"><div class="page-width">
      <h1>{escape(title)}</h1><p class="subpage-summary">{escape(summary)}</p>
      <a class="button button-primary" href="{'./conseil-ingenierie.html' if source == 'index' else enquiry if source == 'work-with-me' else 'mailto:pierre@pierrehenry.dev?subject=Demande%20de%20mission'}">{'Voir les options de mission' if source == 'index' else 'Discuter de votre projet'}</a>
    </div></header>
    <div class="page-width service-layout bilingual-content"><article>
      {body}
      {extra}
      <h2>Services et études de cas</h2><ul class="deliverable-list">{related}</ul>
      <h2>Domaines et projets</h2>
      <ul class="deliverable-list">
        <li><a href="./conseil-ingenierie.html">Conseil en ingénierie</a></li>
        <li><a href="./ingenierie-ia.html">Ingénierie de l’IA</a></li>
        <li><a href="./automatisation-technique.html">Automatisation</a></li>
        <li><a href="./projets-ingenierie.html">Projets publics</a></li>
        <li><a href="./mission-risque-production.html">Diagnostic des risques</a></li>
        <li><a href="./ingenierie-sante.html">Technologies de la santé</a></li>
        <li><a href="./ingenierie-alimentaire.html">Technologies alimentaires</a></li>
        <li><a href="./activite-github.html">Activité GitHub</a></li>
        <li><a href="./maintenant.html">Activités du moment</a></li>
      </ul>
      <p><a href="./{source}.html" lang="en" hreflang="en">Version anglaise</a> · <a href="./index-fr.html">Accueil</a></p>
    </article></div>
    {interactive}
  </main>
  <footer class="site-footer"><div class="page-width"><p>© Pierre-Henry Soria</p></div></footer>
  {scripts}
</body>
</html>
'''

if __name__ == "__main__":
    for source, page in PAGES.items():
        rendered = re.sub(r'(?m)^[ \t]+$', "", render(source, page))
        (ROOT / (page[0] + ".html")).write_text(rendered, encoding="utf-8")
        english = ROOT / (source + ".html")
        content = english.read_text(encoding="utf-8")
        content = re.sub(r'(?m)^[ \t]*<link\b[^>]*rel="alternate"[^>]*hreflang="[^"]*"[^>]*>[^\S\n]*\n?', "", content)
        alternates = "\n".join(
            f'    <link rel="alternate" hreflang="{lang}" href="{address}" />'
            for lang, address in [("en", url(source)), ("fr", url(page[0])), ("x-default", url(source))]
        )
        content = re.sub(r'(?m)^[ \t]*</head>', alternates + "\n</head>", content, count=1)
        if source != "index":
            link = f'<a href="./{page[0]}.html" lang="fr" hreflang="fr">Français</a>'
            content = re.sub(r'(?m)^[ \t]*' + re.escape(link) + r'[^\S\n]*\n?', "", content)
            content = re.sub(r'(?m)^([ \t]*)</nav>', r'\1    ' + link + r'\n\1</nav>', content, count=1)
        content = re.sub(r'(?m)^[ \t]+$', "", content)
        english.write_text(content, encoding="utf-8")
