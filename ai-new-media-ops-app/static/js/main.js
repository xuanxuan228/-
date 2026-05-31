/**
 * MediaOps — 索尼极简风格
 */

(function() {
    'use strict';

    document.addEventListener('DOMContentLoaded', function() {
        // Bootstrap tooltips
        var tooltips = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltips.forEach(function(el) {
            new bootstrap.Tooltip(el);
        });

        // 淡入动画
        var fadeElements = document.querySelectorAll('.fade-in-up');
        var observer = new IntersectionObserver(function(entries) {
            entries.forEach(function(entry) {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });

        fadeElements.forEach(function(el) {
            observer.observe(el);
        });
    });
})();
