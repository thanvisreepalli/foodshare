/**
 * FoodShare - Main JavaScript File
 * Handles responsive sidebar, image previews, flash auto-dismiss,
 * filter interactions, modals, and dynamic UI elements.
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Mobile Sidebar Toggle
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.querySelector('.sidebar');
  const overlay = document.querySelector('.sidebar-overlay');

  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', function () {
      sidebar.classList.toggle('show');
      if (overlay) overlay.classList.toggle('active');
    });
  }

  if (overlay) {
    overlay.addEventListener('click', function () {
      sidebar.classList.remove('show');
      overlay.classList.remove('active');
    });
  }

  // 2. Image Upload Preview
  const imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');
  imageInputs.forEach(input => {
    input.addEventListener('change', function () {
      const previewContainer = document.getElementById(this.dataset.preview || 'imagePreviewContainer');
      const previewImg = document.getElementById(this.dataset.previewImg || 'imagePreview');
      if (this.files && this.files[0] && previewImg) {
        const reader = new FileReader();
        reader.onload = function (e) {
          previewImg.src = e.target.result;
          if (previewContainer) previewContainer.style.display = 'block';
        };
        reader.readAsDataURL(this.files[0]);
      }
    });
  });

  // 3. Flash Messages Auto-Dismiss
  const flashAlerts = document.querySelectorAll('.flash-container .alert');
  flashAlerts.forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 5000);
  });

  // 4. Live Food Search & Filter (client-side card filtering if on listing page)
  const searchInput = document.getElementById('liveSearchInput');
  if (searchInput) {
    searchInput.addEventListener('input', function () {
      const query = this.value.toLowerCase().trim();
      const cards = document.querySelectorAll('.food-item-card');
      cards.forEach(card => {
        const title = card.getAttribute('data-title') || '';
        const category = card.getAttribute('data-category') || '';
        const city = card.getAttribute('data-city') || '';
        const match = title.includes(query) || category.includes(query) || city.includes(query);
        card.style.display = match ? '' : 'none';
      });
    });
  }

  // 5. Star Rating Selector
  const starLabels = document.querySelectorAll('.star-rating label');
  starLabels.forEach(label => {
    label.addEventListener('mouseover', function () {
      const rating = this.getAttribute('data-value');
      highlightStars(rating);
    });
    label.addEventListener('click', function () {
      const radio = document.getElementById('star' + this.getAttribute('data-value'));
      if (radio) radio.checked = true;
    });
  });

  function highlightStars(val) {
    document.querySelectorAll('.star-rating label i').forEach((icon, idx) => {
      if (idx < val) {
        icon.className = 'bi bi-star-fill text-warning';
      } else {
        icon.className = 'bi bi-star text-muted';
      }
    });
  }

  // 6. Navbar shadow on scroll
  window.addEventListener('scroll', function () {
    const nav = document.querySelector('.navbar');
    if (nav) {
      if (window.scrollY > 20) {
        nav.classList.add('shadow-scroll');
      } else {
        nav.classList.remove('shadow-scroll');
      }
    }
  });

  // 7. Interactive counter animation on landing page stats
  const counters = document.querySelectorAll('.counter-value');
  if (counters.length > 0 && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries, obs) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const el = entry.target;
          const target = parseInt(el.getAttribute('data-target') || '0', 10);
          let current = 0;
          const increment = Math.ceil(target / 40) || 1;
          const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
              el.textContent = target.toLocaleString();
              clearInterval(timer);
            } else {
              el.textContent = current.toLocaleString();
            }
          }, 30);
          obs.unobserve(el);
        }
      });
    }, { threshold: 0.3 });

    counters.forEach(c => observer.observe(c));
  }
});
