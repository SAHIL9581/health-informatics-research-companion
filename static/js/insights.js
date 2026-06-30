document.addEventListener("DOMContentLoaded", function () {
    var tabBtns = document.querySelectorAll(".tab-btn");
    tabBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
            tabBtns.forEach(function (b) { b.classList.remove("active"); });
            this.classList.add("active");
            document.querySelectorAll(".tab-panel").forEach(function (p) { p.classList.remove("active"); });
            var tabId = "tab-" + this.getAttribute("data-tab");
            var panel = document.getElementById(tabId);
            if (panel) panel.classList.add("active");
        });
    });

    loadTrends();
    loadDomains();
    loadMethods();
    loadChallenges();
    loadFuture();

    function loadTrends() {
        fetch("/api/insights?type=trends")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) return;
                var data = resp.data;
                var years = Object.keys(data).sort();
                var counts = years.map(function (y) { return data[y].total; });
                if (years.length > 0) {
                    HIRCCharts.createBar("trendChart", years, counts, "Publications");
                }
                var statsHtml = "";
                years.forEach(function (y) {
                    statsHtml += '<div class="stat-item"><div class="stat-label">' + y + "</div>";
                    statsHtml += '<div class="stat-value">' + data[y].total + "</div></div>";
                });
                document.getElementById("trendStats").innerHTML = statsHtml;
            })
            .catch(function (err) { console.error("Trends error:", err); });
    }

    function loadDomains() {
        fetch("/api/insights?type=domains")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) return;
                var data = resp.data;
                var labels = data.map(function (d) { return d.domain; });
                var values = data.map(function (d) { return d.count; });
                if (labels.length > 0) {
                    HIRCCharts.createPie("domainInsightChart", labels, values);
                }
                var statsHtml = "";
                data.forEach(function (d) {
                    statsHtml += '<div class="stat-item"><div class="stat-label">' + d.domain + "</div>";
                    statsHtml += '<div class="stat-value">' + d.count + " papers</div></div>";
                });
                document.getElementById("domainStats").innerHTML = statsHtml;
            })
            .catch(function (err) { console.error("Domains error:", err); });
    }

    function loadMethods() {
        fetch("/api/insights?type=methods")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) return;
                var data = resp.data;
                var labels = data.map(function (d) { return d.method; });
                var values = data.map(function (d) { return d.count; });
                if (labels.length > 0) {
                    HIRCCharts.createHorizontalBar("methodInsightChart", labels, values);
                }
                var statsHtml = "";
                data.forEach(function (d) {
                    statsHtml += '<div class="stat-item"><div class="stat-label">' + d.method + "</div>";
                    statsHtml += '<div class="stat-value">' + d.count + " papers</div></div>";
                });
                document.getElementById("methodStats").innerHTML = statsHtml;
            })
            .catch(function (err) { console.error("Methods error:", err); });
    }

    function loadChallenges() {
        fetch("/api/insights?type=challenges")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) return;
                var data = resp.data;
                var html = "";
                Object.keys(data).forEach(function (key) {
                    var item = data[key];
                    html += '<div class="challenge-card">';
                    html += '<div class="challenge-count">' + item.count + "</div>";
                    html += "<h3>" + key + "</h3>";
                    html += "<p>Papers addressing this challenge</p>";
                    html += '<ul class="challenge-examples">';
                    item.examples.forEach(function (ex) {
                        html += "<li>" + ex + "</li>";
                    });
                    html += "</ul></div>";
                });
                document.getElementById("challengesList").innerHTML = html || '<div class="empty-state">No challenge data available.</div>';
            })
            .catch(function (err) { console.error("Challenges error:", err); });
    }

    function loadFuture() {
        fetch("/api/insights?type=future")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) return;
                var data = resp.data;
                var html = "";
                Object.keys(data).forEach(function (key) {
                    var item = data[key];
                    html += '<div class="future-card-item">';
                    html += '<div class="challenge-count">' + item.count + "</div>";
                    html += "<h3>" + key + "</h3>";
                    html += "<p>Papers exploring this direction</p>";
                    html += '<ul class="challenge-examples">';
                    item.examples.forEach(function (ex) {
                        html += "<li>" + ex + "</li>";
                    });
                    html += "</ul></div>";
                });
                document.getElementById("futureList").innerHTML = html || '<div class="empty-state">No future direction data available.</div>';
            })
            .catch(function (err) { console.error("Future error:", err); });
    }
});
