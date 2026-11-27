// Initialize map for dashboard
function initMap(reports) {
    // Default coordinates (can be set to user's location)
    const defaultLat = 12.9716;  // Default to Bangalore
    const defaultLng = 77.5946;
    
    const map = L.map('map').setView([defaultLat, defaultLng], 12);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    
    // Add markers for each report
    reports.forEach(function(report) {
        if (report.latitude && report.longitude) {
            const marker = L.marker([report.latitude, report.longitude])
                .addTo(map)
                .bindPopup(`
                    <div class="report-popup">
                        <h6>${report.title}</h6>
                        <p class="mb-1"><strong>Status:</strong> ${report.status.replace('_', ' ')}</p>
                        <p class="mb-1"><strong>Severity:</strong> ${report.severity}</p>
                        <a href="/report/${report.id}" class="btn btn-sm btn-primary mt-1">
                            View Details
                        </a>
                    </div>
                `);
        }
    });
}

// Animate progress bars
function animateProgressBars() {
    const progressBars = document.querySelectorAll('.progress-bar[data-percentage]');
    progressBars.forEach(function(bar) {
        const percentage = bar.getAttribute('data-percentage');
        setTimeout(function() {
            bar.style.width = percentage + '%';
            bar.style.transition = 'width 1s ease-in-out';
        }, 100);
    });
}

// Initialize the map when the page loads
document.addEventListener('DOMContentLoaded', function() {
    // Get reports data from global variable set by template
    if (typeof window.reportsData !== 'undefined') {
        initMap(window.reportsData);
    }
    
    // Animate progress bars
    animateProgressBars();
    
    // Enable tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});
