/**
 * Main JavaScript file for UPI Fraud Detection App
 * Handles common functionality across all pages
 */

// Global app configuration
const UPIFraudApp = {
    version: '1.0.0',
    debug: true,
    
    // API endpoints
    api: {
        fraudStats: '/api/fraud_stats',
        exportHistory: '/api/export-history'
    },
    
    // Common utilities
    utils: {
        // Format currency
        formatCurrency: (amount) => {
            return new Intl.NumberFormat('en-IN', {
                style: 'currency',
                currency: 'INR',
                minimumFractionDigits: 2
            }).format(amount);
        },
        
        // Format date
        formatDate: (date, format = 'short') => {
            const options = format === 'long' 
                ? { year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' }
                : { year: 'numeric', month: 'short', day: 'numeric' };
            
            return new Intl.DateTimeFormat('en-IN', options).format(new Date(date));
        },
        
        // Copy to clipboard
        copyToClipboard: async (text) => {
            try {
                await navigator.clipboard.writeText(text);
                UPIFraudApp.utils.showToast('Copied to clipboard!', 'success');
                return true;
            } catch (err) {
                console.error('Failed to copy:', err);
                UPIFraudApp.utils.showToast('Failed to copy to clipboard', 'error');
                return false;
            }
        },
        
        // Show toast notification
        showToast: (message, type = 'info', duration = 3000) => {
            const toastContainer = document.getElementById('toast-container') || UPIFraudApp.utils.createToastContainer();
            
            const toast = document.createElement('div');
            toast.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show toast-notification`;
            toast.style.cssText = 'margin-bottom: 0.5rem; animation: slideInRight 0.3s ease;';
            
            const iconMap = {
                success: 'fas fa-check-circle',
                error: 'fas fa-exclamation-circle',
                warning: 'fas fa-exclamation-triangle',
                info: 'fas fa-info-circle'
            };
            
            toast.innerHTML = `
                <i class="${iconMap[type] || iconMap.info} me-2"></i>
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            `;
            
            toastContainer.appendChild(toast);
            
            // Auto-remove after duration
            setTimeout(() => {
                if (toast.parentNode) {
                    toast.classList.remove('show');
                    setTimeout(() => toast.remove(), 150);
                }
            }, duration);
        },
        
        // Create toast container
        createToastContainer: () => {
            const container = document.createElement('div');
            container.id = 'toast-container';
            container.style.cssText = 'position: fixed; top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
            document.body.appendChild(container);
            return container;
        },
        
        // Debounce function
        debounce: (func, wait) => {
            let timeout;
            return function executedFunction(...args) {
                const later = () => {
                    clearTimeout(timeout);
                    func(...args);
                };
                clearTimeout(timeout);
                timeout = setTimeout(later, wait);
            };
        },
        
        // Throttle function
        throttle: (func, limit) => {
            let inThrottle;
            return function() {
                const args = arguments;
                const context = this;
                if (!inThrottle) {
                    func.apply(context, args);
                    inThrottle = true;
                    setTimeout(() => inThrottle = false, limit);
                }
            };
        },
        
        // Validate UPI ID format
        validateUPIFormat: (upiId) => {
            const regex = /^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+$/;
            return regex.test(upiId);
        },
        
        // Validate email format
        validateEmail: (email) => {
            const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            return regex.test(email);
        },
        
        // Generate random ID
        generateId: () => {
            return Math.random().toString(36).substr(2, 9);
        },
        
        // Format bytes
        formatBytes: (bytes, decimals = 2) => {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const dm = decimals < 0 ? 0 : decimals;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
        }
    },
    
    // Initialize app
    init: () => {
        UPIFraudApp.initializeCommonFeatures();
        UPIFraudApp.initializeFormValidation();
        UPIFraudApp.initializeTooltips();
        UPIFraudApp.initializeKeyboardShortcuts();
        
        if (UPIFraudApp.debug) {
            console.log('UPI Fraud Detection App initialized');
        }
    },
    
    // Initialize common features
    initializeCommonFeatures: () => {
        // Auto-hide alerts after 5 seconds
        document.querySelectorAll('.alert:not(.alert-permanent)').forEach(alert => {
            setTimeout(() => {
                if (alert.classList.contains('show')) {
                    const bsAlert = new bootstrap.Alert(alert);
                    bsAlert.close();
                }
            }, 5000);
        });
        
        // Enhance all copy buttons
        document.querySelectorAll('[data-copy]').forEach(button => {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                const text = button.getAttribute('data-copy');
                UPIFraudApp.utils.copyToClipboard(text);
            });
        });
        
        // Enhance external links
        document.querySelectorAll('a[href^="http"]').forEach(link => {
            if (!link.hostname === window.location.hostname) {
                link.setAttribute('target', '_blank');
                link.setAttribute('rel', 'noopener noreferrer');
            }
        });
        
        // Add loading states to forms
        document.querySelectorAll('form').forEach(form => {
            form.addEventListener('submit', (e) => {
                const submitBtn = form.querySelector('button[type="submit"]');
                if (submitBtn && !submitBtn.disabled) {
                    const originalText = submitBtn.innerHTML;
                    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
                    submitBtn.disabled = true;
                    
                    // Re-enable if form submission fails
                    setTimeout(() => {
                        if (submitBtn.disabled) {
                            submitBtn.innerHTML = originalText;
                            submitBtn.disabled = false;
                        }
                    }, 10000);
                }
            });
        });
    },
    
    // Initialize form validation
    initializeFormValidation: () => {
        // Real-time validation for UPI inputs
        document.querySelectorAll('input[type="text"][name*="upi"]').forEach(input => {
            input.addEventListener('input', UPIFraudApp.utils.debounce((e) => {
                const value = e.target.value.trim();
                if (value.length > 0) {
                    if (UPIFraudApp.utils.validateUPIFormat(value)) {
                        e.target.classList.remove('is-invalid');
                        e.target.classList.add('is-valid');
                    } else {
                        e.target.classList.remove('is-valid');
                        e.target.classList.add('is-invalid');
                    }
                } else {
                    e.target.classList.remove('is-valid', 'is-invalid');
                }
            }, 300));
        });
        
        // Real-time validation for email inputs
        document.querySelectorAll('input[type="email"]').forEach(input => {
            input.addEventListener('input', UPIFraudApp.utils.debounce((e) => {
                const value = e.target.value.trim();
                if (value.length > 0) {
                    if (UPIFraudApp.utils.validateEmail(value)) {
                        e.target.classList.remove('is-invalid');
                        e.target.classList.add('is-valid');
                    } else {
                        e.target.classList.remove('is-valid');
                        e.target.classList.add('is-invalid');
                    }
                } else {
                    e.target.classList.remove('is-valid', 'is-invalid');
                }
            }, 300));
        });
        
        // File size validation
        document.querySelectorAll('input[type="file"]').forEach(input => {
            input.addEventListener('change', (e) => {
                const file = e.target.files[0];
                if (file) {
                    const maxSize = 16 * 1024 * 1024; // 16MB
                    if (file.size > maxSize) {
                        UPIFraudApp.utils.showToast(`File size (${UPIFraudApp.utils.formatBytes(file.size)}) exceeds 16MB limit`, 'error');
                        e.target.value = '';
                        return;
                    }
                    
                    // Validate file type
                    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/bmp', 'image/webp'];
                    if (!allowedTypes.includes(file.type)) {
                        UPIFraudApp.utils.showToast('Invalid file type. Please upload an image file.', 'error');
                        e.target.value = '';
                        return;
                    }
                    
                    UPIFraudApp.utils.showToast(`File "${file.name}" selected (${UPIFraudApp.utils.formatBytes(file.size)})`, 'success');
                }
            });
        });
    },
    
    // Initialize tooltips
    initializeTooltips: () => {
        // Initialize Bootstrap tooltips
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));
        
        // Initialize popovers
        const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
        popoverTriggerList.map(popoverTriggerEl => new bootstrap.Popover(popoverTriggerEl));
    },
    
    // Initialize keyboard shortcuts
    initializeKeyboardShortcuts: () => {
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + K for global search (if implemented)
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                const searchInput = document.querySelector('input[name="search"]');
                if (searchInput) {
                    searchInput.focus();
                }
            }
            
            // Escape to close modals
            if (e.key === 'Escape') {
                const openModal = document.querySelector('.modal.show');
                if (openModal) {
                    const modal = bootstrap.Modal.getInstance(openModal);
                    if (modal) modal.hide();
                }
            }
        });
    }
};

// Progress bar animation utility
const animateProgressBar = (element, targetWidth, duration = 1000) => {
    let startWidth = 0;
    const startTime = performance.now();
    
    const animate = (currentTime) => {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        const currentWidth = startWidth + (targetWidth - startWidth) * progress;
        element.style.width = currentWidth + '%';
        element.setAttribute('aria-valuenow', currentWidth);
        
        if (progress < 1) {
            requestAnimationFrame(animate);
        }
    };
    
    requestAnimationFrame(animate);
};

// Confidence score display utility
const displayConfidenceScore = (containerId, score, label = 'Confidence') => {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    const percentage = Math.round(score * 100);
    const colorClass = score < 0.3 ? 'danger' : score < 0.7 ? 'warning' : 'success';
    
    container.innerHTML = `
        <div class="mb-2">
            <strong>${label}:</strong>
            <span class="float-end">${percentage}%</span>
        </div>
        <div class="progress" style="height: 10px;">
            <div class="progress-bar bg-${colorClass}" role="progressbar" 
                 style="width: 0%" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">
            </div>
        </div>
    `;
    
    // Animate the progress bar
    const progressBar = container.querySelector('.progress-bar');
    setTimeout(() => animateProgressBar(progressBar, percentage), 100);
};

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', UPIFraudApp.init);

// Add global error handler
window.addEventListener('error', (e) => {
    if (UPIFraudApp.debug) {
        console.error('Global error:', e.error);
        UPIFraudApp.utils.showToast('An unexpected error occurred. Please try again.', 'error');
    }
});

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    .toast-notification {
        animation: slideInRight 0.3s ease;
    }
    
    .fade-in-up {
        animation: fadeInUp 0.6s ease forwards;
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
`;
document.head.appendChild(style);

// Export for global use
window.UPIFraudApp = UPIFraudApp;
