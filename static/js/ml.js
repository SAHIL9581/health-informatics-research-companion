document.addEventListener("DOMContentLoaded", function () {
    var selectedModel = "Logistic Regression";

    var modelBtns = document.querySelectorAll(".model-btn");
    modelBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
            modelBtns.forEach(function (b) { b.classList.remove("active"); });
            this.classList.add("active");
            selectedModel = this.getAttribute("data-model");
        });
    });

    document.getElementById("runModelBtn").addEventListener("click", function () {
        runExperiment(selectedModel);
    });

    document.getElementById("compareAllBtn").addEventListener("click", function () {
        compareAllModels();
    });

    checkDatasetStatus();

    function checkDatasetStatus() {
        fetch("/dataset/status")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                var badge = document.querySelector("#mlDatasetStatus .status-badge");
                if (resp.success && resp.data && resp.data.loaded) {
                    badge.className = "status-badge loaded";
                    badge.textContent = "Dataset loaded: " + resp.data.filename + " (" + resp.data.rows + " rows)";
                } else {
                    badge.className = "status-badge empty";
                    badge.textContent = "No dataset loaded";
                }
            })
            .catch(function () {});
    }

    function runExperiment(modelName) {
        var resultsDiv = document.getElementById("mlResults");
        resultsDiv.innerHTML = '<div class="loading">Running ' + modelName + " experiment...</div>";

        fetch("/ml/train", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ model: modelName, test_size: 0.2 }),
        })
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) {
                    resultsDiv.innerHTML = '<div class="error-message">' + (resp.error || "Experiment failed") + "</div>";
                    return;
                }
                renderSingleResult(resp.data);
            })
            .catch(function (err) {
                resultsDiv.innerHTML = '<div class="error-message">Error: ' + err.message + "</div>";
            });
    }

    function renderSingleResult(data) {
        if (data.error) {
            document.getElementById("mlResults").innerHTML = '<div class="error-message">' + data.error + "</div>";
            return;
        }
        var m = data.metrics;
        var html = "";

        html += '<div class="panel-header"><h3>' + data.model_name + " - Results</h3>";
        html += "<p>Train: " + data.train_size + " samples | Test: " + data.test_size + " samples</p></div>";

        html += '<div class="metrics-grid">';
        var metrics = [
            { label: "Accuracy", value: m.accuracy, id: "acc" },
            { label: "Precision", value: m.precision, id: "prec" },
            { label: "Recall", value: m.recall, id: "rec" },
            { label: "F1 Score", value: m.f1_score, id: "f1" },
        ];
        metrics.forEach(function (metric) {
            var cls = "metric-value";
            if (metric.value >= 0.8) cls += " good";
            else if (metric.value >= 0.6) cls += " ok";
            else cls += " bad";
            html += '<div class="metric-card"><h4>' + metric.label + '</h4><div class="' + cls + '">' + (metric.value * 100).toFixed(1) + "%</div></div>";
        });
        html += "</div>";

        var cm = m.confusion_matrix;
        html += '<div class="stat-block"><h4>Confusion Matrix</h4>';
        html += '<div class="confusion-matrix">';
        html += '<div class="cm-cell"></div>';
        html += '<div class="cm-cell" style="font-size:11px;color:var(--text-secondary)">Predicted: 0</div>';
        html += '<div class="cm-cell" style="font-size:11px;color:var(--text-secondary)">Predicted: 1</div>';
        html += '<div class="cm-cell" style="font-size:11px;color:var(--text-secondary)">Actual: 0</div>';
        html += '<div class="cm-cell tn"><div class="cm-value">' + cm.tn + '</div><div class="cm-label">TN</div></div>';
        html += '<div class="cm-cell fp"><div class="cm-value">' + cm.fp + '</div><div class="cm-label">FP</div></div>';
        html += '<div class="cm-cell" style="font-size:11px;color:var(--text-secondary)">Actual: 1</div>';
        html += '<div class="cm-cell fn"><div class="cm-value">' + cm.fn + '</div><div class="cm-label">FN</div></div>';
        html += '<div class="cm-cell tp"><div class="cm-value">' + cm.tp + '</div><div class="cm-label">TP</div></div>';
        html += "</div></div>";

        html += '<div class="stat-block"><h4>Classification Report</h4>';
        html += '<table class="data-table"><thead><tr><th>Class</th><th>Precision</th><th>Recall</th><th>F1-Score</th></tr></thead><tbody>';
        var cr = m.classification_report || {};
        Object.keys(cr).forEach(function (cls) {
            html += "<tr><td>Class " + cls + "</td>";
            html += "<td>" + (cr[cls].precision || 0) + "</td>";
            html += "<td>" + (cr[cls].recall || 0) + "</td>";
            html += "<td>" + (cr[cls]["f1-score"] || 0) + "</td></tr>";
        });
        html += "</tbody></table></div>";

        document.getElementById("mlResults").innerHTML = html;
    }

    function compareAllModels() {
        var resultsDiv = document.getElementById("mlResults");
        resultsDiv.innerHTML = '<div class="loading">Running all models for comparison...</div>';

        fetch("/ml/compare", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ test_size: 0.2 }),
        })
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (!resp.success) {
                    resultsDiv.innerHTML = '<div class="error-message">' + (resp.error || "Comparison failed") + "</div>";
                    return;
                }
                renderComparison(resp.data);
            })
            .catch(function (err) {
                resultsDiv.innerHTML = '<div class="error-message">Error: ' + err.message + "</div>";
            });
    }

    function renderComparison(data) {
        var html = '<div class="panel-header"><h3>Model Comparison</h3></div>';

        html += '<div class="comparison-chart-container">';
        html += '<canvas id="comparisonChart" style="max-height:300px"></canvas>';
        html += "</div>";

        html += '<div style="overflow-x:auto;margin-top:16px">';
        html += '<table class="data-table"><thead><tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1 Score</th></tr></thead><tbody>';

        var labels = [];
        var accData = [];
        var precData = [];
        var recData = [];
        var f1Data = [];

        Object.keys(data).forEach(function (name) {
            labels.push(name);
            var result = data[name];
            if (result.error) {
                html += "<tr><td>" + name + "</td><td colspan='4' style='color:var(--danger)'>Error: " + result.error + "</td></tr>";
                accData.push(0);
                precData.push(0);
                recData.push(0);
                f1Data.push(0);
            } else {
                var m = result.metrics;
                html += "<tr><td><strong>" + name + "</strong></td>";
                html += "<td>" + (m.accuracy * 100).toFixed(1) + "%</td>";
                html += "<td>" + (m.precision * 100).toFixed(1) + "%</td>";
                html += "<td>" + (m.recall * 100).toFixed(1) + "%</td>";
                html += "<td>" + (m.f1_score * 100).toFixed(1) + "%</td></tr>";
                accData.push(+(m.accuracy * 100).toFixed(1));
                precData.push(+(m.precision * 100).toFixed(1));
                recData.push(+(m.recall * 100).toFixed(1));
                f1Data.push(+(m.f1_score * 100).toFixed(1));
            }
        });

        html += "</tbody></table></div>";
        document.getElementById("mlResults").innerHTML = html;

        if (labels.length > 0) {
            HIRCCharts.createGroupedBar("comparisonChart", labels, [
                { label: "Accuracy", data: accData },
                { label: "Precision", data: precData },
                { label: "Recall", data: recData },
                { label: "F1 Score", data: f1Data },
            ]);
        }
    }
});
