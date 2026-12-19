var rustig = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// Mobiel menu
(function () {
  var knop = document.querySelector('.menuknop'), wortel = document.documentElement;
  function zet(open) {
    wortel.classList.toggle('menu-open', open);
    knop.setAttribute('aria-expanded', open);
  }
  knop.addEventListener('click', function () { zet(!wortel.classList.contains('menu-open')); });
  document.querySelectorAll('#menu a').forEach(function (a) { a.addEventListener('click', function () { zet(false); }); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && wortel.classList.contains('menu-open')) { zet(false); knop.focus(); }
  });
})();

// Videoloops. Op de homepage spelen de loops na elkaar: de volgende laadt onzichtbaar vooraf.
(function () {
  var eerste = document.querySelector('.doek video');
  if (!eerste) return;
  var home = document.querySelector('.loops'), knop = document.querySelector('.pauze');
  var actief = eerste, speelt = !rustig;
  function speel(v) { var p = v.play(); if (p) p.catch(function () {}); }
  function toon() {
    if (knop) { knop.hidden = false; knop.textContent = speelt ? 'Pauzeer' : 'Speel af'; }
    if (speelt) speel(actief); else actief.pause();
  }
  if (knop) knop.addEventListener('click', function () { speelt = !speelt; toon(); });
  if (rustig) eerste.removeAttribute('autoplay');
  toon();
  if (!home) return;

  var loops = JSON.parse(home.dataset.loops), titel = home.querySelector('.loop-titel'), nr = 0;
  var tweede = document.createElement('video');
  tweede.muted = true; tweede.playsInline = true;
  eerste.parentNode.appendChild(tweede);
  eerste.loop = false;
  eerste.autoplay = false;  // anders speelt de volgende loop al onzichtbaar mee en raakt de wissel in de war
  function bereid(v) { var l = loops[(nr + 1) % loops.length]; v.preload = 'auto'; v.poster = l.poster; v.src = l.src; }
  function volgende(e) {
    var oud = e.target, nieuw = oud === eerste ? tweede : eerste;
    if (oud !== actief) return;
    actief = nieuw;
    nieuw.addEventListener('playing', function () {
      nr = (nr + 1) % loops.length;
      nieuw.classList.add('aan'); oud.classList.remove('aan');
      var naam = titel.querySelector('.loop-naam, em'), jaar = titel.querySelector('.loop-jaar');
      if (naam && jaar && loops[nr].naam !== undefined) {
        naam.textContent = loops[nr].naam;
        jaar.textContent = ' (' + loops[nr].jaar + ')';
      } else {
        titel.textContent = loops[nr].titel;
      }
      titel.href = loops[nr].href;
      bereid(oud);
    }, { once: true });
    if (speelt) speel(nieuw);
  }
  [eerste, tweede].forEach(function (v) { v.addEventListener('ended', volgende); });
  bereid(tweede);
})();

// Nieuws: ook in browsers zonder <details name> blijft er maar één bericht open
document.querySelectorAll('details[name]').forEach(function (d, i, alle) {
  d.addEventListener('toggle', function () {
    if (d.open) alle.forEach(function (x) { if (x !== d) x.open = false; });
  });
});

// Woordmerk in de voet: één keer per bezoek afvinken (streep, OK, markeerstift)
(function () {
  var merk = document.querySelector('.afvink'), gezien = false;
  try { gezien = sessionStorage.getItem('afgevinkt'); } catch (e) {}
  if (!merk || rustig || gezien || !('IntersectionObserver' in window)) return;
  merk.classList.add('wacht');
  new IntersectionObserver(function (rijen, kijker) {
    if (!rijen[0].isIntersecting) return;
    kijker.disconnect();
    try { sessionStorage.setItem('afgevinkt', '1'); } catch (e) {}
    merk.classList.add('speel');
    merk.classList.remove('wacht');
  }, { threshold: 1 }).observe(merk);
})();

// Documentairelijst: speel alleen zichtbare fragmenten, zonder geluid en laad loops kort voordat ze in beeld komen.
(function () {
  var lijst = document.getElementById('documentairelijst'), knop = document.querySelector('.lijst-pauze');
  if (!lijst || !knop || !('IntersectionObserver' in window)) return;
  var videos = Array.from(lijst.querySelectorAll('video.lijst-loop')), zichtbaar = new Set(), nabij = new Set(), speelt = !rustig;
  if (!videos.length) return;
  function bereid(video) {
    if (!video.hasAttribute('src')) {
      video.preload = 'auto';
      video.src = video.dataset.src;
    }
  }
  function toon() {
    knop.textContent = speelt ? 'Pauzeer loops' : 'Speel loops af';
    videos.forEach(function (video) {
      if (speelt && !document.hidden && (nabij.has(video) || zichtbaar.has(video))) bereid(video);
      if (speelt && zichtbaar.has(video) && !document.hidden) {
        video.muted = true;
        var p = video.play();
        if (p) p.catch(function () {});
      } else {
        video.pause();
      }
    });
  }
  videos.forEach(function (video) {
    video.addEventListener('playing', function () { video.classList.add('aan'); });
    video.addEventListener('error', function () { video.classList.remove('aan'); });
  });
  var voorlader = new IntersectionObserver(function (rijen) {
    rijen.forEach(function (rij) {
      if (rij.isIntersecting) nabij.add(rij.target);
      else nabij.delete(rij.target);
    });
    toon();
  }, { rootMargin: '350px 0px', threshold: 0 });
  var kijker = new IntersectionObserver(function (rijen) {
    rijen.forEach(function (rij) {
      if (rij.isIntersecting && rij.intersectionRatio >= 0.15) zichtbaar.add(rij.target);
      else zichtbaar.delete(rij.target);
    });
    toon();
  }, { threshold: [0, 0.15] });
  videos.forEach(function (video) { voorlader.observe(video); kijker.observe(video); });
  var beweging = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (beweging.addEventListener) beweging.addEventListener('change', function (e) {
    speelt = !e.matches;
    toon();
  });
  knop.addEventListener('click', function () { speelt = !speelt; toon(); });
  document.addEventListener('visibilitychange', toon);
  knop.hidden = false;
  toon();
})();

// Homepage: rolkrant, met pauzemogelijkheid en een statische versie bij minder beweging.
(function () {
  var rolkrant = document.getElementById('rolkrant');
  if (!rolkrant) return;
  var venster = rolkrant.querySelector('.rolkrant-venster');
  var baan = rolkrant.querySelector('.rolkrant-baan');
  var tekst = baan.firstElementChild;
  var knop = rolkrant.querySelector('.rolkrant-pauze');
  var beweging = window.matchMedia('(prefers-reduced-motion: reduce)');
  var gepauzeerd = false, herbereken = false;
  function stelIn() {
    if (rolkrant.querySelector(':focus-visible')) { herbereken = true; return; }
    herbereken = false;
    rolkrant.classList.toggle('is-bewegend', !beweging.matches);
    knop.hidden = beweging.matches;
    while (baan.children.length > 1) baan.lastElementChild.remove();
    if (beweging.matches) return;
    var breedte = tekst.getBoundingClientRect().width;
    if (!breedte) return;
    var aantal = Math.ceil(venster.clientWidth / breedte) + 1;
    for (var i = 1; i < aantal; i++) {
      var kopie = tekst.cloneNode(true);
      kopie.setAttribute('aria-hidden', 'true');
      kopie.querySelectorAll('a').forEach(function (a) { a.tabIndex = -1; });
      baan.appendChild(kopie);
    }
    rolkrant.style.setProperty('--rolkrant-afstand', -breedte + 'px');
    rolkrant.style.setProperty('--rolkrant-duur', breedte / 65 + 's');
  }
  knop.addEventListener('click', function () {
    gepauzeerd = !gepauzeerd;
    rolkrant.classList.toggle('is-gepauzeerd', gepauzeerd);
    knop.textContent = gepauzeerd ? 'Speel af' : 'Pauzeer';
    knop.setAttribute('aria-label', gepauzeerd ? 'Speel rolkrant af' : 'Pauzeer rolkrant');
  });
  stelIn();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(stelIn);
  if (beweging.addEventListener) beweging.addEventListener('change', stelIn);
  window.addEventListener('resize', stelIn);
  rolkrant.addEventListener('focusout', function () {
    requestAnimationFrame(function () {
      if (herbereken && !rolkrant.querySelector(':focus-visible')) stelIn();
    });
  });
})();

// Homepage: beeldrol. Videofragmenten starten pas wanneer ze in beeld komen.
(function () {
  var rol = document.getElementById('beeldrol');
  if (!rol) return;
  var venster = rol.querySelector('.beeldrol-venster');
  var baan = rol.querySelector('.beeldrol-baan');
  var reeks = baan.firstElementChild;
  var knop = rol.querySelector('.beeldrol-pauze');
  var beweging = window.matchMedia('(prefers-reduced-motion: reduce)');
  var gepauzeerd = false, zichtbaar = new Set(), inBeeld = false;
  function toon() {
    var spelen = !gepauzeerd && !beweging.matches && !document.hidden && inBeeld && !rol.querySelector(':focus-visible');
    rol.classList.toggle('is-buitenbeeld', !inBeeld || document.hidden);
    rol.querySelectorAll('video').forEach(function (video) {
      if (spelen && zichtbaar.has(video)) {
        if (!video.hasAttribute('src')) {
          video.preload = 'auto';
          video.src = video.dataset.src;
        }
        video.muted = true;
        if (video.paused) { var p = video.play(); if (p) p.catch(function () {}); }
      } else { video.pause(); }
    });
  }
  var kijker = 'IntersectionObserver' in window ? new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting && e.intersectionRatio >= .15) zichtbaar.add(e.target);
      else zichtbaar.delete(e.target);
    });
    toon();
  }, { threshold: [0, .15] }) : null;
  function observeer(kopie) {
    kopie.querySelectorAll('video').forEach(function (video) {
      video.addEventListener('playing', function () { video.classList.add('aan'); });
      video.addEventListener('error', function () { video.classList.remove('aan'); });
      if (kijker) kijker.observe(video);
    });
  }
  function verwijder(kopie) {
    kopie.querySelectorAll('video').forEach(function (video) {
      if (kijker) kijker.unobserve(video);
      zichtbaar.delete(video);
      video.pause();
      video.removeAttribute('src');
      video.load();
    });
    kopie.remove();
  }
  function stelIn() {
    var actief = !beweging.matches;
    rol.classList.toggle('is-bewegend', actief);
    knop.hidden = !actief;
    if (!actief) {
      while (baan.children.length > 1) verwijder(baan.lastElementChild);
      toon();
      return;
    }
    var breedte = reeks.getBoundingClientRect().width;
    if (!breedte) return;
    var aantal = Math.ceil(venster.clientWidth / breedte) + 1;
    while (baan.children.length > aantal) verwijder(baan.lastElementChild);
    while (baan.children.length < aantal) {
      var kopie = reeks.cloneNode(true);
      kopie.setAttribute('aria-hidden', 'true');
      kopie.querySelectorAll('a').forEach(function (a) { a.tabIndex = -1; });
      kopie.querySelectorAll('video').forEach(function (video) {
        video.removeAttribute('src');
        video.classList.remove('aan');
        video.preload = 'none';
      });
      baan.appendChild(kopie);
      observeer(kopie);
    }
    rol.style.setProperty('--beeldrol-afstand', -breedte + 'px');
    rol.style.setProperty('--beeldrol-duur', breedte / 40 + 's');
    toon();
  }
  observeer(reeks);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      inBeeld = entries[0].isIntersecting;
      toon();
    }).observe(rol);
  } else { inBeeld = true; }
  knop.addEventListener('click', function () {
    gepauzeerd = !gepauzeerd;
    rol.classList.toggle('is-gepauzeerd', gepauzeerd);
    knop.textContent = gepauzeerd ? 'Speel af' : 'Pauzeer';
    knop.setAttribute('aria-label', gepauzeerd ? 'Speel beeldrolkrant af' : 'Pauzeer beeldrolkrant');
    toon();
  });
  rol.addEventListener('focusin', function (e) {
    if (e.target.matches('a:focus-visible')) {
      requestAnimationFrame(function () { e.target.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' }); toon(); });
    } else toon();
  });
  rol.addEventListener('focusout', function () {
    requestAnimationFrame(function () {
      if (!rol.querySelector(':focus-visible') && !beweging.matches) venster.scrollLeft = 0;
      toon();
    });
  });
  if (beweging.addEventListener) beweging.addEventListener('change', stelIn);
  window.addEventListener('resize', stelIn);
  document.addEventListener('visibilitychange', toon);
  stelIn();
})();
