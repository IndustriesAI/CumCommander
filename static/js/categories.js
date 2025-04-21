document.addEventListener('DOMContentLoaded', function() {
    // Load categories
    loadCategories();
    
    // Add category button
    document.getElementById('add-category-btn').addEventListener('click', function() {
        // Reset form
        document.getElementById('category-id').value = '';
        document.getElementById('category-name').value = '';
        document.getElementById('category-slug').value = '';
        document.getElementById('category-description').value = '';
        document.getElementById('category-is-active').checked = true;
        
        // Update modal title and show create button
        document.getElementById('categoryModalLabel').textContent = 'Add Category';
        document.getElementById('delete-category-btn').style.display = 'none';
        
        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('categoryModal'));
        modal.show();
    });
    
    // Save category button
    document.getElementById('save-category-btn').addEventListener('click', saveCategory);
    
    // Delete category button (in edit modal)
    document.getElementById('delete-category-btn').addEventListener('click', function() {
        const categoryId = document.getElementById('category-id').value;
        const categoryName = document.getElementById('category-name').value;
        
        document.getElementById('delete-category-name').textContent = categoryName;
        
        // Hide edit modal
        const editModal = bootstrap.Modal.getInstance(document.getElementById('categoryModal'));
        editModal.hide();
        
        // Check if category has videos
        fetch(`/api/admin/categories`)
            .then(response => response.json())
            .then(data => {
                const category = data.categories.find(cat => cat.id == categoryId);
                
                if (category && category.video_count > 0) {
                    // Cannot delete category with videos
                    document.getElementById('delete-category-warning').classList.remove('d-none');
                    document.getElementById('delete-video-count').textContent = category.video_count;
                    document.getElementById('confirm-delete-category-btn').classList.add('disabled');
                } else {
                    // Can delete
                    document.getElementById('delete-category-warning').classList.add('d-none');
                    document.getElementById('confirm-delete-category-btn').classList.remove('disabled');
                }
                
                // Show delete confirmation modal
                const deleteModal = new bootstrap.Modal(document.getElementById('deleteCategoryModal'));
                deleteModal.show();
            })
            .catch(error => {
                console.error('Error checking category:', error);
                
                // Show delete confirmation modal anyway
                const deleteModal = new bootstrap.Modal(document.getElementById('deleteCategoryModal'));
                deleteModal.show();
            });
    });
    
    // Confirm delete category button
    document.getElementById('confirm-delete-category-btn').addEventListener('click', function() {
        if (this.classList.contains('disabled')) return;
        
        const categoryId = document.getElementById('category-id').value;
        deleteCategory(categoryId);
    });
    
    /**
     * Load categories from API
     */
    function loadCategories() {
        const categoriesTable = document.getElementById('categories-table');
        categoriesTable.innerHTML = `
            <tr>
                <td colspan="7" class="text-center py-4">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <p class="mt-2">Loading categories...</p>
                </td>
            </tr>
        `;
        
        fetch('/api/admin/categories')
            .then(response => response.json())
            .then(data => {
                displayCategories(data.categories);
            })
            .catch(error => {
                categoriesTable.innerHTML = `
                    <tr>
                        <td colspan="7" class="text-center text-danger">
                            <i class="fas fa-exclamation-circle fa-2x mb-3"></i>
                            <p>Error loading categories: ${error.message}</p>
                        </td>
                    </tr>
                `;
            });
    }
    
    /**
     * Display categories in the table
     */
    function displayCategories(categories) {
        const categoriesTable = document.getElementById('categories-table');
        
        if (!categories || categories.length === 0) {
            categoriesTable.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center py-4">
                        <i class="fas fa-folder-open fa-2x mb-3"></i>
                        <p>No categories found</p>
                    </td>
                </tr>
            `;
            return;
        }
        
        let html = '';
        
        categories.forEach(category => {
            const statusBadge = category.is_active 
                ? '<span class="badge bg-success">Active</span>' 
                : '<span class="badge bg-danger">Inactive</span>';
            
            const createdDate = new Date(category.created_at).toLocaleDateString();
            
            html += `
                <tr>
                    <td>${category.id}</td>
                    <td>${category.name}</td>
                    <td>${category.slug}</td>
                    <td>${category.video_count}</td>
                    <td>${statusBadge}</td>
                    <td>${createdDate}</td>
                    <td>
                        <button type="button" class="btn btn-sm btn-primary edit-category-btn" data-category-id="${category.id}" title="Edit">
                            <i class="fas fa-edit"></i>
                        </button>
                    </td>
                </tr>
            `;
        });
        
        categoriesTable.innerHTML = html;
        
        // Add event listeners to edit buttons
        document.querySelectorAll('.edit-category-btn').forEach(button => {
            button.addEventListener('click', function() {
                const categoryId = this.getAttribute('data-category-id');
                openEditModal(categoryId);
            });
        });
    }
    
    /**
     * Open edit modal for a category
     */
    function openEditModal(categoryId) {
        fetch('/api/admin/categories')
            .then(response => response.json())
            .then(data => {
                const category = data.categories.find(cat => cat.id == categoryId);
                
                if (!category) {
                    throw new Error('Category not found');
                }
                
                // Populate form fields
                document.getElementById('category-id').value = category.id;
                document.getElementById('category-name').value = category.name;
                document.getElementById('category-slug').value = category.slug;
                document.getElementById('category-description').value = category.description || '';
                document.getElementById('category-is-active').checked = category.is_active;
                
                // Update modal title and show delete button
                document.getElementById('categoryModalLabel').textContent = 'Edit Category';
                document.getElementById('delete-category-btn').style.display = '';
                
                // Show modal
                const modal = new bootstrap.Modal(document.getElementById('categoryModal'));
                modal.show();
            })
            .catch(error => {
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        Error loading category: ${error.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
            });
    }
    
    /**
     * Save category (create or update)
     */
    function saveCategory() {
        const categoryId = document.getElementById('category-id').value;
        const name = document.getElementById('category-name').value.trim();
        const slug = document.getElementById('category-slug').value.trim();
        const description = document.getElementById('category-description').value.trim();
        const isActive = document.getElementById('category-is-active').checked;
        
        // Validate required fields
        if (!name) {
            alert('Category name is required');
            return;
        }
        
        // Prepare data object
        const data = {
            name: name,
            slug: slug,
            description: description,
            is_active: isActive
        };
        
        if (categoryId) {
            // Update existing category
            fetch(`/api/admin/category/${categoryId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                // Hide modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('categoryModal'));
                modal.hide();
                
                // Show success message
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-success alert-dismissible fade show" role="alert">
                        Category updated successfully.
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
                
                // Reload categories
                loadCategories();
            })
            .catch(error => {
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        Error updating category: ${error.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
            });
        } else {
            // Create new category
            fetch('/api/admin/category', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                // Check for errors
                if (data.error) {
                    throw new Error(data.error);
                }
                
                // Hide modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('categoryModal'));
                modal.hide();
                
                // Show success message
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-success alert-dismissible fade show" role="alert">
                        Category created successfully.
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
                
                // Reload categories
                loadCategories();
            })
            .catch(error => {
                const alertContainer = document.getElementById('alert-container');
                alertContainer.innerHTML = `
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        Error creating category: ${error.message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                    </div>
                `;
            });
        }
    }
    
    /**
     * Delete a category
     */
    function deleteCategory(categoryId) {
        fetch(`/api/admin/category/${categoryId}`, {
            method: 'DELETE'
        })
        .then(response => response.json())
        .then(data => {
            // Check for errors
            if (data.error) {
                throw new Error(data.error);
            }
            
            // Hide modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('deleteCategoryModal'));
            modal.hide();
            
            // Show success message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-success alert-dismissible fade show" role="alert">
                    Category deleted successfully.
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
            
            // Reload categories
            loadCategories();
        })
        .catch(error => {
            // Hide confirmation modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('deleteCategoryModal'));
            modal.hide();
            
            // Show error message
            const alertContainer = document.getElementById('alert-container');
            alertContainer.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    Error deleting category: ${error.message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
            `;
        });
    }
});
