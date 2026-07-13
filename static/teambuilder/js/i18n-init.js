/**
 * ZZZ NEXUS — Inicializador i18n (Edición Ultra-Escalable Automática)
 * ------------------------------------------------------------------
 * Se carga DESPUÉS de i18n.js e i18n-game.js.
 * Aplica traducciones automatizadas sin importar los campos futuros.
 */

(function () {
  'use strict';

  if (!window.i18n || !window.i18n.translations) {
    console.warn('i18n-init.js requiere i18n.js cargado primero.');
    return;
  }

  // Guardamos una copia limpia original de agentsData la primera vez para no perder las claves originales al mutar de idioma continuamente
  var originalAgentsData = null;

  // ---------------------------------------------------------------------------
  // Helpers
  // ---------------------------------------------------------------------------
  function t(key) {
    var lang = window.i18n.current || 'es';
    var dict = window.i18n.translations[lang] || {};
    
    // 1. Búsqueda directa en la raíz
    if (dict[key] !== undefined) return dict[key];
    
    // 2. FALLBACK ESCALABLE: Busca de forma dinámica en cualquier sub-diccionario (Facciones, Attributes, Abilities, etc.)
    for (var category in dict) {
      if (dict.hasOwnProperty(category) && typeof dict[category] === 'object' && dict[category] !== null) {
        if (dict[category][key] !== undefined) {
          return dict[category][key];
        }
      }
    }
    
    return key;
  }

  // ---------------------------------------------------------------------------
  // 1. Traducir atributos data-i18n en el DOM (texto estático seguro)
  // ---------------------------------------------------------------------------
  function applyStaticTranslations(targetNode) {
    if (typeof document === 'undefined') return;
    
    var root = targetNode || document;

    // 1. Traduce elementos estándar (botones, spans, p, etc.)
    var elements = root.querySelectorAll ? root.querySelectorAll('[data-i18n]') : [];
    if (root.hasAttribute && root.hasAttribute('data-i18n')) {
      elements = Array.from(elements);
      elements.push(root);
    }
    
    elements.forEach(function (el) {
      var key = el.getAttribute('data-i18n');
      var translation = t(key);
      if (translation && translation !== key) {
        if (el.children.length > 0) {
          var textNode = Array.prototype.find.call(el.childNodes, function(node) {
            return node.nodeType === Node.TEXT_NODE;
          });
          if (textNode) textNode.nodeValue = translation;
        } else {
          el.textContent = translation;
        }
      }
    });

    // 2. Traduce placeholders de inputs
    var placeholders = root.querySelectorAll ? root.querySelectorAll('[data-i18n-placeholder]') : [];
    if (root.hasAttribute && root.hasAttribute('data-i18n-placeholder')) {
      placeholders = Array.from(placeholders);
      placeholders.push(root);
    }
    
    placeholders.forEach(function (el) {
      var key = el.getAttribute('data-i18n-placeholder');
      var translation = t(key);
      if (translation && translation !== key) {
        el.setAttribute('placeholder', translation);
      }
    });
  }

  // ═══════════════════════════════════════════════════════════════
  // OBSERVADOR AUTOMÁTICO PARA FUTUROS SCRIPTS
  // ═══════════════════════════════════════════════════════════════
  if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', function () {
      applyStaticTranslations();

      var observer = new MutationObserver(function (mutations) {
        mutations.forEach(function (mutation) {
          if (mutation.addedNodes.length > 0) {
            mutation.addedNodes.forEach(function (node) {
              if (node.nodeType === Node.ELEMENT_NODE) {
                applyStaticTranslations(node);
              }
            });
          }
          if (mutation.type === 'characterData' || mutation.type === 'attributes') {
            var targetEl = mutation.target.nodeType === Node.TEXT_NODE ? mutation.target.parentElement : mutation.target;
            if (targetEl) applyStaticTranslations(targetEl);
          }
        });
      });

      observer.observe(document.body, {
        childList: true,
        subtree: true,
        attributes: true,
        attributeFilter: ['data-i18n', 'data-i18n-placeholder'],
        characterData: true
      });
    });
  }

  // ---------------------------------------------------------------------------
  // 2. TRADUCTOR DINÁMICO RECURSIVO (¡El Secreto de la Escalabilidad!)
  // ---------------------------------------------------------------------------
  // Esta función analiza cualquier objeto de manera profunda y traduce de forma automática
  function autoTranslateValue(value) {
    if (typeof value === 'string') {
      return t(value);
    }
    
    if (Array.isArray(value)) {
      return value.map(autoTranslateValue);
    }
    
    if (value !== null && typeof value === 'object') {
      var copy = Object.assign({}, value);
      for (var prop in copy) {
        if (copy.hasOwnProperty(prop)) {
          copy[prop] = autoTranslateValue(copy[prop]);
        }
      }
      return copy;
    }
    
    return value; // Retorna números, booleanos, nulls sin alterar
  }

  function translateAgentData(agent) {
    if (!agent) return agent;
    
    // Si viene de Django la estructura habitual de un listado de modelos con fields
    if (agent.fields && typeof agent.fields === 'object') {
      var copyAgent = Object.assign({}, agent);
      copyAgent.fields = autoTranslateValue(copyAgent.fields);
      return copyAgent;
    }
    
    // Si es el objeto plano de propiedades directamente
    return autoTranslateValue(agent);
  }

  function translateDynamicData() {
    if (window.agentsData && Array.isArray(window.agentsData)) {
      if (!originalAgentsData) {
        originalAgentsData = JSON.parse(JSON.stringify(window.agentsData));
      }
      window.agentsData = originalAgentsData.map(translateAgentData);
    }

    if (window.teamsData && Array.isArray(window.teamsData)) {
      window.teamsData = window.teamsData.map(function (team) {
        var tTeam = Object.assign({}, team);
        if (tTeam.agent_ability_pairs) {
          tTeam.agent_ability_pairs = tTeam.agent_ability_pairs.map(function (pair) {
            var tPair = Object.assign({}, pair);
            if (tPair.agent) {
              tPair.agent = translateAgentData(tPair.agent);
            }
            return tPair;
          });
        }
        return tTeam;
      });
    }
  }

  // ---------------------------------------------------------------------------
  // 3. Traducir textos hardcodeados en JS después de que el DOM esté listo
  // ---------------------------------------------------------------------------
  function translateJSTexts() {
    if (typeof document === 'undefined') return;

    var toggleBtn = document.getElementById('toggle-images-btn');
    if (toggleBtn) {
      var isHidden = document.body.classList.contains('hide-card-images');
      var label = isHidden ? t('Mostrar Imágenes') : t('Ocultar Imágenes'); 
      toggleBtn.innerHTML = '<i class="bi bi-images"></i> ' + label;
    }
  }

  // ---------------------------------------------------------------------------
  // 3b. Modo inmersivo inteligente
  // ---------------------------------------------------------------------------
  function applyImmersiveMode() {
    if (typeof document === 'undefined') return;
    var lang = window.i18n.current || 'es';
    
    var dict = window.i18n.translations[lang] || {};
    var keys = Object.keys(dict).filter(function (k) { return dict[k] !== k; });
    
    keys.sort(function (a, b) { return b.length - a.length; });

    function escapeRegex(str) {
      return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    }

    var ignoredTags = ['SCRIPT', 'STYLE', 'BUTTON', 'A', 'INPUT', 'TEXTAREA', 'OPTION', 'I'];

    function processNode(node) {
      if (node.nodeType === Node.TEXT_NODE) {
        if (node.parentNode && node.parentNode.hasAttribute('data-i18n')) return;

        var txt = node.nodeValue;
        var modified = false;

        for (var i = 0; i < keys.length; i++) {
          var k = keys[i];
          if (txt.indexOf(k) !== -1) {
            txt = txt.replace(new RegExp(escapeRegex(k), 'g'), dict[k]);
            modified = true;
          }
        }
        if (modified) node.nodeValue = txt;
      } else if (node.nodeType === Node.ELEMENT_NODE) {
        if (ignoredTags.indexOf(node.tagName) !== -1) return;
        
        var children = Array.prototype.slice.call(node.childNodes);
        for (var j = 0; j < children.length; j++) {
          processNode(children[j]);
        }
      }
    }

    processNode(document.body);
  }

  // ---------------------------------------------------------------------------
  // 3c. Traducción Automática y Escalable del Título de la Pestaña
  // ---------------------------------------------------------------------------
  function translatePageTitle() {
    if (typeof document === 'undefined' || !document.title) return;

    // Detectamos la estructura habitual: "Texto Variable - Sufijo Fijo"
    var titleParts = document.title.split(' - ');
    var mainTitle = titleParts[0]; // Ej: "Mi Colección" o "Catálogo"
    var suffix = titleParts[1] ? ' - ' + titleParts[1] : ''; // Ej: " - ZZZ Nexus"

    // Buscamos si el texto de la pestaña tiene traducción en los diccionarios JSON
    var translatedMain = t(mainTitle);

    // Si encontró una traducción válida (diferente a la clave original), actualiza la pestaña
    if (translatedMain && translatedMain !== mainTitle) {
      document.title = translatedMain + suffix;
    }
  }

  // Envolvemos la función original applyAll para inyectar la traducción del título de forma limpia
  var originalApplyAll = applyAll;
  applyAll = function() {
    translatePageTitle(); // Ejecuta la traducción del título automáticamente
    originalApplyAll();   // Ejecuta todo el flujo original sin romper nada
  };

  // ---------------------------------------------------------------------------
  // 4. Re-aplicar traducciones limpias cuando cambie el idioma
  // ---------------------------------------------------------------------------
  function applyAll() {
    applyStaticTranslations();
    translateDynamicData();
    translateJSTexts();
    applyImmersiveMode();
  }

  // Exponer API
  window.i18n.apply = applyAll;
  window.i18n.translateDynamicData = translateDynamicData;
  window.i18n.translateJSTexts = translateJSTexts;

  // Inicializar
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', applyAll);
  } else {
    applyAll();
  }

})();