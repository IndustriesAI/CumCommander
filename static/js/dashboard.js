document.addEventListener('DOMContentLoaded', function() {
    // Load stats for dashboard
    loadDashboardStats();
    
    // Periodically refresh stats every 60 seconds
    setInterval(loadDashboardStats, 60000);
});

/**
 * Load dashboard statistics
 */
function loadDashboardStats() {
    fetch('/api/admin/stats')
    .then(response => response.json())
    .then(data => {
        updateStatsCounters(data);
        updateQueueStatus(data.queue);
        updateCategoryChart(data.categories.top);
    })
    .catch(error => {
        console.error('Error loading dashboard stats:', error);
    });
}

/**
 * Update statistics counters on dashboard
 */
function updateStatsCounters(data) {
    // Update video stats
    document.getElementById('total-videos').textContent = data.videos.total;
    document.getElementById('active-videos').textContent = data.videos.active;
    document.getElementById('featured-videos').textContent = data.videos.featured;
    document.getElementById('trending-videos').textContent = data.videos.trending;
    
    // Update category stats
    document.getElementById('total-categories').textContent = data.categories.total;
    document.getElementById('active-categories').textContent = data.categories.active;
    
    // Update queue stats
    document.getElementById('total-queue').textContent = data.queue.total;
    document.getElementById('pending-queue').textContent = data.queue.pending;
    document.getElementById('processing-queue').textContent = data.queue.processing;
    document.getElementById('completed-queue').textContent = data.queue.completed;
    document.getElementById('failed-queue').textContent = data.queue.failed;
}

/**
 * Update queue status chart
 */
function updateQueueStatus(queueData) {
    const ctx = document.getElementById('queue-chart');
    
    // Clear existing chart if it exists
    if (window.queueChart) {
        window.queueChart.destroy();
    }
    
    // Create new chart
    window.queueChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Pending', 'Processing', 'Completed', 'Failed'],
            datasets: [{
                data: [
                    queueData.pending,
                    queueData.processing,
                    queueData.completed,
                    queueData.failed
                ],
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
                        font: {
                            size: 12
                        }
                    }
                }
            }
        }
    });
}

/**
 * Update category chart
 */
function updateCategoryChart(categoriesData) {
    const ctx = document.getElementById('category-chart');
    
    const labels = categoriesData.map(cat => cat.name);
    const counts = categoriesData.map(cat => cat.count);
    
    // Clear existing chart if it exists
    if (window.categoryChart) {
        window.categoryChart.destroy();
    }
    
    // Create new chart
    window.categoryChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Videos per Category',
                data: counts,
                backgroundColor: '#6f42c1',
                borderColor: '#6610f2',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    precision: 0
                }
            }
        }
    });
}
