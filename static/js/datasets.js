document.addEventListener("DOMContentLoaded", function () {
    var currentData = null;
    var currentHeaders = null;

    var tabBtns = document.querySelectorAll(".dataset-tabs .tab-btn");
    tabBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
            tabBtns.forEach(function (b) { b.classList.remove("active"); });
            this.classList.add("active");
            document.querySelectorAll(".datasets-container .tab-panel").forEach(function (p) {
                p.classList.remove("active");
            });
            var tabId = "tab-" + this.getAttribute("data-tab");
            var panel = document.getElementById(tabId);
            if (panel) panel.classList.add("active");
        });
    });

    document.getElementById("loadSampleBtn").addEventListener("click", function () {
        loadSample();
    });

    document.getElementById("uploadForm").addEventListener("submit", function (e) {
        e.preventDefault();
        uploadFile();
    });

    function loadSample() {
        var btn = document.getElementById("loadSampleBtn");
        btn.disabled = true;
        btn.textContent = "Loading...";
        fetch("/dataset/load-sample", { method: "POST" })
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (resp.success) {
                    showStatus(resp.data);
                    refreshAllTabs();
                } else {
                    alert("Error: " + (resp.error || "Failed to load sample dataset"));
                }
            })
            .catch(function (err) {
                alert("Error: " + err.message);
            })
            .finally(function () {
                btn.disabled = false;
                btn.textContent = "Load Sample Healthcare Dataset";
            });
    }

    function uploadFile() {
        var fileInput = document.getElementById("fileInput");
        var file = fileInput.files[0];
        if (!file) {
            alert("Please select a CSV file.");
            return;
        }
        var formData = new FormData();
        formData.append("file", file);
        var btn = document.querySelector("#uploadForm .btn-primary");
        btn.disabled = true;
        btn.textContent = "Uploading...";
        fetch("/dataset/upload", { method: "POST", body: formData })
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (resp.success) {
                    showStatus(resp.data);
                    refreshAllTabs();
                } else {
                    alert("Upload error: " + (resp.error || "Unknown error"));
                }
            })
            .catch(function (err) {
                alert("Upload error: " + err.message);
            })
            .finally(function () {
                btn.disabled = false;
                btn.textContent = "Upload & Analyze";
                fileInput.value = "";
            });
    }

    function showStatus(data) {
        var container = document.getElementById("datasetStatus");
        if (!data) {
            container.innerHTML = '<div class="status-placeholder">No dataset loaded.</div>';
            return;
        }
        container.innerHTML =
            '<div class="status-info">' +
            '<div class="status-item"><div class="label">Rows</div><div class="value">' + (data.rows || 0) + "</div></div>" +
            '<div class="status-item"><div class="label">Columns</div><div class="value">' + (data.columns || 0) + "</div></div>" +
            '<div class="status-item"><div class="label">File</div><div class="value" style="font-size:14px">' + (data.filename || "N/A") + "</div></div>" +
            "</div>";
    }

    function refreshAllTabs() {
        loadProfile();
        loadPreview();
        loadStats();
        loadCorrelation();
        loadPreprocess();
    }

    function loadProfile() {
        fetch("/dataset/profile")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                var container = document.getElementById("profileContent");
                if (!resp.success) {
                    container.innerHTML = '<div class="error-message">' + (resp.error || "Failed to load profile") + "</div>";
                    return;
                }
                var d = resp.data;
                var html =
                    '<div class="profile-stat"><div class="label">Rows</div><div class="value">' + d.rows + "</div></div>" +
                    '<div class="profile-stat"><div class="label">Columns</div><div class="value">' + d.columns + "</div></div>" +
                    '<div class="profile-stat"><div class="label">Numeric</div><div class="value">' + (d.numeric_columns ? d.numeric_columns.length : 0) + "</div></div>" +
                    '<div class="profile-stat"><div class="label">Categorical</div><div class="value">' + (d.categorical_columns ? d.categorical_columns.length : 0) + "</div></div>";
                if (d.class_distribution && Object.keys(d.class_distribution).length > 0) {
                    html += '<div class="profile-stat" style="grid-column:1/-1"><div class="label">Class Distribution</div><div class="value" style="font-size:14px">';
                    Object.keys(d.class_distribution).forEach(function (cls) {
                        html += cls + ": " + d.class_distribution[cls] + " | ";
                    });
                    html += "</div></div>";
                }
                container.innerHTML = html;
            })
            .catch(function (err) {
                document.getElementById("profileContent").innerHTML = '<div class="error-message">' + err.message + "</div>";
            });
    }

    function loadPreview() {
        fetch("/dataset/preview?rows=15")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                var container = document.getElementById("previewContent");
                if (!resp.success) {
                    container.innerHTML = '<div class="error-message">' + (resp.error || "Failed to load preview") + "</div>";
                    return;
                }
                var d = resp.data;
                if (!d.rows || d.rows.length === 0) {
                    container.innerHTML = '<div class="empty-state">No data to preview.</div>';
                    return;
                }
                var headers = d.headers || Object.keys(d.rows[0]);
                var html = '<table class="data-table"><thead><tr>';
                headers.forEach(function (h) {
                    html += "<th>" + h + "</th>";
                });
                html += "</tr></thead><tbody>";
                d.rows.forEach(function (row) {
                    html += "<tr>";
                    headers.forEach(function (h) {
                        html += "<td>" + (row[h] !== undefined ? row[h] : "") + "</td>";
                    });
                    html += "</tr>";
                });
                html += "</tbody></table>";
                if (d.rows.length >= 15) {
                    html += '<p class="table-note">Showing first 15 rows</p>';
                }
                container.innerHTML = html;
            })
            .catch(function (err) {
                document.getElementById("previewContent").innerHTML = '<div class="error-message">' + err.message + "</div>";
            });
    }

    function loadStats() {
        fetch("/dataset/profile")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                var container = document.getElementById("statsContent");
                if (!resp.success) {
                    container.innerHTML = '<div class="error-message">' + (resp.error || "Failed to load stats") + "</div>";
                    return;
                }
                var d = resp.data;
                var stats = d.descriptive_stats;
                if (!stats || Object.keys(stats).length === 0) {
                    container.innerHTML = '<div class="empty-state">No numeric columns found for statistics.</div>';
                    return;
                }
                var html = "";
                Object.keys(stats).forEach(function (col) {
                    var s = stats[col];
                    html += '<div class="stat-block"><h4>' + col + "</h4>";
                    html += '<div class="stat-grid-inner">';
                    html += '<div class="stat-cell"><div class="s-label">Count</div><div class="s-value">' + (s.count || 0) + "</div></div>";
                    html += '<div class="stat-cell"><div class="s-label">Mean</div><div class="s-value">' + (s.mean !== null ? s.mean : "N/A") + "</div></div>";
                    html += '<div class="stat-cell"><div class="s-label">Std</div><div class="s-value">' + (s.std !== null ? s.std : "N/A") + "</div></div>";
                    html += '<div class="stat-cell"><div class="s-label">Min</div><div class="s-value">' + (s.min !== null ? s.min : "N/A") + "</div></div>";
                    html += '<div class="stat-cell"><div class="s-label">Median</div><div class="s-value">' + (s.median !== null ? s.median : "N/A") + "</div></div>";
                    html += '<div class="stat-cell"><div class="s-label">Max</div><div class="s-value">' + (s.max !== null ? s.max : "N/A") + "</div></div>";
                    html += '<div class="stat-cell"><div class="s-label">Q1</div><div class="s-value">' + (s.q1 !== null ? s.q1 : "N/A") + "</div></div>";
                    html += '<div class="stat-cell"><div class="s-label">Q3</div><div class="s-value">' + (s.q3 !== null ? s.q3 : "N/A") + "</div></div>";
                    html += '<div class="stat-cell"><div class="s-label">Missing</div><div class="s-value">' + (s.missing || 0) + "</div></div>";
                    html += '<div class="stat-cell"><div class="s-label">Missing%</div><div class="s-value">' + (s.missing_pct || 0) + "%</div></div>";
                    html += "</div></div>";
                });
                container.innerHTML = html;
            })
            .catch(function (err) {
                document.getElementById("statsContent").innerHTML = '<div class="error-message">' + err.message + "</div>";
            });
    }

    function loadCorrelation() {
        fetch("/dataset/profile")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                var container = document.getElementById("correlationContent");
                if (!resp.success) {
                    container.innerHTML = '<div class="error-message">Loading...</div>';
                    return;
                }
                var d = resp.data;
                var corr = d.correlation_matrix;
                var cols = Object.keys(corr || {});
                if (cols.length === 0) {
                    container.innerHTML = '<div class="empty-state">Not enough numeric data for correlation.</div>';
                    return;
                }
                var html = '<div class="correlation-grid" style="overflow-x:auto"><div class="corr-row"><div class="corr-label"></div>';
                cols.forEach(function (c) {
                    html += '<div class="corr-label" style="font-weight:600">' + c.substring(0, 8) + "</div>";
                });
                html += "</div>";
                cols.forEach(function (r1) {
                    html += '<div class="corr-row"><div class="corr-label">' + r1.substring(0, 8) + "</div>";
                    cols.forEach(function (r2) {
                        var val = corr[r1] ? corr[r1][r2] : null;
                        if (val === null || val === undefined) {
                            html += '<div class="corr-cell" style="background:#132743">--</div>';
                        } else {
                            var intensity = Math.abs(val);
                            var r = Math.round(255 * (1 - intensity));
                            var g = Math.round(200 * (1 - intensity));
                            var b = Math.round(60 * (1 - intensity));
                            var bg = val > 0 ? "rgb(" + r + "," + g + "," + b + ")" : "rgb(" + (50 + r * 0.2) + "," + (50 + g * 0.2) + "," + (50 + b * 0.2) + ")";
                            html += '<div class="corr-cell" style="background:' + bg + '">' + val.toFixed(2) + "</div>";
                        }
                    });
                    html += "</div>";
                });
                html += "</div>";
                container.innerHTML = html;
            })
            .catch(function (err) {
                document.getElementById("correlationContent").innerHTML = '<div class="error-message">' + err.message + "</div>";
            });
    }

    function loadPreprocess() {
        var container = document.getElementById("preprocessContent");
        var html =
            '<div class="preprocess-controls">' +
            '<h3>Preprocessing Pipeline</h3>' +
            '<p style="color:var(--text-secondary);font-size:13px">Select the columns and operations to apply:</p>' +
            '<div style="display:flex;gap:8px;flex-wrap:wrap" id="opControls">' +
            '<button class="op-btn" data-op="drop_missing">Drop Missing</button>' +
            '<button class="op-btn" data-op="fill_mean">Fill Mean</button>' +
            '<button class="op-btn" data-op="fill_median">Fill Median</button>' +
            '<button class="op-btn" data-op="fill_zero">Fill Zero</button>' +
            '<button class="op-btn" data-op="normalize">Normalize</button>' +
            '<button class="op-btn" data-op="standardize">Standardize</button>' +
            '<button class="op-btn" data-op="encode">Label Encode</button>' +
            '<button class="op-btn" data-op="drop_column">Drop Column</button>' +
            "</div>" +
            '<div style="display:flex;gap:8px">' +
            '<input type="text" id="opColumn" class="form-input" placeholder="Column name (e.g., age)" style="max-width:200px">' +
            '<button id="applyOpBtn" class="btn btn-primary">Apply</button>' +
            '<button id="resetPreprocessBtn" class="btn btn-secondary">Reset</button>' +
            "</div>" +
            '<div id="preprocessReport" class="preprocess-report" style="display:none"></div>' +
            '<div id="preprocessPreview" class="table-wrapper" style="display:none;margin-top:12px"></div>' +
            "</div>";
        container.innerHTML = html;

        document.querySelectorAll(".op-btn").forEach(function (btn) {
            btn.addEventListener("click", function () {
                document.querySelectorAll(".op-btn").forEach(function (b) { b.classList.remove("active"); });
                this.classList.add("active");
            });
        });

        document.getElementById("applyOpBtn").addEventListener("click", function () {
            var activeOp = document.querySelector(".op-btn.active");
            if (!activeOp) {
                alert("Select a preprocessing operation first.");
                return;
            }
            var column = document.getElementById("opColumn").value.trim();
            if (!column && activeOp.getAttribute("data-op") !== "drop_column") {
                alert("Enter a column name.");
                return;
            }
            var operation = {
                type: activeOp.getAttribute("data-op"),
                column: column,
            };
            fetch("/dataset/preprocess", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ operations: [operation] }),
            })
                .then(function (r) { return r.json(); })
                .then(function (resp) {
                    var reportDiv = document.getElementById("preprocessReport");
                    var previewDiv = document.getElementById("preprocessPreview");
                    if (!resp.success) {
                        reportDiv.style.display = "block";
                        reportDiv.innerHTML = '<div class="error-message">' + (resp.error || "Operation failed") + "</div>";
                        previewDiv.style.display = "none";
                        return;
                    }
                    var d = resp.data;
                    reportDiv.style.display = "block";
                    var reportHtml = "<h4>Preprocessing Report</h4>";
                    d.report.forEach(function (r) {
                        reportHtml += '<div class="report-item">' + r + "</div>";
                    });
                    reportHtml += '<div class="report-item">Total rows: ' + d.total_rows + "</div>";
                    reportDiv.innerHTML = reportHtml;

                    if (d.data && d.data.length > 0) {
                        previewDiv.style.display = "block";
                        var headers = d.headers || Object.keys(d.data[0]);
                        var tblHtml = '<table class="data-table"><thead><tr>';
                        headers.forEach(function (h) {
                            tblHtml += "<th>" + h + "</th>";
                        });
                        tblHtml += "</tr></thead><tbody>";
                        d.data.forEach(function (row) {
                            tblHtml += "<tr>";
                            headers.forEach(function (h) {
                                tblHtml += "<td>" + (row[h] !== undefined ? row[h] : "") + "</td>";
                            });
                            tblHtml += "</tr>";
                        });
                        tblHtml += "</tbody></table><p class='table-note'>Showing first 50 rows</p>";
                        previewDiv.innerHTML = tblHtml;
                    } else {
                        previewDiv.style.display = "none";
                    }
                })
                .catch(function (err) {
                    alert("Error: " + err.message);
                });
        });

        document.getElementById("resetPreprocessBtn").addEventListener("click", function () {
            document.getElementById("preprocessReport").style.display = "none";
            document.getElementById("preprocessPreview").style.display = "none";
            document.getElementById("opColumn").value = "";
            document.querySelectorAll(".op-btn").forEach(function (b) { b.classList.remove("active"); });
        });
    }

    checkDatasetStatus();

    function checkDatasetStatus() {
        fetch("/dataset/status")
            .then(function (r) { return r.json(); })
            .then(function (resp) {
                if (resp.success && resp.data && resp.data.loaded) {
                    showStatus(resp.data);
                    refreshAllTabs();
                }
            })
            .catch(function () {});
    }
});
