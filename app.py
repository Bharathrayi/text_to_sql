from flask import Flask, request, jsonify, render_template_string
from agent import run_sql_agent

app = Flask(__name__)

HTML_DASHBOARD = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Autonomous SQL Analytics Agent</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { background-color: #0f172a; color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
        .main-card { background-color: #1e293b; border: 1px solid #334155; border-radius: 12px; }
        .sql-box { background-color: #090d16; border: 1px solid #1e293b; border-radius: 8px; font-family: monospace; }
        .badge-tag { background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.3); }
        .summary-card { background: rgba(34, 197, 94, 0.1); border: 1px solid rgba(34, 197, 94, 0.3); border-radius: 8px; }
        table { color: #f8fafc !important; }
        .table-dark-custom { background-color: #0f172a; border-color: #334155; }
        .table-dark-custom th { background-color: #1e293b; color: #94a3b8; border-color: #334155; }
        .table-dark-custom td { border-color: #334155; }
    </style>
</head>
<body class="py-5">
<div class="container" style="max-width: 900px;">
    
    <!-- Header -->
    <div class="text-center mb-5">
        <span class="badge badge-tag px-3 py-2 rounded-pill fw-semibold mb-3">AI Forward Deployed Platform</span>
        <h2 class="fw-bold tracking-tight">Autonomous Text-to-SQL Analytics Agent</h2>
        <p class="text-secondary small">Dynamically inspects schema, writes read-only queries with AST guardrails, executes on SQLite, and delivers synthesized summaries.</p>
    </div>

    <!-- Query Input Card -->
    <div class="main-card p-4 shadow mb-4">
        <label for="promptInput" class="form-label text-slate-200 fw-semibold">Ask any business query in plain English:</label>
        <div class="input-group">
            <input type="text" id="promptInput" class="form-control form-control-lg bg-dark text-white border-secondary" placeholder="e.g. Which city generated the highest delivered sales revenue?">
            <button class="btn btn-primary px-4 fw-semibold" id="btnRun" onclick="dispatchQuery()">Run Agent</button>
        </div>
        <div class="mt-3 small text-secondary">
            <strong>Sample queries to try:</strong>
            <span class="ms-2 text-info text-decoration-underline" role="button" onclick="fillInput(this)">List all cancelled orders with customer names</span> | 
            <span class="ms-2 text-info text-decoration-underline" role="button" onclick="fillInput(this)">What is the average order amount across all delivered orders?</span>
        </div>
    </div>

    <!-- Spinner -->
    <div id="loader" class="text-center my-5 d-none">
        <div class="spinner-border text-primary" role="status"></div>
        <div class="mt-2 text-secondary fw-semibold">Agent reasoning, introspecting schema & querying database...</div>
    </div>

    <!-- Response Dashboard -->
    <div id="resultView" class="main-card p-4 shadow d-none">
        <h5 class="fw-bold text-white mb-3">Executive Summary</h5>
        <div id="summaryContent" class="summary-card p-3 mb-4 text-success fw-medium"></div>

        <h6 class="fw-bold text-secondary mb-2">Synthesized SQL Query</h6>
        <div class="sql-box p-3 mb-4">
            <pre class="m-0 text-info"><code id="sqlDisplay"></code></pre>
        </div>

        <h6 class="fw-bold text-secondary mb-2">Retrieved Result Set</h6>
        <div class="table-responsive">
            <table class="table table-sm table-dark-custom align-middle mb-0" id="dataTable">
                <thead id="headTarget"></thead>
                <tbody id="bodyTarget"></tbody>
            </table>
        </div>
    </div>

</div>

<script>
function fillInput(el) {
    document.getElementById('promptInput').value = el.innerText;
}

async function dispatchQuery() {
    const inputElem = document.getElementById('promptInput');
    const query = inputElem.value.trim();
    if (!query) return;

    const loader = document.getElementById('loader');
    const resultView = document.getElementById('resultView');
    const btn = document.getElementById('btnRun');

    loader.classList.remove('d-none');
    resultView.classList.add('d-none');
    btn.disabled = true;

    try {
        const response = await fetch('/api/agent/query', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ question: query })
        });
        const payload = await response.json();

        loader.classList.add('d-none');
        btn.disabled = false;
        resultView.classList.remove('d-none');

        document.getElementById('summaryContent').innerText = payload.summary;
        document.getElementById('sqlDisplay').innerText = payload.generated_sql;

        const headTarget = document.getElementById('headTarget');
        const bodyTarget = document.getElementById('bodyTarget');
        headTarget.innerHTML = '';
        bodyTarget.innerHTML = '';

        if (payload.results && payload.results.columns && payload.results.columns.length > 0) {
            const hRow = document.createElement('tr');
            payload.results.columns.forEach(col => {
                const th = document.createElement('th');
                th.innerText = col;
                hRow.appendChild(th);
            });
            headTarget.appendChild(hRow);

            payload.results.rows.forEach(row => {
                const bRow = document.createElement('tr');
                row.forEach(val => {
                    const td = document.createElement('td');
                    td.innerText = val !== null ? val : 'NULL';
                    bRow.appendChild(td);
                });
                bodyTarget.appendChild(bRow);
            });
        }
    } catch (err) {
        loader.classList.add('d-none');
        btn.disabled = false;
        alert('Agent execution failed: ' + err);
    }
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_DASHBOARD)

@app.route("/api/agent/query", methods=["POST"])
def agent_endpoint():
    data = request.get_json(silent=True) or {}
    user_query = data.get("question", "").strip()
    if not user_query:
        return jsonify({"error": "Query prompt cannot be empty"}), 400

    agent_result = run_sql_agent(user_query)
    return jsonify(agent_result), 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)