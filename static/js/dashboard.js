// ============================================
// Dashboard UI/UX Enhancements
// ============================================

// Toast Notification System
class ToastNotification {
    constructor() {
        this.container = this.createContainer();
    }

    createContainer() {
        let container = document.querySelector('.toast-container');
        if (!container) {
            container = document.createElement('div');
            container.className = 'toast-container';
            document.body.appendChild(container);
        }
        return container;
    }

    show(message, type = 'info', duration = 5000) {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icons = {
            success: 'fa-check-circle',
            error: 'fa-exclamation-circle',
            info: 'fa-info-circle',
            warning: 'fa-exclamation-triangle'
        };

        toast.innerHTML = `
            <div class="toast-icon">
                <i class="fas ${icons[type] || icons.info}"></i>
            </div>
            <div class="toast-content">
                <div class="toast-title">${type.charAt(0).toUpperCase() + type.slice(1)}</div>
                <div class="toast-message">${message}</div>
            </div>
            <button class="toast-close" onclick="this.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        `;

        this.container.appendChild(toast);

        // Auto remove after duration
        setTimeout(() => {
            toast.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }
}

// Initialize toast system
const toast = new ToastNotification();

// Search and Filter Functionality
function initializeSearchFilter() {
    const searchInput = document.getElementById('searchRequests');
    const statusFilter = document.getElementById('statusFilter');
    const dateFilter = document.getElementById('dateFilter');
    
    if (!searchInput) return;

    function filterTable() {
        const searchTerm = searchInput.value.toLowerCase();
        const statusValue = statusFilter ? statusFilter.value.toLowerCase() : '';
        const dateValue = dateFilter ? dateFilter.value : '';
        
        const rows = document.querySelectorAll('.data-table tbody tr');
        
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            const status = row.querySelector('.status-badge')?.textContent.toLowerCase() || '';
            const date = row.querySelector('td:last-child')?.textContent || '';
            
            const matchesSearch = text.includes(searchTerm);
            const matchesStatus = !statusValue || status.includes(statusValue);
            const matchesDate = !dateValue || date.includes(dateValue);
            
            row.style.display = (matchesSearch && matchesStatus && matchesDate) ? '' : 'none';
        });
        
        updateResultCount();
    }

    function updateResultCount() {
        const visibleRows = document.querySelectorAll('.data-table tbody tr:not([style*="display: none"])').length;
        const totalRows = document.querySelectorAll('.data-table tbody tr').length;
        
        let countElement = document.getElementById('resultCount');
        if (!countElement) {
            countElement = document.createElement('div');
            countElement.id = 'resultCount';
            countElement.style.cssText = 'font-size: 0.85rem; color: var(--text-muted); margin-top: 0.5rem;';
            searchInput.parentElement.appendChild(countElement);
        }
        
        countElement.textContent = `Showing ${visibleRows} of ${totalRows} requests`;
    }

    searchInput.addEventListener('input', filterTable);
    if (statusFilter) statusFilter.addEventListener('change', filterTable);
    if (dateFilter) dateFilter.addEventListener('change', filterTable);
}

// Export to CSV
function exportToCSV(tableId, filename = 'requests.csv') {
    const table = document.querySelector(`#${tableId} table`) || document.querySelector('.data-table');
    if (!table) {
        toast.show('No table found to export', 'error');
        return;
    }

    let csv = [];
    const rows = table.querySelectorAll('tr');

    rows.forEach(row => {
        const cols = row.querySelectorAll('td, th');
        const rowData = Array.from(cols).map(col => {
            let text = col.textContent.trim();
            // Remove extra whitespace and newlines
            text = text.replace(/\s+/g, ' ');
            // Escape quotes
            text = text.replace(/"/g, '""');
            return `"${text}"`;
        });
        csv.push(rowData.join(','));
    });

    const csvContent = csv.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    toast.show('Table exported successfully!', 'success');
}

// Print AI Analysis
function printAnalysis() {
    const modalContent = document.getElementById('validationContent');
    if (!modalContent) return;

    const printWindow = window.open('', '', 'height=600,width=800');
    printWindow.document.write('<html><head><title>AI Validation Analysis</title>');
    printWindow.document.write('<style>');
    printWindow.document.write(`
        body { font-family: Arial, sans-serif; padding: 20px; }
        h2 { color: #1e40af; }
        .layer-card { border: 1px solid #e5e7eb; padding: 15px; margin: 10px 0; border-radius: 8px; }
        .progress-bar { background: #e5e7eb; height: 8px; border-radius: 4px; margin-top: 10px; }
        .progress-fill { background: #10b981; height: 100%; border-radius: 4px; }
    `);
    printWindow.document.write('</style></head><body>');
    printWindow.document.write('<h2>🤖 AI Validation Analysis Report</h2>');
    printWindow.document.write(modalContent.innerHTML);
    printWindow.document.write('</body></html>');
    printWindow.document.close();
    printWindow.print();
}

// Auto-refresh dashboard stats
function autoRefreshStats(interval = 60000) {
    setInterval(() => {
        // Only refresh if user is active (not idle)
        if (document.visibilityState === 'visible') {
            location.reload();
        }
    }, interval);
}

// Smooth scroll to element
function smoothScrollTo(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}

// Copy to clipboard
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        toast.show('Copied to clipboard!', 'success', 2000);
    }).catch(() => {
        toast.show('Failed to copy', 'error');
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Initialize search and filter
    initializeSearchFilter();
    
    // Add smooth animations to cards
    const cards = document.querySelectorAll('.dash-card');
    cards.forEach((card, index) => {
        card.style.animation = `fadeIn 0.5s ease ${index * 0.1}s both`;
    });
    
    // Add tooltips to status badges
    const statusBadges = document.querySelectorAll('.status-badge');
    statusBadges.forEach(badge => {
        badge.title = `Status: ${badge.textContent.trim()}`;
    });
    
    // Auto-hide flash messages after 5 seconds
    const flashMessages = document.querySelectorAll('.flash-msg');
    flashMessages.forEach(msg => {
        setTimeout(() => {
            msg.style.animation = 'fadeOut 0.5s ease';
            setTimeout(() => msg.remove(), 500);
        }, 5000);
    });
});

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + K to focus search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.getElementById('searchRequests');
        if (searchInput) searchInput.focus();
    }
    
    // Escape to close modals
    if (e.key === 'Escape') {
        const modal = document.getElementById('validationModal');
        if (modal && modal.style.display !== 'none') {
            closeValidationModal();
        }
    }
});

// Add fade out animation
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeOut {
        from { opacity: 1; transform: translateY(0); }
        to { opacity: 0; transform: translateY(-10px); }
    }
    @keyframes slideOutRight {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(400px); opacity: 0; }
    }
`;
document.head.appendChild(style);
