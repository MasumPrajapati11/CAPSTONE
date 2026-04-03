// ============================================
// MAIN.JS — Shoe Brand Analytics
// ============================================

// ============================================
// 1. PAGE LOADER
// ============================================
window.addEventListener('load', function () {
    document.body.style.opacity = '0';
    document.body.style.transition = 'opacity 0.5s ease';
    setTimeout(() => {
        document.body.style.opacity = '1';
    }, 100);
});

// ============================================
// 2. NAVBAR SCROLL EFFECT
// ============================================
window.addEventListener('scroll', function () {
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;

    if (window.scrollY > 50) {
        navbar.style.background =
            'rgba(15, 23, 42, 0.98)';
        navbar.style.boxShadow =
            '0 4px 20px rgba(0,0,0,0.3)';
    } else {
        navbar.style.background =
            'rgba(15, 23, 42, 0.95)';
        navbar.style.boxShadow = 'none';
    }
});

// ============================================
// 3. SMOOTH SCROLL
// ============================================
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(
            this.getAttribute('href')
        );
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// ============================================
// 4. ANIMATE ON SCROLL
// ============================================
function animateOnScroll() {
    const elements = document.querySelectorAll(
        '.feature-card, .brand-card, .stat-card, ' +
        '.chart-card, .stats-card'
    );

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity    = '1';
                    entry.target.style.transform  = 'translateY(0)';
                }
            });
        },
        { threshold: 0.1 }
    );

    elements.forEach(el => {
        el.style.opacity   = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
}

// ============================================
// 5. COUNTER ANIMATION
// ============================================
function animateCounter(element, target, duration = 1500) {
    let start     = 0;
    const step    = target / (duration / 16);
    const isFloat = target % 1 !== 0;

    const timer = setInterval(() => {
        start += step;
        if (start >= target) {
            start = target;
            clearInterval(timer);
        }
        element.textContent = isFloat
            ? start.toFixed(1)
            : Math.floor(start);
    }, 16);
}

// ============================================
// 6. TOAST NOTIFICATION
// ============================================
function showToast(message, type = 'success') {
    // Remove old toast
    const old = document.getElementById('toast-msg');
    if (old) old.remove();

    const colors = {
        success: 'rgba(16,185,129,0.9)',
        error  : 'rgba(239,68,68,0.9)',
        info   : 'rgba(99,102,241,0.9)',
        warning: 'rgba(245,158,11,0.9)'
    };

    const icons = {
        success: 'fa-check-circle',
        error  : 'fa-times-circle',
        info   : 'fa-info-circle',
        warning: 'fa-exclamation-circle'
    };

    const toast = document.createElement('div');
    toast.id    = 'toast-msg';
    toast.innerHTML = `
        <i class="fas ${icons[type]} me-2"></i>
        ${message}
    `;

    Object.assign(toast.style, {
        position      : 'fixed',
        bottom        : '30px',
        right         : '30px',
        background    : colors[type],
        color         : '#fff',
        padding       : '14px 24px',
        borderRadius  : '12px',
        fontFamily    : 'Poppins, sans-serif',
        fontWeight    : '500',
        fontSize      : '0.9rem',
        zIndex        : '9999',
        backdropFilter: 'blur(10px)',
        boxShadow     : '0 8px 32px rgba(0,0,0,0.3)',
        transform     : 'translateY(100px)',
        transition    : 'transform 0.3s ease',
        display       : 'flex',
        alignItems    : 'center'
    });

    document.body.appendChild(toast);

    // Slide in
    setTimeout(() => {
        toast.style.transform = 'translateY(0)';
    }, 10);

    // Slide out
    setTimeout(() => {
        toast.style.transform = 'translateY(100px)';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// ============================================
// 7. LOADING BUTTON
// ============================================
function setButtonLoading(btnId, loading = true) {
    const btn = document.getElementById(btnId);
    if (!btn) return;

    if (loading) {
        btn.dataset.original = btn.innerHTML;
        btn.innerHTML =
            '<span class="spinner-border spinner-border-sm me-2"></span>' +
            'Processing...';
        btn.disabled = true;
    } else {
        btn.innerHTML = btn.dataset.original || btn.innerHTML;
        btn.disabled  = false;
    }
}

// ============================================
// 8. TABLE SEARCH HELPER
// ============================================
function searchTable(inputId, tableId) {
    const input  = document.getElementById(inputId);
    const table  = document.getElementById(tableId);
    if (!input || !table) return;

    input.addEventListener('keyup', function () {
        const filter = this.value.toLowerCase();
        const rows   = table.querySelectorAll('tbody tr');

        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            row.style.display = text.includes(filter)
                ? '' : 'none';
        });
    });
}

// ============================================
// 9. COPY TO CLIPBOARD
// ============================================
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copied to clipboard!', 'success');
    }).catch(() => {
        showToast('Failed to copy!', 'error');
    });
}

// ============================================
// 10. FORMAT HELPERS
// ============================================
function formatPrice(price) {
    return '$' + parseFloat(price).toFixed(2);
}

function formatRating(rating) {
    return parseFloat(rating).toFixed(1) + ' ⭐';
}

function formatPercent(value, total) {
    return ((value / total) * 100).toFixed(1) + '%';
}

// ============================================
// 11. CHART COLOR PALETTES
// ============================================
const CHART_COLORS = {
    primary : [
        'rgba(99,102,241,0.8)',
        'rgba(16,185,129,0.8)',
        'rgba(245,158,11,0.8)',
        'rgba(244,114,182,0.8)',
        'rgba(251,146,60,0.8)',
        'rgba(52,211,153,0.8)'
    ],
    borders: [
        'rgba(99,102,241,1)',
        'rgba(16,185,129,1)',
        'rgba(245,158,11,1)',
        'rgba(244,114,182,1)',
        'rgba(251,146,60,1)',
        'rgba(52,211,153,1)'
    ]
};

// Chart.js global defaults
if (typeof Chart !== 'undefined') {
    Chart.defaults.color            = '#94a3b8';
    Chart.defaults.borderColor      = 'rgba(99,102,241,0.1)';
    Chart.defaults.plugins.legend.labels.color = '#cbd5e1';
    Chart.defaults.plugins.tooltip.backgroundColor =
        'rgba(15,23,42,0.95)';
    Chart.defaults.plugins.tooltip.borderColor =
        'rgba(99,102,241,0.3)';
    Chart.defaults.plugins.tooltip.borderWidth = 1;
    Chart.defaults.plugins.tooltip.titleColor  = '#fff';
    Chart.defaults.plugins.tooltip.bodyColor   = '#94a3b8';
    Chart.defaults.plugins.tooltip.padding     = 12;
    Chart.defaults.plugins.tooltip.cornerRadius = 8;
}

// ============================================
// 12. ACTIVE NAV LINK
// ============================================
function setActiveNav() {
    const path  = window.location.pathname;
    const links = document.querySelectorAll('.nav-link');

    links.forEach(link => {
        link.classList.remove('active');
        const href = link.getAttribute('href');
        if (href === path ||
            (path === '/' && href === '/') ||
            (path !== '/' && href !== '/' &&
             path.startsWith(href))) {
            link.classList.add('active');
        }
    });
}

// ============================================
// 13. SCROLL TO TOP BUTTON
// ============================================
function addScrollToTop() {
    const btn = document.createElement('button');
    btn.innerHTML = '<i class="fas fa-arrow-up"></i>';
    btn.id        = 'scrollTopBtn';

    Object.assign(btn.style, {
        position     : 'fixed',
        bottom       : '30px',
        left         : '30px',
        width        : '44px',
        height       : '44px',
        borderRadius : '50%',
        background   : 'linear-gradient(135deg,#6366f1,#8b5cf6)',
        border       : 'none',
        color        : '#fff',
        fontSize     : '1rem',
        cursor       : 'pointer',
        zIndex       : '999',
        opacity      : '0',
        transition   : 'all 0.3s ease',
        boxShadow    : '0 4px 15px rgba(99,102,241,0.4)'
    });

    document.body.appendChild(btn);

    window.addEventListener('scroll', () => {
        btn.style.opacity = window.scrollY > 300 ? '1' : '0';
    });

    btn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

// ============================================
// 14. INIT — Run on DOM Ready
// ============================================
document.addEventListener('DOMContentLoaded', function () {
    animateOnScroll();
    setActiveNav();
    addScrollToTop();

    console.log('%c🥾 Shoe Brand Analytics',
        'color:#6366f1;font-size:1.2rem;font-weight:700');
    console.log('%cFull Stack Project Ready!',
        'color:#10b981;font-size:0.9rem');
});