
async function loadSummary() {
  const res = await fetch('/api/network/summary');
  const data = await res.json();
  document.getElementById('activeNodes').textContent = String(data.active_nodes ?? '--');
  document.getElementById('registeredNodes').textContent = String(data.registered_nodes ?? '--');
  document.getElementById('openPosts').textContent = String(data.open_posts ?? '--');
}

async function loadNodes() {
  const res = await fetch('/api/network/nodes');
  const data = await res.json();
  const body = document.getElementById('nodesBody');
  body.innerHTML = '';

  for (const node of data.nodes || []) {
    const tr = document.createElement('tr');
    const statusClass = node.status === 'active' ? 'status-active' : 'status-stale';
    tr.innerHTML = `
      <td>${node.node_id || ''}</td>
      <td class="${statusClass}">${node.status || ''}</td>
      <td>${node.age_seconds ?? ''}</td>
      <td>${(node.capabilities || []).join(', ')}</td>
    `;
    body.appendChild(tr);
  }
}

async function refresh() {
  try {
    await Promise.all([loadSummary(), loadNodes()]);
  } catch (err) {
    console.error(err);
  }
}

refresh();
setInterval(refresh, 5000);
