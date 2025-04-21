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
