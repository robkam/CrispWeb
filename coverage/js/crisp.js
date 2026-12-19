function navFunction() {
  var menu = document.getElementById("dropmenu");
  if (!menu) {
    return;
  }
  if (menu.className === "nav") {
    menu.className += " responsive";
  } else {
    menu.className = "nav";
  }
}

function GoToTop() {
  document.body.scrollTop = 0;
  document.documentElement.scrollTop = 0;
}

(function () {
  var openDisclosure = function (fragment) {
    if (!fragment || fragment.length < 2) {
      return;
    }
    var target = document.getElementById(fragment.slice(1));
    while (target) {
      if (target.tagName === "DETAILS") {
        target.open = true;
      }
      target = target.parentElement;
    }
  };
  var stateOfDocument = function () {
    var control = document.getElementById("gototop");
    if (!control) {
      return;
    }
    var offset = window.pageYOffset || document.documentElement.scrollTop ||
      document.body.scrollTop || 0;
    if (offset > 200) {
      control.style.display = "flex";
      control.classList.add("crisp-visible");
    } else {
      control.style.display = "";
      control.classList.remove("crisp-visible");
    }
  };
  var followCitation = function (event) {
    var node = event.target;
    if (!node || !node.closest) {
      return;
    }
    var link = node.closest("a[href^='#sref']");
    if (link) {
      openDisclosure(link.getAttribute("href"));
    }
  };
  var cardKey = function (node) {
    var name = node.getAttribute("data-crisp-card");
    if (!name) {
      return null;
    }
    return "crisp-card|" + window.location.pathname + "|" + name;
  };
  var readCard = function (key) {
    try {
      return window.sessionStorage.getItem(key);
    } catch (error) {
      return null;
    }
  };
  var writeCard = function (key, state) {
    try {
      window.sessionStorage.setItem(key, state);
    } catch (error) {
      return;
    }
  };
  var restoreCards = function () {
    var cards = document.querySelectorAll("details[data-crisp-card]");
    for (var index = 0; index < cards.length; index++) {
      var key = cardKey(cards[index]);
      if (!key) {
        continue;
      }
      var state = readCard(key);
      if (state === "open") {
        cards[index].open = true;
      } else if (state === "closed") {
        cards[index].open = false;
      }
    }
  };
  var rememberCard = function (event) {
    var node = event.target;
    if (!node || !node.getAttribute) {
      return;
    }
    var key = cardKey(node);
    if (!key) {
      return;
    }
    writeCard(key, node.open ? "open" : "closed");
  };
  var switchLanguage = function (event) {
    var target = event.target;
    if (!target || target.id !== "crisp-lang-select") {
      return;
    }
    if (target.value) {
      window.location.href = target.value;
    }
  };
  window.addEventListener("scroll", stateOfDocument, { passive: true });
  window.addEventListener("resize", stateOfDocument);
  window.addEventListener("hashchange", function () {
    openDisclosure(window.location.hash);
  });
  document.addEventListener("click", followCitation);
  document.addEventListener("toggle", rememberCard, true);
  document.addEventListener("change", switchLanguage);
  openDisclosure(window.location.hash);
  restoreCards();
  stateOfDocument();
})();
