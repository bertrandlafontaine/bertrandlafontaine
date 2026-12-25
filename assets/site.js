var engels = document.documentElement.lang === 'en';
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
    if (knop) { knop.hidden = false; knop.textContent = speelt ? (engels ? 'Pause' : 'Pauzeer') : (engels ? 'Play' : 'Speel af'); }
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
    knop.textContent = speelt ? (engels ? 'Pause loops' : 'Pauzeer loops') : (engels ? 'Play loops' : 'Speel loops af');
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

// Eén Vimeo-iframe: willekeurige eerste film, standaard gedempt, normale spelerbediening.
(function () {
  var sectie = document.getElementById('home-vimeo');
  if (!sectie) return;
  var links = Array.from(sectie.querySelectorAll('.vimeo-keuze a'));
  var venster = sectie.querySelector('.vimeo-venster');
  var kader = sectie.querySelector('iframe');
  var bijschrift = sectie.querySelector('.vimeo-bijschrift');
  var naam = sectie.querySelector('.vimeo-naam');
  var project = sectie.querySelector('.vimeo-project');
  if (!links.length || !kader) return;
  var gekozen = links[Math.floor(Math.random() * links.length)];
  var geladen = false, kijker = null;
  function zetBijschrift(link) {
    var titel = link.dataset.filmtitel || link.textContent;
    var credit = link.dataset.credit ? ' · ' + link.dataset.credit : '';
    naam.textContent = titel + credit;
    if (project) {
      project.hidden = !link.dataset.project;
      if (link.dataset.project) {
        project.href = link.dataset.project;
        project.setAttribute('aria-label', project.textContent + ': ' + titel);
      } else {
        project.removeAttribute('href');
        project.removeAttribute('aria-label');
      }
    }
  }
  function toon(link, start) {
    var url = new URL(link.href);
    var delen = url.pathname.split('/').filter(Boolean);
    var afspeler = new URL('https://player.vimeo.com/video/' + delen[0]);
    if (delen[1]) afspeler.searchParams.set('h', delen[1]);
    afspeler.searchParams.set('autoplay', start ? '1' : '0');
    afspeler.searchParams.set('muted', '1');
    afspeler.searchParams.set('dnt', '1');
    links.forEach(function (a) { if (a === link) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    gekozen = link;
    zetBijschrift(link);
    kader.title = (engels ? 'Watch ' : 'Bekijk ') + (link.dataset.filmtitel || link.textContent) + (engels ? ' on Vimeo' : ' op Vimeo');
    kader.src = afspeler.toString();
    venster.hidden = false;
    bijschrift.hidden = false;
    geladen = true;
    if (kijker) kijker.disconnect();
  }
  links.forEach(function (link) {
    link.addEventListener('click', function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button !== 0) return;
      e.preventDefault();
      if (geladen && link === gekozen) return;
      toon(link, true);
    });
  });
  // Maak vóór de eerste download duidelijk welke documentaire geselecteerd is.
  gekozen.setAttribute('aria-current', 'true');
  zetBijschrift(gekozen);
  venster.hidden = false; bijschrift.hidden = false;
  if ('IntersectionObserver' in window) {
    kijker = new IntersectionObserver(function (entries) {
      if (entries[0].isIntersecting && !geladen) toon(gekozen, !rustig);
    }, { threshold: 0.1 });
    kijker.observe(venster);
  } else toon(gekozen, !rustig);
})();


// Beeldcarrousel: een nieuwe willekeurige volgorde per bezoek, zonder herhaling binnen een ronde.
(function () {
  var sectie = document.getElementById('beeldcarrousel');
  if (!sectie) return;
  var beelden = JSON.parse(document.getElementById('beeldcarrousel-data').textContent);
  if (beelden.length < 2) return;
  var img = sectie.querySelector('img'), bediening = sectie.querySelector('.beeldcarrousel-bediening');
  var pauze = sectie.querySelector('.car-pauze');
  var beweging = window.matchMedia('(prefers-reduced-motion: reduce)'), speelt = !beweging.matches, zichtbaar = !('IntersectionObserver' in window);
  var positie = 0, timer = null, verzoek = 0, overlay = null, fadeTimer = null, voorlader = null;
  var kader = sectie.querySelector('.beeldcarrousel-kader'), credit = sectie.querySelector('.car-credit'), titel = sectie.querySelector('.car-titel');
  function toonBijschrift(naam, tekst) { if (titel) titel.textContent = naam || ''; if (credit) credit.textContent = tekst || ''; }
  for (var i = beelden.length - 1; i > 0; i--) {
    var j = Math.floor(Math.random() * (i + 1)), tmp = beelden[i];
    beelden[i] = beelden[j]; beelden[j] = tmp;
  }
  function plan() {
    clearTimeout(timer);
    if (speelt && zichtbaar && !document.hidden) {
      voorlader = new Image();
      voorlader.src = beelden[(positie + 1) % beelden.length].src;
      timer = setTimeout(function () { toon(positie + 1); }, 3000);
    }
  }
  function rondAf() {
    clearTimeout(fadeTimer);
    if (!overlay) return;
    img.src = overlay.src;
    img.alt = overlay.dataset.alt;
    toonBijschrift(overlay.dataset.title, overlay.dataset.credit);
    overlay.remove();
    overlay = null;
  }
  function toon(nr) {
    clearTimeout(timer);
    rondAf();
    positie = (nr + beelden.length) % beelden.length;
    var huidig = beelden[positie], id = ++verzoek, laden = new Image();
    laden.onload = function () {
      if (id !== verzoek) return;
      if (beweging.matches) {
        img.src = huidig.src; img.alt = huidig.alt;
        toonBijschrift(huidig.title, huidig.credit);
      } else {
        laden.className = 'car-overlay';
        laden.alt = '';
        laden.dataset.alt = huidig.alt;
        laden.dataset.credit = huidig.credit || '';
        laden.dataset.title = huidig.title || '';
        laden.setAttribute('aria-hidden', 'true');
        kader.appendChild(laden);
        overlay = laden;
        requestAnimationFrame(function () {
          requestAnimationFrame(function () {
            if (overlay !== laden) return;
            laden.classList.add('aan');
            fadeTimer = setTimeout(rondAf, 670);
          });
        });
      }
      plan();
    };
    laden.onerror = function () { if (id === verzoek) plan(); };
    laden.src = huidig.src;
  }
  function zetPauze() {
    var label = speelt ? (engels ? 'Pause slideshow' : 'Pauzeer carrousel') : (engels ? 'Resume slideshow' : 'Hervat carrousel');
    pauze.setAttribute('aria-label', label);
    pauze.setAttribute('title', label);
    pauze.setAttribute('aria-pressed', String(!speelt));
    plan();
  }
  img.src = beelden[0].src; img.alt = beelden[0].alt;
  toonBijschrift(beelden[0].title, beelden[0].credit);
  bediening.hidden = false;
  pauze.addEventListener('click', function () { speelt = !speelt; zetPauze(); });
  if (beweging.addEventListener) beweging.addEventListener('change', function (e) { speelt = !e.matches; zetPauze(); });
  document.addEventListener('visibilitychange', plan);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) { zichtbaar = entries[0].isIntersecting; plan(); }, { threshold: .15 }).observe(sectie.querySelector('.beeldcarrousel-kader'));
  }
  zetPauze();
})();
