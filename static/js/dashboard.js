document.addEventListener("DOMContentLoaded", function () {
    function loadSummary() {
        fetch("/api/papers/statistics")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) return;
                var d = resp.data;
                document.getElementById("totalPapers").textContent = d.total || "--";
                document.getElementById("totalDomains").textContent = Object.keys(d.domains || {}).length || "--";
                document.getElementById("totalMethods").textContent = Object.keys(d.methods || {}).length || "--";

                var domainLabels = Object.keys(d.domains || {});
                var domainValues = Object.values(d.domains || {});
                if (domainLabels.length > 0) {
                    HIRCCharts.createPie("domainChart", domainLabels, domainValues);
                }

                var methodLabels = Object.keys(d.methods || {});
                var methodValues = Object.values(d.methods || {});
                if (methodLabels.length > 0) {
                    HIRCCharts.createHorizontalBar("methodChart", methodLabels, methodValues);
                }

                var yearLabels = Object.keys(d.years || {}).sort();
                var yearValues = yearLabels.map(function (y) { return d.years[y]; });
                if (yearLabels.length > 0) {
                    HIRCCharts.createBar("yearChart", yearLabels, yearValues, "Publications");
                }
            })
            .catch(function (err) {
                console.error("Dashboard load error:", err);
            });
    }

    loadSummary();
});
