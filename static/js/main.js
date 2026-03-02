// ==================== QuickTalk Main JavaScript ====================

document.addEventListener('DOMContentLoaded', function() {
    initTheme();
    initToasts();
    initMobileMenu();
    initScrollAnimations();
    initSoundNotifications();
    initKeyboardShortcuts();
    initCopyToClipboard();
    initSmoothScroll();
    initParallaxEffect();
    initRippleEffects();
    initNavbarScroll();
    initMessageAnimations();
    initStaggerAnimations();
    initCounterAnimations();
    initHoverEffects();
    initSearchHighlight();
    initConnectionStatus();
});

// ==================== Theme Management ====================
function initTheme() {
    const themeToggle = document.getElementById('theme-toggle');
    const savedTheme = localStorage.getItem('theme');
    
    if (savedTheme === 'dark' || (!savedTheme && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
        document.body.classList.add('dark-mode');
        updateThemeIcon(true);
    }
    
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            document.body.classList.toggle('dark-mode');
            const isDark = document.body.classList.contains('dark-mode');
            localStorage.setItem('theme', isDark ? 'dark' : 'light');
            updateThemeIcon(isDark);
            this.classList.add('rotate');
            setTimeout(() => this.classList.remove('rotate'), 500);
            showToast(isDark ? 'Dark mode enabled' : 'Light mode enabled', 'info');
        });
    }
}

function updateThemeIcon(isDark) {
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        const icon = themeToggle.querySelector('i');
        if (isDark) {
            icon.classList.remove('fa-moon');
            icon.classList.add('fa-sun');
        } else {
            icon.classList.remove('fa-sun');
            icon.classList.add('fa-moon');
        }
    }
}

// ==================== Toast Notifications ====================
function initToasts() {
    const toasts = document.querySelectorAll('.toast');
    toasts.forEach(toast => {
        setTimeout(() => {
            toast.style.animation = 'slideInRight 0.3s ease-out reverse';
            setTimeout(() => toast.remove(), 300);
        }, 5000);
    });
}

function closeToast(btn) {
    const toast = btn.closest('.toast');
    toast.style.animation = 'slideInRight 0.3s ease-out reverse';
    setTimeout(() => toast.remove(), 300);
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;
    
    const toast = document.createElement('div');
    toast.className = 'toast toast-' + type;
    toast.style.animation = 'slideInRight 0.3s ease-out';
    
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-exclamation-circle',
        info: 'fa-info-circle',
        warning: 'fa-bell'
    };
    
    toast.innerHTML = '<span class="toast-icon"><i class="fas ' + (icons[type] || icons.info) + '"></i></span>' +
        '<span class="toast-message">' + message + '</span>' +
        '<button class="toast-close" onclick="closeToast(this)"><i class="fas fa-times"></i></button>';
    
    container.appendChild(toast);
    
    if (localStorage.getItem('soundEnabled') === 'true') {
        playNotificationSound();
    }
    
    setTimeout(() => {
        toast.style.animation = 'slideInRight 0.3s ease-out reverse';
        setTimeout(() => toast.remove(), 300);
    }, 5000);
}

// ==================== Sound Notifications ====================
function initSoundNotifications() {
    const soundToggle = document.getElementById('sound-toggle');
    if (soundToggle) {
        soundToggle.addEventListener('click', function() {
            toggleSound();
        });
    }
}

function toggleSound() {
    const isEnabled = localStorage.getItem('soundEnabled') === 'true';
    localStorage.setItem('soundEnabled', (!isEnabled).toString());
    
    const soundToggle = document.getElementById('sound-toggle');
    if (soundToggle) {
        const icon = soundToggle.querySelector('i');
        if (!isEnabled) {
            icon.classList.remove('fa-volume-mute');
            icon.classList.add('fa-volume-up');
            showToast('Notifications sound enabled', 'success');
        } else {
            icon.classList.remove('fa-volume-up');
            icon.classList.add('fa-volume-mute');
            showToast('Notifications sound disabled', 'info');
        }
    }
}

function playNotificationSound() {
    try {
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        oscillator.frequency.value = 800;
        oscillator.type = 'sine';
        
        gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.3);
        
        oscillator.start(audioContext.currentTime);
        oscillator.stop(audioContext.currentTime + 0.3);
    } catch (e) {
        console.log('Audio not supported');
    }
}

// ==================== Mobile Menu ====================
function initMobileMenu() {
    const menuBtn = document.getElementById('mobile-menu-btn');
    const navLinks = document.querySelector('.nav-links');
    
    if (menuBtn && navLinks) {
        menuBtn.addEventListener('click', function() {
            navLinks.classList.toggle('active');
            const icon = this.querySelector('i');
            if (navLinks.classList.contains('active')) {
                icon.classList.remove('fa-bars');
                icon.classList.add('fa-times');
            } else {
                icon.classList.remove('fa-times');
                icon.classList.add('fa-bars');
            }
        });
    }
}

// ==================== Scroll Animations ====================
function initScrollAnimations() {
    const observerOptions = { threshold: 0.1, rootMargin: '0px 0px -50px 0px' };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate', 'fade-in-up');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    document.querySelectorAll('.scroll-animation, .feature-card, .stat-item').forEach(el => {
        observer.observe(el);
    });
}

// ==================== Keyboard Shortcuts ====================
function initKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            const searchInput = document.querySelector('.search-input');
            if (searchInput) {
                searchInput.focus();
                searchInput.classList.add('pulse');
                setTimeout(() => searchInput.classList.remove('pulse'), 500);
            }
        }
        
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal-overlay.active').forEach(modal => {
                modal.classList.remove('active');
            });
        }
        
        if ((e.ctrlKey || e.metaKey) && e.key === 'd') {
            e.preventDefault();
            const themeToggle = document.getElementById('theme-toggle');
            if (themeToggle) themeToggle.click();
        }
    });
}

// ==================== Copy to Clipboard ====================
function initCopyToClipboard() {
    document.addEventListener('click', function(e) {
        const copyBtn = e.target.closest('.copy-btn');
        if (copyBtn) {
            const textToCopy = copyBtn.dataset.copy || copyBtn.closest('.message-bubble').textContent;
            navigator.clipboard.writeText(textToCopy).then(() => {
                showToast('Copied to clipboard!', 'success');
                const originalIcon = copyBtn.innerHTML;
                copyBtn.innerHTML = '<i class="fas fa-check"></i>';
                copyBtn.classList.add('copied');
                setTimeout(() => {
                    copyBtn.innerHTML = originalIcon;
                    copyBtn.classList.remove('copied');
                }, 2000);
            }).catch(() => {
                showToast('Failed to copy', 'error');
            });
        }
    });
}

// ==================== Smooth Scroll ====================
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const targetId = this.getAttribute('href');
            if (targetId && targetId !== '#') {
                const target = document.querySelector(targetId);
                if (target) {
                    e.preventDefault();
                    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            }
        });
    });
    
    // Scroll to top button
    const scrollTopBtn = document.createElement('button');
    scrollTopBtn.className = 'scroll-top-btn';
    scrollTopBtn.innerHTML = '<i class="fas fa-arrow-up"></i>';
    scrollTopBtn.style.cssText = 'position:fixed;bottom:30px;right:30px;width:50px;height:50px;border-radius:50%;background:linear-gradient(135deg, var(--primary-color), var(--secondary-color));color:white;border:none;cursor:pointer;box-shadow:var(--shadow-lg);z-index:999;opacity:0;transform:translateY(20px);transition:all 0.3s ease;';
    document.body.appendChild(scrollTopBtn);
    
    window.addEventListener('scroll', () => {
        if (window.scrollY > 300) {
            scrollTopBtn.style.opacity = '1';
            scrollTopBtn.style.transform = 'translateY(0)';
        } else {
            scrollTopBtn.style.opacity = '0';
            scrollTopBtn.style.transform = 'translateY(20px)';
        }
    });
    
    scrollTopBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}

// ==================== Parallax Effect ====================
function initParallaxEffect() {
    const bgShapes = document.querySelectorAll('.bg-shape');
    if (bgShapes.length > 0) {
        document.addEventListener('mousemove', (e) => {
            const x = (window.innerWidth - e.pageX * 2) / 100;
            const y = (window.innerHeight - e.pageY * 2) / 100;
            bgShapes.forEach((shape, index) => {
                const speed = (index + 1) * 0.5;
                shape.style.transform = 'translate(' + (x * speed) + 'px, ' + (y * speed) + 'px)';
            });
        });
    }
}

// ==================== Ripple Effects ====================
function initRippleEffects() {
    document.addEventListener('click', function(e) {
        const button = e.target.closest('.btn, .btn-auth, .btn-primary, .btn-secondary, .icon-btn');
        if (button && !button.classList.contains('no-ripple')) {
            const ripple = document.createElement('span');
            const rect = button.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;
            
            ripple.style.cssText = 'position:absolute;width:' + size + 'px;height:' + size + 'px;left:' + x + 'px;top:' + y + 'px;background:rgba(255,255,255,0.3);border-radius:50%;transform:scale(0);animation:ripple 0.6s ease-out;pointer-events:none;';
            
            button.style.position = 'relative';
            button.style.overflow = 'hidden';
            button.appendChild(ripple);
            setTimeout(() => ripple.remove(), 600);
        }
    });
}

// ==================== Navbar Scroll Effect ====================
function initNavbarScroll() {
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', () => {
            navbar.classList.toggle('scrolled', window.scrollY > 50);
        });
    }
}

// ==================== Message Animations ====================
function initMessageAnimations() {
    document.querySelectorAll('.message').forEach((message, index) => {
        message.style.animationDelay = (index * 0.05) + 's';
        message.classList.add('message-enter');
    });
}

// ==================== Stagger Animations ====================
function initStaggerAnimations() {
    document.querySelectorAll('.features-grid, .stats-grid, .user-list').forEach(container => {
        const items = container.querySelectorAll('.feature-card, .stat-item, .user-list-item');
        items.forEach((item, index) => {
            item.style.opacity = '0';
            item.style.transform = 'translateY(20px)';
            item.style.animation = 'fadeInUp 0.5s ease-out forwards';
            item.style.animationDelay = (index * 0.1) + 's';
        });
    });
}

// ==================== Counter Animations ====================
function initCounterAnimations() {
    const counters = document.querySelectorAll('.stat-number[data-count]');
    const observerOptions = { threshold: 0.5 };
    
    const counterObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const counter = entry.target;
                const target = parseInt(counter.getAttribute('data-count'));
                let count = 0;
                const duration = 2000;
                const increment = target / (duration / 16);
                
                const timer = setInterval(() => {
                    count += increment;
                    if (count >= target) {
                        counter.textContent = target.toLocaleString() + (target < 100 ? '%' : '+');
                        clearInterval(timer);
                    } else {
                        counter.textContent = Math.floor(count).toLocaleString();
                    }
                }, 16);
                
                counterObserver.unobserve(counter);
            }
        });
    }, observerOptions);
    
    counters.forEach(counter => counterObserver.observe(counter));
}

// ==================== Hover Effects ====================
function initHoverEffects() {
    document.querySelectorAll('.feature-card, .auth-card, .chat-preview').forEach(card => {
        card.addEventListener('mousemove', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            const rotateX = (y - centerY) / 10;
            const rotateY = (centerX - x) / 10;
            this.style.transform = 'perspective(1000px) rotateX(' + rotateX + 'deg) rotateY(' + rotateY + 'deg) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'perspective(1000px) rotateX(0) rotateY(0) scale(1)';
        });
    });
}

// ==================== Search Highlight ====================
function initSearchHighlight() {
    const searchInput = document.querySelector('.search-input, #user-search, #search-input');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const targetContainer = this.closest('.modal') ? 
                document.querySelector('.user-list') : 
                document.querySelector('.chat-list, .groups-list');
            
            if (targetContainer) {
                const items = targetContainer.querySelectorAll('.chat-item, .group-item, .user-list-item');
                items.forEach(item => {
                    const text = item.textContent.toLowerCase();
                    item.style.display = (text.includes(searchTerm) || searchTerm === '') ? 'flex' : 'none';
                });
            }
        });
    }
}

// ==================== Connection Status ====================
function initConnectionStatus() {
    const statusIndicator = document.createElement('div');
    statusIndicator.className = 'connection-status';
    statusIndicator.innerHTML = '<span class="status-dot"></span><span class="status-text">Connecting...</span>';
    statusIndicator.style.cssText = 'position:fixed;bottom:20px;left:20px;padding:10px 20px;background:var(--surface-color);border-radius:20px;box-shadow:var(--shadow-lg);display:flex;align-items:center;gap:8px;z-index:1000;opacity:0;transform:translateY(20px);transition:all 0.3s ease;';
    document.body.appendChild(statusIndicator);
    
    setTimeout(() => {
        statusIndicator.style.opacity = '1';
        statusIndicator.style.transform = 'translateY(0)';
        statusIndicator.querySelector('.status-text').textContent = 'Connected';
        statusIndicator.querySelector('.status-dot').style.background = '#10b981';
        setTimeout(() => {
            statusIndicator.style.opacity = '0';
            statusIndicator.style.transform = 'translateY(20px)';
        }, 3000);
    }, 1000);
}

// ==================== Utility Functions ====================
function timeAgo(date) {
    const seconds = Math.floor((new Date() - new Date(date)) / 1000);
    const intervals = { year: 31536000, month: 2592000, week: 604800, day: 86400, hour: 3600, minute: 60 };
    
    for (const [unit, secondsInUnit] of Object.entries(intervals)) {
        const interval = Math.floor(seconds / secondsInUnit);
        if (interval >= 1) return interval + ' ' + unit + (interval > 1 ? 's' : '') + ' ago';
    }
    return 'Just now';
}

function formatDate(date) {
    return new Date(date).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
}

function formatTime(date) {
    return new Date(date).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
}

function debounce(func, wait) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}

function throttle(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// ==================== Socket.IO Connection ====================
let socket = null;

function initSocket() {
    if (!socket) {
        socket = io();
        socket.on('connect', () => console.log('Connected to server'));
        socket.on('disconnect', () => console.log('Disconnected from server'));
    }
    return socket;
}

// ==================== API Helpers ====================
async function fetchAPI(url, options = {}) {
    try {
        const response = await fetch(url, { ...options, headers: { 'Content-Type': 'application/json', ...options.headers } });
        if (!response.ok) throw new Error('HTTP error! status: ' + response.status);
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        showToast('Something went wrong', 'error');
        throw error;
    }
}

// ==================== Export utilities ====================
window.QuickTalk = {
    showToast, timeAgo, formatDate, formatTime, debounce, throttle, initSocket, fetchAPI, playNotificationSound, toggleSound
};

// ==================== Custom Styles ====================
const customStyles = document.createElement('style');
customStyles.textContent = `
    .navbar.scrolled { box-shadow: var(--shadow-lg); }
    .message-enter { animation: messageSlide 0.3s ease-out forwards; }
    .message:hover { transform: scale(1.01); }
    .scroll-top-btn:hover { transform: scale(1.1) !important; }
    .connection-status .status-dot { width:10px;height:10px;border-radius:50%;background:#f59e0b;animation:pulse 2s infinite; }
    .bell-ringing { animation: shake 0.5s ease-in-out; }
    .copied { color: #10b981 !important; }
    .nav-links.active { display:flex;flex-direction:column;position:absolute;top:100%;left:0;right:0;background:var(--surface-color);padding:1rem;box-shadow:var(--shadow-lg);animation:fadeInDown 0.3s ease-out; }
    @keyframes messageSlide { from { opacity:0;transform:translateY(20px); } to { opacity:1;transform:translateY(0); } }
`;
document.head.appendChild(customStyles);
