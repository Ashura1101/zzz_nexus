/* ═══════════════════════════════════════════════════════════════
   ZZZ NEXUS — JAVASCRIPT ESPECÍFICO: BUILDER (Simulador)
   ═══════════════════════════════════════════════════════════════ */

(function () {
  'use strict';

  // ─── INTERCEPTOR DE TRADUCCIÓN GLOBAL ANTES DE INICIALIZAR ───
  if (window.agentsData && Array.isArray(window.agentsData)) {
    window.agentsData.forEach(function (agent) {
      agent.attribute = window.i18n.t(agent.attribute);
      agent.specialty = window.i18n.t(agent.specialty);
      agent.faction = window.i18n.t(agent.faction);

      if (Array.isArray(agent.abilityReqs)) {
        agent.abilityReqs = agent.abilityReqs.map(function (req) {
          if (!req) return '';
          var limpio = req.trim();
          if (limpio.indexOf('specialty:') === 0 ||
              limpio.indexOf('same_faction') === 0 ||
              limpio.indexOf('same_attribute') === 0) {
            return limpio;
          }
          return window.i18n.t(limpio);
        });
      }
    });
  }

  // ─── INICIALIZACIÓN DEL FORMULARIO Y COMPONENTES ───
  var form = document.getElementById('builder-form');
  if (!form) return;
  
  var grid = document.getElementById('agents-grid');
  var searchInput = document.getElementById('agent-search');
  var boxes = Array.prototype.slice.call(form.querySelectorAll('input[name="agents"]'));
  var countNum = document.getElementById('count-num');
  var countLabel = document.getElementById('count-label');
  var submitBtn = document.getElementById('submit-btn');
  var clearBtn = document.getElementById('clear-btn');

  // ── Búsqueda de agentes ──
  if (searchInput) {
    searchInput.addEventListener('keyup', function () {
      ZZZ.filterGrid(grid, searchInput, '.pick', 'data-search-values');
    });
  }

  // ── Contador de selección ──
  ZZZ.initCheckboxCounter(boxes, countNum, countLabel, submitBtn, clearBtn, 3);

  // ── Lógica del Modal ──
  var modal = document.getElementById('agent-modal');
  var modalClose = document.getElementById('modal-close');
  var modalHeader = document.getElementById('modal-header');
  var modalName = document.getElementById('modal-name');
  var modalRank = document.getElementById('modal-rank');
  var modalFaction = document.getElementById('modal-faction');
  var modalAttribute = document.getElementById('modal-attribute');
  var modalSpecialty = document.getElementById('modal-specialty');
  var modalAbilityDesc = document.getElementById('modal-ability-desc');
  var modalAbilityReq = document.getElementById('modal-ability-req');
  var _modalTrigger = null;

  function openModal(agentId, triggerEl) {
    var agent = window.agentsData.find(function(a) { return a.id === agentId; });
    if (!agent) return;

    modalHeader.innerHTML = '';
    if (agent.imageUrl) {
      var img = document.createElement('img');
      img.src = agent.imageUrl;
      img.alt = agent.name + ' — imagen de perfil';
      modalHeader.appendChild(img);
    } else {
      var ph = document.createElement('div');
      ph.className = 'placeholder-img';
      ph.textContent = 'SIN IMAGEN';
      modalHeader.appendChild(ph);
    }

    modalName.textContent = agent.name;

    var rankNorm = (agent.rank || '').trim().toLowerCase();
    modalRank.textContent = agent.rank;
    modalRank.className = 'rank-badge ' + rankNorm;

    modalFaction.textContent   = agent.faction   || '—';
    modalAttribute.textContent = agent.attribute || '—';
    modalSpecialty.textContent = agent.specialty  || '—';

    modalAbilityDesc.textContent = agent.ability ? agent.ability : window.i18n.t('Sin descripción disponible.');

    var reqs = Array.isArray(agent.abilityReqs) ? agent.abilityReqs : [];
    if (reqs.length > 0) {
      var labels = {
        'same_faction': window.i18n.t('Misma facción'),
        'same_attribute': window.i18n.t('Mismo atributo'),
        'same_specialty': window.i18n.t('Misma especialidad')
      };

      modalAbilityReq.textContent = window.i18n.t('Requiere: ') + ' ' + reqs.map(function(r) {
        if (!r) return '';
        var limpio = r.trim();

        // 1. Si coincide con una regla fija estructurada (Mismo atributo, etc.)
        if (labels[limpio]) return labels[labels[limpio] ? limpio : limpio]; // usa el mapa de labels locales

        // 2. Si viene con el prefijo "character:" de Django
        if (limpio.indexOf('character:') === 0 || limpio.indexOf('condition_') === 0) {
          return '(aliado ' + limpio.slice(10) + ')';
        }

        // 🚀 NUEVO: 3. Si viene con el prefijo "specialty:" (Ej: specialty:Anomaly)
        if (limpio.indexOf('specialty:') === 0) {
          var specKey = limpio.slice(10); // Extrae "Anomaly" o "Support"
          return window.i18n.t(specKey);   // Lo traduce usando tu i18n-game.js ("Anómalo", "Auxiliar")
        }

        // De lo contrario, devuelve la cadena previamente traducida por el mapeo inicial
        return limpio;
      }).join(' + ');
      modalAbilityReq.style.display = 'flex';
    } else {
      modalAbilityReq.style.display = 'none';
      modalAbilityReq.textContent = '';
    }

    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.setAttribute('aria-labelledby', 'modal-name');

    _modalTrigger = triggerEl || null;
    modal.classList.add('active');

    setTimeout(function() { modalClose.focus(); }, 50);
  }

  function closeModal() {
    modal.classList.remove('active');
    modal.removeAttribute('role');
    modal.removeAttribute('aria-modal');
    modal.removeAttribute('aria-labelledby');
    if (_modalTrigger) { 
      _modalTrigger.focus(); 
      _modalTrigger = null; 
    }
  }

  var infoButtons = Array.prototype.slice.call(grid.querySelectorAll('.btn-info-modal'));
  infoButtons.forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation(); 
      var agentId = parseInt(btn.getAttribute('data-id'), 10);
      openModal(agentId, btn);
    });
  });

  if (modalClose) {
    modalClose.addEventListener('click', closeModal);
  }

  if (modal) {
    modal.addEventListener('click', function (e) {
      if (e.target === modal) {
        closeModal();
      }
    });
  }

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && modal.classList.contains('active')) {
      closeModal();
    }
  });
})();