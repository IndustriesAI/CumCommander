document.addEventListener('DOMContentLoaded', function() {
    // Load settings
    loadSettings();

    // Save settings button
    document.getElementById('save-settings-btn').addEventListener('click', saveSettings);

    /**
     * Load settings from API
     */
    function loadSettings() {
        fetch('/api/admin/settings')
            .then(response => response.json())
            .then(data => {
                populateSettingsForm(data.settings);
            })
            .catch(error => {
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        Error loading settings: ${error.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
            });
    }

    /**
     * Populate settings form with values
     */
    function populateSettingsForm(settings) {
        // General settings
        setSetting('site_name', settings.site_name?.value || 'VibeStream');
        setSetting('site_description', settings.site_description?.value || 'Video content aggregation platform');
        setSetting('videos_per_page', settings.videos_per_page?.value || '20');

        // Content settings
        setSetting('popular_categories', settings.popular_categories?.value || '[]');
        setSetting('auto_fetch_enabled', settings.auto_fetch_enabled?.value === 'true');
        setSetting('auto_process_enabled', settings.auto_process_enabled?.value === 'true');

        // Monetization settings
        setSetting('monetization_enabled', settings.monetization_enabled?.value === 'true');
        setSetting('monetization_type', settings.monetization_type?.value || 'ads');
        setSetting('ad_refresh_rate', settings.ad_refresh_rate?.value || '60');

        // API settings
        setSetting('streamtape_api_login', settings.streamtape_api_login?.value || '');
        setSetting('streamtape_api_key', settings.streamtape_api_key?.value || '');
        setSetting('max_videos_per_run', settings.max_videos_per_run?.value || '10');
        setSetting('request_delay', settings.request_delay?.value || '2');
    }

    /**
     * Set value for a setting field
     */
    function setSetting(id, value) {
        const element = document.getElementById(id);
        if (!element) return;

        if (element.type === 'checkbox') {
            element.checked = value;
        } else {
            element.value = value;
        }
    }

    /**
     * Save settings to API
     */
    function saveSettings() {
        // Disable save button and show spinner
        const saveBtn = document.getElementById('save-settings-btn');
        saveBtn.disabled = true;
        saveBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Saving...';

        // Collect all settings values
        const settings = {
            // General settings
            site_name: getValue('site_name'),
            site_description: getValue('site_description'),
            videos_per_page: getValue('videos_per_page'),

            // Content settings
            popular_categories: getValue('popular_categories'),
            auto_fetch_enabled: getCheckboxValue('auto_fetch_enabled'),
            auto_process_enabled: getCheckboxValue('auto_process_enabled'),

            // Monetization settings
            monetization_enabled: getCheckboxValue('monetization_enabled'),
            monetization_type: getValue('monetization_type'),
            ad_refresh_rate: getValue('ad_refresh_rate'),

            // API settings
            streamtape_api_login: getValue('streamtape_api_login'),
            streamtape_api_key: getValue('streamtape_api_key'),
            max_videos_per_run: getValue('max_videos_per_run'),
            request_delay: getValue('request_delay')
        };

        // Validate popular_categories field
        try {
            if (settings.popular_categories) {
                JSON.parse(settings.popular_categories);
            }
        } catch (e) {
            // Reset button
            saveBtn.disabled = false;
            saveBtn.innerHTML = '<i class="fas fa-save"></i> Save Changes';

            // Show error
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    Invalid JSON format in Popular Categories field.
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
            return;
        }

        // Save settings
        fetch('/api/admin/settings', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(settings)
        })
        .then(response => response.json())
        .then(data => {
            // Reset button
            saveBtn.disabled = false;
            saveBtn.innerHTML = '<i class="fas fa-save"></i> Save Changes';

            // Show success message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-success alert-dismissible fade show" role="alert">
                    Settings saved successfully.
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;

            // Reload settings
            loadSettings();
        })
        .catch(error => {
            // Reset button
            saveBtn.disabled = false;
            saveBtn.innerHTML = '<i class="fas fa-save"></i> Save Changes';

            // Show error message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    Error saving settings: ${error.message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
        });
    }

    /**
     * Get value from input, textarea, or select element
     */
    function getValue(id) {
        const element = document.getElementById(id);
        return element ? element.value : '';
    }

    /**
     * Get value from checkbox as string 'true' or 'false'
     */
    function getCheckboxValue(id) {
        const element = document.getElementById(id);
        return element ? (element.checked ? 'true' : 'false') : 'false';
    }
});
// Settings management
document.addEventListener('DOMContentLoaded', function() {
    loadSettings();

    // Save settings form
    const settingsForm = document.getElementById('settings-form');
    if (settingsForm) {
        settingsForm.addEventListener('submit', function(e) {
            e.preventDefault();
            saveSettings();
        });
    }
});

function loadSettings() {
    fetch('/admin/api/settings')
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('Settings loaded:', data);
            // Populate form fields
            if (data && typeof data === 'object') {
                for (const [key, value] of Object.entries(data)) {
                    const field = document.getElementById(key);
                    if (field) {
                        field.value = value || '';
                    }
                }
            }
        })
        .catch(error => {
            console.error('Error loading settings:', error);
            showMessage('Error loading settings: ' + error.message, 'error');
        });
}

function saveSettings() {
    const form = document.getElementById('settings-form');
    if (!form) {
        console.error('Settings form not found');
        return;
    }

    const formData = new FormData(form);
    const settings = {};

    for (const [key, value] of formData.entries()) {
        settings[key] = value;
    }

    fetch('/admin/api/settings', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(settings)
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        return response.json();
    })
    .then(data => {
        console.log('Settings saved:', data);
        showMessage('Settings saved successfully', 'success');
    })
    .catch(error => {
        console.error('Error saving settings:', error);
        showMessage('Error saving settings: ' + error.message, 'error');
    });
}

function showMessage(message, type) {
    // Create or update message element
    let messageEl = document.getElementById('settings-message');
    if (!messageEl) {
        messageEl = document.createElement('div');
        messageEl.id = 'settings-message';
        messageEl.style.cssText = 'margin: 10px 0; padding: 10px; border-radius: 4px;';
        const form = document.getElementById('settings-form');
        if (form) {
            form.parentNode.insertBefore(messageEl, form);
        }
    }

    messageEl.textContent = message;
    messageEl.className = type === 'success' ? 'alert alert-success' : 'alert alert-danger';

    // Auto-hide after 3 seconds
    setTimeout(() => {
        if (messageEl.parentNode) {
            messageEl.parentNode.removeChild(messageEl);
        }
    }, 3000);
}
document.addEventListener('DOMContentLoaded', function() {
    loadSettings();

    // Save settings button
    document.getElementById('save-settings-btn').addEventListener('click', saveSettings);
});

/**
 * Load current settings
 */
function loadSettings() {
    fetch('/api/admin/settings')
    .then(response => response.json())
    .then(data => {
        // Populate form fields
        for (const [key, setting] of Object.entries(data)) {
            const input = document.getElementById(key);
            if (input) {
                if (input.type === 'checkbox') {
                    input.checked = setting.value === 'true' || setting.value === true;
                } else {
                    input.value = setting.value || '';
                }
            }
        }
    })
    .catch(error => {
        console.error('Error loading settings:', error);
        showAlert('Error loading settings', 'danger');
    });
}

/**
 * Save settings
 */
function saveSettings() {
    const settings = {};

    // Collect all form inputs
    const forms = ['general-settings-form', 'content-settings-form', 'api-settings-form', 'analytics-settings-form'];

    forms.forEach(formId => {
        const form = document.getElementById(formId);
        if (form) {
            const formData = new FormData(form);
            for (const [key, value] of formData.entries()) {
                const input = form.querySelector(`[name="${key}"]`);
                if (input && input.type === 'checkbox') {
                    settings[key] = input.checked;
                } else {
                    settings[key] = value;
                }
            }
        }
    });

    // Save settings
    fetch('/api/admin/settings', {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(settings)
    })
    .then(response => response.json())
    .then(data => {
        if (data.message) {
            showAlert('Settings saved successfully', 'success');
        } else {
            showAlert('Error saving settings', 'danger');
        }
    })
    .catch(error => {
        console.error('Error saving settings:', error);
        showAlert('Error saving settings', 'danger');
    });
}

/**
 * Show alert message
 */
function showAlert(message, type) {
    // Create alert element
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    // Insert at top of container
    const container = document.querySelector('.container-fluid');
    container.insertBefore(alert, container.firstChild);

    // Auto-dismiss after 3 seconds
    setTimeout(() => {
        if (alert.parentNode) {
            alert.remove();
        }
    }, 3000);
}