document.addEventListener('DOMContentLoaded', function() {
    // Variables for pagination
    let currentPage = 1;
    let totalPages = 1;
    let itemsPerPage = 20;
    
    // Variables for filters
    let statusFilter = '';
    let sortOrder = 'newest';
    
    // Initialize the queue table
    loadQueueItems();
    
    // Refresh summary stats
    refreshQueueSummary();
    
    // Event listeners for filter changes
    document.getElementById('status-filter').addEventListener('change', function() {
        statusFilter = this.value;
        currentPage = 1;
        loadQueueItems();
    });
    
    document.getElementById('per-page').addEventListener('change', function() {
        itemsPerPage = parseInt(this.value);
        currentPage = 1;
        loadQueueItems();
    });
    
    document.getElementById('sort-order').addEventListener('change', function() {
        sortOrder = this.value;
        currentPage = 1;
        loadQueueItems();
    });
    
    // Refresh button
    document.getElementById('refresh-queue-btn').addEventListener('click', function() {
        loadQueueItems();
        refreshQueueSummary();
    });
    
    // Process queue button
    document.getElementById('process-queue-btn').addEventListener('click', function() {
        this.disabled = true;
        this.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Processing...';
        
        fetch('/api/admin/process-queue', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-success alert-dismissible fade show" role="alert">
                    ${data.message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
            
            this.disabled = false;
            this.innerHTML = '<i class="fas fa-play"></i> Process Queue';
            
            // Refresh data after processing starts
            setTimeout(() => {
                loadQueueItems();
                refreshQueueSummary();
            }, 1000);
        })
        .catch(error => {
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    Error processing queue: ${error.message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
            
            this.disabled = false;
            this.innerHTML = '<i class="fas fa-play"></i> Process Queue';
        });
    });
    
    // Retry queue item
    document.getElementById('retry-queue-btn').addEventListener('click', function() {
        const queueId = document.getElementById('queue-id').value;
        retryQueueItem(queueId);
    });
    
    // Delete queue item button
    document.getElementById('delete-queue-btn').addEventListener('click', function() {
        const queueId = document.getElementById('queue-id').value;
        const sourceId = document.getElementById('queue-source-id').value;
        
        document.getElementById('delete-queue-source-id').textContent = sourceId;
        
        // Hide details modal
        const detailsModal = bootstrap.Modal.getInstance(document.getElementById('queueItemModal'));
        detailsModal.hide();
        
        // Show delete confirmation modal
        const deleteModal = new bootstrap.Modal(document.getElementById('deleteQueueModal'));
        deleteModal.show();
    });
    
    // Confirm delete queue item
    document.getElementById('confirm-delete-queue-btn').addEventListener('click', function() {
        const queueId = document.getElementById('queue-id').value;
        deleteQueueItem(queueId);
    });
    
    /**
     * Load queue items from API
     */
    function loadQueueItems() {
        const queueTable = document.getElementById('queue-table');
        queueTable.innerHTML = `
            <tr>
                <td colspan="8" class="text-center py-4">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <p class="mt-2">Loading queue items...</p>
                </td>
            </tr>
        `;
        
        // Build query parameters
        let params = new URLSearchParams({
            page: currentPage,
            per_page: itemsPerPage
        });
        
        if (statusFilter) {
            params.append('status', statusFilter);
        }
        
        fetch(`/api/admin/queue?${params.toString()}`)
            .then(response => response.json())
            .then(data => {
                displayQueueItems(data);
                updatePagination(data);
            })
            .catch(error => {
                queueTable.innerHTML = `
                    <tr>
                        <td colspan="8" class="text-center text-danger">
                            <i class="fas fa-exclamation-circle fa-2x mb-3"></i>
                            <p>Error loading queue items: ${error.message}</p>
                        </td>
                    </tr>
                `;
            });
    }
    
    /**
     * Refresh queue summary statistics
     */
    function refreshQueueSummary() {
        fetch('/api/admin/stats')
            .then(response => response.json())
            .then(data => {
                document.getElementById('pending-count').textContent = data.queue.pending;
                document.getElementById('processing-count').textContent = data.queue.processing;
                document.getElementById('completed-count').textContent = data.queue.completed;
                document.getElementById('failed-count').textContent = data.queue.failed;
            })
            .catch(error => {
                console.error('Error loading queue summary:', error);
            });
    }
    
    /**
     * Display queue items in the table
     */
    function displayQueueItems(data) {
        const queueTable = document.getElementById('queue-table');
        
        if (!data.items || data.items.length === 0) {
            queueTable.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center py-4">
                        <i class="fas fa-inbox fa-2x mb-3"></i>
                        <p>No queue items found</p>
                    </td>
                </tr>
            `;
            return;
        }
        
        let html = '';
        
        // Sort items if needed
        const items = [...data.items];
        if (sortOrder === 'oldest') {
            items.sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
        } else {
            items.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
        }
        
        items.forEach(item => {
            const statusBadge = getStatusBadge(item.status);
            const createdDate = new Date(item.created_at).toLocaleString();
            const updatedDate = new Date(item.updated_at).toLocaleString();
            
            html += `
                <tr>
                    <td>${item.id}</td>
                    <td>${item.source_id}</td>
                    <td>${item.source_platform}</td>
                    <td>${statusBadge}</td>
                    <td>${item.attempts}</td>
                    <td>${createdDate}</td>
                    <td>${updatedDate}</td>
                    <td>
                        <div class="btn-group">
                            <button type="button" class="btn btn-sm btn-info view-queue-btn" data-queue-id="${item.id}" title="View">
                                <i class="fas fa-eye"></i>
                            </button>
                            ${item.status === 'failed' ? `
                                <button type="button" class="btn btn-sm btn-warning retry-queue-btn" data-queue-id="${item.id}" title="Retry">
                                    <i class="fas fa-redo"></i>
                                </button>
                            ` : ''}
                            <button type="button" class="btn btn-sm btn-danger delete-queue-btn-table" data-queue-id="${item.id}" data-source-id="${item.source_id}" title="Delete">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </td>
                </tr>
            `;
        });
        
        queueTable.innerHTML = html;
        
        // Add event listeners to buttons
        document.querySelectorAll('.view-queue-btn').forEach(button => {
            button.addEventListener('click', function() {
                const queueId = this.getAttribute('data-queue-id');
                openQueueItemModal(queueId, data.items);
            });
        });
        
        document.querySelectorAll('.retry-queue-btn').forEach(button => {
            button.addEventListener('click', function() {
                const queueId = this.getAttribute('data-queue-id');
                retryQueueItem(queueId);
            });
        });
        
        document.querySelectorAll('.delete-queue-btn-table').forEach(button => {
            button.addEventListener('click', function() {
                const queueId = this.getAttribute('data-queue-id');
                const sourceId = this.getAttribute('data-source-id');
                
                document.getElementById('queue-id').value = queueId;
                document.getElementById('delete-queue-source-id').textContent = sourceId;
                
                const deleteModal = new bootstrap.Modal(document.getElementById('deleteQueueModal'));
                deleteModal.show();
            });
        });
    }
    
    /**
     * Update pagination controls
     */
    function updatePagination(data) {
        const paginationElement = document.getElementById('pagination');
        const showingInfo = document.getElementById('showing-info');
        
        totalPages = data.pages;
        currentPage = data.current_page;
        
        showingInfo.textContent = `Showing ${data.items.length} of ${data.total} items`;
        
        // Generate pagination HTML
        let paginationHtml = '';
        
        // Previous button
        paginationHtml += `
            <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" data-page="${currentPage - 1}" aria-label="Previous">
                    <span aria-hidden="true">&laquo;</span>
                </a>
            </li>
        `;
        
        // Page numbers
        const startPage = Math.max(1, currentPage - 2);
        const endPage = Math.min(totalPages, currentPage + 2);
        
        if (startPage > 1) {
            paginationHtml += `
                <li class="page-item">
                    <a class="page-link" href="#" data-page="1">1</a>
                </li>
            `;
            
            if (startPage > 2) {
                paginationHtml += `
                    <li class="page-item disabled">
                        <a class="page-link" href="#">...</a>
                    </li>
                `;
            }
        }
        
        for (let i = startPage; i <= endPage; i++) {
            paginationHtml += `
                <li class="page-item ${i === currentPage ? 'active' : ''}">
                    <a class="page-link" href="#" data-page="${i}">${i}</a>
                </li>
            `;
        }
        
        if (endPage < totalPages) {
            if (endPage < totalPages - 1) {
                paginationHtml += `
                    <li class="page-item disabled">
                        <a class="page-link" href="#">...</a>
                    </li>
                `;
            }
            
            paginationHtml += `
                <li class="page-item">
                    <a class="page-link" href="#" data-page="${totalPages}">${totalPages}</a>
                </li>
            `;
        }
        
        // Next button
        paginationHtml += `
            <li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
                <a class="page-link" href="#" data-page="${currentPage + 1}" aria-label="Next">
                    <span aria-hidden="true">&raquo;</span>
                </a>
            </li>
        `;
        
        paginationElement.innerHTML = paginationHtml;
        
        // Add event listeners to pagination links
        document.querySelectorAll('.page-link').forEach(link => {
            link.addEventListener('click', function(e) {
                e.preventDefault();
                
                if (this.parentElement.classList.contains('disabled')) {
                    return;
                }
                
                const page = parseInt(this.getAttribute('data-page'));
                currentPage = page;
                loadQueueItems();
            });
        });
    }
    
    /**
     * Open queue item details modal
     */
    function openQueueItemModal(queueId, items) {
        const item = items.find(item => item.id == queueId);
        
        if (!item) {
            console.error('Queue item not found:', queueId);
            return;
        }
        
        // Populate modal fields
        document.getElementById('queue-id').value = item.id;
        document.getElementById('queue-source-id').value = item.source_id;
        document.getElementById('queue-platform').value = item.source_platform;
        document.getElementById('queue-source-url').value = item.source_url || 'N/A';
        document.getElementById('queue-status').value = item.status;
        document.getElementById('queue-attempts').value = item.attempts;
        document.getElementById('queue-created').value = new Date(item.created_at).toLocaleString();
        document.getElementById('queue-updated').value = new Date(item.updated_at).toLocaleString();
        
        // Handle error display
        const errorContainer = document.getElementById('error-container');
        if (item.error) {
            errorContainer.style.display = '';
            document.getElementById('queue-error').value = item.error;
        } else {
            errorContainer.style.display = 'none';
        }
        
        // Show/hide retry button
        const retryBtn = document.getElementById('retry-queue-btn');
        if (item.status === 'failed') {
            retryBtn.style.display = '';
        } else {
            retryBtn.style.display = 'none';
        }
        
        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('queueItemModal'));
        modal.show();
    }
    
    /**
     * Retry a failed queue item
     */
    function retryQueueItem(queueId) {
        fetch(`/api/admin/queue/${queueId}/retry`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            // Hide modal if open
            const modal = bootstrap.Modal.getInstance(document.getElementById('queueItemModal'));
            if (modal) modal.hide();
            
            // Show success message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-success alert-dismissible fade show" role="alert">
                    Queue item has been marked for retry.
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
            
            // Reload queue items and summary
            loadQueueItems();
            refreshQueueSummary();
        })
        .catch(error => {
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    Error retrying queue item: ${error.message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
        });
    }
    
    /**
     * Delete a queue item
     */
    function deleteQueueItem(queueId) {
        fetch(`/api/admin/queue/${queueId}`, {
            method: 'DELETE'
        })
        .then(response => response.json())
        .then(data => {
            // Hide delete confirmation modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('deleteQueueModal'));
            modal.hide();
            
            // Show success message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-success alert-dismissible fade show" role="alert">
                    Queue item deleted successfully.
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
            
            // Reload queue items and summary
            loadQueueItems();
            refreshQueueSummary();
        })
        .catch(error => {
            // Hide confirmation modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('deleteQueueModal'));
            modal.hide();
            
            // Show error message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    Error deleting queue item: ${error.message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
        });
    }
    
    /**
     * Get status badge HTML for a queue item status
     */
    function getStatusBadge(status) {
        switch (status) {
            case 'pending':
                return '<span class="badge bg-warning">Pending</span>';
            case 'processing':
                return '<span class="badge bg-info">Processing</span>';
            case 'completed':
                return '<span class="badge bg-success">Completed</span>';
            case 'failed':
                return '<span class="badge bg-danger">Failed</span>';
            default:
                return '<span class="badge bg-secondary">Unknown</span>';
        }
    }
});
