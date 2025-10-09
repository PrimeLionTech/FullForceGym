// ================================
// FULL FORCE ACADEMIA - V2
// JavaScript Essencial
// ================================

// Configuração
const CONFIG = {
    whatsappNumber: '556699100808',
    messages: {
        default: 'Olá! Gostaria de conhecer a Full Force Academia. Estou interessado na 1ª semana grátis!',
        trimestral: 'Olá! Tenho interesse no Plano Trimestral (R$ 119/mês). Gostaria de mais informações.',
        semestral: 'Olá! Tenho interesse no Plano Semestral (R$ 109/mês). Gostaria de mais informações.',
        'clube-full': 'Olá! Tenho interesse no Clube+ Full (11x R$ 129). Gostaria de mais informações.',
        anual: 'Olá! Tenho interesse no Plano Anual (R$ 99/mês). Gostaria de mais informações.'
    }
};

// Abrir WhatsApp
function openWhatsApp(message = CONFIG.messages.default) {
    const encodedMessage = encodeURIComponent(message);
    const url = `https://wa.me/${CONFIG.whatsappNumber}?text=${encodedMessage}`;
    window.open(url, '_blank');
    
    // Analytics (se configurado)
    trackEvent('whatsapp_click', { message_type: 'default' });
}

// Selecionar plano
function selectPlan(plan) {
    const message = CONFIG.messages[plan] || CONFIG.messages.default;
    openWhatsApp(message);
    
    // Analytics
    trackEvent('plan_selected', { plan: plan });
}

// Scroll suave para planos
function scrollToPlanos() {
    const planosSection = document.getElementById('planos');
    if (planosSection) {
        planosSection.scrollIntoView({ 
            behavior: 'smooth',
            block: 'start'
        });
    }
    
    // Analytics
    trackEvent('scroll_to_plans');
}

// Analytics simples
function trackEvent(eventName, eventData = {}) {
    // Console log para debug
    console.log('📊 Event:', eventName, eventData);
    
    // Google Analytics (se configurado)
    if (typeof gtag !== 'undefined') {
        gtag('event', eventName, eventData);
    }
    
    // Facebook Pixel (se configurado)
    if (typeof fbq !== 'undefined') {
        fbq('track', eventName, eventData);
    }
}

// Intersection Observer para animações
function setupScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-on-scroll');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Elementos para animar
    const elementsToAnimate = document.querySelectorAll(`
        .benefit-card,
        .pricing-card,
        .testimonial-card,
        .gallery-item
    `);
    
    elementsToAnimate.forEach(el => observer.observe(el));
}

// Lazy loading de imagens
function setupLazyLoading() {
    if ('loading' in HTMLImageElement.prototype) {
        // Navegador suporta lazy loading nativo
        const images = document.querySelectorAll('img[loading="lazy"]');
        images.forEach(img => {
            img.src = img.dataset.src || img.src;
        });
    } else {
        // Fallback para navegadores antigos
        const imageObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src || img.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });
        
        document.querySelectorAll('img[loading="lazy"]').forEach(img => {
            imageObserver.observe(img);
        });
    }
}

// Rastreamento de CTAs
function setupCTATracking() {
    // Botões de plano
    document.querySelectorAll('.btn-plan').forEach(btn => {
        btn.addEventListener('click', () => {
            const card = btn.closest('.pricing-card');
            const planName = card.querySelector('h3').textContent;
            trackEvent('cta_click', { 
                type: 'pricing_button',
                plan: planName
            });
        });
    });
    
    // WhatsApp float button
    const whatsappFloat = document.querySelector('.whatsapp-float');
    if (whatsappFloat) {
        whatsappFloat.addEventListener('click', () => {
            trackEvent('cta_click', { type: 'whatsapp_float' });
        });
    }
    
    // Hero CTAs
    document.querySelectorAll('.hero-cta button').forEach(btn => {
        btn.addEventListener('click', () => {
            trackEvent('cta_click', { 
                type: 'hero_button',
                text: btn.textContent
            });
        });
    });
}

// Header scroll effect
function setupHeaderScroll() {
    let lastScroll = 0;
    const header = document.querySelector('.header');
    
    window.addEventListener('scroll', () => {
        const currentScroll = window.pageYOffset;
        
        if (currentScroll > 100) {
            header.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
        } else {
            header.style.boxShadow = '0 1px 2px rgba(0,0,0,0.05)';
        }
        
        lastScroll = currentScroll;
    }, { passive: true });
}

// Smooth scroll para todos os links âncora
function setupSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            
            // Ignora # vazio e links com onclick
            if (href === '#' || this.hasAttribute('onclick')) {
                return;
            }
            
            e.preventDefault();
            const target = document.querySelector(href);
            
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Performance: Preload critical resources
function preloadCriticalResources() {
    // Preload hero image se ainda não carregou
    const heroImg = document.querySelector('.hero-bg img');
    if (heroImg && !heroImg.complete) {
        const preloadLink = document.createElement('link');
        preloadLink.rel = 'preload';
        preloadLink.as = 'image';
        preloadLink.href = heroImg.src;
        document.head.appendChild(preloadLink);
    }
}

// Inicialização quando DOM estiver pronto
document.addEventListener('DOMContentLoaded', () => {
    console.log('🔥 Full Force Academia V2 - Carregado!');
    
    // Setup features
    setupScrollAnimations();
    setupLazyLoading();
    setupCTATracking();
    setupHeaderScroll();
    setupSmoothScroll();
    preloadCriticalResources();
    
    // Track page view
    trackEvent('page_view', {
        page: window.location.pathname,
        referrer: document.referrer
    });
    
    console.log('✅ Todas funcionalidades inicializadas');
});

// Performance monitoring (opcional)
if ('PerformanceObserver' in window) {
    try {
        // Largest Contentful Paint
        const lcpObserver = new PerformanceObserver((list) => {
            const entries = list.getEntries();
            const lastEntry = entries[entries.length - 1];
            console.log('📊 LCP:', lastEntry.renderTime || lastEntry.loadTime);
        });
        lcpObserver.observe({ entryTypes: ['largest-contentful-paint'] });
        
        // First Input Delay
        const fidObserver = new PerformanceObserver((list) => {
            const entries = list.getEntries();
            entries.forEach(entry => {
                console.log('📊 FID:', entry.processingStart - entry.startTime);
            });
        });
        fidObserver.observe({ entryTypes: ['first-input'] });
    } catch (e) {
        // Silently fail if browser doesn't support
    }
}

// Service Worker (opcional - para PWA)
if ('serviceWorker' in navigator && location.protocol === 'https:') {
    window.addEventListener('load', () => {
        // Descomente para ativar PWA
        // navigator.serviceWorker.register('/sw.js')
        //     .then(reg => console.log('✅ Service Worker registrado'))
        //     .catch(err => console.log('❌ SW Error:', err));
    });
}

// Export para uso em outros scripts
window.FullForce = {
    openWhatsApp,
    selectPlan,
    scrollToPlanos,
    trackEvent
};
