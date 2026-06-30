document.addEventListener("DOMContentLoaded", function () {
    var currentPage = 1;
    var currentQuery = "";
    var currentDomain = "";
    var currentMethod = "";
    var currentYear = "";
    var currentSortBy = "year";
    var currentSortOrder = "desc";

    var searchInput = document.getElementById("searchInput");
    var searchBtn = document.getElementById("searchBtn");
    var domainFilter = document.getElementById("domainFilter");
    var methodFilter = document.getElementById("methodFilter");
    var yearFilter = document.getElementById("yearFilter");
    var sortBy = document.getElementById("sortBy");
    var resetBtn = document.getElementById("resetFilters");
    var papersList = document.getElementById("papersList");
    var pagination = document.getElementById("pagination");
    var resultsCount = document.getElementById("resultsCount");

    function loadFilters() {
        fetch("/api/papers?per_page=1")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success || !resp.data) return;
                var d = resp.data;
                if (d.domains) {
                    d.domains.forEach(function (dom) {
                        var opt = document.createElement("option");
                        opt.value = dom;
                        opt.textContent = dom;
                        domainFilter.appendChild(opt);
                    });
                }
                if (d.methods) {
                    d.methods.forEach(function (m) {
                        var opt = document.createElement("option");
                        opt.value = m;
                        opt.textContent = m;
                        methodFilter.appendChild(opt);
                    });
                }
                if (d.years) {
                    d.years.forEach(function (y) {
                        var opt = document.createElement("option");
                        opt.value = y;
                        opt.textContent = y;
                        yearFilter.appendChild(opt);
                    });
                }
            })
            .catch(function (err) {
                console.error("Failed to load filters:", err);
            });
    }

    function loadPapers(page) {
        page = page || currentPage;
        var params = new URLSearchParams();
        params.set("page", page);
        params.set("per_page", 10);
        params.set("sort_by", currentSortBy);
        params.set("sort_order", currentSortOrder);
        if (currentQuery) params.set("query", currentQuery);
        if (currentDomain) params.set("domain", currentDomain);
        if (currentMethod) params.set("ai_method", currentMethod);
        if (currentYear) params.set("year_range", currentYear + "-" + currentYear);

        papersList.innerHTML = '<div class="loading">Loading papers...</div>';

        fetch("/api/papers?" + params.toString())
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) {
                    papersList.innerHTML = '<div class="error-message">Failed to load papers.</div>';
                    return;
                }
                var d = resp.data;
                renderPapers(d.papers);
                renderPagination(d.page, d.total_pages, d.total);
                if (resultsCount) {
                    resultsCount.textContent = "Showing " + d.papers.length + " of " + d.total + " papers";
                }
                currentPage = d.page;
            })
            .catch(function (err) {
                papersList.innerHTML = '<div class="error-message">Error: ' + err.message + "</div>";
            });
    }

    function renderPapers(papers) {
        if (!papers || papers.length === 0) {
            papersList.innerHTML = '<div class="empty-state">No papers found matching your criteria.</div>';
            return;
        }
        var html = "";
        papers.forEach(function (p) {
            html += '<div class="paper-card" onclick="window.location.href=\'/papers/' + p.id + '\'">';
            html += '<h3>' + escapeHtml(p.title) + "</h3>";
            html += '<div class="paper-meta">';
            html += '<span class="paper-tag year">' + p.year + "</span>";
            html += '<span class="paper-tag domain">' + escapeHtml(p.domain) + "</span>";
            html += '<span class="paper-tag method">' + escapeHtml(p.ai_method) + "</span>";
            html += "</div>";
            html += '<p class="paper-abstract">' + escapeHtml(p.abstract) + "</p>";
            html += "</div>";
        });
        papersList.innerHTML = html;
    }

    function renderPagination(page, totalPages, total) {
        if (!pagination) return;
        if (totalPages <= 1) {
            pagination.innerHTML = "";
            return;
        }
        var html = "";
        html += '<button class="page-btn" onclick="goToPage(' + (page - 1) + ')" ' + (page <= 1 ? "disabled" : "") + ">&#8592; Prev</button>";
        for (var i = 1; i <= totalPages; i++) {
            html += '<button class="page-btn' + (i === page ? " active" : "") + '" onclick="goToPage(' + i + ')">' + i + "</button>";
        }
        html += '<button class="page-btn" onclick="goToPage(' + (page + 1) + ')" ' + (page >= totalPages ? "disabled" : "") + ">Next &#8592;</button>";
        pagination.innerHTML = html;
    }

    window.goToPage = function (page) {
        loadPapers(page);
    };

    function escapeHtml(text) {
        if (!text) return "";
        var div = document.createElement("div");
        div.textContent = text;
        return div.innerHTML;
    }

    if (searchBtn) {
        searchBtn.addEventListener("click", function () {
            currentQuery = searchInput ? searchInput.value.trim() : "";
            currentPage = 1;
            loadPapers(1);
        });
    }

    if (searchInput) {
        searchInput.addEventListener("keyup", function (e) {
            if (e.key === "Enter") {
                currentQuery = searchInput.value.trim();
                currentPage = 1;
                loadPapers(1);
            }
        });
    }

    if (domainFilter) {
        domainFilter.addEventListener("change", function () {
            currentDomain = this.value;
            currentPage = 1;
            loadPapers(1);
        });
    }

    if (methodFilter) {
        methodFilter.addEventListener("change", function () {
            currentMethod = this.value;
            currentPage = 1;
            loadPapers(1);
        });
    }

    if (yearFilter) {
        yearFilter.addEventListener("change", function () {
            currentYear = this.value;
            currentPage = 1;
            loadPapers(1);
        });
    }

    if (sortBy) {
        sortBy.addEventListener("change", function () {
            currentSortBy = this.value;
            currentPage = 1;
            loadPapers(1);
        });
    }

    if (resetBtn) {
        resetBtn.addEventListener("click", function () {
            currentQuery = "";
            currentDomain = "";
            currentMethod = "";
            currentYear = "";
            currentSortBy = "year";
            currentSortOrder = "desc";
            if (searchInput) searchInput.value = "";
            if (domainFilter) domainFilter.value = "";
            if (methodFilter) methodFilter.value = "";
            if (yearFilter) yearFilter.value = "";
            if (sortBy) sortBy.value = "year";
            currentPage = 1;
            loadPapers(1);
        });
    }

    if (typeof PAPER_ID !== "undefined") {
        loadPaperDetail(PAPER_ID);
    } else {
        loadFilters();
        loadPapers(1);
    }

    function loadPaperDetail(id) {
        var container = document.getElementById("paperDetail");
        fetch("/api/papers/" + id)
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) {
                    container.innerHTML = '<div class="error-message">Paper not found.</div>';
                    return;
                }
                var p = resp.data;
                var html = '<div class="paper-detail-card">';
                html += '<h1>' + escapeHtml(p.title) + "</h1>";
                html += '<div class="paper-detail-meta">';
                html += '<span class="paper-tag year">' + p.year + "</span>";
                html += '<span class="paper-tag domain">' + escapeHtml(p.domain) + "</span>";
                html += '<span class="paper-tag method">' + escapeHtml(p.ai_method) + "</span>";
                html += "</div>";
                html += '<div class="paper-detail-section"><h3>Abstract</h3><p>' + escapeHtml(p.abstract) + "</p></div>";
                html += '<div class="paper-detail-section"><h3>Key Challenges</h3><p>' + escapeHtml(p.challenges) + "</p></div>";
                html += '<div class="paper-detail-section"><h3>Future Scope</h3><p>' + escapeHtml(p.future_scope) + "</p></div>";
                html += '<div class="paper-detail-section"><a href="' + window.location.pathname.replace(/\/\d+$/, "") + '" class="btn btn-secondary">&larr; Back to Papers</a></div>';
                html += "</div>";
                container.innerHTML = html;
            })
            .catch(function (err) {
                container.innerHTML = '<div class="error-message">Error: ' + err.message + "</div>";
            });
    }
});
