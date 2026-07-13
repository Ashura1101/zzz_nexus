/* ═══════════════════════════════════════════════════════════════
   ZZZ NEXUS — JAVASCRIPT ESPECÍFICO: CATÁLOGO
   ═══════════════════════════════════════════════════════════════ */

(function () {
  'use strict';

  const container = document.getElementById('catalog-main-container');
  if (!container) return;

  const editBtn = document.getElementById('toggle-edit-btn');
  const selectAllBtn = document.getElementById('select-all-btn');
  const grid = document.getElementById('agents-grid');
  const searchInput = document.getElementById('agent-search');

  let editMode = false;
  let isDragging = false;
  let dragSelectState = true;
  const touchedElements = new Set();

  // ── Búsqueda de agentes ──
  if (searchInput) {
    searchInput.addEventListener('keyup', function () {
      ZZZ.filterGrid(grid, searchInput, '.card', 'data-search-values');
      if (editMode) updateSelectAllButtonText();
    });
  }

  // ── Modo edición ──
  if (editBtn) {
    editBtn.addEventListener('click', function () {
      editMode = !editMode;
      const icon = editBtn.querySelector('i');
      const textSpan = editBtn.querySelector('span') || editBtn; // Por si no tuviera span, pero idealmente debe tenerlo
      
      if (editMode) {
        container.classList.add('edit-mode-active');
        editBtn.classList.add('active-mode');
        
        // Cambiamos el icono y asignamos el texto/clave traducidos
        if (icon) icon.className = "bi bi-x-circle";
        if (textSpan) {
          textSpan.setAttribute('data-i18n', 'Cancelar Edición');
          textSpan.textContent = window.i18n && typeof window.i18n.t === 'function' ? window.i18n.t('Cancelar Edición') : 'Cancelar Edición';
        }
        
        selectAllBtn.classList.add('visible');
        updateSelectAllButtonText();
      } else {
        container.classList.remove('edit-mode-active');
        editBtn.classList.remove('active-mode');
        
        if (icon) icon.className = "bi bi-gear";
        if (textSpan) {
          textSpan.setAttribute('data-i18n', 'Gestionar mi Inventario');
          textSpan.textContent = window.i18n && typeof window.i18n.t === 'function' ? window.i18n.t('Gestionar mi Inventario') : 'Gestionar mi Inventario';
        }
        
        selectAllBtn.classList.remove('visible');
      }
    });
  }

  // ── Seleccionar todo ──
  if (selectAllBtn) {
    selectAllBtn.addEventListener('click', function () {
      if (!editMode) return;
      
      const visibleCheckboxes = Array.from(grid.querySelectorAll('.card'))
        .filter(card => card.style.display !== 'none')
        .map(card => card.querySelector('.agent-checkbox'))
        .filter(cb => cb !== null);

      const allChecked = visibleCheckboxes.every(cb => cb.checked);
      
      visibleCheckboxes.forEach(cb => {
        cb.checked = !allChecked;
        const card = cb.closest('.card');
        updateCardVisualState(card, cb);
      });
      
      updateSelectAllButtonText();
    });
  }

  function updateSelectAllButtonText() {
    const visibleCheckboxes = Array.from(grid.querySelectorAll('.card'))
      .filter(card => card.style.display !== 'none')
      .map(card => card.querySelector('.agent-checkbox'))
      .filter(cb => cb !== null);

    const icon = selectAllBtn.querySelector('i');
    const textSpan = selectAllBtn.querySelector('span') || selectAllBtn;

    // Si no hay agentes o no están todos seleccionados
    const allChecked = visibleCheckboxes.length > 0 && visibleCheckboxes.every(cb => cb.checked);
    
    if (allChecked) {
      if (icon) icon.className = "bi bi-x-circle";
      if (textSpan) {
        textSpan.setAttribute('data-i18n', 'Deseleccionar Todo');
        textSpan.textContent = window.i18n && typeof window.i18n.t === 'function' ? window.i18n.t('Deseleccionar Todo') : 'Deseleccionar Todo';
      }
    } else {
      if (icon) icon.className = "bi bi-check2-all";
      if (textSpan) {
        textSpan.setAttribute('data-i18n', 'Seleccionar Todo');
        textSpan.textContent = window.i18n && typeof window.i18n.t === 'function' ? window.i18n.t('Seleccionar Todo') : 'Seleccionar Todo';
      }
    }
  }

  // ── Cambio de checkbox ──
  window.handleCheckboxChange = function (checkboxElement) {
    if (!editMode) return;
    const cardElement = checkboxElement.closest('.card');
    updateCardVisualState(cardElement, checkboxElement);
    updateSelectAllButtonText();
  };

  function updateCardVisualState(cardElement, checkboxElement) {
    const badge = cardElement.querySelector('.status-badge');
    if (checkboxElement.checked) {
      cardElement.classList.remove('not-owned');
      if (badge) badge.innerText = window.i18n.t('En propiedad');
    } else {
      cardElement.classList.add('not-owned');
      if (badge) badge.innerText = window.i18n.t('No obtenido');
    }
  }
  
  function setCardState(card, state) {
    const checkbox = card.querySelector('.agent-checkbox');
    if (checkbox && checkbox.checked !== state) {
      checkbox.checked = state;
      updateCardVisualState(card, checkbox);
    }
  }

  // ── Eventos Mouse ──
  grid.addEventListener('mousedown', (e) => {
    if (!editMode) return;
    const card = e.target.closest('.interactive-card');
    if (!card || card.style.display === 'none') return;

    isDragging = true;
    const checkbox = card.querySelector('.agent-checkbox');
    dragSelectState = !checkbox.checked; 
    setCardState(card, dragSelectState);
    updateSelectAllButtonText();
  });

  grid.addEventListener('mouseenter', (e) => {
    if (!editMode || !isDragging) return;
    const card = e.target.closest('.interactive-card');
    if (card && card.style.display !== 'none') {
      setCardState(card, dragSelectState);
      updateSelectAllButtonText();
    }
  }, true);

  window.addEventListener('mouseup', () => {
    isDragging = false;
  });

  // ── Eventos Touch ──
  grid.addEventListener('touchstart', (e) => {
    if (!editMode) return;
    const card = e.target.closest('.interactive-card');
    if (!card || card.style.display === 'none') return;

    isDragging = true;
    touchedElements.clear();
    
    const checkbox = card.querySelector('.agent-checkbox');
    dragSelectState = !checkbox.checked;
    setCardState(card, dragSelectState);
    touchedElements.add(card);
    updateSelectAllButtonText();
  }, { passive: true });

  grid.addEventListener('touchmove', (e) => {
    if (!editMode || !isDragging) return;
    
    const touch = e.touches[0];
    const element = document.elementFromPoint(touch.clientX, touch.clientY);
    if (!element) return;
    
    const card = element.closest('.interactive-card');
    if (card && !touchedElements.has(card) && card.style.display !== 'none') {
      setCardState(card, dragSelectState);
      touchedElements.add(card);
      updateSelectAllButtonText();
    }
  }, { passive: true });

  grid.addEventListener('touchend', () => {
    isDragging = false;
    touchedElements.clear();
  });
})();