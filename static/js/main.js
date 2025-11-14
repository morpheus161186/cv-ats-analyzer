/**
 * CV ATS Analyzer - Main JavaScript
 * Handles client-side form validation and user interactions
 */

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    // File upload validation
    initializeFileUpload();

    // Job ad input page
    initializeJobAdInput();

    // Flash message auto-dismiss
    initializeFlashMessages();

    // Results page functionality
    initializeResultsPage();

    // Keyboard shortcuts
    initializeKeyboardShortcuts();

    // Smooth scrolling
    initializeSmoothScrolling();
});

/**
 * Initialize file upload functionality with validation
 */
function initializeFileUpload() {
    const fileInput = document.getElementById('cv_file');
    const submitBtn = document.getElementById('submitBtn');
    const filenameDisplay = document.getElementById('filename-display');
    const filenameText = document.getElementById('filename-text');
    const errorMessage = document.getElementById('error-message');

    // Only proceed if elements exist on the page
    if (!fileInput || !submitBtn) {
        return;
    }

    // Maximum file size: 15MB in bytes
    const MAX_FILE_SIZE = 15 * 1024 * 1024;

    // Allowed file extensions
    const ALLOWED_EXTENSIONS = ['pdf', 'doc', 'docx'];

    /**
     * Handle file input change event
     */
    fileInput.addEventListener('change', function(event) {
        const file = event.target.files[0];

        // Reset displays
        hideError();
        hideFilename();
        disableSubmit();

        // Check if file is selected
        if (!file) {
            return;
        }

        // Validate file extension
        const fileExtension = getFileExtension(file.name);
        if (!isValidExtension(fileExtension)) {
            showError('Invalid file type. Please upload a PDF or Word document (.pdf, .doc, .docx).');
            return;
        }

        // Validate file size
        if (!isValidSize(file.size)) {
            const fileSizeMB = (file.size / (1024 * 1024)).toFixed(2);
            showError(`File too large (${fileSizeMB} MB). Maximum size is 15MB.`);
            return;
        }

        // File is valid - show filename and enable submit
        showFilename(file.name, file.size);
        enableSubmit();
    });

    /**
     * Get file extension from filename
     */
    function getFileExtension(filename) {
        return filename.split('.').pop().toLowerCase();
    }

    /**
     * Check if file extension is valid
     */
    function isValidExtension(extension) {
        return ALLOWED_EXTENSIONS.includes(extension);
    }

    /**
     * Check if file size is within limit
     */
    function isValidSize(size) {
        return size <= MAX_FILE_SIZE;
    }

    /**
     * Show selected filename
     */
    function showFilename(filename, size) {
        const sizeKB = (size / 1024).toFixed(2);
        const sizeMB = (size / (1024 * 1024)).toFixed(2);
        const displaySize = size > 1024 * 1024 ? `${sizeMB} MB` : `${sizeKB} KB`;

        filenameText.textContent = `Selected: ${filename} (${displaySize})`;
        filenameDisplay.style.display = 'block';
    }

    /**
     * Hide filename display
     */
    function hideFilename() {
        filenameDisplay.style.display = 'none';
    }

    /**
     * Show error message
     */
    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.style.display = 'block';
    }

    /**
     * Hide error message
     */
    function hideError() {
        errorMessage.style.display = 'none';
    }

    /**
     * Enable submit button
     */
    function enableSubmit() {
        submitBtn.disabled = false;
    }

    /**
     * Disable submit button
     */
    function disableSubmit() {
        submitBtn.disabled = true;
    }
}

/**
 * Initialize job ad input functionality
 */
function initializeJobAdInput() {
    const jobAdTextarea = document.getElementById('job_ad');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const charCount = document.getElementById('charCount');
    const uploadDifferentBtn = document.getElementById('uploadDifferentBtn');
    const jobAdForm = document.getElementById('jobAdForm');

    // Only proceed if elements exist on the page
    if (!jobAdTextarea || !analyzeBtn) {
        return;
    }

    /**
     * Update character counter with validation feedback
     */
    function updateCharCounter() {
        const text = jobAdTextarea.value;
        const charLength = text.length;
        const minLength = 50;

        if (charLength === 0) {
            charCount.textContent = `${charLength} characters`;
            charCount.className = 'char-count';
        } else if (charLength < minLength) {
            charCount.textContent = `${charLength} characters (minimum ${minLength} required)`;
            charCount.className = 'char-count warning';
        } else {
            charCount.textContent = `${charLength} characters`;
            charCount.className = 'char-count success';
        }
    }

    /**
     * Check if textarea has valid content
     */
    function hasValidContent() {
        const text = jobAdTextarea.value.trim();
        const minLength = 50;
        return text.length >= minLength;
    }

    /**
     * Update submit button state with visual feedback
     */
    function updateSubmitButton() {
        if (hasValidContent()) {
            analyzeBtn.disabled = false;
            analyzeBtn.classList.remove('btn-disabled');
        } else {
            analyzeBtn.disabled = true;
            analyzeBtn.classList.add('btn-disabled');
        }
    }

    // Listen for textarea input
    jobAdTextarea.addEventListener('input', function() {
        updateCharCounter();
        updateSubmitButton();
    });

    // Listen for paste events (some browsers don't trigger 'input' immediately on paste)
    jobAdTextarea.addEventListener('paste', function() {
        // Use setTimeout to allow paste to complete before checking
        setTimeout(function() {
            updateCharCounter();
            updateSubmitButton();
        }, 10);
    });

    // Listen for change events (backup for paste)
    jobAdTextarea.addEventListener('change', function() {
        updateCharCounter();
        updateSubmitButton();
    });

    // Listen for keyup events (additional backup)
    jobAdTextarea.addEventListener('keyup', function() {
        updateCharCounter();
        updateSubmitButton();
    });

    // Initial state
    updateCharCounter();
    updateSubmitButton();

    // Handle form submission - show loading state
    if (jobAdForm) {
        jobAdForm.addEventListener('submit', function(event) {
            // Debug: Log the textarea value
            console.log('Form submitting. Textarea length:', jobAdTextarea.value.length);
            console.log('Textarea value:', jobAdTextarea.value.substring(0, 100));

            // Validate one more time before submission
            if (jobAdTextarea.value.trim().length < 50) {
                event.preventDefault();
                alert('Please paste a job advertisement with at least 50 characters.');
                return false;
            }

            // Show loading state
            analyzeBtn.disabled = true;
            analyzeBtn.innerHTML = '<span class="spinner"></span> Analyzing...';
            analyzeBtn.classList.add('loading');

            // Disable the upload different button too
            if (uploadDifferentBtn) {
                uploadDifferentBtn.disabled = true;
            }

            // Make textarea readonly instead of disabled (so it still submits)
            jobAdTextarea.readOnly = true;
        });
    }

    // Handle "Upload Different CV" button click
    if (uploadDifferentBtn) {
        uploadDifferentBtn.addEventListener('click', function(event) {
            const confirmed = confirm('This will clear your uploaded CV. Continue?');
            if (!confirmed) {
                event.preventDefault();
            }
        });
    }
}

/**
 * Initialize flash message auto-dismiss functionality
 */
function initializeFlashMessages() {
    const flashMessages = document.querySelectorAll('.flash-message');

    if (!flashMessages || flashMessages.length === 0) {
        return;
    }

    flashMessages.forEach(function(message) {
        // Add close button if not already present
        if (!message.querySelector('.flash-close')) {
            const closeButton = document.createElement('button');
            closeButton.className = 'flash-close';
            closeButton.innerHTML = '&times;';
            closeButton.setAttribute('aria-label', 'Close message');
            closeButton.addEventListener('click', function() {
                dismissFlashMessage(message);
            });
            message.appendChild(closeButton);
        }

        // Auto-dismiss after 5 seconds
        setTimeout(function() {
            dismissFlashMessage(message);
        }, 5000);
    });
}

/**
 * Dismiss a flash message with fade-out animation
 */
function dismissFlashMessage(messageElement) {
    // Add fade-out class
    messageElement.style.opacity = '0';
    messageElement.style.transform = 'translateY(-10px)';
    messageElement.style.transition = 'opacity 0.3s ease, transform 0.3s ease';

    // Remove from DOM after animation
    setTimeout(function() {
        if (messageElement.parentNode) {
            messageElement.parentNode.removeChild(messageElement);
        }
    }, 300);
}

/**
 * Initialize results page functionality
 */
function initializeResultsPage() {
    // Only proceed if we're on the results page
    const categoryCards = document.querySelectorAll('.category-card');
    if (!categoryCards || categoryCards.length === 0) {
        return;
    }

    // Initialize progress bar animations
    initializeProgressBars();

    // Initialize accordion toggles
    initializeAccordions();

    // Initialize tooltips
    initializeTooltips();
}

/**
 * Animate progress bars on page load
 */
function initializeProgressBars() {
    const progressFills = document.querySelectorAll('.progress-fill');

    progressFills.forEach(function(fill, index) {
        const targetScore = parseInt(fill.getAttribute('data-score'));

        // Stagger animation based on index
        setTimeout(function() {
            fill.style.width = targetScore + '%';
        }, index * 150); // 150ms delay between each bar
    });
}

/**
 * Initialize accordion functionality for category details
 */
function initializeAccordions() {
    const expandToggles = document.querySelectorAll('.expand-toggle');

    expandToggles.forEach(function(toggle) {
        toggle.addEventListener('click', function() {
            const category = this.getAttribute('data-category');
            const details = document.getElementById('details-' + category);

            // Toggle expanded class
            this.classList.toggle('expanded');
            details.classList.toggle('expanded');

            // Update button text
            const expandText = this.querySelector('.expand-text');
            if (this.classList.contains('expanded')) {
                expandText.textContent = 'Hide Details';
            } else {
                expandText.textContent = 'View Details';
            }
        });
    });
}

/**
 * Initialize tooltip functionality
 */
function initializeTooltips() {
    const tooltipTriggers = document.querySelectorAll('.tooltip-trigger');
    let activeTooltip = null;

    tooltipTriggers.forEach(function(trigger) {
        trigger.addEventListener('click', function(event) {
            event.stopPropagation();

            const tooltipId = 'tooltip-' + this.getAttribute('data-tooltip');
            const tooltip = document.getElementById(tooltipId);

            // Hide active tooltip if different
            if (activeTooltip && activeTooltip !== tooltip) {
                activeTooltip.classList.remove('show');
            }

            // Toggle current tooltip
            if (tooltip.classList.contains('show')) {
                tooltip.classList.remove('show');
                activeTooltip = null;
            } else {
                // Position tooltip near the trigger
                const rect = this.getBoundingClientRect();
                tooltip.style.top = (rect.top + window.scrollY - tooltip.offsetHeight - 10) + 'px';
                tooltip.style.left = (rect.left + window.scrollX - (tooltip.offsetWidth / 2) + (rect.width / 2)) + 'px';

                tooltip.classList.add('show');
                activeTooltip = tooltip;
            }
        });
    });

    // Click outside to close tooltips
    document.addEventListener('click', function() {
        if (activeTooltip) {
            activeTooltip.classList.remove('show');
            activeTooltip = null;
        }
    });

    // Store reference for keyboard shortcuts
    window._activeTooltip = activeTooltip;
    window._hideActiveTooltip = function() {
        if (window._activeTooltip) {
            window._activeTooltip.classList.remove('show');
            window._activeTooltip = null;
        }
    };
}

/**
 * Initialize keyboard shortcuts
 */
function initializeKeyboardShortcuts() {
    document.addEventListener('keydown', function(event) {
        // Ctrl/Cmd + Enter to submit forms
        if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
            // Find the active form and submit it
            const activeElement = document.activeElement;

            // Check if we're in the job ad textarea
            if (activeElement && activeElement.id === 'job_ad') {
                const form = activeElement.closest('form');
                const submitBtn = document.getElementById('analyzeBtn');

                if (form && submitBtn && !submitBtn.disabled) {
                    event.preventDefault();
                    form.submit();
                }
            }

            // Check if we're on the upload page
            const uploadForm = document.getElementById('uploadForm');
            const submitBtn = document.getElementById('submitBtn');

            if (uploadForm && submitBtn && !submitBtn.disabled) {
                event.preventDefault();
                uploadForm.submit();
            }
        }

        // Escape to close tooltips and modals
        if (event.key === 'Escape') {
            // Close tooltips
            const tooltips = document.querySelectorAll('.tooltip.show');
            tooltips.forEach(function(tooltip) {
                tooltip.classList.remove('show');
            });

            // Reset active tooltip reference
            if (window._hideActiveTooltip) {
                window._hideActiveTooltip();
            }
        }
    });
}

/**
 * Initialize smooth scrolling for anchor links
 */
function initializeSmoothScrolling() {
    const anchorLinks = document.querySelectorAll('a[href^="#"]');

    anchorLinks.forEach(function(link) {
        link.addEventListener('click', function(event) {
            const targetId = this.getAttribute('href');

            // Skip if it's just "#"
            if (targetId === '#') {
                return;
            }

            const targetElement = document.querySelector(targetId);

            if (targetElement) {
                event.preventDefault();
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });

                // Update focus for accessibility
                targetElement.setAttribute('tabindex', '-1');
                targetElement.focus();
            }
        });
    });
}
