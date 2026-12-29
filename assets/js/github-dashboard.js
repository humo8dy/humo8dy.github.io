(() => {
  "use strict";
  const root = document.getElementById("github-dashboard");
  if (!root) return;
  const $ = (selector) => root.querySelector(selector);
  const escapeHTML = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
  const formatNumber = (value) => Number(value || 0).toLocaleString();
  const formatDate = (value) => {
    const match = String(value || "").match(/^(\d{4})-(\d{2})-(\d{2})/);
    if (!match) return "—";
    const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    return match[3] + " " + months[Number(match[2]) - 1] + " " + match[1];
  };
  const setStat = (key, value) => {
    const node = root.querySelector('[data-github-stat="' + key + '"]');
    if (node) node.textContent = value == null ? "N/A" : formatNumber(value);
  };
  const renderUnavailable = () => {
    const coverage = $("#github-coverage");
    const languages = $("#github-languages");
    const repositories = $("#github-repositories");
    if (coverage) coverage.textContent = "The public activity snapshot is temporarily unavailable. Repository and profile links remain available.";
    if (languages) languages.innerHTML = '<p class="github-empty">Language statistics are temporarily unavailable.</p>';
    if (repositories) repositories.innerHTML = '<p class="github-empty">Repository statistics are temporarily unavailable.</p>';
  };
  const render = (data) => {
    if (!data || data.status !== "ready" || !data.generatedAt) {
      renderUnavailable();
      return;
    }
    const summary = data.summary || {};
    setStat("publicRepos", summary.publicRepos);
    setStat("stars", summary.stars);
    setStat("forks", summary.forks);
    setStat("publicCommits", summary.publicCommits);

    const heatmap = $("#github-heatmap");
    const contributions = Array.isArray(data.contributions) ? data.contributions : [];
    const firstDate = contributions[0]?.date || data.periodStart;
    const lastDate = contributions[contributions.length - 1]?.date || data.periodEnd;
    const period = $("#github-period");
    if (period && firstDate && lastDate) period.textContent = formatDate(firstDate) + " — " + formatDate(lastDate);

    if (heatmap && firstDate && lastDate) {
      const counts = new Map(contributions.map((item) => [item.date, Number(item.count || 0)]));
      const startParts = firstDate.split("-").map(Number);
      const endParts = lastDate.split("-").map(Number);
      const cursor = new Date(Date.UTC(startParts[0], startParts[1] - 1, startParts[2]));
      const end = new Date(Date.UTC(endParts[0], endParts[1] - 1, endParts[2]));
      cursor.setUTCDate(cursor.getUTCDate() - cursor.getUTCDay());
      const gridStart = new Date(cursor.getTime());
      const max = Math.max(1, ...contributions.map((item) => Number(item.count || 0)));
      const cells = [];
      const monthMarkers = [];
      const firstMonth = new Date(Date.UTC(startParts[0], startParts[1] - 1, 1));
      const monthFormatter = new Intl.DateTimeFormat(undefined, { month: "short", timeZone: "UTC" });
      const startMonthKey = startParts[0] + "-" + String(startParts[1]).padStart(2, "0");
      // Do not force a label for a partial first month: it can collide with
      // the following month's label when the 12-month window starts mid-week.
      if (startParts[2] === 1) monthMarkers.push({ column: 0, label: monthFormatter.format(firstMonth) });
      let previousMonth = startMonthKey;
      while (cursor <= end) {
        const date = cursor.toISOString().slice(0, 10);
        const monthKey = date.slice(0, 7);
        const column = Math.floor((cursor.getTime() - gridStart.getTime()) / (7 * 24 * 60 * 60 * 1000));
        if (date >= firstDate && date.slice(8, 10) === "01" && monthKey !== previousMonth) {
          const markerDate = new Date(Date.UTC(Number(date.slice(0, 4)), Number(date.slice(5, 7)) - 1, 1));
          monthMarkers.push({ column, label: monthFormatter.format(markerDate) });
          previousMonth = monthKey;
        }
        if (date < firstDate || date > lastDate) {
          cells.push('<span class="contribution-cell is-outside-range" aria-hidden="true"></span>');
        } else {
          const count = counts.get(date) || 0;
          const level = count === 0 ? 0 : Math.min(4, Math.max(1, Math.ceil((count / max) * 4)));
          const label = formatDate(date) + ": " + count + " public commit" + (count === 1 ? "" : "s");
          cells.push('<span class="contribution-cell level-' + level + '" title="' + escapeHTML(label) + '" aria-label="' + escapeHTML(label) + '"></span>');
        }
        cursor.setUTCDate(cursor.getUTCDate() + 1);
      }
      heatmap.innerHTML = cells.join("");
      const monthRoot = $("#github-months");
      if (monthRoot) {
        const columns = Math.ceil(cells.length / 7);
        monthRoot.style.gridTemplateColumns = "repeat(" + columns + ", 10px)";
        monthRoot.innerHTML = monthMarkers.map((month) =>
          '<span style="grid-column:' + (month.column + 1) + ' / span 3">' + escapeHTML(month.label) + '</span>'
        ).join("");
      }
    }

    const languageRoot = $("#github-languages");
    const languages = Array.isArray(data.languages) ? data.languages : [];
    if (languageRoot) {
      languageRoot.innerHTML = languages.length ? languages.map((item) => {
        const percent = Math.max(0, Math.min(100, Number(item.percent || 0)));
        return '<div class="github-language"><span class="github-language-name">' + escapeHTML(item.name) + '</span><span class="github-language-value">' + percent.toFixed(1) + '%</span><div class="github-language-track"><span style="width:' + percent + '%"></span></div></div>';
      }).join("") : '<p class="github-empty">No language totals are available in this snapshot.</p>';
    }

    const repositoryRoot = $("#github-repositories");
    const repositories = Array.isArray(data.repositories) ? data.repositories.slice(0, 6) : [];
    if (repositoryRoot) {
      repositoryRoot.innerHTML = repositories.length ? repositories.map((repo) => {
        const validUrl = typeof repo.url === "string" && /^https:\/\/github\.com\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+\/?$/.test(repo.url);
        const url = validUrl ? repo.url : "https://github.com/humo8dy";
        const name = escapeHTML(repo.name || "Repository");
        const description = escapeHTML(repo.description || (repo.name === "humo8dy.github.io" ? "Personal portfolio website." : "Public repository without a description."));
        return '<article class="github-repo"><a href="' + escapeHTML(url) + '" target="_blank" rel="noopener noreferrer">' + name + ' ↗</a><p>' + description + '</p><div class="github-repo-meta">' + (repo.language ? '<span>' + escapeHTML(repo.language) + '</span>' : '') + '<span>' + formatNumber(repo.stars) + (Number(repo.stars) === 1 ? ' star' : ' stars') + '</span><span>Updated ' + escapeHTML(formatDate(repo.updatedAt) || "—") + '</span></div></article>';
      }).join("") : '<p class="github-empty">No public repositories were returned.</p>';
    }

    const coverage = $("#github-coverage");
    if (coverage) {
      const truncated = Array.isArray(data.coverage && data.coverage.truncatedRepositories) ? data.coverage.truncatedRepositories.length : 0;
      coverage.textContent = "Public commits authored in owned, non-fork public repositories only. Private repositories and non-commit contribution types are not included. Language bars show GitHub-reported source-code byte share." + (truncated ? " " + truncated + " repository history reached the collector's page limit." : "");
    }
    const updated = $("#github-updated");
    if (updated) updated.textContent = "SNAPSHOT / UPDATED " + formatDate(data.generatedAt);
  };
  fetch("/assets/data/github-activity.json", { cache: "no-cache" })
    .then((response) => {
      if (!response.ok) throw new Error("Snapshot request failed (" + response.status + ")");
      return response.json();
    })
    .then(render)
    .catch((error) => {
      renderUnavailable();
      const coverage = $("#github-coverage");
      if (coverage) coverage.textContent = "GitHub snapshot is temporarily unavailable: " + error.message + ". The profile remains accessible from the links above.";
    });
})();