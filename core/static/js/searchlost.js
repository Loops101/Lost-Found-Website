// searchlost.js - Lost & Found Search Page Functionality

// Global variables to store current item data
let currentItemData = {};

// Function to extract data from card element
function getCardData(buttonElement) {
  const card = buttonElement.closest('.item-card');
  return {
    id: card.dataset.id,
    ticket: card.dataset.ticket,
    name: card.dataset.name,
    category: card.dataset.category,
    location: card.dataset.location,
    date: card.dataset.date,
    description: card.dataset.description,
    color: card.dataset.color,
    brand: card.dataset.brand,
    finder: card.dataset.finder,
    finderEmail: card.dataset.finderEmail,
    finderPhone: card.dataset.finderPhone,
    contactMethod: card.dataset.contactMethod,
    image: card.dataset.image,
    docType: card.dataset.doctype,
    nameInitials: card.dataset.nameInitials,
    idLast4: card.dataset.idLast4,
    notes: card.dataset.notes
  };
}

// View details from card
function viewDetailsFromCard(buttonElement) {
  currentItemData = getCardData(buttonElement);
  viewDetails(currentItemData);
}

// Open claim modal from card
function openClaimModalFromCard(buttonElement) {
  currentItemData = getCardData(buttonElement);
  openClaimModal(currentItemData.ticket);
}

// View item details
function viewDetails(data) {
  // Set basic details
  document.getElementById('detailTitle').textContent = data.name;
  document.getElementById('detailCategory').textContent = data.category;
  document.getElementById('detailDate').textContent = data.date;
  document.getElementById('detailLocation').textContent = data.location;
  document.getElementById('detailFinder').textContent = data.finder;
  
  // Set image
  const imgEl = document.getElementById('detailImage');
  if (data.image) {
    imgEl.src = data.image;
  } else {
    imgEl.src = 'https://images.unsplash.com/photo-1584985429926-08867327d3a6?w=500';
  }
  
  // Hide all detail sections first
  document.getElementById('generalDetails').style.display = 'none';
  document.getElementById('idDetails').style.display = 'none';
  
  // Show appropriate details based on category
  if (data.category.toLowerCase().includes('id') || data.category.toLowerCase().includes('document')) {
    // ID Document
    document.getElementById('idDetails').style.display = 'block';
    document.getElementById('detailDocType').textContent = data.docType || 'N/A';
    document.getElementById('detailName').textContent = data.nameInitials || 'N/A';
    document.getElementById('detailIdNumber').textContent = data.idLast4 ? '****' + data.idLast4 : 'N/A';
    document.getElementById('detailIdNotes').textContent = data.notes || 'None';
  } else {
    // General Items
    document.getElementById('generalDetails').style.display = 'block';
    document.getElementById('detailColor').textContent = data.color || 'N/A';
    document.getElementById('detailDescription').textContent = data.description;
  }
  
  // Show modal
  const modal = new bootstrap.Modal(document.getElementById('detailsModal'));
  modal.show();
}

// Open claim modal
function openClaimModal(ticketNumber) {
  if (ticketNumber) {
    currentItemData.ticket = ticketNumber;
  }
  
  // Set item name in claim modal
  document.getElementById('claimItemName').textContent = currentItemData.name || 'this item';
  
  // Show modal
  const modal = new bootstrap.Modal(document.getElementById('claimModal'));
  modal.show();
}

// Close details and open claim modal
function closeDetailsAndOpenClaim() {
  // Close details modal
  const detailsModal = bootstrap.Modal.getInstance(document.getElementById('detailsModal'));
  if (detailsModal) {
    detailsModal.hide();
  }
  
  // Open claim modal after a short delay
  setTimeout(() => {
    openClaimModal(currentItemData.ticket);
  }, 300);
}

// Show contact information
function showContactInfo() {
  const contactMethod = currentItemData.contactMethod;
  const email = currentItemData.finderEmail;
  const phone = currentItemData.finderPhone;
  
  // Set finder name
  document.getElementById('contactFinderName').textContent = currentItemData.finder;
  
  // Show/hide email section based on contact method
  const emailSection = document.getElementById('emailSection');
  const phoneSection = document.getElementById('phoneSection');
  
  emailSection.style.display = 'none';
  phoneSection.style.display = 'none';
  
  if (contactMethod === 'email' || contactMethod === 'both') {
    if (email) {
      emailSection.style.display = 'block';
      const emailLink = document.getElementById('contactEmail');
      emailLink.textContent = email;
      emailLink.href = 'mailto:' + email;
    }
  }
  
  if (contactMethod === 'phone' || contactMethod === 'both') {
    if (phone) {
      phoneSection.style.display = 'block';
      const phoneLink = document.getElementById('contactPhone');
      phoneLink.textContent = phone;
      phoneLink.href = 'tel:' + phone;
    }
  }
  
  // Close claim modal
  const claimModal = bootstrap.Modal.getInstance(document.getElementById('claimModal'));
  if (claimModal) {
    claimModal.hide();
  }
  
  // Open contact modal after a short delay
  setTimeout(() => {
    const contactModal = new bootstrap.Modal(document.getElementById('contactModal'));
    contactModal.show();
  }, 300);
}

// Open messaging/chat widget
function openMessaging() {
  // Close claim modal
  const claimModal = bootstrap.Modal.getInstance(document.getElementById('claimModal'));
  if (claimModal) {
    claimModal.hide();
  }
  
  // Set finder name in chat
  document.getElementById('chatFinderName').textContent = currentItemData.finder;
  
  // Show chat widget after modal closes
  setTimeout(() => {
    document.getElementById('chatWidget').style.display = 'flex';
  }, 300);
}

// Close chat widget
function closeChat() {
  document.getElementById('chatWidget').style.display = 'none';
}

// Send message in chat
function sendMessage() {
  const input = document.getElementById('chatInput');
  const message = input.value.trim();
  
  if (message === '') return;
  
  // Create message element
  const chatBody = document.getElementById('chatBody');
  const messageEl = document.createElement('div');
  messageEl.className = 'chat-message sent';
  messageEl.innerHTML = `
    <div class="chat-message-content">
      <p style="margin: 0;">${message}</p>
      <small style="opacity: 0.7; font-size: 11px;">${new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</small>
    </div>
  `;
  
  chatBody.appendChild(messageEl);
  
  // Scroll to bottom
  chatBody.scrollTop = chatBody.scrollHeight;
  
  // Clear input
  input.value = '';
  
  // TODO: Send message to backend via AJAX
  // This is where you'd integrate with your Django messaging system
}