const navToggle = document.querySelector('.nav-toggle');
const primaryNav = document.querySelector('.primary-nav');

if (navToggle && primaryNav) {
  const navLabel = navToggle.querySelector('.nav-toggle-label');

  const setNavigation = (open) => {
    navToggle.setAttribute('aria-expanded', String(open));
    primaryNav.classList.toggle('is-open', open);
    if (navLabel) {
      navLabel.textContent = open ? 'Fermer' : 'Menu';
    }
  };

  navToggle.addEventListener('click', () => {
    setNavigation(navToggle.getAttribute('aria-expanded') !== 'true');
  });

  primaryNav.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => setNavigation(false));
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && navToggle.getAttribute('aria-expanded') === 'true') {
      setNavigation(false);
      navToggle.focus();
    }
  });

  window.addEventListener('resize', () => {
    if (window.innerWidth > 860) {
      setNavigation(false);
    }
  });
}

const filterButtons = [...document.querySelectorAll('[data-filter]')];
const galleryProjects = [...document.querySelectorAll('[data-category]')];
const filterCount = document.querySelector('[data-filter-count]');
const galleryEmpty = document.querySelector('[data-gallery-empty]');

const applyFilter = (filter) => {
  let visibleProjects = 0;

  galleryProjects.forEach((project) => {
    const categories = project.dataset.category.split(' ');
    const isVisible = filter === 'all' || categories.includes(filter);
    project.hidden = !isVisible;
    if (isVisible) {
      visibleProjects += 1;
    }
  });

  filterButtons.forEach((button) => {
    button.setAttribute('aria-pressed', String(button.dataset.filter === filter));
  });

  if (filterCount) {
    filterCount.textContent = `${visibleProjects} illustration${visibleProjects > 1 ? 's' : ''} affichée${visibleProjects > 1 ? 's' : ''}`;
  }

  if (galleryEmpty) {
    galleryEmpty.hidden = visibleProjects !== 0;
  }
};

filterButtons.forEach((button) => {
  button.addEventListener('click', () => applyFilter(button.dataset.filter));
});

const serviceSelect = document.querySelector('[data-service-select]');

if (serviceSelect) {
  const requestedService = new URLSearchParams(window.location.search).get('service');
  const serviceExists = [...serviceSelect.options].some((option) => option.value === requestedService);

  if (requestedService && serviceExists) {
    serviceSelect.value = requestedService;
  }
}

const quoteForm = document.querySelector('[data-quote-form]');

if (quoteForm) {
  const endpoint = quoteForm.dataset.endpoint.trim();
  const submitButton = quoteForm.querySelector('[data-submit-button]');
  const formStatus = quoteForm.querySelector('[data-form-status]');
  const defaultButtonLabel = submitButton ? submitButton.textContent : '';

  const showFormStatus = (type, message) => {
    if (!formStatus) {
      return;
    }
    formStatus.className = `form-status is-visible is-${type}`;
    formStatus.textContent = message;
  };

  if (endpoint && submitButton) {
    submitButton.textContent = 'Envoyer ma demande';
  }

  quoteForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    if (!endpoint) {
      showFormStatus('info', 'Mode démonstration : le formulaire est valide, mais aucun message n’a été envoyé. Connectez un service d’e-mail pour activer l’envoi.');
      return;
    }

    if (submitButton) {
      submitButton.disabled = true;
      submitButton.textContent = 'Envoi en cours…';
    }

    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        body: new FormData(quoteForm),
        headers: { Accept: 'application/json' }
      });

      if (!response.ok) {
        throw new Error('Send failed');
      }

      quoteForm.reset();
      showFormStatus('success', 'Merci, votre demande a bien été envoyée. Une réponse vous sera adressée après étude de votre projet.');
    } catch {
      showFormStatus('error', 'L’envoi a échoué. Votre message est conservé dans le formulaire ; veuillez réessayer.');
    } finally {
      if (submitButton) {
        submitButton.disabled = false;
        submitButton.textContent = defaultButtonLabel === 'Préparer ma demande' ? 'Envoyer ma demande' : defaultButtonLabel;
      }
    }
  });
}
