/* ═══════════════════════════════════════════════════════════════
   ZZZ NEXUS — JAVASCRIPT GLOBAL
   Funciones reutilizables: búsqueda fuzzy, modales, utilidades
   ═══════════════════════════════════════════════════════════════ */

(function (global) {
  'use strict';

  /* ─── Búsqueda Fuzzy (Levenshtein) ─── */
  function editDistance(s1, s2) {
    s1 = s1.toLowerCase();
    s2 = s2.toLowerCase();
    const costs = [];
    for (let i = 0; i <= s1.length; i++) {
      let lastValue = i;
      for (let j = 0; j <= s2.length; j++) {
        if (i === 0) costs[j] = j;
        else {
          if (j > 0) {
            const newValue = costs[j - 1];
            if (s1.charAt(i - 1) !== s2.charAt(j - 1)) {
              costs[j - 1] = lastValue;
              lastValue = Math.min(Math.min(newValue, lastValue), costs[j]) + 1;
            } else {
              costs[j - 1] = lastValue;
            }
          }
        }
      }
      if (i > 0) costs[s2.length] = lastValue;
    }
    return costs[s2.length];
  }

  function getSimilarity(s1, s2) {
    const longer = s1.length >= s2.length ? s1 : s2;
    const shorter = s1.length < s2.length ? s1 : s2;
    if (longer.length === 0) return 1.0;
    return (longer.length - editDistance(longer, shorter)) / parseFloat(longer.length);
  }

  /**
   * Filtra elementos del grid según el texto de búsqueda.
   * @param {HTMLElement} grid - Contenedor con los elementos a filtrar
   * @param {HTMLElement} searchInput - Input de búsqueda
   * @param {string} selector - Selector de los items (ej: '.pick', '.card')
   * @param {string} dataAttr - Atributo data con valores de búsqueda
   */
  function filterGrid(grid, searchInput, selector, dataAttr) {
    const filter = searchInput.value.toLowerCase().trim();
    const items = Array.prototype.slice.call(grid.querySelectorAll(selector));

    if (filter === '') {
      items.forEach(item => item.style.display = '');
      return;
    }

    items.forEach(item => {
      const searchContent = item.getAttribute(dataAttr) || '';
      
      // Coincidencia exacta
      if (searchContent.indexOf(filter) !== -1) {
        item.style.display = '';
        return;
      }

      // Búsqueda aproximada
      const searchWords = searchContent.split(' ');
      const filterWords = filter.split(' ');
      let isCloseMatch = false;

      filterWords.forEach(fWord => {
        if (fWord.length < 2) return;
        searchWords.forEach(sWord => {
          if (getSimilarity(fWord, sWord) >= 0.65) {
            isCloseMatch = true;
          }
        });
      });

      item.style.display = isCloseMatch ? '' : 'none';
    });
  }

  /* ─── Modal Genérico ─── */
  function initModal(modalId, closeBtnId, openHandler) {
    const modal = document.getElementById(modalId);
    const closeBtn = document.getElementById(closeBtnId);
    if (!modal || !closeBtn) return;

    function openModal(data, triggerEl) {
      if (openHandler) openHandler(modal, data);
      modal.classList.add('active');
      modal.setAttribute('role', 'dialog');
      modal.setAttribute('aria-modal', 'true');
      setTimeout(() => closeBtn.focus(), 50);
    }

    function closeModal() {
      modal.classList.remove('active');
      modal.removeAttribute('role');
      modal.removeAttribute('aria-modal');
      if (triggerEl) triggerEl.focus();
    }

    closeBtn.addEventListener('click', closeModal);
    modal.addEventListener('click', (e) => {
      if (e.target === modal) closeModal();
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && modal.classList.contains('active')) {
        closeModal();
      }
    });

    return { openModal, closeModal };
  }

  /* ─── Contador de Checkboxes ─── */
  function initCheckboxCounter(checkboxes, countNum, countLabel, submitBtn, clearBtn, maxCount) {
    function update() {
      const checked = checkboxes.filter(b => b.checked);
      countNum.textContent = checked.length;
      if (countLabel) countLabel.classList.toggle('full', checked.length === maxCount);
      submitBtn.disabled = checked.length !== maxCount;
      clearBtn.disabled = checked.length === 0;
      
      checkboxes.forEach(b => {
        b.disabled = !b.checked && checked.length >= maxCount;
      });
    }

    checkboxes.forEach(b => b.addEventListener('change', update));
    if (clearBtn) {
      clearBtn.addEventListener('click', () => {
        checkboxes.forEach(b => b.checked = false);
        update();
      });
    }
    update();
  }

  /* ─── Exportar API ─── */
  global.ZZZ = {
    editDistance,
    getSimilarity,
    filterGrid,
    initModal,
    initCheckboxCounter
  };

})(window);

// Inicializar toggle de imágenes cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function () {
  const toggleBtn = document.getElementById('toggle-images-btn');
  if (!toggleBtn) return;
  const STORAGE_KEY = 'zzz_hide_card_images';
  const body = document.body;
  if (localStorage.getItem(STORAGE_KEY) === 'true') {
    body.classList.add('hide-card-images');
    toggleBtn.innerHTML = '<i class="bi bi-images"></i> Mostrar Imágenes';
  }
  toggleBtn.addEventListener('click', function () {
    const isHidden = body.classList.toggle('hide-card-images');
    localStorage.setItem(STORAGE_KEY, isHidden);
    toggleBtn.innerHTML = isHidden
      ? '<i class="bi bi-images"></i> Mostrar Imágenes'
      : '<i class="bi bi-eye-slash"></i> Ocultar Imágenes';
  });
});