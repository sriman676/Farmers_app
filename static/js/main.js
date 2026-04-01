document.addEventListener('DOMContentLoaded', () => {
    // Mobile Nav Toggle
    const navToggle = document.getElementById('navToggle');
    const navLinks = document.querySelector('.nav-links');
    
    if (navToggle) {
        navToggle.addEventListener('click', () => {
            navLinks.style.display = navLinks.style.display === 'flex' ? 'none' : 'flex';
            navLinks.style.flexDirection = 'column';
            navLinks.style.position = 'absolute';
            navLinks.style.top = '70px';
            navLinks.style.left = '0';
            navLinks.style.width = '100%';
            navLinks.style.backgroundColor = 'white';
            navLinks.style.padding = '20px';
            navLinks.style.boxShadow = '0 10px 10px rgba(0,0,0,0.1)';
        });
    }

    // Role Selection in Registration
    const roleSelect = document.getElementById('roleSelect');
    const farmerFields = document.getElementById('farmerFields');
    
    if (roleSelect && farmerFields) {
        roleSelect.addEventListener('change', (e) => {
            if (e.target.value === 'farmer') {
                farmerFields.style.display = 'block';
                farmerFields.querySelectorAll('input').forEach(input => input.required = true);
            } else {
                farmerFields.style.display = 'none';
                farmerFields.querySelectorAll('input').forEach(input => input.required = false);
            }
        });
    }

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            document.querySelector(this.getAttribute('href')).scrollIntoView({
                behavior: 'smooth'
            });
        });
    });
});
