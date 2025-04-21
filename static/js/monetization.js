/**
 * VibeStream Monetization Management JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize charts
    initializeCharts();
    
    // Load link statistics
    loadLinkStatistics();
    
    // Setup form submit handlers
    setupFormHandlers();
    
    // Setup button click handlers
    setupButtonHandlers();
});

/**
 * Initialize charts with placeholder data
 */
function initializeCharts() {
    // Monetization performance chart - last 7 days
    const labels = getLastNDays(7);
    const monetizationCtx = document.getElementById('monetizationChart');
    
    if (monetizationCtx) {
        const monetizationChart = new Chart(monetizationCtx.getContext('2d'), {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Clicks',
                    data: generateRandomData(7, 50, 200),
                    backgroundColor: 'rgba(54, 162, 235, 0.2)',
                    borderColor: 'rgba(54, 162, 235, 1)',
                    borderWidth: 1,
                    tension: 0.4
                }, {
                    label: 'Conversions',
                    data: generateRandomData(7, 5, 50),
                    backgroundColor: 'rgba(75, 192, 192, 0.2)',
                    borderColor: 'rgba(75, 192, 192, 1)',
                    borderWidth: 1,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }
    
    // Geo conversions chart
    const geoCtx = document.getElementById('geoConversionsChart');
    
    if (geoCtx) {
        const countries = ['US', 'GB', 'CA', 'AU', 'DE', 'FR', 'IT', 'ES'];
        const geoChart = new Chart(geoCtx.getContext('2d'), {
            type: 'bar',
            data: {
                labels: countries,
                datasets: [{
                    label: 'Conversions by Country',
                    data: generateRandomData(8, 10, 100),
                    backgroundColor: [
                        'rgba(255, 99, 132, 0.5)',
                        'rgba(54, 162, 235, 0.5)',
                        'rgba(255, 206, 86, 0.5)',
                        'rgba(75, 192, 192, 0.5)',
                        'rgba(153, 102, 255, 0.5)',
                        'rgba(255, 159, 64, 0.5)',
                        'rgba(199, 199, 199, 0.5)',
                        'rgba(83, 102, 255, 0.5)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }
}

/**
 * Helper function to get array of last N days
 */
function getLastNDays(n) {
    const result = [];
    for (let i = n - 1; i >= 0; i--) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        result.push(date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
    }
    return result;
}

/**
 * Helper function to generate random data
 */
function generateRandomData(count, min, max) {
    return Array.from({ length: count }, () => Math.floor(Math.random() * (max - min + 1)) + min);
}

/**
 * Load statistics for each link
 */
function loadLinkStatistics() {
    // Get all link rows in the table
    const linkRows = document.querySelectorAll('table#linksTable tbody tr');
    
    // For each row, load statistics
    linkRows.forEach(row => {
        const viewBtn = row.querySelector('.view-link-btn');
        if (viewBtn) {
            const linkId = viewBtn.dataset.linkId;
            
            // Get stats cells
            const clicksCell = document.getElementById(`clicks-${linkId}`);
            const conversionsCell = document.getElementById(`conversions-${linkId}`);
            
            if (clicksCell && conversionsCell) {
                // In a real app, this would fetch from API
                // For now, use placeholder data
                const clicks = Math.floor(Math.random() * 1000);
                const conversions = Math.floor(Math.random() * 100);
                
                clicksCell.textContent = clicks;
                conversionsCell.textContent = conversions;
            }
        }
    });
}

/**
 * Setup form submission handlers
 */
function setupFormHandlers() {
    // Monetization settings form
    const settingsForm = document.getElementById('monetizationSettingsForm');
    
    if (settingsForm) {
        settingsForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const data = {
                monetization_enabled: formData.get('monetization_enabled') ? 'true' : 'false',
                monetization_type: formData.get('monetization_type'),
                ad_refresh_rate: formData.get('ad_refresh_rate')
            };
            
            // Save settings via API
            fetch('/api/settings', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                // Show success message
                showToast('Settings saved successfully!', 'success');
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('Error saving settings', 'danger');
            });
        });
    }
    
    // Add Monetization Link form
    const saveLinkBtn = document.getElementById('saveLinkBtn');
    
    if (saveLinkBtn) {
        saveLinkBtn.addEventListener('click', function() {
            const form = document.getElementById('addLinkForm');
            const formData = new FormData(form);
            
            const data = {
                name: formData.get('name'),
                base_url: formData.get('base_url'),
                affiliate_id: formData.get('affiliate_id'),
                is_active: formData.get('is_active') === 'on'
            };
            
            // Parse tracking params if provided
            if (formData.get('tracking_params')) {
                try {
                    data.tracking_params = JSON.parse(formData.get('tracking_params'));
                } catch (e) {
                    showToast('Invalid JSON in tracking parameters', 'danger');
                    return;
                }
            }
            
            // Save link via API
            fetch('/monetization/api/links', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showToast(`Error: ${data.error}`, 'danger');
                } else {
                    showToast('Link added successfully!', 'success');
                    // Close modal and refresh page
                    const modal = bootstrap.Modal.getInstance(document.getElementById('addLinkModal'));
                    modal.hide();
                    window.location.reload();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('Error adding link', 'danger');
            });
        });
    }
    
    // Add Geo Rule form
    const saveGeoRuleBtn = document.getElementById('saveGeoRuleBtn');
    
    if (saveGeoRuleBtn) {
        saveGeoRuleBtn.addEventListener('click', function() {
            const form = document.getElementById('addGeoRuleForm');
            const formData = new FormData(form);
            
            const data = {
                country_code: formData.get('country_code').toUpperCase(),
                link_id: formData.get('link_id'),
                priority: formData.get('priority'),
                is_active: formData.get('is_active') === 'on'
            };
            
            // Validate country code
            if (!data.country_code || data.country_code.length !== 2) {
                showToast('Country code must be a 2-letter ISO code', 'danger');
                return;
            }
            
            // Save rule via API
            fetch('/monetization/api/geo-targeting', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showToast(`Error: ${data.error}`, 'danger');
                } else {
                    showToast('Geo targeting rule added successfully!', 'success');
                    // Close modal and refresh page
                    const modal = bootstrap.Modal.getInstance(document.getElementById('addGeoRuleModal'));
                    modal.hide();
                    window.location.reload();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('Error adding geo targeting rule', 'danger');
            });
        });
    }
}

/**
 * Setup button click handlers
 */
function setupButtonHandlers() {
    // Edit Link buttons
    document.querySelectorAll('.edit-link-btn').forEach(button => {
        button.addEventListener('click', function() {
            const linkId = this.dataset.linkId;
            
            // Fetch link details
            fetch(`/monetization/api/links/${linkId}`)
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showToast(`Error: ${data.error}`, 'danger');
                    } else {
                        // Populate form
                        document.getElementById('editLinkId').value = data.id;
                        document.getElementById('editLinkName').value = data.name;
                        document.getElementById('editBaseUrl').value = data.base_url;
                        document.getElementById('editAffiliateId').value = data.affiliate_id || '';
                        document.getElementById('editIsActive').checked = data.is_active;
                        
                        if (data.tracking_params) {
                            document.getElementById('editTrackingParams').value = 
                                JSON.stringify(data.tracking_params, null, 2);
                        } else {
                            document.getElementById('editTrackingParams').value = '';
                        }
                        
                        // Open modal
                        new bootstrap.Modal(document.getElementById('editLinkModal')).show();
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showToast('Error fetching link details', 'danger');
                });
        });
    });
    
    // Update Link button
    const updateLinkBtn = document.getElementById('updateLinkBtn');
    
    if (updateLinkBtn) {
        updateLinkBtn.addEventListener('click', function() {
            const form = document.getElementById('editLinkForm');
            const formData = new FormData(form);
            const linkId = formData.get('id');
            
            const data = {
                name: formData.get('name'),
                base_url: formData.get('base_url'),
                affiliate_id: formData.get('affiliate_id'),
                is_active: formData.get('is_active') === 'on'
            };
            
            // Parse tracking params if provided
            if (formData.get('tracking_params')) {
                try {
                    data.tracking_params = JSON.parse(formData.get('tracking_params'));
                } catch (e) {
                    showToast('Invalid JSON in tracking parameters', 'danger');
                    return;
                }
            }
            
            // Update link via API
            fetch(`/monetization/api/links/${linkId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showToast(`Error: ${data.error}`, 'danger');
                } else {
                    showToast('Link updated successfully!', 'success');
                    // Close modal and refresh page
                    const modal = bootstrap.Modal.getInstance(document.getElementById('editLinkModal'));
                    modal.hide();
                    window.location.reload();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('Error updating link', 'danger');
            });
        });
    }
    
    // Delete Link buttons
    document.querySelectorAll('.delete-link-btn').forEach(button => {
        button.addEventListener('click', function() {
            const linkId = this.dataset.linkId;
            const linkName = this.closest('tr').querySelector('td:first-child').textContent.trim();
            
            // Set confirmation message
            document.getElementById('confirmationMessage').textContent = 
                `Are you sure you want to delete the link "${linkName}"?`;
            
            // Set confirm button action
            document.getElementById('confirmActionBtn').onclick = function() {
                // Delete link via API
                fetch(`/monetization/api/links/${linkId}`, {
                    method: 'DELETE'
                })
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showToast(`Error: ${data.error}`, 'danger');
                    } else {
                        showToast('Link deleted successfully!', 'success');
                        // Close modal and refresh page
                        const modal = bootstrap.Modal.getInstance(document.getElementById('confirmationModal'));
                        modal.hide();
                        window.location.reload();
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showToast('Error deleting link', 'danger');
                });
            };
            
            // Show confirmation modal
            new bootstrap.Modal(document.getElementById('confirmationModal')).show();
        });
    });
    
    // View Link Stats buttons
    document.querySelectorAll('.view-link-btn').forEach(button => {
        button.addEventListener('click', function() {
            const linkId = this.dataset.linkId;
            
            // Set default date range (last 30 days)
            const endDate = new Date();
            const startDate = new Date();
            startDate.setDate(startDate.getDate() - 30);
            
            document.getElementById('statsStartDate').value = formatDate(startDate);
            document.getElementById('statsEndDate').value = formatDate(endDate);
            
            // Load link stats
            loadLinkStats(linkId);
            
            // Set update button handler
            document.getElementById('updateStatsBtn').onclick = function() {
                loadLinkStats(linkId);
            };
            
            // Show stats modal
            new bootstrap.Modal(document.getElementById('linkStatsModal')).show();
        });
    });
    
    // Edit Geo Rule buttons
    document.querySelectorAll('.edit-rule-btn').forEach(button => {
        button.addEventListener('click', function() {
            const ruleId = this.dataset.ruleId;
            
            // Fetch rule details
            fetch(`/monetization/api/geo-targeting/${ruleId}`)
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showToast(`Error: ${data.error}`, 'danger');
                    } else {
                        // Populate form
                        document.getElementById('editGeoRuleId').value = data.id;
                        document.getElementById('editCountryCode').value = data.country_code;
                        document.getElementById('editLinkId').value = data.link_id;
                        document.getElementById('editPriority').value = data.priority;
                        document.getElementById('editGeoRuleIsActive').checked = data.is_active;
                        
                        // Open modal
                        new bootstrap.Modal(document.getElementById('editGeoRuleModal')).show();
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showToast('Error fetching geo targeting rule details', 'danger');
                });
        });
    });
    
    // Update Geo Rule button
    const updateGeoRuleBtn = document.getElementById('updateGeoRuleBtn');
    
    if (updateGeoRuleBtn) {
        updateGeoRuleBtn.addEventListener('click', function() {
            const form = document.getElementById('editGeoRuleForm');
            const formData = new FormData(form);
            const ruleId = formData.get('id');
            
            const data = {
                country_code: formData.get('country_code').toUpperCase(),
                link_id: formData.get('link_id'),
                priority: formData.get('priority'),
                is_active: formData.get('is_active') === 'on'
            };
            
            // Validate country code
            if (!data.country_code || data.country_code.length !== 2) {
                showToast('Country code must be a 2-letter ISO code', 'danger');
                return;
            }
            
            // Update rule via API
            fetch(`/monetization/api/geo-targeting/${ruleId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showToast(`Error: ${data.error}`, 'danger');
                } else {
                    showToast('Geo targeting rule updated successfully!', 'success');
                    // Close modal and refresh page
                    const modal = bootstrap.Modal.getInstance(document.getElementById('editGeoRuleModal'));
                    modal.hide();
                    window.location.reload();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('Error updating geo targeting rule', 'danger');
            });
        });
    }
    
    // Delete Geo Rule buttons
    document.querySelectorAll('.delete-rule-btn').forEach(button => {
        button.addEventListener('click', function() {
            const ruleId = this.dataset.ruleId;
            const countryCode = this.closest('tr').querySelector('td:first-child').textContent.trim();
            
            // Set confirmation message
            document.getElementById('confirmationMessage').textContent = 
                `Are you sure you want to delete the geo targeting rule for ${countryCode}?`;
            
            // Set confirm button action
            document.getElementById('confirmActionBtn').onclick = function() {
                // Delete rule via API
                fetch(`/monetization/api/geo-targeting/${ruleId}`, {
                    method: 'DELETE'
                })
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showToast(`Error: ${data.error}`, 'danger');
                    } else {
                        showToast('Geo targeting rule deleted successfully!', 'success');
                        // Close modal and refresh page
                        const modal = bootstrap.Modal.getInstance(document.getElementById('confirmationModal'));
                        modal.hide();
                        window.location.reload();
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showToast('Error deleting geo targeting rule', 'danger');
                });
            };
            
            // Show confirmation modal
            new bootstrap.Modal(document.getElementById('confirmationModal')).show();
        });
    });
}

/**
 * Load statistics for a specific link
 */
function loadLinkStats(linkId) {
    const startDate = document.getElementById('statsStartDate').value;
    const endDate = document.getElementById('statsEndDate').value;
    
    // Fetch statistics from API
    fetch(`/monetization/link/${linkId}/stats?start_date=${startDate}&end_date=${endDate}`)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                showToast(`Error: ${data.error}`, 'danger');
                return;
            }
            
            // Update stats display
            document.getElementById('statsClicks').textContent = data.stats.clicks;
            document.getElementById('statsConversions').textContent = data.stats.conversions;
            document.getElementById('statsCtr').textContent = data.stats.ctr + '%';
            
            // Update country chart
            updateCountryChart(data.stats.countries);
            
            // Update campaign chart
            updateCampaignChart(data.stats.campaigns);
        })
        .catch(error => {
            console.error('Error:', error);
            showToast('Error loading link statistics', 'danger');
            
            // Display placeholder data for demo
            document.getElementById('statsClicks').textContent = Math.floor(Math.random() * 1000);
            document.getElementById('statsConversions').textContent = Math.floor(Math.random() * 100);
            document.getElementById('statsCtr').textContent = (Math.random() * 10).toFixed(2) + '%';
            
            // Display placeholder charts
            updateCountryChart({
                'US': 120, 'GB': 80, 'CA': 60, 'DE': 40, 'FR': 30, 'IN': 25
            });
            
            updateCampaignChart({
                'default': 90, 'email': 70, 'social': 60, 'banner': 40, 'affiliate': 30
            });
        });
}

/**
 * Update the countries chart with data
 */
function updateCountryChart(countryData) {
    const countriesCtx = document.getElementById('countriesChart');
    
    if (!countriesCtx) return;
    
    const countries = Object.keys(countryData).slice(0, 8);
    const values = countries.map(country => countryData[country]);
    
    // Generate colors
    const colors = countries.map((_, i) => {
        const hue = Math.floor(360 * i / countries.length);
        return `hsla(${hue}, 70%, 60%, 0.7)`;
    });
    
    // Create or update chart
    if (window.countryChart) {
        window.countryChart.data.labels = countries;
        window.countryChart.data.datasets[0].data = values;
        window.countryChart.data.datasets[0].backgroundColor = colors;
        window.countryChart.update();
    } else {
        window.countryChart = new Chart(countriesCtx.getContext('2d'), {
            type: 'bar',
            data: {
                labels: countries,
                datasets: [{
                    label: 'Clicks by Country',
                    data: values,
                    backgroundColor: colors,
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }
}

/**
 * Update the campaigns chart with data
 */
function updateCampaignChart(campaignData) {
    const campaignsCtx = document.getElementById('campaignsChart');
    
    if (!campaignsCtx) return;
    
    const campaigns = Object.keys(campaignData).slice(0, 8);
    const values = campaigns.map(campaign => campaignData[campaign]);
    
    // Create or update chart
    if (window.campaignChart) {
        window.campaignChart.data.labels = campaigns;
        window.campaignChart.data.datasets[0].data = values;
        window.campaignChart.update();
    } else {
        window.campaignChart = new Chart(campaignsCtx.getContext('2d'), {
            type: 'pie',
            data: {
                labels: campaigns,
                datasets: [{
                    label: 'Clicks by Campaign',
                    data: values,
                    backgroundColor: [
                        '#ff6384', '#36a2eb', '#ffcd56', '#4bc0c0', 
                        '#9966ff', '#ff9f40', '#c9cbcf', '#8ac926'
                    ],
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });
    }
}

/**
 * Format date as YYYY-MM-DD for input fields
 */
function formatDate(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    // Create toast container if it doesn't exist
    let toastContainer = document.getElementById('toast-container');
    
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'toast-container position-fixed bottom-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }
    
    // Create toast element
    const toast = document.createElement('div');
    toast.className = `toast text-bg-${type}`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    
    // Create toast content
    toast.innerHTML = `
        <div class="toast-header">
            <strong class="me-auto">VibeStream</strong>
            <small>Just now</small>
            <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
        <div class="toast-body">
            ${message}
        </div>
    `;
    
    // Add to container
    toastContainer.appendChild(toast);
    
    // Initialize and show toast
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove after it's hidden
    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}