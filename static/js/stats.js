document.addEventListener('DOMContentLoaded', function() {
    // Initialize charts
    let categoryDistributionChart = null;
    let categoryViewsChart = null;
    let processingStatsChart = null;
    
    // Load stats
    loadStats();
    
    // Refresh stats button
    document.getElementById('refresh-stats-btn').addEventListener('click', function() {
        this.disabled = true;
        this.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Refreshing...';
        
        loadStats()
            .then(() => {
                this.disabled = false;
                this.innerHTML = '<i class="fas fa-sync-alt"></i> Refresh Stats';
                
                // Show success message
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-success alert-dismissible fade show" role="alert">
                        Statistics refreshed successfully.
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
            })
            .catch(error => {
                this.disabled = false;
                this.innerHTML = '<i class="fas fa-sync-alt"></i> Refresh Stats';
                
                // Show error message
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        Error refreshing statistics: ${error.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
            });
    });
    
    /**
     * Load statistics from API
     */
    function loadStats() {
        return new Promise((resolve, reject) => {
            fetch('/api/admin/stats')
                .then(response => response.json())
                .then(data => {
                    updateStats(data);
                    loadTopVideos();
                    resolve();
                })
                .catch(error => {
                    console.error('Error loading stats:', error);
                    reject(error);
                });
        });
    }
    
    /**
     * Load top videos
     */
    function loadTopVideos() {
        // In a real implementation, you would fetch top videos from an API endpoint
        // For this example, we'll use the videos API with a sort parameter
        fetch('/api/videos?page=1&per_page=10&sort=views')
            .then(response => response.json())
            .then(data => {
                displayTopVideos(data.videos);
            })
            .catch(error => {
                console.error('Error loading top videos:', error);
                
                document.getElementById('top-videos-table').innerHTML = `
                    <tr>
                        <td colspan="4" class="text-center text-danger">
                            <i class="fas fa-exclamation-circle"></i>
                            Error loading top videos: ${error.message}
                        </td>
                    </tr>
                `;
            });
    }
    
    /**
     * Update statistics UI with data
     */
    function updateStats(data) {
        // Update counter stats
        document.getElementById('total-videos-stat').textContent = data.videos.total.toLocaleString();
        
        // Calculate total views and likes
        let totalViews = 0;
        let totalLikes = 0;
        
        // For this demo, we'll simulate these values since the API doesn't provide them directly
        fetch('/api/admin/videos?page=1&per_page=100')
            .then(response => response.json())
            .then(videosData => {
                videosData.videos.forEach(video => {
                    totalViews += video.views;
                    totalLikes += video.likes;
                });
                
                document.getElementById('total-views-stat').textContent = totalViews.toLocaleString();
                document.getElementById('total-likes-stat').textContent = totalLikes.toLocaleString();
                
                // Calculate average views per video
                const avgViews = data.videos.total > 0 ? Math.round(totalViews / data.videos.total) : 0;
                document.getElementById('avg-views-stat').textContent = avgViews.toLocaleString();
            });
        
        // Update processing stats
        const totalProcessed = data.queue.completed + data.queue.failed;
        const successRate = totalProcessed > 0 ? Math.round((data.queue.completed / totalProcessed) * 100) : 0;
        
        document.getElementById('total-processed-stat').textContent = totalProcessed.toLocaleString();
        document.getElementById('success-rate-stat').textContent = `${successRate}%`;
        
        // Update category distribution chart
        updateCategoryDistributionChart(data.categories.top);
        
        // Update processing stats chart
        updateProcessingStatsChart(data.queue);
        
        // For category views chart, we need to calculate views per category
        // In a real implementation, you would have an API endpoint for this
        // For this example, we'll use the category distribution data
        updateCategoryViewsChart(data.categories.top);
    }
    
    /**
     * Display top videos in the table
     */
    function displayTopVideos(videos) {
        const topVideosTable = document.getElementById('top-videos-table');
        
        if (!videos || videos.length === 0) {
            topVideosTable.innerHTML = `
                <tr>
                    <td colspan="4" class="text-center">
                        <i class="fas fa-info-circle"></i>
                        No videos found
                    </td>
                </tr>
            `;
            return;
        }
        
        let html = '';
        
        // Sort videos by views (descending)
        videos.sort((a, b) => b.views - a.views);
        
        // Display top 10 videos
        videos.slice(0, 10).forEach(video => {
            html += `
                <tr>
                    <td>
                        <div class="d-flex align-items-center">
                            <img src="${video.thumbnail_url}" alt="${video.title}" class="img-thumbnail me-2" style="width: 60px;">
                            <div class="video-title">${video.title}</div>
                        </div>
                    </td>
                    <td>${video.category || 'Uncategorized'}</td>
                    <td>${video.views.toLocaleString()}</td>
                    <td>${video.likes.toLocaleString()}</td>
                </tr>
            `;
        });
        
        topVideosTable.innerHTML = html;
    }
    
    /**
     * Update category distribution chart
     */
    function updateCategoryDistributionChart(categories) {
        const ctx = document.getElementById('category-distribution-chart');
        
        // Prepare data
        const labels = categories.map(cat => cat.name);
        const counts = categories.map(cat => cat.count);
        
        // Destroy existing chart if it exists
        if (categoryDistributionChart) {
            categoryDistributionChart.destroy();
        }
        
        // Create new chart
        categoryDistributionChart = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: labels,
                datasets: [{
                    data: counts,
                    backgroundColor: [
                        '#6f42c1',
                        '#007bff',
                        '#28a745',
                        '#fd7e14',
                        '#dc3545',
                        '#17a2b8',
                        '#6c757d',
                        '#20c997',
                        '#e83e8c',
                        '#ffc107'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: {
                            color: '#f8f9fa'
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const label = context.label || '';
                                const value = context.formattedValue;
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = Math.round((context.raw / total) * 100);
                                return `${label}: ${value} (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        });
    }
    
    /**
     * Update category views chart
     */
    function updateCategoryViewsChart(categories) {
        const ctx = document.getElementById('category-views-chart');
        
        // For this demo, we'll simulate views per category
        // In a real implementation, you would get this data from an API
        const labels = categories.map(cat => cat.name);
        const views = categories.map(cat => cat.count * Math.floor(Math.random() * 100 + 50)); // Simulate views
        
        // Destroy existing chart if it exists
        if (categoryViewsChart) {
            categoryViewsChart.destroy();
        }
        
        // Create new chart
        categoryViewsChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Views',
                    data: views,
                    backgroundColor: '#007bff',
                    borderColor: '#0056b3',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            color: '#f8f9fa'
                        },
                        grid: {
                            color: 'rgba(255, 255, 255, 0.1)'
                        }
                    },
                    x: {
                        ticks: {
                            color: '#f8f9fa'
                        },
                        grid: {
                            color: 'rgba(255, 255, 255, 0.1)'
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }
    
    /**
     * Update processing stats chart
     */
    function updateProcessingStatsChart(queueData) {
        const ctx = document.getElementById('processing-stats-chart');
        
        // Prepare data
        const labels = ['Pending', 'Processing', 'Completed', 'Failed'];
        const data = [
            queueData.pending,
            queueData.processing,
            queueData.completed,
            queueData.failed
        ];
        
        // Destroy existing chart if it exists
        if (processingStatsChart) {
            processingStatsChart.destroy();
        }
        
        // Create new chart
        processingStatsChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: data,
                    backgroundColor: [
                        '#ffc107', // Pending - warning
                        '#17a2b8', // Processing - info
                        '#28a745', // Completed - success
                        '#dc3545'  // Failed - danger
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#f8f9fa'
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const label = context.label || '';
                                const value = context.formattedValue;
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = Math.round((context.raw / total) * 100);
                                return `${label}: ${value} (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        });
    }
});
let categoryChart, queueChart;

document.addEventListener('DOMContentLoaded', function() {
    loadDashboardStats();
    initCharts();
    
    // Refresh button
    document.getElementById('refresh-stats-btn').addEventListener('click', function() {
        this.disabled = true;
        this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Refreshing...';
        
        loadDashboardStats().finally(() => {
            this.disabled = false;
            this.innerHTML = '<i class="fas fa-sync-alt"></i> Refresh';
        });
    });
    
    // Auto-refresh every 60 seconds
    setInterval(loadDashboardStats, 60000);
});

/**
 * Load dashboard statistics
 */
function loadDashboardStats() {
    return fetch('/api/admin/stats')
    .then(response => response.json())
    .then(data => {
        updateStatsCounters(data);
        updateCharts(data);
        updateRecentActivity(data.recent);
    })
    .catch(error => {
        console.error('Error loading dashboard stats:', error);
    });
}

/**
 * Update statistics counters
 */
function updateStatsCounters(data) {
    document.getElementById('total-videos').textContent = data.general.total_videos.toLocaleString();
    document.getElementById('total-views').textContent = data.general.total_views.toLocaleString();
    document.getElementById('total-likes').textContent = data.general.total_likes.toLocaleString();
    document.getElementById('pending-queue').textContent = data.queue.pending.toLocaleString();
}

/**
 * Initialize charts
 */
function initCharts() {
    // Category Chart
    const categoryCtx = document.getElementById('categoryChart').getContext('2d');
    categoryChart = new Chart(categoryCtx, {
        type: 'doughnut',
        data: {
            labels: [],
            datasets: [{
                data: [],
                backgroundColor: [
                    '#FF6384',
                    '#36A2EB',
                    '#FFCE56',
                    '#4BC0C0',
                    '#9966FF',
                    '#FF9F40',
                    '#FF6384',
                    '#C9CBCF'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#fff'
                    }
                }
            }
        }
    });
    
    // Queue Chart
    const queueCtx = document.getElementById('queueChart').getContext('2d');
    queueChart = new Chart(queueCtx, {
        type: 'bar',
        data: {
            labels: ['Pending', 'Processing', 'Completed', 'Failed'],
            datasets: [{
                label: 'Queue Items',
                data: [0, 0, 0, 0],
                backgroundColor: [
                    '#FFC107',
                    '#17A2B8',
                    '#28A745',
                    '#DC3545'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: '#fff'
                    }
                },
                x: {
                    ticks: {
                        color: '#fff'
                    }
                }
            }
        }
    });
}

/**
 * Update charts with new data
 */
function updateCharts(data) {
    // Update category chart
    if (data.categories && data.categories.length > 0) {
        categoryChart.data.labels = data.categories.map(cat => cat.name);
        categoryChart.data.datasets[0].data = data.categories.map(cat => cat.count);
        categoryChart.update();
    }
    
    // Update queue chart
    if (data.queue) {
        queueChart.data.datasets[0].data = [
            data.queue.pending || 0,
            data.queue.processing || 0,
            data.queue.completed || 0,
            data.queue.failed || 0
        ];
        queueChart.update();
    }
}

/**
 * Update recent activity
 */
function updateRecentActivity(recentData) {
    const activityList = document.getElementById('activity-list');
    activityList.innerHTML = '';
    
    if (recentData && recentData.videos) {
        recentData.videos.forEach(video => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${new Date(video.created_at).toLocaleString()}</td>
                <td>Video Added</td>
                <td>${video.title}</td>
            `;
            activityList.appendChild(row);
        });
    }
    
    if (recentData && recentData.queue) {
        recentData.queue.forEach(item => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${new Date(item.updated_at).toLocaleString()}</td>
                <td>Queue ${item.status}</td>
                <td>Source ID: ${item.source_id}</td>
            `;
            activityList.appendChild(row);
        });
    }
}
