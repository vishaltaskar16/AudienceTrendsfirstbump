// Navigation and routing functionality
document.addEventListener('DOMContentLoaded', function() {
    initializeNavigation();
    setupMobileMenu();
});

function initializeNavigation() {
    // Update active navigation state based on current page
    updateActiveNav();
    
    // Handle navigation clicks
    const navLinks = document.querySelectorAll('.nav-link[href]');
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            if (this.getAttribute('href').startsWith('/')) {
                // Allow default navigation for actual routes
                return true;
            }
            
            // Handle in-page navigation if needed
            e.preventDefault();
            const targetPage = this.getAttribute('href').substring(1);
            navigateToPage(targetPage);
        });
    });
}

function updateActiveNav() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        const linkPath = link.getAttribute('href');
        if (linkPath === currentPath || (currentPath === '/' && linkPath === '/')) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

function navigateToPage(page) {
    // For single-page application behavior
    console.log('Navigating to:', page);
    // This would be used if implementing SPA functionality
}

function setupMobileMenu() {
    const navbarToggler = document.querySelector('.navbar-toggler');
    const navbarNav = document.querySelector('#navbarNav');
    
    if (navbarToggler && navbarNav) {
        navbarToggler.addEventListener('click', function() {
            navbarNav.classList.toggle('show');
        });
        
        // Close mobile menu when clicking on a link
        const navLinks = navbarNav.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', function() {
                if (window.innerWidth < 992) {
                    navbarNav.classList.remove('show');
                }
            });
        });
    }
}

// Handle browser navigation (back/forward buttons)
window.addEventListener('popstate', function() {
    updateActiveNav();
});