// Utility functions
class TrendPulseUtils {
    static formatNumber(num) {
        if (num >= 1000000) {
            return (num / 1000000).toFixed(1) + 'M';
        } else if (num >= 1000) {
            return (num / 1000).toFixed(1) + 'K';
        }
        return num.toString();
    }

    static getPlatformColor(platform) {
        const colors = {
            'youtube': '#FF0000',
            'instagram': '#E1306C',
            'twitter': '#1DA1F2',
            'linkedin': '#0A66C2',
            'tiktok': '#000000',
            'whatsapp': '#25D366',
            'facebook': '#1877F2'
        };
        return colors[platform.toLowerCase()] || '#6c757d';
    }

    static getPlatformIcon(platform) {
        const icons = {
            'youtube': 'fab fa-youtube',
            'instagram': 'fab fa-instagram',
            'twitter': 'fab fa-twitter',
            'linkedin': 'fab fa-linkedin',
            'tiktok': 'fab fa-tiktok',
            'whatsapp': 'fab fa-whatsapp',
            'facebook': 'fab fa-facebook'
        };
        return icons[platform.toLowerCase()] || 'fas fa-globe';
    }

    static debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    static generateRandomData(min, max, decimals = 0) {
        const value = Math.random() * (max - min) + min;
        return decimals === 0 ? Math.round(value) : parseFloat(value.toFixed(decimals));
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = TrendPulseUtils;
}