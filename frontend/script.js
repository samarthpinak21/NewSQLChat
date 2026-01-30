document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('query-form');
    const input = document.getElementById('question-input');
    const chatHistory = document.getElementById('chat-history');
    const welcomeMsg = document.getElementById('welcome-message');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const question = input.value.trim();
        if (!question) return;

        // UI Updates
        welcomeMsg.classList.add('hidden');
        appendUserMessage(question);
        input.value = '';
        
        // Show loading state (placeholder)
        const loadingId = appendLoadingMessage();

        try {
            const response = await fetch('/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question })
            });
            
            const data = await response.json();
            
            // Remove loading
            document.getElementById(loadingId).remove();
            
            appendBotMessage(data);
            
        } catch (err) {
            document.getElementById(loadingId).remove();
            appendErrorMessage("Connection Error: " + err.message);
        }
    });

    function appendUserMessage(text) {
        const template = document.getElementById('user-msg-template');
        const clone = template.content.cloneNode(true);
        clone.querySelector('.content').textContent = text;
        chatHistory.appendChild(clone);
        scrollToBottom();
    }

    function appendLoadingMessage() {
        const id = 'loading-' + Date.now();
        const div = document.createElement('div');
        div.id = id;
        div.className = 'message bot-message';
        div.innerHTML = '<div style="color:var(--text-secondary)">Thinking...</div>';
        chatHistory.appendChild(div);
        scrollToBottom();
        return id;
    }

    function appendBotMessage(data) {
        const template = document.getElementById('bot-msg-template');
        const clone = template.content.cloneNode(true);
        const msgDiv = clone.querySelector('.message');
        
        // SQL Preview
        if (data.sql) {
            const sqlPreview = msgDiv.querySelector('.sql-preview');
            sqlPreview.classList.remove('hidden');
            sqlPreview.querySelector('code').textContent = data.sql;
        }

        // Error or Data
        if (data.status === 'error' || data.error) {
            const errDiv = msgDiv.querySelector('.error-msg');
            errDiv.classList.remove('hidden');
            errDiv.textContent = data.error || "Unknown error occurred";
        } else if (data.data) {
            renderTable(data.data, msgDiv.querySelector('.result-table-container'));
        }

        chatHistory.appendChild(clone);
        scrollToBottom();
    }

    function appendErrorMessage(text) {
        const div = document.createElement('div');
        div.className = 'message bot-message';
        div.innerHTML = `<div class="error-msg">${text}</div>`;
        chatHistory.appendChild(div);
        scrollToBottom();
    }

    function renderTable(rows, container) {
        if (!rows || rows.length === 0) {
            container.innerHTML = '<div style="padding:16px; color:var(--text-secondary)">No results found.</div>';
            return;
        }

        const table = document.createElement('table');
        const thead = document.createElement('thead');
        const tbody = document.createElement('tbody');
        
        // Headers
        const headers = Object.keys(rows[0]);
        const trHead = document.createElement('tr');
        headers.forEach(h => {
            const th = document.createElement('th');
            th.textContent = h;
            trHead.appendChild(th);
        });
        thead.appendChild(trHead);
        
        // Body
        rows.forEach(row => {
            const tr = document.createElement('tr');
            headers.forEach(h => {
                const td = document.createElement('td');
                td.textContent = row[h];
                tr.appendChild(td);
            });
            tbody.appendChild(tr);
        });

        table.appendChild(thead);
        table.appendChild(tbody);
        container.appendChild(table);
    }

    function scrollToBottom() {
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }
});
