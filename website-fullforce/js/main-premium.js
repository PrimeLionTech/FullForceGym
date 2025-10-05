/**
 * Full Force Academia - Premium JavaScript
 * Landing Page Principal - Versão Completa
 * @version 2.0.0
 */

// ========================================
// CONFIGURAÇÕES GLOBAIS
// ========================================
const CONFIG = {
    whatsapp: {
        number: '556699100808',
        defaultMessage: 'Olá! Vim do site e gostaria de saber mais sobre os planos da Full Force Academia.'
    },
    countdown: {
        duration: 24 * 60 * 60 * 1000, // 24 horas em milissegundos
        storageKey: 'ffgym_countdown_end'
    },
    animation: {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    }
};

// ========================================
// 1. COUNTDOWN DE 24 HORAS
// ========================================
function initCountdown() {
    const countdownElement = document.getElementById('countdown');
    if (!countdownElement) return;

    let endTime = localStorage.getItem(CONFIG.countdown.storageKey);

    // Se não existir ou já passou, criar novo countdown
    if (!endTime || new Date().getTime() > parseInt(endTime)) {
        endTime = new Date().getTime() + CONFIG.countdown.duration;
        localStorage.setItem(CONFIG.countdown.storageKey, endTime);
    } else {
        endTime = parseInt(endTime);
    }

    function updateCountdown() {
        const now = new Date().getTime();
        const distance = endTime - now;

        // Se o countdown acabou, reiniciar
        if (distance < 0) {
            endTime = new Date().getTime() + CONFIG.countdown.duration;
            localStorage.setItem(CONFIG.countdown.storageKey, endTime);
            updateCountdown();
            return;
        }

        // Calcular tempo restante
        const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
        const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((distance % (1000 * 60)) / 1000);

        // Atualizar elementos HTML
        const hoursEl = countdownElement.querySelector('.hours');
        const minutesEl = countdownElement.querySelector('.minutes');
        const secondsEl = countdownElement.querySelector('.seconds');

        if (hoursEl) hoursEl.textContent = String(hours).padStart(2, '0');
        if (minutesEl) minutesEl.textContent = String(minutes).padStart(2, '0');
        if (secondsEl) secondsEl.textContent = String(seconds).padStart(2, '0');
    }

    // Atualizar imediatamente e depois a cada segundo
    updateCountdown();
    setInterval(updateCountdown, 1000);

    console.log('✅ Countdown inicializado');
}

// ========================================
// 2. LAZY LOADING DE IMAGENS
// ========================================
function initLazyLoading() {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;

                // Carregar imagem
                if (img.dataset.src) {
                    img.src = img.dataset.src;
                    img.removeAttribute('data-src');
                }

                // Carregar background image
                if (img.dataset.bg) {
                    img.style.backgroundImage = `url(${img.dataset.bg})`;
                    img.removeAttribute('data-bg');
                }

                // Adicionar classe de carregado
                img.classList.add('loaded');

                // Parar de observar
                observer.unobserve(img);
            }
        });
    }, {
        rootMargin: '50px 0px',
        threshold: 0.01
    });

    // Observar todas as imagens lazy
    const lazyImages = document.querySelectorAll('img[data-src], [data-bg]');
    lazyImages.forEach(img => imageObserver.observe(img));

    console.log(`✅ Lazy loading inicializado (${lazyImages.length} imagens)`);
}

// ========================================
// 3. SMOOTH SCROLL PARA LINKS INTERNOS
// ========================================
function initSmoothScroll() {
    const links = document.querySelectorAll('a[href^="#"]');

    links.forEach(link => {
        link.addEventListener('click', function(e) {
            const href = this.getAttribute('href');

            // Ignorar links vazios ou só com #
            if (href === '#' || href === '') return;

            const target = document.querySelector(href);

            if (target) {
                e.preventDefault();

                const headerOffset = 80; // Altura do header fixo
                const elementPosition = target.getBoundingClientRect().top;
                const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

                window.scrollTo({
                    top: offsetPosition,
                    behavior: 'smooth'
                });

                // Tracking
                trackEvent('navigation', 'smooth_scroll', href);
            }
        });
    });

    console.log(`✅ Smooth scroll inicializado (${links.length} links)`);
}

// ========================================
// 4. FAQ ACCORDION
// ========================================
function toggleFaq(element) {
    const faqItem = element.closest('.faq-item');
    const answer = faqItem.querySelector('.faq-answer');
    const icon = faqItem.querySelector('.faq-icon');

    // Verificar se já está aberto
    const isOpen = faqItem.classList.contains('active');

    // Fechar todos os outros
    document.querySelectorAll('.faq-item.active').forEach(item => {
        if (item !== faqItem) {
            item.classList.remove('active');
            const otherAnswer = item.querySelector('.faq-answer');
            const otherIcon = item.querySelector('.faq-icon');
            if (otherAnswer) otherAnswer.style.maxHeight = null;
            if (otherIcon) otherIcon.style.transform = 'rotate(0deg)';
        }
    });

    // Toggle do item atual
    if (isOpen) {
        faqItem.classList.remove('active');
        answer.style.maxHeight = null;
        if (icon) icon.style.transform = 'rotate(0deg)';
    } else {
        faqItem.classList.add('active');
        answer.style.maxHeight = answer.scrollHeight + 'px';
        if (icon) icon.style.transform = 'rotate(180deg)';

        // Tracking
        const question = faqItem.querySelector('.faq-question')?.textContent || 'unknown';
        trackEvent('engagement', 'faq_open', question);
    }
}

// ========================================
// 5. WHATSAPP - MENSAGEM PADRÃO
// ========================================
function openWhatsApp() {
    const message = encodeURIComponent(CONFIG.whatsapp.defaultMessage);
    const url = `https://wa.me/${CONFIG.whatsapp.number}?text=${message}`;

    // Tracking
    trackEvent('conversion', 'whatsapp_click', 'default_message');

    // Abrir WhatsApp
    window.open(url, '_blank');
}

// ========================================
// 6. SCROLL TO FORM
// ========================================
function scrollToForm() {
    const formSection = document.getElementById('formulario') || document.querySelector('.conversion-form');

    if (formSection) {
        const headerOffset = 80;
        const elementPosition = formSection.getBoundingClientRect().top;
        const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

        window.scrollTo({
            top: offsetPosition,
            behavior: 'smooth'
        });

        // Tracking
        trackEvent('navigation', 'scroll_to_form');

        // Focar no primeiro campo após scroll
        setTimeout(() => {
            const firstInput = formSection.querySelector('input');
            if (firstInput) firstInput.focus();
        }, 800);
    }
}

// ========================================
// 7. SCROLL TO TRANSFORMAÇÕES
// ========================================
function scrollToTransformacoes() {
    const transformacoesSection = document.getElementById('transformacoes') ||
                                  document.querySelector('.transformacoes-section') ||
                                  document.querySelector('.results-section');

    if (transformacoesSection) {
        const headerOffset = 80;
        const elementPosition = transformacoesSection.getBoundingClientRect().top;
        const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

        window.scrollTo({
            top: offsetPosition,
            behavior: 'smooth'
        });

        // Tracking
        trackEvent('navigation', 'scroll_to_transformacoes');
    }
}

// ========================================
// 8. SCROLL TO PLANOS
// ========================================
function scrollToPlanos() {
    const planosSection = document.getElementById('planos') ||
                          document.querySelector('.planos-section') ||
                          document.querySelector('.pricing-section');

    if (planosSection) {
        const headerOffset = 80;
        const elementPosition = planosSection.getBoundingClientRect().top;
        const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

        window.scrollTo({
            top: offsetPosition,
            behavior: 'smooth'
        });

        // Tracking
        trackEvent('navigation', 'scroll_to_planos');
    }
}

// ========================================
// 9. SELEÇÃO DE PLANO
// ========================================
function selectPlan(planName) {
    const message = `Olá! Vim do site e tenho interesse no plano *${planName}*. Gostaria de saber mais informações sobre valores e benefícios.`;
    const encodedMessage = encodeURIComponent(message);
    const url = `https://wa.me/${CONFIG.whatsapp.number}?text=${encodedMessage}`;

    // Tracking
    trackEvent('conversion', 'plan_selected', planName);

    // Abrir WhatsApp
    window.open(url, '_blank');
}

// ========================================
// 10. CLASSE DE FORMULÁRIO DE CONVERSÃO
// ========================================
class ConversionForm {
    constructor(formId) {
        this.form = document.getElementById(formId);
        if (!this.form) {
            console.warn(`Formulário ${formId} não encontrado`);
            return;
        }

        this.submitButton = this.form.querySelector('button[type="submit"]');
        this.phoneInput = this.form.querySelector('input[type="tel"]');

        this.init();
    }

    init() {
        // Máscara de telefone
        if (this.phoneInput) {
            this.phoneInput.addEventListener('input', (e) => this.phoneMask(e));
        }

        // Validação em tempo real
        const inputs = this.form.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('blur', () => this.validateField(input));
            input.addEventListener('input', () => {
                if (input.classList.contains('error')) {
                    this.validateField(input);
                }
            });
        });

        // Submit do formulário
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));

        console.log('✅ Formulário de conversão inicializado');
    }

    phoneMask(e) {
        let value = e.target.value.replace(/\D/g, '');

        if (value.length <= 11) {
            value = value.replace(/^(\d{2})(\d)/g, '($1) $2');
            value = value.replace(/(\d)(\d{4})$/, '$1-$2');
        }

        e.target.value = value;
    }

    validateField(field) {
        const value = field.value.trim();
        let isValid = true;
        let errorMessage = '';

        // Limpar erro anterior
        this.clearFieldError(field);

        // Validação por tipo
        if (field.hasAttribute('required') && !value) {
            isValid = false;
            errorMessage = 'Este campo é obrigatório';
        } else if (field.type === 'email' && value) {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(value)) {
                isValid = false;
                errorMessage = 'E-mail inválido';
            }
        } else if (field.type === 'tel' && value) {
            const phoneRegex = /^\(\d{2}\)\s\d{4,5}-\d{4}$/;
            if (!phoneRegex.test(value)) {
                isValid = false;
                errorMessage = 'Telefone inválido';
            }
        } else if (field.name === 'nome' && value) {
            if (value.length < 3) {
                isValid = false;
                errorMessage = 'Nome deve ter pelo menos 3 caracteres';
            }
        }

        // Aplicar erro se inválido
        if (!isValid) {
            this.showFieldError(field, errorMessage);
        }

        return isValid;
    }

    showFieldError(field, message) {
        field.classList.add('error');

        // Criar ou atualizar mensagem de erro
        let errorEl = field.parentElement.querySelector('.error-message');
        if (!errorEl) {
            errorEl = document.createElement('span');
            errorEl.className = 'error-message';
            field.parentElement.appendChild(errorEl);
        }
        errorEl.textContent = message;
    }

    clearFieldError(field) {
        field.classList.remove('error');
        const errorEl = field.parentElement.querySelector('.error-message');
        if (errorEl) {
            errorEl.remove();
        }
    }

    setLoadingState(loading) {
        if (!this.submitButton) return;

        if (loading) {
            this.submitButton.disabled = true;
            this.submitButton.dataset.originalText = this.submitButton.textContent;
            this.submitButton.innerHTML = '<span class="spinner"></span> Enviando...';
            this.submitButton.classList.add('loading');
        } else {
            this.submitButton.disabled = false;
            this.submitButton.textContent = this.submitButton.dataset.originalText || 'Enviar';
            this.submitButton.classList.remove('loading');
        }
    }

    async handleSubmit(e) {
        e.preventDefault();

        // Validar todos os campos
        const inputs = this.form.querySelectorAll('input, textarea, select');
        let isFormValid = true;

        inputs.forEach(input => {
            if (!this.validateField(input)) {
                isFormValid = false;
            }
        });

        if (!isFormValid) {
            trackEvent('form', 'validation_error');
            return;
        }

        // Coletar dados
        const formData = new FormData(this.form);
        const data = Object.fromEntries(formData.entries());

        // Loading state
        this.setLoadingState(true);

        try {
            // Tracking
            trackEvent('conversion', 'form_submit', 'conversion_form');

            // Simular delay de envio (remover em produção)
            await new Promise(resolve => setTimeout(resolve, 1500));

            // Construir mensagem para WhatsApp
            const message = this.buildWhatsAppMessage(data);
            const encodedMessage = encodeURIComponent(message);
            const url = `https://wa.me/${CONFIG.whatsapp.number}?text=${encodedMessage}`;

            // Sucesso
            this.showSuccessMessage();
            trackEvent('conversion', 'form_success');

            // Redirecionar para WhatsApp após 1 segundo
            setTimeout(() => {
                window.open(url, '_blank');
            }, 1000);

            // Resetar formulário
            setTimeout(() => {
                this.form.reset();
                this.setLoadingState(false);
            }, 2000);

        } catch (error) {
            console.error('Erro no envio:', error);
            this.showErrorMessage();
            trackEvent('conversion', 'form_error', error.message);
            this.setLoadingState(false);
        }
    }

    buildWhatsAppMessage(data) {
        let message = '🏋️ *NOVO LEAD - FULL FORCE ACADEMIA* 🏋️\n\n';

        if (data.nome) message += `👤 *Nome:* ${data.nome}\n`;
        if (data.email) message += `📧 *E-mail:* ${data.email}\n`;
        if (data.telefone) message += `📱 *Telefone:* ${data.telefone}\n`;
        if (data.objetivo) message += `🎯 *Objetivo:* ${data.objetivo}\n`;
        if (data.mensagem) message += `\n💬 *Mensagem:*\n${data.mensagem}\n`;

        message += '\n✅ _Enviado via site Full Force Academia_';

        return message;
    }

    showSuccessMessage() {
        const successMsg = document.createElement('div');
        successMsg.className = 'form-success-message';
        successMsg.innerHTML = `
            <div class="success-icon">✓</div>
            <h3>Mensagem enviada com sucesso!</h3>
            <p>Em breve você será redirecionado para o WhatsApp.</p>
        `;

        this.form.appendChild(successMsg);

        setTimeout(() => {
            successMsg.classList.add('show');
        }, 100);
    }

    showErrorMessage() {
        const errorMsg = document.createElement('div');
        errorMsg.className = 'form-error-message';
        errorMsg.innerHTML = `
            <div class="error-icon">✕</div>
            <h3>Ops! Algo deu errado.</h3>
            <p>Por favor, tente novamente ou entre em contato diretamente pelo WhatsApp.</p>
        `;

        this.form.appendChild(errorMsg);

        setTimeout(() => {
            errorMsg.remove();
        }, 5000);
    }
}

// ========================================
// 11. TRACKING DE EVENTOS
// ========================================
function trackEvent(category, action, label = null) {
    // Google Analytics (GA4)
    if (typeof gtag !== 'undefined') {
        gtag('event', action, {
            event_category: category,
            event_label: label,
            value: 1
        });
    }

    // Facebook Pixel
    if (typeof fbq !== 'undefined') {
        fbq('trackCustom', action, {
            category: category,
            label: label
        });
    }

    // Console log para debug
    console.log(`📊 Track: ${category} > ${action}${label ? ' > ' + label : ''}`);
}

// ========================================
// 12. ANIMAÇÕES AO SCROLL
// ========================================
function initScrollAnimations() {
    const animatedElements = document.querySelectorAll(
        '.fade-in, .slide-up, .slide-left, .slide-right, .zoom-in, [data-animate]'
    );

    const animationObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const delay = entry.target.dataset.delay || 0;

                setTimeout(() => {
                    entry.target.classList.add('animated');
                }, delay);

                animationObserver.unobserve(entry.target);
            }
        });
    }, {
        threshold: CONFIG.animation.threshold,
        rootMargin: CONFIG.animation.rootMargin
    });

    animatedElements.forEach(el => animationObserver.observe(el));

    console.log(`✅ Animações de scroll inicializadas (${animatedElements.length} elementos)`);
}

// ========================================
// HEADER FIXO AO SCROLL
// ========================================
function initStickyHeader() {
    const header = document.querySelector('header') || document.querySelector('.header');
    if (!header) return;

    let lastScroll = 0;

    window.addEventListener('scroll', () => {
        const currentScroll = window.pageYOffset;

        if (currentScroll > 100) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }

        // Hide/show header ao scrollar
        if (currentScroll > lastScroll && currentScroll > 300) {
            header.classList.add('hidden');
        } else {
            header.classList.remove('hidden');
        }

        lastScroll = currentScroll;
    });

    console.log('✅ Header fixo inicializado');
}

// ========================================
// BOTÃO VOLTAR AO TOPO
// ========================================
function initBackToTop() {
    const backToTopBtn = document.getElementById('backToTop') || document.querySelector('.back-to-top');
    if (!backToTopBtn) return;

    window.addEventListener('scroll', () => {
        if (window.pageYOffset > 300) {
            backToTopBtn.classList.add('show');
        } else {
            backToTopBtn.classList.remove('show');
        }
    });

    backToTopBtn.addEventListener('click', () => {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
        trackEvent('navigation', 'back_to_top');
    });

    console.log('✅ Botão voltar ao topo inicializado');
}

// ========================================
// MENU MOBILE
// ========================================
function initMobileMenu() {
    const menuToggle = document.querySelector('.menu-toggle') || document.querySelector('.hamburger');
    const mobileMenu = document.querySelector('.mobile-menu') || document.querySelector('.nav-mobile');
    const menuLinks = document.querySelectorAll('.mobile-menu a, .nav-mobile a');

    if (!menuToggle || !mobileMenu) return;

    // Toggle menu
    menuToggle.addEventListener('click', () => {
        menuToggle.classList.toggle('active');
        mobileMenu.classList.toggle('active');
        document.body.classList.toggle('menu-open');

        trackEvent('navigation', 'mobile_menu_toggle');
    });

    // Fechar ao clicar em link
    menuLinks.forEach(link => {
        link.addEventListener('click', () => {
            menuToggle.classList.remove('active');
            mobileMenu.classList.remove('active');
            document.body.classList.remove('menu-open');
        });
    });

    // Fechar ao clicar fora
    document.addEventListener('click', (e) => {
        if (!menuToggle.contains(e.target) && !mobileMenu.contains(e.target)) {
            menuToggle.classList.remove('active');
            mobileMenu.classList.remove('active');
            document.body.classList.remove('menu-open');
        }
    });

    console.log('✅ Menu mobile inicializado');
}

// ========================================
// MODAL DE VÍDEO
// ========================================
function initVideoModals() {
    const videoButtons = document.querySelectorAll('[data-video]');

    videoButtons.forEach(button => {
        button.addEventListener('click', () => {
            const videoUrl = button.dataset.video;
            openVideoModal(videoUrl);
            trackEvent('engagement', 'video_open', videoUrl);
        });
    });

    console.log(`✅ Modais de vídeo inicializados (${videoButtons.length} vídeos)`);
}

function openVideoModal(videoUrl) {
    const modal = document.createElement('div');
    modal.className = 'video-modal';
    modal.innerHTML = `
        <div class="video-modal-overlay"></div>
        <div class="video-modal-content">
            <button class="video-modal-close">&times;</button>
            <div class="video-wrapper">
                <iframe src="${videoUrl}?autoplay=1" frameborder="0" allow="autoplay; encrypted-media" allowfullscreen></iframe>
            </div>
        </div>
    `;

    document.body.appendChild(modal);
    document.body.style.overflow = 'hidden';

    setTimeout(() => modal.classList.add('active'), 10);

    // Fechar modal
    const closeModal = () => {
        modal.classList.remove('active');
        setTimeout(() => {
            modal.remove();
            document.body.style.overflow = '';
        }, 300);
    };

    modal.querySelector('.video-modal-close').addEventListener('click', closeModal);
    modal.querySelector('.video-modal-overlay').addEventListener('click', closeModal);
}

// ========================================
// CARROSSEL DE DEPOIMENTOS
// ========================================
function initTestimonialsCarousel() {
    const carousel = document.querySelector('.testimonials-carousel');
    if (!carousel) return;

    const track = carousel.querySelector('.testimonials-track');
    const slides = carousel.querySelectorAll('.testimonial-card');
    const prevBtn = carousel.querySelector('.carousel-prev');
    const nextBtn = carousel.querySelector('.carousel-next');
    const dotsContainer = carousel.querySelector('.carousel-dots');

    if (!track || slides.length === 0) return;

    let currentIndex = 0;
    const totalSlides = slides.length;

    // Criar dots
    if (dotsContainer) {
        slides.forEach((_, index) => {
            const dot = document.createElement('span');
            dot.className = 'dot';
            if (index === 0) dot.classList.add('active');
            dot.addEventListener('click', () => goToSlide(index));
            dotsContainer.appendChild(dot);
        });
    }

    function goToSlide(index) {
        currentIndex = index;
        const offset = -index * 100;
        track.style.transform = `translateX(${offset}%)`;

        // Atualizar dots
        if (dotsContainer) {
            dotsContainer.querySelectorAll('.dot').forEach((dot, i) => {
                dot.classList.toggle('active', i === index);
            });
        }

        trackEvent('engagement', 'testimonial_view', `slide_${index + 1}`);
    }

    function nextSlide() {
        currentIndex = (currentIndex + 1) % totalSlides;
        goToSlide(currentIndex);
    }

    function prevSlide() {
        currentIndex = (currentIndex - 1 + totalSlides) % totalSlides;
        goToSlide(currentIndex);
    }

    if (prevBtn) prevBtn.addEventListener('click', prevSlide);
    if (nextBtn) nextBtn.addEventListener('click', nextSlide);

    // Auto-play
    setInterval(nextSlide, 5000);

    console.log('✅ Carrossel de depoimentos inicializado');
}

// ========================================
// PARALAXE SIMPLES
// ========================================
function initParallax() {
    const parallaxElements = document.querySelectorAll('[data-parallax]');
    if (parallaxElements.length === 0) return;

    window.addEventListener('scroll', () => {
        const scrolled = window.pageYOffset;

        parallaxElements.forEach(el => {
            const speed = parseFloat(el.dataset.parallax) || 0.5;
            const yPos = -(scrolled * speed);
            el.style.transform = `translateY(${yPos}px)`;
        });
    });

    console.log(`✅ Parallax inicializado (${parallaxElements.length} elementos)`);
}

// ========================================
// CONTADOR ANIMADO
// ========================================
function initCounters() {
    const counters = document.querySelectorAll('[data-counter]');
    if (counters.length === 0) return;

    const counterObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const counter = entry.target;
                const target = parseInt(counter.dataset.counter);
                const duration = parseInt(counter.dataset.duration) || 2000;

                animateCounter(counter, target, duration);
                counterObserver.unobserve(counter);
            }
        });
    }, { threshold: 0.5 });

    counters.forEach(counter => counterObserver.observe(counter));

    console.log(`✅ Contadores inicializados (${counters.length} contadores)`);
}

function animateCounter(element, target, duration) {
    const start = 0;
    const increment = target / (duration / 16);
    let current = start;

    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            element.textContent = target;
            clearInterval(timer);
        } else {
            element.textContent = Math.floor(current);
        }
    }, 16);
}

// ========================================
// INICIALIZAÇÃO GLOBAL
// ========================================
function init() {
    console.log('🚀 Iniciando Full Force Academia - Premium JS');

    // Funções principais
    initCountdown();
    initLazyLoading();
    initSmoothScroll();
    initScrollAnimations();

    // Header e navegação
    initStickyHeader();
    initMobileMenu();
    initBackToTop();

    // Formulários
    const conversionForm = new ConversionForm('conversion-form');

    // Componentes interativos
    initVideoModals();
    initTestimonialsCarousel();
    initParallax();
    initCounters();

    // FAQ - Event listeners
    document.querySelectorAll('.faq-question').forEach(question => {
        question.addEventListener('click', function() {
            toggleFaq(this);
        });
    });

    // WhatsApp - Event listeners globais
    document.querySelectorAll('[data-whatsapp]').forEach(btn => {
        btn.addEventListener('click', openWhatsApp);
    });

    // Botões de planos
    document.querySelectorAll('[data-plan]').forEach(btn => {
        btn.addEventListener('click', function() {
            const planName = this.dataset.plan;
            selectPlan(planName);
        });
    });

    // Tracking de página carregada
    trackEvent('page', 'loaded', window.location.pathname);

    console.log('✅ Full Force Academia - Premium JS carregado com sucesso!');
}

// ========================================
// AUTO-INICIALIZAÇÃO
// ========================================
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}

// ========================================
// EXPORTAR FUNÇÕES GLOBAIS
// ========================================
window.ConversionForm = ConversionForm;
window.toggleFaq = toggleFaq;
window.openWhatsApp = openWhatsApp;
window.selectPlan = selectPlan;
window.scrollToForm = scrollToForm;
window.scrollToTransformacoes = scrollToTransformacoes;
window.scrollToPlanos = scrollToPlanos;
window.trackEvent = trackEvent;
