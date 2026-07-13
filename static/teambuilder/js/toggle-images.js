/* ═══════════════════════════════════════════════════════════════
   ZZZ NEXUS — TOGGLE DE IMÁGENES
   Oculta/muestra las imágenes de los agentes en todas las tarjetas
   ═══════════════════════════════════════════════════════════════ */

(function () {
  'use strict';

  const toggleBtn = document.getElementById('toggle-images-btn');
  if (!toggleBtn) return;

  const STORAGE_KEY = 'zzz_hide_card_images';
  const body = document.body;

  // Aplicar estado guardado al cargar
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

})();
