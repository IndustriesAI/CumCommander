document.addEventListener('DOMContentLoaded', function() {
    // Variables for pagination
    let currentPage = 1;
    let totalPages = 1;
    let videosPerPage = 20;
    
    // Variables for filters
    let categoryFilter = '';
    let statusFilter = '';
    let searchQuery = '';
    
    // Initialize the videos table
    loadVideos();
    
    // Event listeners for filter changes
    document.getElementById('category-filter').addEventListener('change', function() {
        categoryFilter = this.value;
        currentPage = 1;
        loadVideos();
    });
    
    document.getElementById('status-filter').addEventListener('change', function() {
        statusFilter = this.value;
        currentPage = 1;
        loadVideos();
    });
    
    document.getElementById('per-page').addEventListener('change', function() {
        videosPerPage = parseInt(this.value);
        currentPage = 1;
        loadVideos();
    });
    
    document.getElementById('search-btn').addEventListener('click', function() {
        searchQuery = document.getElementById('search-filter').value;
        currentPage = 1;
        loadVideos();
    });
    
    document.getElementById('search-filter').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchQuery = this.value;
            currentPage = 1;
            loadVideos();
        }
    });
    
    // Save video changes
    document.getElementById('save-video-btn').addEventListener('click', saveVideoChanges);
    
    // Delete video confirmation
    document.getElementById('delete-video-btn').addEventListener('click', function() {
        const videoId = document.getElementById('edit-video-id').value;
        const videoTitle = document.getElementById('edit-title').value;
        
        document.getElementById('delete-video-title').textContent = videoTitle;
        
        const editModal = bootstrap.Modal.getInstance(document.getElementById('editVideoModal'));
        editModal.hide();
        
        const deleteModal = new bootstrap.Modal(document.getElementById('deleteConfirmModal'));
        deleteModal.show();
    });
    
    // Confirm video deletion
    document.getElementById('confirm-delete-btn').addEventListener('click', function() {
        const videoId = document.getElementById('edit-video-id').value;
        deleteVideo(videoId);
    });
    
    // Edit from preview
    document.getElementById('edit-from-preview-btn').addEventListener('click', function() {
        const videoId = this.getAttribute('data-video-id');
        
        const previewModal = bootstrap.Modal.getInstance(document.getElementById('previewVideoModal'));
        previewModal.hide();
        
        openEditModal(videoId);
    });
    
    // Fetch new videos button
    document.getElementById('fetch-videos-btn').addEventListener('click', function() {
        this.disabled = true;
        this.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Fetching...';
        
        fetch('/api/admin/fetch-videos', {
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
            this.innerHTML = '<i class="fas fa-cloud-download-alt"></i> Fetch New Videos';
        })
        .catch(error => {
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    Error fetching videos: ${error.message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
            
            this.disabled = false;
            this.innerHTML = '<i class="fas fa-cloud-download-alt"></i> Fetch New Videos';
        });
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
    
    /**
     * Load videos from API
     */
    function loadVideos() {
        const videosTable = document.getElementById('videos-table');
        videosTable.innerHTML = `
            <tr>
                <td colspan="8" class="text-center py-4">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <p class="mt-2">Loading videos...</p>
                </td>
            </tr>
        `;
        
        // Build query parameters
        let params = new URLSearchParams({
            page: currentPage,
            per_page: videosPerPage
        });
        
        if (categoryFilter) {
            params.append('category_id', categoryFilter);
        }
        
        if (statusFilter) {
            if (statusFilter === 'active') {
                params.append('is_active', 'true');
            } else if (statusFilter === 'inactive') {
                params.append('is_active', 'false');
            } else if (statusFilter === 'featured') {
                params.append('is_featured', 'true');
            } else if (statusFilter === 'trending') {
                params.append('is_trending', 'true');
            }
        }
        
        if (searchQuery) {
            params.append('q', searchQuery);
        }
        
        fetch(`/api/admin/videos?${params.toString()}`)
            .then(response => response.json())
            .then(data => {
                displayVideos(data);
                updatePagination(data);
            })
            .catch(error => {
                videosTable.innerHTML = `
                    <tr>
                        <td colspan="8" class="text-center text-danger">
                            <i class="fas fa-exclamation-circle fa-2x mb-3"></i>
                            <p>Error loading videos: ${error.message}</p>
                        </td>
                    </tr>
                `;
            });
    }
    
    /**
     * Display videos in the table
     */
    function displayVideos(data) {
        const videosTable = document.getElementById('videos-table');
        
        if (!data.videos || data.videos.length === 0) {
            videosTable.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center py-4">
                        <i class="fas fa-video-slash fa-2x mb-3"></i>
                        <p>No videos found</p>
                    </td>
                </tr>
            `;
            return;
        }
        
        let html = '';
        
        data.videos.forEach(video => {
            const formattedDuration = formatDuration(video.duration);
            const statusBadge = getStatusBadge(video);
            
            html += `
                <tr>
                    <td>
                        <img src="${video.thumbnail_url}" alt="${video.title}" class="img-thumbnail" style="width: 80px;">
                    </td>
                    <td>
                        <div class="fw-bold">${video.title}</div>
                        <small class="text-muted">ID: ${video.id}</small>
                    </td>
                    <td>
                        ${video.category ? `<span class="badge bg-secondary">${video.category}</span>` : '<span class="badge bg-secondary">Uncategorized</span>'}
                    </td>
                    <td>${formattedDuration}</td>
                    <td>${video.views.toLocaleString()}</td>
                    <td>${video.likes.toLocaleString()}</td>
                    <td>${statusBadge}</td>
                    <td>
                        <div class="btn-group">
                            <button type="button" class="btn btn-sm btn-info preview-video-btn" data-video-id="${video.id}" title="Preview">
                                <i class="fas fa-eye"></i>
                            </button>
                            <button type="button" class="btn btn-sm btn-primary edit-video-btn" data-video-id="${video.id}" title="Edit">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button type="button" class="btn btn-sm btn-danger delete-video-btn" data-video-id="${video.id}" data-video-title="${video.title}" title="Delete">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </td>
                </tr>
            `;
        });
        
        videosTable.innerHTML = html;
        
        // Add event listeners to buttons
        document.querySelectorAll('.edit-video-btn').forEach(button => {
            button.addEventListener('click', function() {
                const videoId = this.getAttribute('data-video-id');
                openEditModal(videoId);
            });
        });
        
        document.querySelectorAll('.preview-video-btn').forEach(button => {
            button.addEventListener('click', function() {
                const videoId = this.getAttribute('data-video-id');
                openPreviewModal(videoId);
            });
        });
        
        document.querySelectorAll('.delete-video-btn').forEach(button => {
            button.addEventListener('click', function() {
                const videoId = this.getAttribute('data-video-id');
                const videoTitle = this.getAttribute('data-video-title');
                
                document.getElementById('delete-video-title').textContent = videoTitle;
                document.getElementById('edit-video-id').value = videoId;
                
                const deleteModal = new bootstrap.Modal(document.getElementById('deleteConfirmModal'));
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
        
        showingInfo.textContent = `Showing ${data.videos.length} of ${data.total} videos`;
        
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
                loadVideos();
            });
        });
    }
    
    /**
     * Open edit modal for a video
     */
    function openEditModal(videoId) {
        fetch(`/api/video/${videoId}`)
            .then(response => response.json())
            .then(video => {
                // Populate form fields
                document.getElementById('edit-video-id').value = video.id;
                document.getElementById('edit-title').value = video.title;
                document.getElementById('edit-category').value = video.category_id || '';
                document.getElementById('edit-tags').value = video.tags.join(', ');
                document.getElementById('edit-thumbnail').src = video.thumbnail_url;
                document.getElementById('edit-duration').textContent = `Duration: ${formatDuration(video.duration)}`;
                document.getElementById('edit-views').textContent = `Views: ${video.views.toLocaleString()}`;
                document.getElementById('edit-source-id').value = video.source_id;
                document.getElementById('edit-source-platform').value = video.source_platform;
                document.getElementById('edit-streamtape-id').value = video.streamtape_id;
                document.getElementById('edit-streamtape-url').value = video.streamtape_url;
                document.getElementById('edit-is-active').checked = video.is_active;
                document.getElementById('edit-is-featured').checked = video.is_featured;
                document.getElementById('edit-is-trending').checked = video.is_trending;
                
                // Show modal
                const modal = new bootstrap.Modal(document.getElementById('editVideoModal'));
                modal.show();
            })
            .catch(error => {
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        Error loading video: ${error.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
            });
    }
    
    /**
     * Open preview modal for a video
     */
    function openPreviewModal(videoId) {
        fetch(`/api/video/${videoId}`)
            .then(response => response.json())
            .then(video => {
                // Populate preview modal
                document.getElementById('preview-title').textContent = video.title;
                document.getElementById('preview-category').textContent = video.category || 'Uncategorized';
                document.getElementById('preview-duration').textContent = formatDuration(video.duration);
                document.getElementById('preview-tags').textContent = video.tags.join(', ') || 'No tags';
                
                // Set embed code
                const embedContainer = document.getElementById('preview-embed-code');
                embedContainer.innerHTML = video.embed_code;
                
                // Set edit button data
                document.getElementById('edit-from-preview-btn').setAttribute('data-video-id', video.id);
                
                // Show modal
                const modal = new bootstrap.Modal(document.getElementById('previewVideoModal'));
                modal.show();
            })
            .catch(error => {
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        Error loading video preview: ${error.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
            });
    }
    
    /**
     * Save video changes
     */
    function saveVideoChanges() {
        const videoId = document.getElementById('edit-video-id').value;
        const title = document.getElementById('edit-title').value;
        const categoryId = document.getElementById('edit-category').value;
        const tagsInput = document.getElementById('edit-tags').value;
        const isActive = document.getElementById('edit-is-active').checked;
        const isFeatured = document.getElementById('edit-is-featured').checked;
        const isTrending = document.getElementById('edit-is-trending').checked;
        
        // Convert tags from comma-separated string to array
        const tags = tagsInput.split(',')
            .map(tag => tag.trim())
            .filter(tag => tag.length > 0);
        
        // Prepare data object
        const data = {
            title: title,
            category_id: categoryId || null,
            tags: tags,
            is_active: isActive,
            is_featured: isFeatured,
            is_trending: isTrending
        };
        
        // Send update request
        fetch(`/api/admin/video/${videoId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        })
        .then(response => response.json())
        .then(data => {
            // Hide modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('editVideoModal'));
            modal.hide();
            
            // Show success message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-success alert-dismissible fade show" role="alert">
                    Video updated successfully.
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
            
            // Reload videos to reflect changes
            loadVideos();
        })
        .catch(error => {
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    Error updating video: ${error.message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
        });
    }
    
    /**
     * Delete a video
     */
    function deleteVideo(videoId) {
        fetch(`/api/admin/video/${videoId}`, {
            method: 'DELETE'
        })
        .then(response => response.json())
        .then(data => {
            // Hide modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('deleteConfirmModal'));
            modal.hide();
            
            // Show success message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-success alert-dismissible fade show" role="alert">
                    Video deleted successfully.
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
            
            // Reload videos to reflect changes
            loadVideos();
        })
        .catch(error => {
            // Hide confirmation modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('deleteConfirmModal'));
            modal.hide();
            
            // Show error message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    Error deleting video: ${error.message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
        });
    }
    
    /**
     * Format duration from seconds to MM:SS format
     */
    function formatDuration(seconds) {
        if (!seconds) return '00:00';
        
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        
        return `${minutes.toString().padStart(2, '0')}:${remainingSeconds.toString().padStart(2, '0')}`;
    }
    
    /**
     * Get status badge HTML for a video
     */
    function getStatusBadge(video) {
        let badges = [];
        
        if (!video.is_active) {
            badges.push('<span class="badge bg-danger">Inactive</span>');
        } else {
            badges.push('<span class="badge bg-success">Active</span>');
        }
        
        if (video.is_featured) {
            badges.push('<span class="badge bg-primary">Featured</span>');
        }
        
        if (video.is_trending) {
            badges.push('<span class="badge bg-warning">Trending</span>');
        }
        
        return badges.join(' ');
    }
});
