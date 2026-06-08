// ── Modal helpers ─────────────────────────────────────
function openAuthModal(tab = 'login') {
    const modal = document.getElementById('authModal');
    if (modal) modal.classList.add('open');
    switchTab(tab);
}

function closeAuthModal() {
    const modal = document.getElementById('authModal');
    if (modal) modal.classList.remove('open');
    clearErrors();
}

function switchTab(tab) {
    const isLogin = tab === 'login';
    const loginForm  = document.getElementById('loginForm');
    const signupForm = document.getElementById('signupForm');
    const tabLogin   = document.getElementById('tabLogin');
    const tabSignup  = document.getElementById('tabSignup');

    if (loginForm)  loginForm.style.display  = isLogin ? 'block' : 'none';
    if (signupForm) signupForm.style.display = isLogin ? 'none'  : 'block';
    if (tabLogin)   tabLogin.classList.toggle('active',  isLogin);
    if (tabSignup)  tabSignup.classList.toggle('active', !isLogin);
    clearErrors();
}

function clearErrors() {
    const le = document.getElementById('loginError');
    const se = document.getElementById('signupError');
    if (le) le.textContent = '';
    if (se) se.textContent = '';
}

// Close on backdrop click
const authModal = document.getElementById('authModal');
if (authModal) {
    authModal.addEventListener('click', (e) => {
        if (e.target === e.currentTarget) closeAuthModal();
    });
}

// ── Auth API calls ────────────────────────────────────
async function doLogin() {
    const emailEl    = document.getElementById('loginEmail');
    const passwordEl = document.getElementById('loginPassword');
    const errEl      = document.getElementById('loginError');

    if (!emailEl || !passwordEl || !errEl) return;

    const email    = emailEl.value.trim();
    const password = passwordEl.value;

    if (!email || !password) {
        errEl.textContent = 'Please fill in all fields.';
        return;
    }

    const btn = document.querySelector('#loginForm .modal-btn');
    if (btn) { btn.disabled = true; btn.textContent = 'Signing in…'; }

    try {
        const res  = await fetch('/login/', {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ email, password }),
        });
        const data = await res.json();

        if (data.success) {
            closeAuthModal();
            setLoggedIn(data.name);
        } else {
            errEl.textContent = data.error || 'Login failed.';
        }
    } catch {
        errEl.textContent = 'Network error. Try again.';
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = '<i class="fa-solid fa-right-to-bracket"></i> Sign In';
        }
    }
}

async function doSignup() {
    const nameEl     = document.getElementById('signupName');
    const emailEl    = document.getElementById('signupEmail');
    const phoneEl    = document.getElementById('signupPhone');
    const passwordEl = document.getElementById('signupPassword');
    const errEl      = document.getElementById('signupError');

    if (!nameEl || !emailEl || !phoneEl || !passwordEl || !errEl) return;

    const name     = nameEl.value.trim();
    const email    = emailEl.value.trim();
    const phone    = phoneEl.value.trim();
    const password = passwordEl.value;

    if (!name || !email || !phone || !password) {
        errEl.textContent = 'All fields are required.';
        return;
    }
    if (password.length < 8) {
        errEl.textContent = 'Password must be at least 8 characters.';
        return;
    }

    const btn = document.querySelector('#signupForm .modal-btn');
    if (btn) { btn.disabled = true; btn.textContent = 'Creating account…'; }

    try {
        const res  = await fetch('/signup/', {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ name, email, phone, password }),
        });
        const data = await res.json();

        if (data.success) {
            closeAuthModal();
            setLoggedIn(data.name);
        } else {
            errEl.textContent = data.error || 'Signup failed.';
        }
    } catch {
        errEl.textContent = 'Network error. Try again.';
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = '<i class="fa-solid fa-user-plus"></i> Create Account';
        }
    }
}

// ── UI state ──────────────────────────────────────────
function setLoggedIn(name) {
    const btn = document.getElementById('navAuthBtn');
    if (btn) {
        btn.innerHTML = `<i class="fa-solid fa-user-check"></i> ${name} <span style="opacity:0.6;font-size:12px">▾</span>`;
        btn.onclick = () => { if (confirm('Sign out?')) window.location.href = '/logout/'; };
    }

    const dash = document.getElementById('navDashboard');
    if (dash) dash.style.display = 'flex';
}

function setLoggedOut() {
    const btn = document.getElementById('navAuthBtn');
    if (btn) {
        btn.innerHTML = `<i class="fa-solid fa-user"></i> Sign In`;
        btn.onclick = () => openAuthModal('login');
    }

    const dash = document.getElementById('navDashboard');
    if (dash) dash.style.display = 'none';
}

// ── Check session on page load ────────────────────────
(async () => {
    try {
        const res  = await fetch('/auth-status/');
        const data = await res.json();
        if (data.logged_in) {
            setLoggedIn(data.name);
        } else {
            setLoggedOut();
        }
    } catch { /* silently ignore */ }
})();