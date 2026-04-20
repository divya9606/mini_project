/**
 * TokenFlow — Main JavaScript
 * Shared utilities, AJAX helpers, and UI interactions
 */

"use strict";

// ─────────────────────────────────────────────
// GLOBAL UTILITIES
// ─────────────────────────────────────────────

/**
 * Show a toast notification
 * @param {string} msg - Message text
 * @param {string} type - 'success' | 'warn' | 'error'
 */
function showToast(msg, type = 'success') {
    let toast = document.getElementById('toast');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'toast';
        toast.className = 'toast';
        document.body.appendChild(toast);
    }
    toast.textContent = msg;
    toast.className = `toast toast-${type} show`;
    clearTimeout(toast._timer);
    toast._timer = setTimeout(() => toast.classList.remove('show'), 3500);
}

/**
 * Format a date string to local time
 */
function formatDate(dateStr) {
    if (!dateStr) return '—';
    const d = new Date(dateStr);
    return d.toLocaleString('en-IN', {
        day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit'
    });
}

/**
 * Animate a counter from current value to target
 */
function animateCounter(el, target) {
    if (!el) return;
    const current = parseInt(el.textContent) || 0;
    if (current === target) return;
    const step = target > current ? 1 : -1;
    const delay = Math.max(20, 300 / Math.abs(target - current));
    let val = current;
    const timer = setInterval(() => {
        val += step;
        el.textContent = val;
        if (val === target) clearInterval(timer);
    }, delay);
}

// ─────────────────────────────────────────────
// SIDEBAR NAVIGATION (User Dashboard)
// ─────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    // Smooth scroll for sidebar links
    document.querySelectorAll('.snav-link[href^="#"]').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const target = document.querySelector(link.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
            // Activate link
            document.querySelectorAll('.snav-link').forEach(l => l.classList.remove('active'));
            link.classList.add('active');
        });
    });

    // Stagger-animate stat cards on load
    document.querySelectorAll('.stat-card, .astat-card').forEach((card, i) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(12px)';
        setTimeout(() => {
            card.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, i * 80);
    });

    // Animate panels
    document.querySelectorAll('.panel, .queue-control-panel').forEach((panel, i) => {
        panel.style.opacity = '0';
        setTimeout(() => {
            panel.style.transition = 'opacity 0.5s ease';
            panel.style.opacity = '1';
        }, 200 + i * 100);
    });
});

// ─────────────────────────────────────────────
// FORM VALIDATION
// ─────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    // Real-time password match validation on register
    const pw = document.querySelector('input[name="password"]');
    const cpw = document.querySelector('input[name="confirm_password"]');
    if (pw && cpw) {
        cpw.addEventListener('input', () => {
            if (cpw.value && cpw.value !== pw.value) {
                cpw.style.borderColor = 'var(--red)';
            } else {
                cpw.style.borderColor = '';
            }
        });
    }

    // Prevent double-form-submit
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', function () {
            const btn = form.querySelector('button[type="submit"]');
            if (btn) {
                btn.disabled = true;
                btn.textContent = 'Processing…';
            }
        });
    });
});

// ─────────────────────────────────────────────
// MOBILE MENU TOGGLE
// ─────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    const menuBtn = document.getElementById('mobileMenuBtn');
    const navLinks = document.querySelector('.topnav-links');
    if (menuBtn && navLinks) {
        menuBtn.addEventListener('click', () => {
            navLinks.classList.toggle('mobile-open');
        });
    }
});

// ─────────────────────────────────────────────
// KEYBOARD SHORTCUTS
// ─────────────────────────────────────────────

document.addEventListener('keydown', (e) => {
    // ESC closes any open modal
    if (e.key === 'Escape') {
        document.querySelectorAll('.modal.open').forEach(m => m.classList.remove('open'));
    }
});

// ─────────────────────────────────────────────
// PAGE TRANSITIONS
// ─────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    document.body.style.opacity = '0';
    requestAnimationFrame(() => {
        document.body.style.transition = 'opacity 0.3s ease';
        document.body.style.opacity = '1';
    });
});
