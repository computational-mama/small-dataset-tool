// Feminist LM Dataset Tool - Client-side JavaScript
// Auto-save, navigation, and collaboration features

class DatasetApp {
    constructor() {
        this.currentEntry = null;
        this.saveTimeout = null;
        this.contributorName = localStorage.getItem('contributorName') || '';

        this.initializeUI();
        this.loadStats();
        this.setupEventListeners();
        this.setupKeyboardShortcuts();
    }

    initializeUI() {
        // Set contributor name
        const nameInput = document.getElementById('contributor-name');
        nameInput.value = this.contributorName;

        nameInput.addEventListener('change', (e) => {
            this.contributorName = e.target.value;
            localStorage.setItem('contributorName', this.contributorName);
        });
    }

    setupEventListeners() {
        // Upload button
        document.getElementById('upload-btn').addEventListener('click', () => {
            document.getElementById('file-input').click();
        });

        document.getElementById('file-input').addEventListener('change', (e) => {
            this.uploadFile(e.target.files[0]);
        });

        // Navigation buttons
        document.getElementById('prev-btn').addEventListener('click', () => {
            this.navigate('previous');
        });

        document.getElementById('next-btn').addEventListener('click', () => {
            this.navigate('next');
        });

        document.getElementById('random-btn').addEventListener('click', () => {
            this.navigate('random');
        });

        // Rewrite textarea with auto-save
        const rewriteTextarea = document.getElementById('rewritten-response');
        rewriteTextarea.addEventListener('input', () => {
            this.debouncedSave();
        });

        // Status buttons
        document.querySelectorAll('.status-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.updateStatus(e.target.dataset.status);
            });
        });

        // Suggest rewrite
        document.getElementById('suggest-btn').addEventListener('click', () => {
            this.suggestRewrite();
        });

        // Add new entry
        document.getElementById('add-entry-btn').addEventListener('click', () => {
            this.showAddEntryView();
        });

        document.getElementById('cancel-add-btn').addEventListener('click', () => {
            this.hideAddEntryView();
        });

        document.getElementById('add-entry-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.addNewEntry();
        });

        // Export and backup
        document.getElementById('export-btn').addEventListener('click', () => {
            this.exportDataset();
        });

        document.getElementById('backup-btn').addEventListener('click', () => {
            this.downloadBackup();
        });

        // Search
        const searchInput = document.getElementById('search-input');
        let searchTimeout;

        searchInput.addEventListener('input', (e) => {
            clearTimeout(searchTimeout);
            const query = e.target.value.trim();

            if (query.length < 2) {
                this.hideSearchResults();
                return;
            }

            searchTimeout = setTimeout(() => {
                this.search(query);
            }, 300);
        });

        searchInput.addEventListener('blur', () => {
            setTimeout(() => this.hideSearchResults(), 200);
        });
    }

    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ignore if typing in input/textarea
            if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
                return;
            }

            switch(e.key.toLowerCase()) {
                case 'n':
                    this.navigate('next');
                    break;
                case 'p':
                    this.navigate('previous');
                    break;
                case 's':
                    e.preventDefault();
                    this.suggestRewrite();
                    break;
            }
        });
    }

    async loadStats() {
        try {
            const response = await fetch('/api/stats');
            const stats = await response.json();

            document.getElementById('total-count').textContent = stats.total;
            document.getElementById('completed-count').textContent = stats.completed;
            document.getElementById('remaining-count').textContent = stats.remaining;

            // Load first entry if we have data
            if (stats.total > 0 && !this.currentEntry) {
                this.navigate('first');
            }
        } catch (error) {
            console.error('Failed to load stats:', error);
        }
    }

    async uploadFile(file) {
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();
            alert(`✓ Uploaded ${result.count} entries`);
            this.loadStats();
            this.navigate('first');
        } catch (error) {
            alert('Upload failed: ' + error.message);
        }
    }

    async navigate(direction) {
        const currentId = this.currentEntry ? this.currentEntry.id : null;
        let url = `/api/entry/${direction}`;

        if (currentId && (direction === 'next' || direction === 'previous')) {
            url += `?current_id=${currentId}`;
        }

        try {
            const response = await fetch(url);
            if (!response.ok) {
                if (response.status === 404) {
                    alert('No more entries in that direction');
                }
                return;
            }

            const entry = await response.json();
            this.displayEntry(entry);
        } catch (error) {
            console.error('Navigation failed:', error);
        }
    }

    displayEntry(entry) {
        this.currentEntry = entry;

        // Hide welcome message, show annotation view
        document.getElementById('welcome-message').style.display = 'none';
        document.getElementById('annotation-view').style.display = 'block';

        // Update entry metadata
        document.getElementById('entry-id').textContent = `Entry #${entry.id}`;
        document.getElementById('entry-source').textContent = entry.source ? `Source: ${entry.source}` : '';

        // Display original content
        document.getElementById('original-instruction').textContent = entry.instruction;
        document.getElementById('original-response').textContent = entry.original_response || '(no original response)';

        // Display rewrite
        const rewriteTextarea = document.getElementById('rewritten-response');
        rewriteTextarea.value = entry.rewritten_response || '';

        // Display status
        document.getElementById('status-value').textContent = entry.status;

        // Display edit history
        const historyList = document.getElementById('history-list');
        if (entry.history && entry.history.length > 0) {
            historyList.innerHTML = entry.history.map(h => `
                <div class="history-item">
                    ${new Date(h.timestamp).toLocaleString()} - ${h.contributor}: ${h.action}
                </div>
            `).join('');
        } else {
            historyList.innerHTML = '<div class="history-item">No edit history</div>';
        }

        // Clear last saved indicator
        document.getElementById('last-saved').textContent = '';
    }

    debouncedSave() {
        clearTimeout(this.saveTimeout);
        this.saveTimeout = setTimeout(() => {
            this.saveEntry();
        }, 2000); // Auto-save after 2 seconds of inactivity
    }

    async saveEntry(statusUpdate = null) {
        if (!this.currentEntry) return;

        const rewriteTextarea = document.getElementById('rewritten-response');
        const data = {
            id: this.currentEntry.id,
            rewritten_response: rewriteTextarea.value,
            status: statusUpdate,
            contributor: this.contributorName || 'anonymous'
        };

        try {
            const response = await fetch('/api/entry/save', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            // Update last saved indicator
            const now = new Date(result.saved_at);
            document.getElementById('last-saved').textContent = `Last saved ${this.timeAgo(now)}`;

            // Update status display if changed
            if (statusUpdate) {
                document.getElementById('status-value').textContent = statusUpdate;
                this.loadStats(); // Refresh stats
            }

            // Start updating "time ago" every second
            this.updateTimeAgo();
        } catch (error) {
            console.error('Save failed:', error);
            alert('⚠ Save failed. Check your connection.');
        }
    }

    updateTimeAgo() {
        const lastSavedEl = document.getElementById('last-saved');
        if (!lastSavedEl.textContent) return;

        const match = lastSavedEl.textContent.match(/Last saved (.*)/);
        if (match) {
            // Update every few seconds
            setTimeout(() => {
                const text = lastSavedEl.textContent;
                if (text.includes('seconds ago')) {
                    const seconds = parseInt(text) + 1;
                    lastSavedEl.textContent = `Last saved ${seconds} seconds ago`;
                    this.updateTimeAgo();
                }
            }, 1000);
        }
    }

    timeAgo(date) {
        const seconds = Math.floor((new Date() - date) / 1000);
        if (seconds < 10) return 'just now';
        if (seconds < 60) return `${seconds} seconds ago`;
        if (seconds < 120) return '1 minute ago';
        if (seconds < 3600) return `${Math.floor(seconds / 60)} minutes ago`;
        return date.toLocaleTimeString();
    }

    async updateStatus(status) {
        await this.saveEntry(status);
    }

    async suggestRewrite() {
        if (!this.currentEntry) return;

        const suggestBtn = document.getElementById('suggest-btn');
        const aiStatus = document.getElementById('ai-status');

        suggestBtn.disabled = true;
        aiStatus.textContent = 'Thinking...';

        try {
            const response = await fetch('/api/suggest', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    instruction: this.currentEntry.instruction,
                    original_response: this.currentEntry.original_response
                })
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail);
            }

            const result = await response.json();
            const rewriteTextarea = document.getElementById('rewritten-response');
            rewriteTextarea.value = result.suggestion;

            aiStatus.textContent = '✓ Suggestion generated';
            setTimeout(() => { aiStatus.textContent = ''; }, 3000);

            // Trigger auto-save
            this.debouncedSave();
        } catch (error) {
            aiStatus.textContent = '✗ ' + error.message;
            alert('AI suggestion failed: ' + error.message);
        } finally {
            suggestBtn.disabled = false;
        }
    }

    async search(query) {
        try {
            const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
            const data = await response.json();

            const resultsDiv = document.getElementById('search-results');
            if (data.results.length === 0) {
                resultsDiv.innerHTML = '<div class="search-result-item">No results found</div>';
            } else {
                resultsDiv.innerHTML = data.results.map(r => `
                    <div class="search-result-item" data-id="${r.id}">
                        <strong>#${r.id}</strong> [${r.status}]<br>
                        ${r.instruction.substring(0, 100)}...
                    </div>
                `).join('');

                // Add click handlers
                resultsDiv.querySelectorAll('.search-result-item').forEach(item => {
                    item.addEventListener('click', () => {
                        this.navigate(item.dataset.id);
                        this.hideSearchResults();
                    });
                });
            }

            resultsDiv.classList.add('active');
        } catch (error) {
            console.error('Search failed:', error);
        }
    }

    hideSearchResults() {
        document.getElementById('search-results').classList.remove('active');
    }

    showAddEntryView() {
        document.getElementById('annotation-view').style.display = 'none';
        document.getElementById('welcome-message').style.display = 'none';
        document.getElementById('add-entry-view').style.display = 'block';
    }

    hideAddEntryView() {
        document.getElementById('add-entry-view').style.display = 'none';
        if (this.currentEntry) {
            document.getElementById('annotation-view').style.display = 'block';
        } else {
            document.getElementById('welcome-message').style.display = 'block';
        }
    }

    async addNewEntry() {
        const instruction = document.getElementById('new-instruction').value;
        const response = document.getElementById('new-response').value;

        try {
            const res = await fetch('/api/entry/new', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    instruction,
                    original_response: response,
                    status: 'needs-work'
                })
            });

            const result = await res.json();
            alert(`✓ Entry #${result.id} created`);

            // Clear form
            document.getElementById('new-instruction').value = '';
            document.getElementById('new-response').value = '';

            this.hideAddEntryView();
            this.loadStats();
            this.navigate(result.id.toString());
        } catch (error) {
            alert('Failed to add entry: ' + error.message);
        }
    }

    async exportDataset() {
        try {
            window.location.href = '/api/export';
        } catch (error) {
            alert('Export failed: ' + error.message);
        }
    }

    async downloadBackup() {
        try {
            window.location.href = '/api/backup';
        } catch (error) {
            alert('Backup failed: ' + error.message);
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.app = new DatasetApp();
});
