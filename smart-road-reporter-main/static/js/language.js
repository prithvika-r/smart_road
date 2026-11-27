// Language Management for Smart Road Reporter
class LanguageManager {
    constructor() {
        this.currentLanguage = localStorage.getItem('language') || 'en';
        this.translations = {};
        this.loadLanguage(this.currentLanguage);
    }

    async loadLanguage(lang) {
        try {
            const response = await fetch(`/static/languages/${lang}.json`);
            this.translations = await response.json();
            this.currentLanguage = lang;
            localStorage.setItem('language', lang);
            this.updatePageLanguage();
            this.updateLanguageSelector();
        } catch (error) {
            console.error('Failed to load language:', error);
            // Fallback to English if language fails to load
            if (lang !== 'en') {
                this.loadLanguage('en');
            }
        }
    }

    translate(key, fallback = key) {
        const keys = key.split('.');
        let translation = this.translations;
        
        for (const k of keys) {
            translation = translation[k];
            if (!translation) return fallback;
        }
        
        return translation;
    }

    updatePageLanguage() {
        // Update all elements with data-translate attribute
        document.querySelectorAll('[data-translate]').forEach(element => {
            const key = element.getAttribute('data-translate');
            const translation = this.translate(key);
            
            if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
                element.placeholder = translation;
            } else {
                element.textContent = translation;
            }
        });

        // Update page title
        const titleKey = document.querySelector('meta[name="title-key"]')?.getAttribute('content');
        if (titleKey) {
            document.title = this.translate(titleKey, 'Smart Road Reporter');
        }

        // Update language direction for Kannada (RTL support if needed in future)
        document.documentElement.lang = this.currentLanguage;
        if (this.currentLanguage === 'kn') {
            document.documentElement.dir = 'ltr'; // Kannada is LTR, but keeping for future flexibility
        } else {
            document.documentElement.dir = 'ltr';
        }

        // Trigger custom event for other components
        window.dispatchEvent(new CustomEvent('languageChanged', { 
            detail: { language: this.currentLanguage } 
        }));
    }

    updateLanguageSelector() {
        const selector = document.getElementById('language-selector');
        if (selector) {
            selector.value = this.currentLanguage;
        }
    }

    switchLanguage(lang) {
        if (lang !== this.currentLanguage) {
            this.loadLanguage(lang);
        }
    }

    // Helper function to format translated strings with variables
    t(key, variables = {}) {
        let translation = this.translate(key);
        
        // Replace variables in the translation string
        Object.keys(variables).forEach(varKey => {
            const regex = new RegExp(`{${varKey}}`, 'g');
            translation = translation.replace(regex, variables[varKey]);
        });
        
        return translation;
    }
}

// Initialize language manager
const languageManager = new LanguageManager();

// Language switcher event handler
document.addEventListener('DOMContentLoaded', function() {
    const languageSelector = document.getElementById('language-selector');
    if (languageSelector) {
        languageSelector.addEventListener('change', function() {
            languageManager.switchLanguage(this.value);
        });
    }
});

// Make language manager globally available
window.languageManager = languageManager;
window.t = function(key, variables) {
    return languageManager.t(key, variables);
};
