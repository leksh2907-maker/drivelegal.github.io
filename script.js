const micButton = document.getElementById('micButton');
const statusEl  = document.getElementById('status');
const messages  = document.getElementById('messages');
const langSel   = document.getElementById('language');

let recognition = null;
let isListening  = false;

// ── Build SpeechRecognition ───────────────────────────
function buildRecognition() {
    const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) return null;

    const r          = new SpeechRecognition();
    r.continuous     = false;
    r.interimResults = false;
    r.lang           = langSel.value;

    r.onstart = () => setStatus('listening', 'Listening…');

    r.onresult = async (e) => {
        const text = e.results[0][0].transcript;
        appendMessage('user', text);
        stopListening();
        await askAI(text);
    };

    r.onerror = (e) => {
        console.error('Speech error:', e.error);
        setStatus('error', 'Mic error — try again');
        stopListening();
    };

    r.onend = () => { if (isListening) stopListening(); };

    return r;
}

// ── Mic button ────────────────────────────────────────
micButton.addEventListener('click', () => {
    if (isListening) { stopListening(); return; }

    recognition = buildRecognition();
    if (!recognition) {
        setStatus('error', 'Browser does not support speech input');
        return;
    }
    recognition.lang = langSel.value;
    try {
        recognition.start();
    } catch (err) {
        console.error('Recognition start error:', err);
        return;
    }
    isListening = true;
    micButton.classList.add('listening');
});

function stopListening() {
    isListening = false;
    micButton.classList.remove('listening');
    if (recognition) {
        try { recognition.stop(); } catch (_) { /* ignore */ }
    }
    setStatus('', 'Assistant Ready');
}

// ── Ask AI (Grok via Django backend) ─────────────────
async function askAI(text) {
    setStatus('thinking', 'Thinking…');

    try {
        const res = await fetch('/ai/', {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ message: text, language: langSel.value }),
        });

        if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
        }

        const data  = await res.json();
        const reply = data.reply || 'No response received.';

        appendMessage('ai', reply);
        speak(reply);
        setStatus('', 'Assistant Ready');

    } catch (err) {
        console.error('AI fetch error:', err);
        appendMessage('ai', 'Connection error. Is the server running?');
        setStatus('error', 'Error — check console');
    }
}

// ── Text-to-Speech ────────────────────────────────────
function speak(text) {
    if (!window.speechSynthesis) return;
    window.speechSynthesis.cancel();

    const utter = new SpeechSynthesisUtterance(text);
    utter.lang  = langSel.value;
    utter.rate  = 1;
    utter.pitch = 1;
    window.speechSynthesis.speak(utter);
}

// ── UI helpers ────────────────────────────────────────
function appendMessage(role, text) {
    const div       = document.createElement('div');
    div.className   = `message ${role}`;
    div.textContent = text;
    messages.appendChild(div);
    div.scrollIntoView({ behavior: 'smooth', block: 'end' });
}

function setStatus(type, text) {
    // Ensure dot element exists
    let dot = statusEl.querySelector('.status-dot');
    if (!dot) {
        dot = document.createElement('span');
        dot.className = 'status-dot';
        statusEl.insertBefore(dot, statusEl.firstChild);
    }

    dot.className = 'status-dot' + (type ? ` ${type}` : '');

    // Update text node (last child) or create it
    let textNode = null;
    for (let i = statusEl.childNodes.length - 1; i >= 0; i--) {
        if (statusEl.childNodes[i].nodeType === Node.TEXT_NODE) {
            textNode = statusEl.childNodes[i];
            break;
        }
    }
    if (textNode) {
        textNode.textContent = ' ' + text;
    } else {
        statusEl.appendChild(document.createTextNode(' ' + text));
    }
}