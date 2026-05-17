console.log("DeepRepoInsight loaded");

async function analyzeRepo() {
    const repoUrl = document.getElementById("repoUrl").value.trim();
    if (!repoUrl) return alert("Please enter a GitHub repository URL.");

    document.getElementById("loader").classList.remove("hidden");
    document.getElementById("results").classList.add("hidden");
    document.getElementById("downloadBtn").classList.add("hidden");

    try {
        const res = await fetch("/api/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ repo_url: repoUrl })
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || "Server error");
        }

        const data = await res.json();
        console.log("Full API response:", data);

        document.getElementById("loader").classList.add("hidden");
        document.getElementById("results").classList.remove("hidden");

        renderResults(data);

    } catch (e) {
        console.error(e);
        document.getElementById("loader").classList.add("hidden");
        alert("Error: " + e.message);
    }
}

function renderResults(data) {
    // FIX: metrics and risk_analysis are separate objects
    const m = data.metrics || {};
    const risk = data.risk_analysis || {};

    console.log("Metrics:", m);
    console.log("Risk:", risk);

    renderRiskBox(risk);
    renderMetrics(m, risk);
    renderHotFiles(m.hot_files || []);
    renderCharts(m);
    renderGraph(data.graph || { nodes: [], links: [] });
    setupDownloadButton(data.pdf_path);
}

function renderRiskBox(risk) {
    const riskBox = document.getElementById("riskBox");
    const level = risk.risk_level || "Unknown";
    const score = risk.risk_score ?? "N/A";
    const levelClass = {
        "Low": "risk-low",
        "Medium": "risk-medium",
        "High": "risk-high"
    }[level] || "";

    riskBox.className = levelClass;
    riskBox.innerHTML = `
        <h2>Risk Level: ${level}</h2>
        <p>Overall Risk Score: <strong>${score} / 100</strong></p>
        <div style="display:flex; gap:20px; justify-content:center; flex-wrap:wrap; margin-top:10px; font-size:0.9rem;">
            <span>Complexity: ${risk.complexity_score ?? "N/A"}</span>
            <span>Doc Score: ${risk.documentation_score ?? "N/A"}</span>
            <span>Churn Impact: ${risk.churn_impact ?? "N/A"}</span>
        </div>
    `;
}

function renderMetrics(m, risk) {
    document.getElementById("metricsBox").innerHTML = `
        <div class="metric-grid">
            <div class="card"><strong>Total Files</strong><br>${m.total_files ?? 0}</div>
            <div class="card"><strong>Python Files</strong><br>${m.python_files ?? 0}</div>
            <div class="card"><strong>Total Lines</strong><br>${(m.total_lines ?? 0).toLocaleString()}</div>
            <div class="card"><strong>Functions</strong><br>${m.functions ?? 0}</div>
            <div class="card"><strong>Classes</strong><br>${m.classes ?? 0}</div>
            <div class="card"><strong>Imports</strong><br>${m.imports ?? 0}</div>
            <div class="card"><strong>Doc Coverage</strong><br>${m.doc_coverage ?? 0}%</div>
            <div class="card"><strong>Avg Function Length</strong><br>${m.avg_function_length ?? 0} lines</div>
            <div class="card"><strong>Total Commits</strong><br>${m.total_commits ?? 0}</div>
            <div class="card"><strong>Churn Score</strong><br>${m.churn_score ?? 0}</div>
        </div>
    `;
}

function renderHotFiles(hotFiles) {
    const container = document.getElementById("hotFilesBox");
    if (!container) return;

    if (!hotFiles.length) {
        container.innerHTML = "<p style='color:#94a3b8'>No git history found.</p>";
        return;
    }

    const rows = hotFiles.map(f => `
        <tr>
            <td style="padding:8px 12px; font-family:monospace; font-size:0.85rem">${f.file}</td>
            <td style="padding:8px 12px; text-align:center">
                <span style="background:#7f1d1d; color:#f87171; padding:2px 10px; border-radius:20px">${f.churn}</span>
            </td>
        </tr>
    `).join("");

    container.innerHTML = `
        <table style="width:100%; border-collapse:collapse">
            <thead>
                <tr style="color:#94a3b8; font-size:0.85rem">
                    <th style="padding:8px 12px; text-align:left">File</th>
                    <th style="padding:8px 12px; text-align:center">Commit Changes</th>
                </tr>
            </thead>
            <tbody>${rows}</tbody>
        </table>
    `;
}

function renderCharts(m) {
    if (window.chartInstance) window.chartInstance.destroy();
    if (window.docChartInstance) window.docChartInstance.destroy();

    window.chartInstance = new Chart(document.getElementById("structureChart"), {
        type: "bar",
        data: {
            labels: ["Functions", "Classes", "Imports"],
            datasets: [{
                label: "Count",
                data: [m.functions || 0, m.classes || 0, m.imports || 0],
                backgroundColor: ["#60a5fa", "#a78bfa", "#34d399"]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: { y: { ticks: { color: "#94a3b8" }, grid: { color: "#334155" } }, x: { ticks: { color: "#94a3b8" }, grid: { color: "#334155" } } }
        }
    });

    window.docChartInstance = new Chart(document.getElementById("docChart"), {
        type: "doughnut",
        data: {
            labels: ["Documented", "Undocumented"],
            datasets: [{
                data: [m.documented_functions || 0, m.undocumented_functions || 0],
                backgroundColor: ["#4ade80", "#f87171"],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: "#e2e8f0" } } }
        }
    });
}

function renderGraph(graph) {
    const container = document.getElementById("graphContainer");
    if (!container) return;
    if (!graph.nodes.length) {
        container.innerHTML += "<p style='color:#94a3b8; text-align:center'>No dependency graph data.</p>";
        return;
    }

    const width = container.clientWidth || 800;
    const height = 560;

    // Clear old SVG
    const old = container.querySelector("svg");
    if (old) old.remove();

    const svg = d3.select(container).append("svg")
        .attr("width", width)
        .attr("height", height);

    const simulation = d3.forceSimulation(graph.nodes)
        .force("link", d3.forceLink(graph.links).id(d => d.id).distance(80))
        .force("charge", d3.forceManyBody().strength(-200))
        .force("center", d3.forceCenter(width / 2, height / 2));

    const link = svg.append("g")
        .selectAll("line")
        .data(graph.links)
        .enter().append("line")
        .attr("stroke", "#334155")
        .attr("stroke-width", 1.5);

    const node = svg.append("g")
        .selectAll("circle")
        .data(graph.nodes)
        .enter().append("circle")
        .attr("r", d => 5 + Math.min((d.weight || 1) * 3, 15))
        .attr("fill", "#60a5fa")
        .attr("stroke", "#1e293b")
        .attr("stroke-width", 2)
        .call(d3.drag()
            .on("start", (event, d) => { if (!event.active) simulation.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y; })
            .on("drag", (event, d) => { d.fx = event.x; d.fy = event.y; })
            .on("end", (event, d) => { if (!event.active) simulation.alphaTarget(0); d.fx = null; d.fy = null; }));

    node.append("title").text(d => d.full_path);

    const label = svg.append("g")
        .selectAll("text")
        .data(graph.nodes)
        .enter().append("text")
        .text(d => d.name)
        .attr("font-size", "10px")
        .attr("fill", "#94a3b8")
        .attr("dx", 10)
        .attr("dy", 4);

    simulation.on("tick", () => {
        link.attr("x1", d => d.source.x).attr("y1", d => d.source.y)
            .attr("x2", d => d.target.x).attr("y2", d => d.target.y);
        node.attr("cx", d => d.x).attr("cy", d => d.y);
        label.attr("x", d => d.x).attr("y", d => d.y);
    });
}

// FIX: download uses an API endpoint, not a raw file path
function setupDownloadButton(pdfPath) {
    const btn = document.getElementById("downloadBtn");
    if (!btn || !pdfPath) return;

    btn.classList.remove("hidden");
    btn.onclick = () => {
        const filename = pdfPath.split(/[\\/]/).pop();
        window.location.href = `/api/download-report?filename=${encodeURIComponent(filename)}`;
    };
}

window.analyzeRepo = analyzeRepo;