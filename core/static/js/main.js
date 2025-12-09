(function() {
  "use strict";

  // =========================
  // Helper Functions
  // =========================

  // Toggle body scrolled class
  function toggleScrolled() {
    const body = document.body;
    const header = document.querySelector('#header');
    if (!header.classList.contains('scroll-up-sticky') && !header.classList.contains('sticky-top') && !header.classList.contains('fixed-top')) return;
    window.scrollY > 100 ? body.classList.add('scrolled') : body.classList.remove('scrolled');
  }

  // Toggle mobile navigation
  function toggleMobileNav() {
    const body = document.body;
    const btn = document.querySelector('.mobile-nav-toggle');
    if (!btn) return;
    body.classList.toggle('mobile-nav-active');
    btn.classList.toggle('bi-list');
    btn.classList.toggle('bi-x');
  }

  // Toggle scroll-top button
  function toggleScrollTop(scrollTop) {
    if (!scrollTop) return;
    window.scrollY > 100 ? scrollTop.classList.add('active') : scrollTop.classList.remove('active');
  }

  // Initialize AOS (animation on scroll)
  function aosInit() {
    if (typeof AOS !== 'undefined') {
      AOS.init({
        duration: 600,
        easing: 'ease-in-out',
        once: true,
        mirror: false
      });
    }
  }

  // Initialize Swiper sliders
  function initSwiper() {
    document.querySelectorAll(".init-swiper").forEach(swiperElement => {
      const config = JSON.parse(swiperElement.querySelector(".swiper-config").innerHTML.trim());
      if (swiperElement.classList.contains("swiper-tab")) {
        initSwiperWithCustomPagination(swiperElement, config);
      } else {
        new Swiper(swiperElement, config);
      }
    });
  }

  // Initialize Isotope layouts
  function initIsotopeLayouts() {
    document.querySelectorAll('.isotope-layout').forEach(isotopeItem => {
      const layout = isotopeItem.getAttribute('data-layout') ?? 'masonry';
      const filter = isotopeItem.getAttribute('data-default-filter') ?? '*';
      const sort = isotopeItem.getAttribute('data-sort') ?? 'original-order';
      let isoInstance;

      imagesLoaded(isotopeItem.querySelector('.isotope-container'), () => {
        isoInstance = new Isotope(isotopeItem.querySelector('.isotope-container'), {
          itemSelector: '.isotope-item',
          layoutMode: layout,
          filter: filter,
          sortBy: sort
        });
      });

      isotopeItem.querySelectorAll('.isotope-filters li').forEach(filterBtn => {
        filterBtn.addEventListener('click', () => {
          isotopeItem.querySelector('.isotope-filters .filter-active').classList.remove('filter-active');
          filterBtn.classList.add('filter-active');
          isoInstance.arrange({ filter: filterBtn.getAttribute('data-filter') });
          aosInit();
        });
      });
    });
  }

  // Initialize FAQ toggles
  function initFaqToggles() {
    document.querySelectorAll('.faq-item h3, .faq-item .faq-toggle, .faq-item .faq-header').forEach(faqItem => {
      faqItem.addEventListener('click', () => {
        faqItem.parentNode.classList.toggle('faq-active');
      });
    });
  }

  // Initialize panels
  function initPanels() {
    const panels = document.querySelectorAll('.panel');
    panels.forEach(panel => {
      panel.addEventListener('click', () => {
        panels.forEach(p => p.classList.remove('active'));
        panel.classList.add('active');
      });
    });
  }

  // Scrollspy for navmenu
  function navmenuScrollspy() {
    const links = document.querySelectorAll('.navmenu a');
    links.forEach(link => {
      if (!link.hash) return;
      const section = document.querySelector(link.hash);
      if (!section) return;
      const position = window.scrollY + 200;
      if (position >= section.offsetTop && position <= (section.offsetTop + section.offsetHeight)) {
        document.querySelectorAll('.navmenu a.active').forEach(l => l.classList.remove('active'));
        link.classList.add('active');
      } else {
        link.classList.remove('active');
      }
    });
  }

  // =========================
  // Event Bindings
  // =========================

  window.addEventListener('scroll', toggleScrolled);
  window.addEventListener('load', toggleScrolled);

  const mobileNavBtn = document.querySelector('.mobile-nav-toggle');
  if (mobileNavBtn) mobileNavBtn.addEventListener('click', toggleMobileNav);

  document.querySelectorAll('#navmenu a').forEach(a => {
    a.addEventListener('click', () => {
      if (document.querySelector('.mobile-nav-active')) toggleMobileNav();
    });
  });

  const preloader = document.querySelector('#preloader');
  if (preloader) window.addEventListener('load', () => preloader.remove());

  const scrollTopBtn = document.querySelector('.scroll-top');
  if (scrollTopBtn) {
    scrollTopBtn.addEventListener('click', e => {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  window.addEventListener('scroll', () => toggleScrollTop(scrollTopBtn));
  window.addEventListener('load', () => toggleScrollTop(scrollTopBtn));

  window.addEventListener('load', aosInit);
  window.addEventListener('load', initSwiper);
  window.addEventListener('load', initIsotopeLayouts);
  window.addEventListener('load', initFaqToggles);
  window.addEventListener('load', initPanels);
  window.addEventListener('load', navmenuScrollspy);
  document.addEventListener('scroll', navmenuScrollspy);

  // Correct scrolling position for hash links
  window.addEventListener('load', () => {
    if (window.location.hash) {
      const section = document.querySelector(window.location.hash);
      if (section) {
        setTimeout(() => {
          const scrollMarginTop = parseInt(getComputedStyle(section).scrollMarginTop) || 0;
          window.scrollTo({ top: section.offsetTop - scrollMarginTop, behavior: 'smooth' });
        }, 100);
      }
    }
  });

  // Initialize GLightbox & PureCounter
  if (typeof GLightbox !== 'undefined') GLightbox({ selector: '.glightbox' });
  if (typeof PureCounter !== 'undefined') new PureCounter();

})();

// =========================
// Global Functions for Authentication
// =========================

function switchAuthTab(tab, event) {
  if (event) {
    event.preventDefault();
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
  }

  document.querySelectorAll('.auth-form').forEach(form => form.classList.remove('active'));
  
  if (tab === 'login') {
    document.getElementById('loginForm').classList.add('active');
  } else {
    document.getElementById('registerForm').classList.add('active');
  }
}

function toggleAuthPassword(fieldId, event) {
  if (event) event.preventDefault();
  
  const field = document.getElementById(fieldId);
  if (!field) return;
  
  const button = field.parentElement.querySelector('.password-toggle');
  const icon = button ? button.querySelector('i') : null;
  
  if (field.type === 'password') {
    field.type = 'text';
    if (icon) {
      icon.classList.remove('bi-eye');
      icon.classList.add('bi-eye-slash');
    }
  } else {
    field.type = 'password';
    if (icon) {
      icon.classList.remove('bi-eye-slash');
      icon.classList.add('bi-eye');
    }
  }
}

function checkPasswordStrength(password) {
  const strengthIndicator = document.getElementById('passwordStrength');
  const strengthBar = document.getElementById('strengthBar');
  if (!strengthIndicator || !strengthBar) return;

  if (password.length === 0) {
    strengthIndicator.classList.remove('active');
    return;
  }

  strengthIndicator.classList.add('active');

  let strength = 0;
  if (password.length >= 8) strength++;
  if (/[a-z]/.test(password) && /[A-Z]/.test(password)) strength++;
  if (/\d/.test(password)) strength++;
  if (/[^a-zA-Z\d]/.test(password)) strength++;

  strengthBar.className = 'password-strength-bar';
  if (strength <= 2) strengthBar.classList.add('weak');
  else if (strength === 3) strengthBar.classList.add('medium');
  else strengthBar.classList.add('strong');
}

// =========================
// Post/Report Item Functions
// =========================

function removeImage(index) {
  const container = document.getElementById('imagePreviewContainer');
  if (!container) return;
  
  const previews = container.querySelectorAll('.image-preview');
  if (previews[index]) previews[index].remove();
}

// =========================
// Search/Browse Functions
// =========================

function toggleAdvancedFilters() {
  const filters = document.getElementById('advancedFilters');
  const toggleButton = document.querySelector('.toggle-filters');
  
  if (filters) {
    filters.classList.toggle('show');
    
    if (toggleButton) {
      const icon = toggleButton.querySelector('i');
      if (icon) {
        if (filters.classList.contains('show')) {
          icon.classList.remove('bi-chevron-down');
          icon.classList.add('bi-chevron-up');
        } else {
          icon.classList.remove('bi-chevron-up');
          icon.classList.add('bi-chevron-down');
        }
      }
    }
  }
}

// Item Details Modal Functions
let currentItemType = '';
let isVerified = false;

// Correct verification data (example - will be replaced by backend)
const correctData = {
  name: 'Jane Doe',
  idNumber: '12345678',
  dob: '1995-06-15'
};

function viewDetails1() {
  openDetailsModal(
    'iPhone 13 Pro - Blue',
    'https://images.unsplash.com/photo-1585386959984-a4155224a1ad?w=400',
    'Electronics',
    'Westlands, Nairobi',
    'Dec 5, 2025',
    'electronics',
    {
      brand: 'Apple iPhone 13 Pro',
      color: 'Blue',
      serial: '****3456',
      description: 'Blue iPhone 13 Pro with a cracked screen protector. Has a black case with initials "JD".'
    },
    'Sarah M.'
  );
}

function viewDetails2() {
  openDetailsModal(
    'Brown Leather Wallet',
    'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400',
    'Wallet',
    'CBD, Nairobi',
    'Dec 4, 2025',
    'general',
    {
      color: 'Brown',
      description: 'Brown leather wallet found near bus stop. Contains ID and some cards. Has a zipper pocket.'
    },
    'John K.'
  );
}

function viewDetails3() {
  openDetailsModal(
    'Car Keys with Remote',
    'https://images.unsplash.com/photo-1491637639811-60e2756cc1c7?w=400',
    'General Item',
    'Kilimani',
    'Dec 3, 2025',
    'general',
    {
      color: 'Silver with blue keychain',
      description: 'Toyota car keys with blue keychain. Found in parking lot near entrance.'
    },
    'Mike T.'
  );
}

function viewDetails4() {
  openDetailsModal(
    'Black Backpack',
    'https://images.unsplash.com/photo-1622560480654-d96214fdc887?w=400',
    'General Item',
    'Sarit Centre',
    'Dec 2, 2025',
    'general',
    {
      color: 'Black',
      description: 'Black North Face backpack with laptop inside. Found at food court. Has university stickers.'
    },
    'Grace W.'
  );
}

function viewDetails5() {
  openDetailsModal(
    'Silver Watch',
    'https://images.unsplash.com/photo-1605192704979-2bb15327c206?w=400',
    'Jewelry',
    'Karen',
    'Dec 1, 2025',
    'general',
    {
      color: 'Silver',
      description: 'Silver Casio watch with date function. Found near gym entrance. Slightly scratched.'
    },
    'David L.'
  );
}

function viewDetails6() {
  openDetailsModal(
    'National ID Card',
    'https://images.unsplash.com/photo-1571715268998-d6e79bed5fc9?w=500',
    'ID Document',
    'UoN Campus',
    'Nov 30, 2025',
    'id',
    {
      docType: 'National ID Card',
      name: 'J. D.',
      fullName: 'Jane Doe',
      idNumber: '********6789',
      fullIdNumber: '123456789',
      dob: '1995-06-15',
      notes: 'Found near library entrance. Owner must verify full details for collection.'
    },
    'Emma N.'
  );
}

function openDetailsModal(title, image, category, location, date, type, details, finder) {
  currentItemType = type;
  isVerified = false;
  
  // Reset UI
  const verifyPanel = document.getElementById('verifyPanel');
  const verifyMessage = document.getElementById('verifyMessage');
  const verifyName = document.getElementById('verifyName');
  const verifyIdNumber = document.getElementById('verifyIdNumber');
  const verifyDOB = document.getElementById('verifyDOB');
  
  if (verifyPanel) {
    verifyPanel.classList.remove('active');
    verifyPanel.style.display = 'none';
  }
  if (verifyMessage) verifyMessage.className = 'verify-message';
  if (verifyName) verifyName.value = '';
  if (verifyIdNumber) verifyIdNumber.value = '';
  if (verifyDOB) verifyDOB.value = '';
  
  // Hide all buttons initially
  const regularClaimBtn = document.getElementById('regularClaimBtn');
  const verifyBtn = document.getElementById('verifyBtn');
  const verifiedClaimBtn = document.getElementById('verifiedClaimBtn');
  
  if (regularClaimBtn) regularClaimBtn.style.display = 'none';
  if (verifyBtn) verifyBtn.style.display = 'none';
  if (verifiedClaimBtn) verifiedClaimBtn.style.display = 'none';
  
  // Set common details
  const detailTitle = document.getElementById('detailTitle');
  const detailImage = document.getElementById('detailImage');
  const detailCategory = document.getElementById('detailCategory');
  const detailLocation = document.getElementById('detailLocation');
  const detailDate = document.getElementById('detailDate');
  const detailFinder = document.getElementById('detailFinder');
  
  if (detailTitle) detailTitle.textContent = title;
  if (detailImage) detailImage.src = image;
  if (detailCategory) detailCategory.textContent = category;
  if (detailLocation) detailLocation.textContent = location;
  if (detailDate) detailDate.textContent = date;
  if (detailFinder) detailFinder.textContent = finder;

  // Manage image blur for ID documents
  const imgContainer = document.getElementById('imageContainer');
  if (type === 'id' && detailImage && imgContainer) {
    detailImage.classList.add('blurred');
    imgContainer.classList.add('id-card-overlay');
  } else if (detailImage && imgContainer) {
    detailImage.classList.remove('blurred');
    imgContainer.classList.remove('id-card-overlay');
  }

  // Hide all detail sections
  const generalDetails = document.getElementById('generalDetails');
  const electronicsDetails = document.getElementById('electronicsDetails');
  const idDetails = document.getElementById('idDetails');
  
  if (generalDetails) generalDetails.style.display = 'none';
  if (electronicsDetails) electronicsDetails.style.display = 'none';
  if (idDetails) idDetails.style.display = 'none';

  // Show relevant section based on type
  if (type === 'general') {
    if (generalDetails) {
      generalDetails.style.display = 'block';
      const detailColor = document.getElementById('detailColor');
      const detailDescription = document.getElementById('detailDescription');
      if (detailColor) detailColor.textContent = details.color;
      if (detailDescription) detailDescription.textContent = details.description;
    }
    if (regularClaimBtn) regularClaimBtn.style.display = 'block';
    
  } else if (type === 'electronics') {
    if (electronicsDetails) {
      electronicsDetails.style.display = 'block';
      const detailBrand = document.getElementById('detailBrand');
      const detailElectronicsColor = document.getElementById('detailElectronicsColor');
      const detailSerial = document.getElementById('detailSerial');
      const detailElectronicsDescription = document.getElementById('detailElectronicsDescription');
      
      if (detailBrand) detailBrand.textContent = details.brand;
      if (detailElectronicsColor) detailElectronicsColor.textContent = details.color;
      if (detailSerial) detailSerial.textContent = details.serial;
      if (detailElectronicsDescription) detailElectronicsDescription.textContent = details.description;
    }
    if (regularClaimBtn) regularClaimBtn.style.display = 'block';
    
  } else if (type === 'id') {
    if (idDetails) {
      idDetails.style.display = 'block';
      const detailDocType = document.getElementById('detailDocType');
      const detailName = document.getElementById('detailName');
      const detailIdNumber = document.getElementById('detailIdNumber');
      const detailIdNotes = document.getElementById('detailIdNotes');
      
      if (detailDocType) detailDocType.textContent = details.docType;
      if (detailName) detailName.textContent = details.name;
      if (detailIdNumber) detailIdNumber.textContent = details.idNumber;
      if (detailIdNotes) detailIdNotes.textContent = details.notes;
    }
    
    // Blur the content and show verify button
    const detailContentWrapper = document.getElementById('detailContentWrapper');
    if (detailContentWrapper) detailContentWrapper.classList.add('blurred');
    if (verifyBtn) verifyBtn.style.display = 'block';
    
    // Store full details for verification
    window.idFullDetails = details;
  }

  // Show modal
  const modalElement = document.getElementById('detailsModal');
  if (modalElement && typeof bootstrap !== 'undefined') {
    const modal = new bootstrap.Modal(modalElement);
    modal.show();
  }
}

function showVerifyPanel() {
  const verifyPanel = document.getElementById('verifyPanel');
  const verifyBtn = document.getElementById('verifyBtn');
  
  if (verifyPanel) {
    verifyPanel.classList.add('active');
    verifyPanel.style.display = 'block';
  }
  if (verifyBtn) verifyBtn.style.display = 'none';
}

function verifyIdentity() {
  const verifyName = document.getElementById('verifyName');
  const verifyIdNumber = document.getElementById('verifyIdNumber');
  const verifyDOB = document.getElementById('verifyDOB');
  const messageEl = document.getElementById('verifyMessage');
  
  if (!verifyName || !verifyIdNumber || !verifyDOB || !messageEl) return;
  
  const name = verifyName.value.trim();
  const idNumber = verifyIdNumber.value.trim();
  const dob = verifyDOB.value;

  // Validate inputs
  if (!name || !idNumber || !dob) {
    messageEl.textContent = '❌ Please fill in all fields.';
    messageEl.className = 'verify-message error';
    return;
  }

  // Check if details match
  if (name.toLowerCase() === correctData.name.toLowerCase() && 
      idNumber === correctData.idNumber && 
      dob === correctData.dob) {
    
    // Success - reveal details
    messageEl.textContent = '✅ Identity verified successfully!';
    messageEl.className = 'verify-message success';
    
    setTimeout(() => {
      isVerified = true;
      
      // Remove blur from image and content
      const detailImage = document.getElementById('detailImage');
      const imgContainer = document.getElementById('imageContainer');
      const detailContentWrapper = document.getElementById('detailContentWrapper');
      
      if (detailImage) detailImage.classList.remove('blurred');
      if (imgContainer) imgContainer.classList.remove('id-card-overlay');
      if (detailContentWrapper) detailContentWrapper.classList.remove('blurred');
      
      // Update ID details with full information
      const details = window.idFullDetails;
      if (details) {
        const detailName = document.getElementById('detailName');
        const detailIdNumber = document.getElementById('detailIdNumber');
        
        if (detailName) detailName.textContent = details.fullName;
        if (detailIdNumber) detailIdNumber.textContent = details.fullIdNumber;
      }
      
      // Hide verify panel and show verified claim button
      const verifyPanel = document.getElementById('verifyPanel');
      const verifiedClaimBtn = document.getElementById('verifiedClaimBtn');
      
      if (verifyPanel) {
        verifyPanel.classList.remove('active');
        verifyPanel.style.display = 'none';
      }
      if (verifiedClaimBtn) verifiedClaimBtn.style.display = 'block';
    }, 1500);
    
  } else {
    // Failed verification
    messageEl.textContent = '❌ Details do not match. Please verify your information.';
    messageEl.className = 'verify-message error';
  }
}

function openClaimModal() {
  // Close details modal if open
  const detailsModalEl = document.getElementById('detailsModal');
  if (detailsModalEl && typeof bootstrap !== 'undefined') {
    const detailsModal = bootstrap.Modal.getInstance(detailsModalEl);
    if (detailsModal) detailsModal.hide();
  }
  
  // Open claim modal
  const claimModalEl = document.getElementById('claimModal');
  if (claimModalEl && typeof bootstrap !== 'undefined') {
    const modal = new bootstrap.Modal(claimModalEl);
    modal.show();
  }
}

function startChat() {
  const claimModalEl = document.getElementById('claimModal');
  if (claimModalEl && typeof bootstrap !== 'undefined') {
    const modal = bootstrap.Modal.getInstance(claimModalEl);
    if (modal) modal.hide();
  }
  
  const chatWidget = document.getElementById('chatWidget');
  if (chatWidget) chatWidget.classList.add('active');
}

function closeChat() {
  const chatWidget = document.getElementById('chatWidget');
  if (chatWidget) chatWidget.classList.remove('active');
}

function sendMessage() {
  const input = document.getElementById('chatInput');
  const chatBody = document.getElementById('chatBody');
  
  if (!input || !chatBody) return;
  
  const message = input.value.trim();
  
  if (message) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'chat-message sent';
    messageDiv.innerHTML = `
      <div class="chat-message-content">
        <p style="margin: 0;">${message}</p>
        <small style="opacity: 0.7; font-size: 11px;">Just now</small>
      </div>
    `;
    chatBody.appendChild(messageDiv);
    chatBody.scrollTop = chatBody.scrollHeight;
    input.value = '';
  }
}

// =========================
// DOMContentLoaded for Forms & Dynamic Content
// =========================

document.addEventListener("DOMContentLoaded", function () {

  // Dynamic field switching for category selection
  const itemCategory = document.getElementById('itemCategory');
  if (itemCategory) {
    itemCategory.addEventListener('change', function () {
      document.querySelectorAll('.dynamic-fields').forEach(f => {
        f.classList.remove('active');
        f.style.display = 'none';
      });
      
      const category = this.value;
      const categoryText = this.options[this.selectedIndex].text.toLowerCase();
      
      if (categoryText.includes('electronics') || categoryText.includes('phone') || categoryText.includes('laptop')) {
        const electronicsFields = document.getElementById('electronicsFields');
        if (electronicsFields) {
          electronicsFields.classList.add('active');
          electronicsFields.style.display = 'block';
        }
      } else if (categoryText.includes('id') || categoryText.includes('document')) {
        const idFields = document.getElementById('idFields');
        if (idFields) {
          idFields.classList.add('active');
          idFields.style.display = 'block';
        }
      } else {
        const generalFields = document.getElementById('generalFields');
        if (generalFields) {
          generalFields.classList.add('active');
          generalFields.style.display = 'block';
        }
      }
    });
    
    // Trigger initial change
    itemCategory.dispatchEvent(new Event('change'));
  }

  // Image preview for multiple image inputs
  const imageInputs = ['imageUpload', 'id_image1', 'id_image2', 'id_image3'];
  imageInputs.forEach(inputId => {
    const imageUpload = document.getElementById(inputId);
    if (imageUpload) {
      imageUpload.addEventListener('change', function (e) {
        const container = document.getElementById('imagePreviewContainer');
        if (!container) return;
        
        container.innerHTML = '';
        Array.from(e.target.files).forEach((file, index) => {
          if (!file.type.startsWith('image/')) return;
          
          const reader = new FileReader();
          reader.onload = function (event) {
            const preview = document.createElement('div');
            preview.className = 'image-preview';
            preview.innerHTML = `
              <img src="${event.target.result}" alt="Preview ${index + 1}">
              <button type="button" class="remove-image" onclick="removeImage(${index})">×</button>
            `;
            container.appendChild(preview);
          };
          reader.readAsDataURL(file);
        });
      });
    }
  });

  // Chat input enter key
  const chatInput = document.getElementById('chatInput');
  if (chatInput) {
    chatInput.addEventListener('keypress', function(e) {
      if (e.key === 'Enter') {
        e.preventDefault();
        sendMessage();
      }
    });
  }

});