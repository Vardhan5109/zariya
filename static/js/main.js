
(() => {
  const menu = document.getElementById('menu');
  const nav = document.getElementById('navlinks');
  if (menu && nav) {
    menu.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      menu.setAttribute('aria-expanded', String(open));
    });
    nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
      nav.classList.remove('open');
      menu.setAttribute('aria-expanded', 'false');
    }));
  }

  const service = document.getElementById('service');
  const level = document.getElementById('level');
  const addons = [...document.querySelectorAll('.addon')];
  const total = document.getElementById('total');
  const estimateText = document.getElementById('estimateText');
  function updateEstimate() {
    if (!service || !level || !total || !estimateText) return;
    let amount = Number(service.value) * Number(level.value);
    addons.forEach(a => { if (a.checked) amount += Number(a.value); });
    total.textContent = '₹' + Math.round(amount).toLocaleString('en-IN');
    estimateText.textContent = level.options[level.selectedIndex].text + ' · ' + service.options[service.selectedIndex].text;
  }
  [service, level, ...addons].filter(Boolean).forEach(el => el.addEventListener('change', updateEstimate));
  updateEstimate();

  const quoteBtn = document.getElementById('quoteBtn');
  if (quoteBtn) quoteBtn.addEventListener('click', () => {
    const need = document.querySelector('[name="need"]');
    const message = document.querySelector('[name="message"]');
    if (need && service) need.value = service.options[service.selectedIndex].text;
    if (message && level && total) message.value = 'I would like to discuss the ' + level.options[level.selectedIndex].text + ' package. Estimated starting price: ' + total.textContent + '.';
  });

  const launch = document.getElementById('chatLaunch');
  const panel = document.getElementById('chatPanel');
  const close = document.getElementById('chatClose');
  if (launch && panel) launch.addEventListener('click', () => {
    panel.classList.toggle('open');
    launch.setAttribute('aria-expanded', String(panel.classList.contains('open')));
  });
  if (close && panel && launch) close.addEventListener('click', () => {
    panel.classList.remove('open');
    launch.setAttribute('aria-expanded', 'false');
  });

  async function submitEnquiry(form, status, button) {
    if (!form.reportValidity()) return;
    const data = Object.fromEntries(new FormData(form).entries());
    if (button) { button.disabled = true; button.textContent = 'Sending…'; }
    if (status) status.textContent = 'Sending your enquiry securely…';
    try {
      const response = await fetch('/api/enquiry', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
      });
      const result = await response.json();
      if (status) {
        status.textContent = result.message || result.error || 'Your enquiry could not be delivered automatically.';
        status.style.color = response.ok ? '#527c39' : '#b42318';
      }
      if (result.whatsapp_link && status) {
        const link = document.createElement('a');
        link.href = result.whatsapp_link;
        link.target = '_blank';
        link.rel = 'noopener';
        link.className = 'btn';
        link.textContent = 'Continue on WhatsApp';
        status.appendChild(document.createElement('br'));
        status.appendChild(link);
      }
      if (!response.ok) throw new Error(result.error || 'Could not send enquiry.');
      form.reset();
    } catch (error) {
      if (status) {
        status.textContent = error.message + ' You can contact us on WhatsApp: +91 86908 56747 or email zariya.digital16@gmail.com.';
        status.style.color = '#b42318';
      }
    } finally {
      if (button) { button.disabled = false; button.textContent = button.dataset.originalText || 'Send enquiry ↗'; }
    }
  }

  const contactForm = document.getElementById('contactForm');
  if (contactForm) contactForm.addEventListener('submit', e => {
    e.preventDefault();
    const button = contactForm.querySelector('button[type="submit"]');
    if (button) button.dataset.originalText = button.textContent;
    submitEnquiry(contactForm, document.getElementById('formStatus'), button);
  });

  const chatForm = document.getElementById('chatForm');
  if (chatForm) chatForm.addEventListener('submit', e => {
    e.preventDefault();
    const button = chatForm.querySelector('button[type="submit"]');
    if (button) button.dataset.originalText = button.textContent;
    submitEnquiry(chatForm, document.getElementById('chatStatus'), button);
  });

  const year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();
