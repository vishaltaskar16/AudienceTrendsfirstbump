// Main JavaScript functionality
document.addEventListener('DOMContentLoaded', function() {
    console.log('TrendPulse Pro Dashboard initialized');
    
    // Initialize components
    setupRefreshButtons();
    setupNavigation();
});

function setupRefreshButtons() {
    // Data refresh
    const refreshAllData = document.getElementById('refresh-all-data');
    if (refreshAllData) {
        refreshAllData.addEventListener('click', refreshAllDataHandler);
    }
    
    // General refresh button
    const refreshData = document.getElementById('refresh-data');
    if (refreshData) {
        refreshData.addEventListener('click', refreshAllDataHandler);
    }
}

async function refreshAllDataHandler() {
    const btn = this;
    const originalText = btn.innerHTML;
    
    try {
        btn.innerHTML = '<span class="loading-spinner"></span> Refreshing...';
        btn.disabled = true;
        
        // Simulate API call
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        const now = new Date();
        const timeString = now.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        const lastUpdated = document.getElementById('last-updated');
        if (lastUpdated) {
            lastUpdated.textContent = `Today at ${timeString}`;
        }
        
        // Show success message
        showNotification('Data refreshed successfully!', 'success');
        
    } catch (error) {
        console.error('Refresh error:', error);
        showNotification('Error refreshing data', 'error');
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

function setupNavigation() {
    // Handle navigation links
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            navLinks.forEach(l => l.classList.remove('active'));
            this.classList.add('active');
        });
    });
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = `
        top: 20px;
        right: 20px;
        z-index: 9999;
        min-width: 300px;
    `;
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Utility function for API calls
async function apiCall(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        throw error;
    }
}