// Dynamic field switching
    document.getElementById('itemCategory').addEventListener('change', function() {
      const category = this.value;
      document.querySelectorAll('.dynamic-fields').forEach(field => {
        field.classList.remove('active');
      });
      
      if (category === 'general' || category === 'jewelry' || category === 'wallet' || category === 'pet' || category === 'other') {
        document.getElementById('generalFields').classList.add('active');
      } else if (category === 'electronics') {
        document.getElementById('electronicsFields').classList.add('active');
      } else if (category === 'id') {
        document.getElementById('idFields').classList.add('active');
      }
    });

    // Image preview
    document.getElementById('imageUpload').addEventListener('change', function(e) {
      const container = document.getElementById('imagePreviewContainer');
      container.innerHTML = '';
      
      Array.from(e.target.files).forEach((file, index) => {
        const reader = new FileReader();
        reader.onload = function(event) {
          const preview = document.createElement('div');
          preview.className = 'image-preview';
          preview.innerHTML = `
            <img src="${event.target.result}" alt="Preview ${index + 1}">
            <button class="remove-image" onclick="removeImage(${index})">×</button>
          `;
          container.appendChild(preview);
        };
        reader.readAsDataURL(file);
      });
    });

    function removeImage(index) {
      const container = document.getElementById('imagePreviewContainer');
      const previews = container.querySelectorAll('.image-preview');
      if (previews[index]) {
        previews[index].remove();
      }
    }

    // Form submission
    document.getElementById('postItemForm').addEventListener('submit', function(e) {
      e.preventDefault();
      
      const category = document.getElementById('itemCategory').value;
      const location = document.getElementById('location').value;
      const dateFound = document.getElementById('dateFound').value;
      const contactMethod = document.getElementById('contactMethod').value;
      
      let previewHTML = `
        <div class="mb-3">
          <strong style="color: var(--accent-color);">Category:</strong>
          <span style="color: var(--default-color);"> ${category}</span>
        </div>
        <div class="mb-3">
          <strong style="color: var(--accent-color);">Location Found:</strong>
          <span style="color: var(--default-color);"> ${location}</span>
        </div>
        <div class="mb-3">
          <strong style="color: var(--accent-color);">Date Found:</strong>
          <span style="color: var(--default-color);"> ${dateFound}</span>
        </div>
        <div class="mb-3">
          <strong style="color: var(--accent-color);">Contact Method:</strong>
          <span style="color: var(--default-color);"> ${contactMethod}</span>
        </div>
      `;
      
      document.getElementById('previewContent').innerHTML = previewHTML;
      document.getElementById('previewCard').classList.add('active');
      
      // Scroll to preview
      document.getElementById('previewCard').scrollIntoView({ behavior: 'smooth', block: 'start' });
    });