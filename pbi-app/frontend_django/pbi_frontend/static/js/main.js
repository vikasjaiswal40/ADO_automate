/**
 * Enterprise PBI Tool - Main JavaScript
 */

document.addEventListener('DOMContentLoaded', function () {
    // Initialize debug panels - expand by default
    const debugPanels = document.querySelectorAll('.debug-content');
    debugPanels.forEach(panel => {
        panel.classList.add('expanded');
    });

    const toggleIcons = document.querySelectorAll('.toggle-icon');
    toggleIcons.forEach(icon => {
        icon.classList.add('rotated');
    });
});

// Toggle debug panel visibility
function togglePanel(panelId) {
    const panel = document.getElementById(panelId);
    const icon = document.getElementById(panelId + '-icon');

    if (panel) {
        panel.classList.toggle('expanded');
    }
    if (icon) {
        icon.classList.toggle('rotated');
    }
}

// Show loading state on form submit
document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', function () {
        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn) {
            const originalContent = submitBtn.innerHTML;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
            submitBtn.disabled = true;

            // Re-enable after 60 seconds (timeout fallback)
            setTimeout(() => {
                submitBtn.innerHTML = originalContent;
                submitBtn.disabled = false;
            }, 60000);
        }
    });
});
