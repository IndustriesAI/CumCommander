document.addEventListener('DOMContentLoaded', function() {
    // Enable tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Enable popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Show alert messages with auto-dismiss
    const alertMessages = document.querySelectorAll('.alert-dismissible:not(.alert-permanent)');
    alertMessages.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // Fetch task buttons
    const fetchVideosBtn = document.getElementById('fetch-videos-btn');
    const processQueueBtn = document.getElementById('process-queue-btn');
    
    if (fetchVideosBtn) {
        fetchVideosBtn.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Disable button and show spinner
            this.disabled = true;
            this.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Fetching...';
            
            // Call API to start fetching
            fetch('/api/admin/fetch-videos', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                // Show success message
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-success alert-dismissible fade show" role="alert">
                        ${data.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
                
                // Reset button
                this.disabled = false;
                this.innerHTML = '<i class="bi bi-cloud-download"></i> Fetch New Videos';
            })
            .catch(error => {
                // Show error message
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        Error fetching videos: ${error.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
                
                // Reset button
                this.disabled = false;
                this.innerHTML = '<i class="bi bi-cloud-download"></i> Fetch New Videos';
            });
        });
    }
    
    if (processQueueBtn) {
        processQueueBtn.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Disable button and show spinner
            this.disabled = true;
            this.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Processing...';
            
            // Call API to start processing
            fetch('/api/admin/process-queue', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                // Show success message
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-success alert-dismissible fade show" role="alert">
                        ${data.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
                
                // Reset button
                this.disabled = false;
                this.innerHTML = '<i class="bi bi-play-fill"></i> Process Queue';
            })
            .catch(error => {
                // Show error message
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        Error processing queue: ${error.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
                
                // Reset button
                this.disabled = false;
                this.innerHTML = '<i class="bi bi-play-fill"></i> Process Queue';
            });
        });
    }
});
