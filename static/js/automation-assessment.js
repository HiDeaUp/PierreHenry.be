(function () {
    "use strict";

    const form = document.getElementById("automationAssessment");
    if (!form) return;
    const french = document.documentElement.lang.startsWith("fr") ? window.automationAssessmentFrench : null;
    const translate = (value) => french?.[value] || value;

    const steps = Array.from(form.querySelectorAll("[data-step]"));
    const progress = Array.from(form.querySelectorAll("[data-progress]"));
    const back = document.getElementById("assessmentBack");
    const next = document.getElementById("assessmentNext");
    const submit = document.getElementById("assessmentSubmit");
    const error = document.getElementById("assessmentError");
    const result = document.getElementById("assessmentResult");
    let currentStep = 0;

    function showStep(index) {
        currentStep = index;
        steps.forEach((step, stepIndex) => { step.hidden = stepIndex !== index; });
        progress.forEach((item, stepIndex) => {
            item.classList.toggle("is-active", stepIndex === index);
            item.classList.toggle("is-complete", stepIndex < index);
        });
        back.hidden = index === 0;
        next.hidden = index === steps.length - 1;
        submit.hidden = index !== steps.length - 1;
        error.hidden = true;
        steps[index].querySelector("legend")?.focus?.();
    }

    function validateStep() {
        const fields = Array.from(steps[currentStep].querySelectorAll("input[required], textarea[required]"));
        const invalid = fields.find((field) => !field.checkValidity());
        if (invalid) {
            invalid.reportValidity();
            error.textContent = translate("Complete the highlighted field before continuing.");
            error.hidden = false;
            return false;
        }
        error.hidden = true;
        return true;
    }

    next.addEventListener("click", () => { if (validateStep()) showStep(currentStep + 1); });
    back.addEventListener("click", () => showStep(currentStep - 1));

    const sensitiveBoxes = Array.from(form.querySelectorAll('input[name="sensitive"]'));
    sensitiveBoxes.forEach((box) => box.addEventListener("change", () => {
        if (!box.checked) return;
        if (box.value === "none") sensitiveBoxes.filter((item) => item !== box).forEach((item) => { item.checked = false; });
        else sensitiveBoxes.filter((item) => item.value === "none").forEach((item) => { item.checked = false; });
    }));

    function text(value) {
        return String(value || "").trim();
    }

    function escapeHtml(value) {
        return text(value).replace(/[&<>'"]/g, (character) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" })[character]);
    }

    function listFromText(value) {
        return text(value).split(/\n|→|->|;|\.(?=\s+[A-Z])/).map((item) => item.replace(/^\d+[.)]\s*/, "").trim()).filter(Boolean);
    }

    function analyse(data) {
        const combined = `${data.process} ${data.steps} ${data.judgement} ${data.outcome}`.toLowerCase();
        const applications = text(data.applications).split(",").map((item) => item.trim()).filter(Boolean);
        const sensitive = data.sensitive;
        const consequential = /approve|reject|diagnos|medical|clinical|legal|credit|fraud|payment|refund|hire|fire|eligib|safety|prescri|approuv|refus|médical|clinique|juridique|paiement|rembours|sécurité/.test(combined) || sensitive.includes("health") || sensitive.includes("financial");
        const unstructured = /email|document|pdf|message|text|classif|extract|summari|draft|research|triage|interpret|courriel|texte|résum|brouillon|interprét/.test(combined);
        const repetitive = Number(data.frequency) >= 20;
        const integrationComplexity = applications.length >= 4 ? 2 : applications.length >= 2 ? 1 : 0;
        const sensitivePenalty = sensitive.filter((item) => item !== "none").length > 0 ? 8 : 0;
        const humanPenalty = consequential ? 12 : 0;
        const basePotential = repetitive ? 82 : 70;
        const automationPercentage = Math.max(35, Math.min(85, basePotential - humanPenalty - sensitivePenalty + (unstructured ? -3 : 3)));
        const score = Math.max(30, Math.min(92, automationPercentage - integrationComplexity * 3 + (Number(data.frequency) >= 80 ? 4 : 0)));
        const currentHours = Number(data.frequency) * Number(data.minutes) * Number(data.people) / 60;
        const recoveredHours = currentHours * automationPercentage / 100;
        const monthlyValue = text(data.hourlyCost) ? recoveredHours * Number(data.hourlyCost) : null;
        const complexity = consequential || sensitivePenalty || integrationComplexity === 2 ? "High" : integrationComplexity === 1 || unstructured ? "Medium" : "Low";
        const potential = score >= 75 ? "Strong opportunity" : score >= 55 ? "Promising with controls" : "Selective automation only";
        const approach = [
            "A deterministic workflow orchestrator for triggers, validation, retries and system updates",
            unstructured ? "Bounded AI for extracting or classifying unstructured information into a strict schema" : "Rule-based logic for known decisions and data transformations",
            consequential ? "Explicit human approval before any consequential or irreversible action" : "Human review for exceptions and low-confidence cases",
            "An audit trail, idempotency keys, monitoring and a recoverable failure queue"
        ];
        const automatable = ["Input capture and validation", "Routine data lookup and movement", unstructured ? "Structured extraction and draft preparation" : "Rules-based routing and updates", "Logging, reminders and operational reporting"];
        const human = consequential ? ["Final consequential decisions", "Ambiguous or low-confidence cases", "Policy exceptions and failure recovery"] : ["Ambiguous exceptions", "Quality sampling during rollout", "Policy changes and unresolved failures"];
        const risks = [
            applications.length ? (french ? french.integration(applications.join(", ")) : `API access, permissions and rate limits for ${applications.join(", ")} must be verified.`) : "The integration path still needs verification.",
            "Duplicate or partial runs could create inconsistent downstream state without idempotency and reconciliation.",
            unstructured ? "AI interpretation can be wrong or overconfident; outputs need schemas, thresholds and evidence." : "Input quality and undocumented rules may create incorrect routing."
        ];
        if (sensitivePenalty) risks.unshift(french ? french.sensitive(sensitive.filter((item) => item !== "none").map(translate).join(", ")) : `The workflow includes ${sensitive.filter((item) => item !== "none").join(", ")} information, requiring minimisation, access control and a defined retention policy.`);
        return { applications, consequential, unstructured, automationPercentage, score, currentHours, recoveredHours, monthlyValue, complexity, potential, approach, automatable, human, risks };
    }

    function money(value) {
        return new Intl.NumberFormat(french ? "fr-NZ" : "en-NZ", { style: "currency", currency: "NZD", maximumFractionDigits: 0 }).format(value);
    }

    function bullets(items) {
        return `<ul>${items.map((item) => `<li>${escapeHtml(translate(item))}</li>`).join("")}</ul>`;
    }

    form.addEventListener("submit", (event) => {
        event.preventDefault();
        if (!validateStep()) return;
        const values = new FormData(form);
        const data = Object.fromEntries(values.entries());
        data.sensitive = values.getAll("sensitive");
        const assessment = analyse(data);
        const valueCard = assessment.monthlyValue === null
            ? `<strong>Not calculated</strong><span>No cost supplied</span>`
            : `<strong>${money(assessment.monthlyValue)}</strong><span>potential monthly capacity value</span>`;
        const subject = encodeURIComponent(`${french ? "Demande de mission d’automatisation" : "Automation Sprint request"}: ${text(data.process).slice(0, 70)}`);
        const body = encodeURIComponent(french
            ? `Bonjour Pierre-Henry,\n\nJ’ai rempli l’évaluation.\n\nEntreprise : ${data.business}\nProcessus : ${data.process}\nApplications : ${data.applications}\nEffort actuel : ${assessment.currentHours.toFixed(1)} heures/mois\nPotentiel indicatif : ${translate(assessment.potential)} (${assessment.score}/100)\n\nJe souhaite discuter de ce processus.`
            : `Hi Pierre-Henry,\n\nI completed the Automation Opportunity Assessment.\n\nBusiness: ${data.business}\nProcess: ${data.process}\nApplications: ${data.applications}\nCurrent effort: ${assessment.currentHours.toFixed(1)} hours/month\nPreliminary potential: ${assessment.potential} (${assessment.score}/100)\n\nI would like to discuss whether this is suitable for an Automation Sprint.`);
        result.innerHTML = `
            <div class="result-heading">
                <div><p class="eyebrow">Preliminary assessment</p><h2>${escapeHtml(assessment.potential)}</h2><p>This is a directional system assessment based only on your answers. Integration capabilities, business rules and data constraints still require discovery.</p></div>
                <div class="score-block"><strong>${assessment.score}</strong><span>/ 100</span><small>automation potential</small></div>
            </div>
            <div class="value-grid">
                <div><strong>${assessment.currentHours.toFixed(1)} hrs</strong><span>current effort / month</span></div>
                <div><strong>${assessment.recoveredHours.toFixed(1)} hrs</strong><span>potentially recoverable / month</span></div>
                <div>${valueCard}</div>
                <div><strong>${escapeHtml(assessment.complexity)}</strong><span>indicative complexity</span></div>
            </div>
            <div class="result-grid">
                <article><p class="result-number">01</p><h3>Likely approach</h3>${bullets(assessment.approach)}</article>
                <article><p class="result-number">02</p><h3>What could be automated</h3>${bullets(assessment.automatable)}</article>
                <article><p class="result-number">03</p><h3>What should remain human</h3>${bullets(assessment.human)}</article>
                <article><p class="result-number">04</p><h3>Risks to resolve</h3>${bullets(assessment.risks)}</article>
            </div>
            <div class="result-next">
                <div><p class="eyebrow eyebrow-light">Potential next step</p><h3>${assessment.score >= 55 ? "Validate the workflow in an Opportunity Audit." : "Narrow the workflow before commissioning a build."}</h3><p>${assessment.score >= 55 ? "Confirm the real process, API access, exception rate and acceptance criteria. If the evidence holds, define a fixed-price Automation Sprint." : "The current description suggests targeted assistance may create more value than end-to-end automation."}</p></div>
                <a class="button button-light" href="mailto:pierre@pierrehenry.dev?subject=${subject}&body=${body}">Request an Automation Sprint</a>
            </div>
            <p class="result-disclaimer">The recoverable percentage is a preliminary engineering heuristic, not guaranteed ROI. Financial value appears only when you supplied an hourly cost.</p>`;
        if (french) {
            const labels = {
                "Preliminary assessment": "Évaluation préliminaire",
                "This is a directional system assessment based only on your answers. Integration capabilities, business rules and data constraints still require discovery.": "Cette évaluation repose sur vos réponses. Les intégrations, les règles métier et les contraintes de données restent à vérifier.",
                "automation potential": "potentiel d’automatisation", "current effort / month": "effort actuel / mois",
                "potentially recoverable / month": "temps récupérable estimé / mois", "indicative complexity": "complexité indicative",
                "Not calculated": "Non calculé", "No cost supplied": "Coût non fourni", "potential monthly capacity value": "valeur mensuelle potentielle",
                "Likely approach": "Approche probable", "What could be automated": "Éléments automatisables",
                "What should remain human": "Décisions humaines", "Risks to resolve": "Risques à examiner",
                "Potential next step": "Prochaine étape possible", "Validate the workflow in an Opportunity Audit.": "Valider le processus par une évaluation.",
                "Narrow the workflow before commissioning a build.": "Préciser le processus avant de lancer une réalisation.",
                "Confirm the real process, API access, exception rate and acceptance criteria. If the evidence holds, define a fixed-price Automation Sprint.": "Vérifiez le processus, les accès API, les exceptions et les critères d’acceptation avant de définir une mission.",
                "The current description suggests targeted assistance may create more value than end-to-end automation.": "Une assistance ciblée pourrait être plus utile qu’une automatisation complète.",
                "Request an Automation Sprint": "Demander une mission",
                "The recoverable percentage is a preliminary engineering heuristic, not guaranteed ROI. Financial value appears only when you supplied an hourly cost.": "Le pourcentage est une estimation préliminaire. La valeur financière dépend du coût horaire fourni."
            };
            const walker = document.createTreeWalker(result, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                const node = walker.currentNode;
                if (labels[node.textContent]) node.textContent = labels[node.textContent];
            }
            result.querySelectorAll("h2, .value-grid strong").forEach(el => { el.textContent = translate(el.textContent); });
        }
        result.hidden = false;
        result.focus();
    });

    const copyrightYear = document.getElementById("copyrightYear");
    if (copyrightYear) copyrightYear.textContent = new Date().getFullYear();
    showStep(0);
})();
