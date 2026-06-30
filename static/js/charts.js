var HIRCCharts = {
    charts: {},

    defaultOptions: function () {
        return {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: {
                        color: "#8899b4",
                        font: { family: "-apple-system, BlinkMacSystemFont, sans-serif", size: 11 },
                    },
                },
            },
            scales: {
                x: {
                    ticks: { color: "#5a6d8a", font: { size: 11 } },
                    grid: { color: "rgba(30, 58, 94, 0.5)" },
                },
                y: {
                    ticks: { color: "#5a6d8a", font: { size: 11 } },
                    grid: { color: "rgba(30, 58, 94, 0.5)" },
                },
            },
        };
    },

    createBar: function (id, labels, values, label, color) {
        var canvas = document.getElementById(id);
        if (!canvas) return;
        if (this.charts[id]) this.charts[id].destroy();
        var ctx = canvas.getContext("2d");
        this.charts[id] = new Chart(ctx, {
            type: "bar",
            data: {
                labels: labels,
                datasets: [{
                    label: label || "Count",
                    data: values,
                    backgroundColor: color || "rgba(26, 107, 138, 0.7)",
                    borderColor: color || "#1a6b8a",
                    borderWidth: 1,
                }],
            },
            options: Object.assign({}, this.defaultOptions(), {
                plugins: {
                    legend: { display: false },
                },
            }),
        });
    },

    createPie: function (id, labels, values, colors) {
        var canvas = document.getElementById(id);
        if (!canvas) return;
        if (this.charts[id]) this.charts[id].destroy();
        var ctx = canvas.getContext("2d");
        var defaultColors = [
            "#1a6b8a", "#2ecc71", "#f39c12", "#e74c3c", "#3498db",
            "#9b59b6", "#1abc9c", "#e67e22", "#2c3e50", "#7f8c8d",
        ];
        this.charts[id] = new Chart(ctx, {
            type: "doughnut",
            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: colors || defaultColors.slice(0, labels.length),
                    borderColor: "#0f1d35",
                    borderWidth: 2,
                }],
            },
            options: Object.assign({}, this.defaultOptions(), {
                plugins: {
                    legend: {
                        position: "right",
                        labels: { color: "#8899b4", font: { size: 11 }, padding: 12 },
                    },
                },
            }),
        });
    },

    createLine: function (id, labels, datasets) {
        var canvas = document.getElementById(id);
        if (!canvas) return;
        if (this.charts[id]) this.charts[id].destroy();
        var ctx = canvas.getContext("2d");
        this.charts[id] = new Chart(ctx, {
            type: "line",
            data: {
                labels: labels,
                datasets: datasets.map(function (ds) {
                    return {
                        label: ds.label,
                        data: ds.data,
                        borderColor: ds.color || "#1a6b8a",
                        backgroundColor: ds.color || "#1a6b8a",
                        borderWidth: 2,
                        fill: false,
                        tension: 0.3,
                        pointRadius: 3,
                        pointHoverRadius: 5,
                    };
                }),
            },
            options: Object.assign({}, this.defaultOptions()),
        });
    },

    createHorizontalBar: function (id, labels, values, label, color) {
        var canvas = document.getElementById(id);
        if (!canvas) return;
        if (this.charts[id]) this.charts[id].destroy();
        var ctx = canvas.getContext("2d");
        this.charts[id] = new Chart(ctx, {
            type: "bar",
            data: {
                labels: labels,
                datasets: [{
                    label: label || "Count",
                    data: values,
                    backgroundColor: color || "rgba(26, 107, 138, 0.7)",
                    borderColor: color || "#1a6b8a",
                    borderWidth: 1,
                }],
            },
            options: Object.assign({}, this.defaultOptions(), {
                indexAxis: "y",
                plugins: { legend: { display: false } },
            }),
        });
    },

    createGroupedBar: function (id, labels, datasets) {
        var canvas = document.getElementById(id);
        if (!canvas) return;
        if (this.charts[id]) this.charts[id].destroy();
        var ctx = canvas.getContext("2d");
        var colors = ["#1a6b8a", "#2ecc71", "#f39c12", "#e74c3c", "#3498db"];
        this.charts[id] = new Chart(ctx, {
            type: "bar",
            data: {
                labels: labels,
                datasets: datasets.map(function (ds, i) {
                    return {
                        label: ds.label,
                        data: ds.data,
                        backgroundColor: colors[i % colors.length],
                        borderWidth: 0,
                    };
                }),
            },
            options: Object.assign({}, this.defaultOptions()),
        });
    },

    destroy: function (id) {
        if (this.charts[id]) {
            this.charts[id].destroy();
            delete this.charts[id];
        }
    },

    destroyAll: function () {
        Object.keys(this.charts).forEach(function (id) {
            HIRCCharts.charts[id].destroy();
        });
        this.charts = {};
    },
};
