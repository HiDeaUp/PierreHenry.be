// Display a small, public GitHub event feed without inserting remote HTML.
(() => {
    "use strict";
    const feed = document.getElementById("public-github-feed");
    if (!feed) return;
    const names = {
        PushEvent: "Mise à jour du code", CreateEvent: "Création",
        ReleaseEvent: "Version publiée", IssuesEvent: "Ticket",
        PullRequestEvent: "Demande de fusion", WatchEvent: "Ajout aux favoris",
        ForkEvent: "Copie du dépôt", IssueCommentEvent: "Commentaire"
    };
    fetch("https://api.github.com/users/pH-7/events/public?per_page=12", {
        headers: { Accept: "application/vnd.github+json" }
    }).then(response => {
        if (!response.ok) throw new Error("GitHub unavailable");
        return response.json();
    }).then(events => {
        const list = document.createElement("ul");
        list.className = "deliverable-list";
        events.filter(event => names[event.type] && /^[\w.-]+\/[\w.-]+$/.test(event.repo?.name))
            .forEach(event => {
                const item = document.createElement("li");
                const link = document.createElement("a");
                link.href = "https://github.com/" + event.repo.name;
                link.textContent = event.repo.name;
                item.append(names[event.type] + " · ", link);
                if (event.created_at) {
                    const date = new Date(event.created_at);
                    if (!Number.isNaN(date.getTime())) item.append(" · " + new Intl.DateTimeFormat("fr", { dateStyle: "medium" }).format(date));
                }
                list.append(item);
            });
        feed.replaceChildren(list.childElementCount ? list : document.createTextNode("Aucune activité récente disponible."));
    }).catch(() => {
        feed.textContent = "Le flux est indisponible pour le moment. Consultez le profil GitHub ci-dessus.";
    });
})();
