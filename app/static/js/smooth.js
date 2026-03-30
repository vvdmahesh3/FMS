/**
 * FMS Smooth Experience Engine
 * ─────────────────────────────────
 * Adds butter-smooth scrolling behavior, scroll-triggered
 * reveals, topbar enhancement, and momentum-based interactions.
 */

(function () {
    'use strict';

    // ─── 1. SMOOTH SCROLL-LINKED TOPBAR ───
    function initTopbarEffect() {
        const topbar = document.querySelector('.dash-topbar');
        if (!topbar) return;

        let lastScroll = 0;
        let ticking = false;

        function onScroll() {
            const scrollY = window.scrollY || window.pageYOffset;

            if (scrollY > 20) {
                topbar.classList.add('scrolled');
            } else {
                topbar.classList.remove('scrolled');
            }

            lastScroll = scrollY;
            ticking = false;
        }

        window.addEventListener('scroll', function () {
            if (!ticking) {
                requestAnimationFrame(onScroll);
                ticking = true;
            }
        }, { passive: true });
    }

    // ─── 2. INTERSECTION OBSERVER FOR SCROLL REVEALS ───
    function initScrollReveals() {
        // Auto-tag sections for reveal
        const revealSelectors = [
            '.welcome-section',
            '.stats-row',
            '.section-title',
            '.features-grid',
            '.pending-section',
            '.cross-section',
            '.profile-card',
            '.info-banner',
            '.upload-alert',
            '.pc-grid',
            '.flash-wrapper',
        ];

        const elements = document.querySelectorAll(revealSelectors.join(', '));

        if (elements.length === 0) return;
        if (!('IntersectionObserver' in window)) {
            // Fallback: show all elements immediately
            elements.forEach(el => {
                el.style.opacity = '1';
                el.style.transform = 'none';
            });
            return;
        }

        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('visible');
                        entry.target.style.opacity = '1';
                        entry.target.style.transform = 'translateY(0)';
                        observer.unobserve(entry.target);
                    }
                });
            },
            {
                threshold: 0.08,
                rootMargin: '0px 0px -40px 0px',
            }
        );

        elements.forEach((el) => {
            // Only apply reveal if element isn't already animated by CSS
            const existingAnimation = window.getComputedStyle(el).animation;
            if (existingAnimation && existingAnimation !== 'none' && !existingAnimation.includes('initial')) {
                return; // Skip elements with existing CSS animations
            }

            el.classList.add('smooth-reveal');
            observer.observe(el);
        });
    }

    // ─── 3. SMOOTH ANCHOR SCROLL ───
    function initSmoothAnchors() {
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    e.preventDefault();
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start',
                    });
                }
            });
        });
    }

    // ─── 4. PREMIUM HOVER TILT EFFECT FOR CARDS ───
    function initCardTilt() {
        const cards = document.querySelectorAll(
            '.feature-card, .role-card-item, .stat-card'
        );

        cards.forEach(card => {
            card.addEventListener('mousemove', function (e) {
                const rect = card.getBoundingClientRect();
                const x = e.clientX - rect.left;
                const y = e.clientY - rect.top;
                const centerX = rect.width / 2;
                const centerY = rect.height / 2;

                // Very subtle tilt — max 2 degrees
                const tiltX = ((y - centerY) / centerY) * -1.5;
                const tiltY = ((x - centerX) / centerX) * 1.5;

                card.style.transform = `perspective(800px) rotateX(${tiltX}deg) rotateY(${tiltY}deg) translateY(-3px) scale(1.01)`;
            });

            card.addEventListener('mouseleave', function () {
                card.style.transform = '';
                card.style.transition = 'transform 0.5s cubic-bezier(0.22, 1, 0.36, 1)';
                setTimeout(() => {
                    card.style.transition = '';
                }, 500);
            });
        });
    }

    // ─── 5. SMOOTH NOTIFICATION LIST SCROLL ───
    function initSmoothListScroll() {
        const lists = document.querySelectorAll('.np-list');
        lists.forEach(list => {
            list.style.scrollBehavior = 'smooth';
            list.style.webkitOverflowScrolling = 'touch';
        });
    }

    // ─── 6. RIPPLE EFFECT ON BUTTONS ───
    function initRippleEffect() {
        const buttons = document.querySelectorAll(
            '.primary-btn, .login-btn, .btn-approve, .btn-reject, .faculty-btn, .hod-btn, .upload-alert-btn'
        );

        buttons.forEach(btn => {
            btn.style.position = 'relative';
            btn.style.overflow = 'hidden';

            btn.addEventListener('click', function (e) {
                const rect = btn.getBoundingClientRect();
                const ripple = document.createElement('span');
                const size = Math.max(rect.width, rect.height);

                ripple.style.cssText = `
                    position: absolute;
                    width: ${size}px;
                    height: ${size}px;
                    left: ${e.clientX - rect.left - size / 2}px;
                    top: ${e.clientY - rect.top - size / 2}px;
                    background: rgba(255, 255, 255, 0.15);
                    border-radius: 50%;
                    transform: scale(0);
                    animation: rippleExpand 0.6s cubic-bezier(0.22, 1, 0.36, 1) forwards;
                    pointer-events: none;
                    z-index: 10;
                `;

                btn.appendChild(ripple);
                setTimeout(() => ripple.remove(), 700);
            });
        });

        // Inject ripple keyframes
        if (!document.querySelector('#fms-ripple-style')) {
            const style = document.createElement('style');
            style.id = 'fms-ripple-style';
            style.textContent = `
                @keyframes rippleExpand {
                    0% { transform: scale(0); opacity: 1; }
                    100% { transform: scale(2.5); opacity: 0; }
                }
            `;
            document.head.appendChild(style);
        }
    }

    // ─── 7. SMOOTH PAGE LOAD ORCHESTRATION ───
    function initPageLoad() {
        // Ensure page fades in smoothly
        document.body.style.opacity = '0';
        requestAnimationFrame(() => {
            document.body.style.transition = 'opacity 0.5s cubic-bezier(0.22, 1, 0.36, 1)';
            document.body.style.opacity = '1';
        });
    }

    // ─── INITIALIZATION ───
    function init() {
        // Check for reduced motion preference
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
            document.body.style.opacity = '1';
            return;
        }

        initPageLoad();
        initTopbarEffect();
        initSmoothAnchors();
        initSmoothListScroll();
        initRippleEffect();

        // Defer non-critical effects
        requestAnimationFrame(() => {
            initScrollReveals();
            initCardTilt();
        });
    }

    // Run on DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
