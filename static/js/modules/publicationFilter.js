(function () {
  "use strict";

  function extractYear(text) {
    var matches = (text || "").match(/\b((?:19|20)\d{2})\b/g);
    return matches ? matches[0] : "";
  }

  function init() {
    var container = document.querySelector(".pub-list");
    if (!container) return;

    var blocks = [];
    var seen = [];
    Array.prototype.slice.call(container.querySelectorAll("p")).forEach(function (p) {
      var el = p.closest("li") || p;
      if (seen.indexOf(el) === -1) {
        seen.push(el);
        blocks.push({ el: el, year: extractYear(p.textContent) });
      }
    });

    var select = document.getElementById("pub-year-filter");
    var count = document.getElementById("pub-count");
    if (!select) return;

    var years = {};
    blocks.forEach(function (b) {
      if (b.year) years[b.year] = true;
    });

    Object.keys(years)
      .sort()
      .reverse()
      .forEach(function (year) {
        var option = document.createElement("option");
        option.value = year;
        option.textContent = year;
        select.appendChild(option);
      });

    function apply() {
      var selected = select.value;
      var shown = 0;
      blocks.forEach(function (b) {
        var visible =
          !b.year || !selected || selected === "all" || b.year === selected;
        b.el.style.display = visible ? "" : "none";
        if (visible && b.year) shown += 1;
      });

      Array.prototype.slice.call(container.querySelectorAll("h2, h3")).forEach(function (h) {
        var hasVisible = false;
        var sib = h.nextElementSibling;
        while (sib && !/^H[1-6]$/.test(sib.tagName) && !hasVisible) {
          var nodes =
            sib.tagName === "LI" || sib.tagName === "UL"
              ? sib.querySelectorAll("li")
              : [sib];
          for (var i = 0; i < nodes.length; i += 1) {
            if (
              nodes[i].style.display !== "none" &&
              (nodes[i].textContent || "").trim()
            ) {
              hasVisible = true;
              break;
            }
          }
          sib = sib.nextElementSibling;
        }
        h.style.display = hasVisible ? "" : "none";
      });

      if (count) {
        count.textContent = selected === "all" ? "" : shown + " shown";
      }
    }

    select.addEventListener("change", apply);
    apply();

    document.querySelectorAll(".author-toggle").forEach(function (link) {
      link.addEventListener("click", function (event) {
        event.preventDefault();
        var full = link.nextElementSibling;
        if (!full || !full.classList.contains("full-authors")) return;
        var expanded = full.style.display !== "none";
        full.style.display = expanded ? "none" : "inline";
        link.textContent = expanded ? link.dataset.show : link.dataset.hide;
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
