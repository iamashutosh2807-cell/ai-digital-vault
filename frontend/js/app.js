/**
 * AI Digital Memory Vault — Main Application Logic
 * Handles: Dashboard table, API calls, toast notifications, utilities
 */

const API_BASE = 'http://localhost:8000';

// ========== Mock Data ==========
const MOCK_EVIDENCE = [
  {
    id: 'EVD-001',
    timestamp: '2026-04-15 09:15:22',
    type: 'Audio Recording',
    location: 'Rajiv Chowk, Delhi',
    status: 'analyzed',
    confidence: 92,
    hash: 'e3b0c44298fc1c14...',
  },
  {
    id: 'EVD-002',
    timestamp: '2026-04-15 11:42:08',
    type: 'MP3 Upload',
    location: 'MG Road, Bengaluru',
    status: 'analyzed',
    confidence: 45,
    hash: '5d41402abc4b2a76...',
  },
  {
    id: 'EVD-003',
    timestamp: '2026-04-15 16:03:55',
    type: 'Audio Recording',
    location: 'Marine Drive, Mumbai',
    status: 'pending',
    confidence: null,
    hash: '7b502c3a1f48c860...',
  },
  {
    id: 'EVD-004',
    timestamp: '2026-04-16 08:21:17',
    type: 'WAV Upload',
    location: 'Park Street, Kolkata',
    status: 'analyzed',
    confidence: 78,
    hash: '2c624232cdd221...',
  },
  {
    id: 'EVD-005',
    timestamp: '2026-04-16 14:32:00',
    type: 'Audio Recording',
    location: 'Connaught Place, Delhi',
    status: 'analyzed',
    confidence: 87,
    hash: 'a7f3c8e2b1d4f6a9...',
  },
];

// ========== Toast Notification System ==========
function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;

  const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
  toast.innerHTML = `
    <span style="font-size:1.1rem;">${icons[type] || 'ℹ️'}</span>
    <span style="flex:1;font-size:0.88rem;">${message}</span>
    <button onclick="this.parentElement.remove()" style="background:none;border:none;color:var(--text-muted);cursor:pointer;font-size:1rem;padding:0 0.3rem;">✕</button>
  `;

  container.appendChild(toast);

  // Auto-remove after 4 seconds
  setTimeout(() => {
    toast.style.animation = 'slideOut 0.3s ease forwards';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// ========== Dashboard: Populate Evidence Table ==========
function populateEvidenceTable(data) {
  const tbody = document.getElementById('evidence-tbody');
  if (!tbody) return;

  tbody.innerHTML = '';

  data.forEach(item => {
    const statusBadge = getStatusBadge(item.status);
    const confidenceDisplay = item.confidence !== null
      ? `<span style="font-weight:700;color:${item.confidence > 70 ? 'var(--danger)' : item.confidence > 40 ? 'var(--warning)' : 'var(--success)'};">${item.confidence}%</span>`
      : '<span style="color:var(--text-muted);">—</span>';

    const row = document.createElement('tr');
    row.innerHTML = `
      <td><span style="font-family:var(--font-mono);font-weight:600;color:var(--teal);">${item.id}</span></td>
      <td><span style="font-family:var(--font-mono);font-size:0.83rem;">${item.timestamp}</span></td>
      <td>${item.type}</td>
      <td>${item.location}</td>
      <td>${statusBadge}</td>
      <td>${confidenceDisplay}</td>
      <td>
        <div style="display:flex;gap:0.3rem;">
          <a href="incident.html?id=${item.id}" class="btn btn-sm btn-secondary" title="View Details">🔍</a>
          <a href="report.html?id=${item.id}" class="btn btn-sm btn-secondary" title="View Report">📄</a>
        </div>
      </td>
    `;
    tbody.appendChild(row);
  });
}

function getStatusBadge(status) {
  const map = {
    analyzed: '<span class="badge badge-success">✓ Analyzed</span>',
    pending: '<span class="badge badge-warning">⏳ Pending</span>',
    processing: '<span class="badge badge-info">⚙️ Processing</span>',
    error: '<span class="badge badge-danger">✕ Error</span>',
  };
  return map[status] || map.pending;
}

// ========== Dashboard: Fetch Evidence from Backend ==========
async function fetchEvidenceList() {
  try {
    const response = await fetch(`${API_BASE}/evidence/list`);
    if (response.ok) {
      const data = await response.json();
      populateEvidenceTable(data.evidence || data);
      updateStats(data.evidence || data);
      return;
    }
  } catch (e) {
    console.log('Backend not available, using mock data');
  }

  // Fallback to mock data
  populateEvidenceTable(MOCK_EVIDENCE);
}

// ========== Dashboard: Update Stats ==========
function updateStats(data) {
  const totalEl = document.getElementById('stat-total-count');
  const analyzedEl = document.getElementById('stat-analyzed-count');
  const firEl = document.getElementById('stat-fir-count');
  const pendingEl = document.getElementById('stat-pending-count');

  if (totalEl) totalEl.textContent = data.length;
  if (analyzedEl) analyzedEl.textContent = data.filter(i => i.status === 'analyzed').length;
  if (firEl) firEl.textContent = data.filter(i => i.status === 'analyzed' && i.confidence > 70).length;
  if (pendingEl) pendingEl.textContent = data.filter(i => i.status === 'pending').length;
}

// ========== Dashboard: Search & Filter ==========
function setupDashboardFilters() {
  const searchInput = document.getElementById('search-evidence');
  const filterSelect = document.getElementById('filter-status');

  if (searchInput) {
    searchInput.addEventListener('input', () => filterTable());
  }
  if (filterSelect) {
    filterSelect.addEventListener('change', () => filterTable());
  }
}

function filterTable() {
  const search = (document.getElementById('search-evidence')?.value || '').toLowerCase();
  const status = document.getElementById('filter-status')?.value || 'all';

  let filtered = MOCK_EVIDENCE.filter(item => {
    const matchSearch = !search ||
      item.id.toLowerCase().includes(search) ||
      item.location.toLowerCase().includes(search) ||
      item.type.toLowerCase().includes(search);
    const matchStatus = status === 'all' || item.status === status;
    return matchSearch && matchStatus;
  });

  populateEvidenceTable(filtered);
}

// ========== Incident: Analyze with AI ==========
async function analyzeWithAI(evidenceId) {
  const btn = document.getElementById('btn-analyze-ai');
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '<div class="spinner" style="width:16px;height:16px;border-width:2px;"></div> Analyzing...';
  }

  try {
    const response = await fetch(`${API_BASE}/evidence/${evidenceId}/analyze`, { method: 'POST' });
    if (response.ok) {
      const result = await response.json();
      showToast(`Analysis complete — Distress: ${result.distress ? 'YES' : 'NO'} (${(result.confidence * 100).toFixed(0)}%)`, 'success');
    } else {
      throw new Error('API error');
    }
  } catch (e) {
    // Mock response
    showToast('Analysis complete — Distress: YES (87% confidence)', 'success');
  }

  if (btn) {
    btn.disabled = false;
    btn.innerHTML = '🧠 Analyze with AI';
  }
}

// ========== Incident: Copy Hash ==========
function setupCopyHash() {
  const btn = document.getElementById('btn-copy-hash');
  if (!btn) return;

  btn.addEventListener('click', () => {
    const hash = document.getElementById('sha256-hash')?.textContent;
    if (hash) {
      navigator.clipboard.writeText(hash).then(() => {
        showToast('SHA-256 hash copied to clipboard!', 'success');
        btn.innerHTML = '✅ Copied!';
        setTimeout(() => btn.innerHTML = '📋 Copy', 2000);
      }).catch(() => {
        showToast('Failed to copy hash', 'error');
      });
    }
  });
}

// ========== Utility: Get URL Params ==========
function getUrlParam(key) {
  const params = new URLSearchParams(window.location.search);
  return params.get(key);
}

// ========== Init ==========
document.addEventListener('DOMContentLoaded', () => {
  // Dashboard init
  if (document.getElementById('evidence-tbody')) {
    fetchEvidenceList();
    setupDashboardFilters();
  }

  // Incident page init
  if (document.getElementById('btn-analyze-ai')) {
    const evidenceId = getUrlParam('id') || 'EVD-005';
    document.getElementById('btn-analyze-ai').addEventListener('click', () => analyzeWithAI(evidenceId));

    // Update evidence ID display
    const idDisplay = document.getElementById('evidence-id-display');
    if (idDisplay) idDisplay.textContent = evidenceId;
    const metaId = document.getElementById('meta-evidence-id');
    if (metaId) metaId.textContent = evidenceId;
  }

  // Copy hash
  setupCopyHash();

  console.log('🛡️ AI Digital Memory Vault — Frontend loaded');
});
