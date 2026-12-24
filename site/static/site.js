/* Kleines Skript: Menü auf dem Handy und Bild-Vergrößerung. Ohne Skript funktioniert die Seite weiterhin. */
(function () {
  var knopf = document.querySelector('.menue-knopf'), nav = document.getElementById('hauptmenue');
  if (knopf && nav) {
    knopf.addEventListener('click', function () {
      var offen = nav.classList.toggle('offen');
      knopf.setAttribute('aria-expanded', offen ? 'true' : 'false');
    });
  }
  document.addEventListener('click', function (e) {          // Untermenü schließen bei Klick daneben
    document.querySelectorAll('.gruppe details[open]').forEach(function (d) { if (!d.contains(e.target)) d.removeAttribute('open'); });
  });

  var links = Array.prototype.slice.call(document.querySelectorAll('a.lb'));
  if (!links.length) return;
  var box = document.createElement('div');
  box.className = 'lightbox'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', 'Bildansicht');
  box.innerHTML = '<button type="button" class="lb-zu" aria-label="Schließen">×</button><button type="button" class="lb-zurueck" aria-label="Voriges Bild">‹</button>' +
    '<figure><img alt=""><figcaption></figcaption></figure><button type="button" class="lb-weiter" aria-label="Nächstes Bild">›</button>';
  document.body.appendChild(box);
  var img = box.querySelector('img'), cap = box.querySelector('figcaption'), gruppe = [], idx = 0, letzter = null;

  function zeige(i) {
    idx = (i + gruppe.length) % gruppe.length;
    var a = gruppe[idx], t = a.querySelector('img');
    img.src = a.getAttribute('href'); img.alt = (t && t.alt) || '';
    cap.textContent = a.getAttribute('data-caption') || (t && t.alt) || '';
    box.querySelector('.lb-zurueck').style.display = box.querySelector('.lb-weiter').style.display = gruppe.length > 1 ? '' : 'none';
  }
  function oeffne(a) {
    var g = a.getAttribute('data-gruppe');
    gruppe = g ? links.filter(function (l) { return l.getAttribute('data-gruppe') === g; }) : [a];
    letzter = a; zeige(gruppe.indexOf(a)); box.hidden = false; document.body.style.overflow = 'hidden';
    box.querySelector('.lb-zu').focus();
  }
  function schliesse() { box.hidden = true; img.removeAttribute('src'); document.body.style.overflow = ''; if (letzter) letzter.focus(); }

  links.forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); oeffne(a); }); });
  box.querySelector('.lb-zu').addEventListener('click', schliesse);
  box.querySelector('.lb-zurueck').addEventListener('click', function () { zeige(idx - 1); });
  box.querySelector('.lb-weiter').addEventListener('click', function () { zeige(idx + 1); });
  box.addEventListener('click', function (e) { if (e.target === box) schliesse(); });
  document.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    if (e.key === 'Escape') schliesse();
    else if (e.key === 'ArrowLeft') zeige(idx - 1);
    else if (e.key === 'ArrowRight') zeige(idx + 1);
  });
  var x0 = null;                                                // Wischen auf dem Handy
  box.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  box.addEventListener('touchend', function (e) {
    if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 50) zeige(idx + (dx < 0 ? 1 : -1));
  });
})();
