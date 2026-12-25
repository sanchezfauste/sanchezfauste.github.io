// Stores the language chosen in the menu, or by the link to English of the
// notice, and takes a visitor of the English page to their language. The menu
// is plain links, so the page works without JavaScript.
(function () {
  "use strict";
  var shared = window.siteLanguage;
  if (!shared) return;

  var targets = {};
  var links = document.querySelectorAll(".language-menu a[hreflang], .ai-notice a[hreflang]");
  Array.prototype.forEach.call(links, function (link) {
    var code = link.getAttribute("hreflang");
    if (link.closest(".language-menu")) targets[code] = link.href;
    link.addEventListener("click", function () { shared.remember(code); });
  });

  var choice = shared.decide({
    current: document.documentElement.lang,
    codes: Object.keys(targets).filter(function (code) { return code !== "en"; }),
    search: window.location.search,
    stored: shared.stored(),
    wanted: navigator.languages || (navigator.language ? [navigator.language] : [])
  });
  if (choice.remember) shared.remember(choice.remember);
  if (choice.go && targets[choice.go]) {
    window.location.replace(targets[choice.go] + window.location.hash);
  }
})();
