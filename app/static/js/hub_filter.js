(function () {
  var input = document.getElementById("hub-q");
  if (!input) return;
  var rows = Array.prototype.slice.call(document.querySelectorAll("[data-hub-row]"));
  var sections = Array.prototype.slice.call(document.querySelectorAll(".hub-section[id]"));
  var empty = document.getElementById("hub-empty");
  function norm(s) { return (s || "").toLowerCase().replace(/\s+/g, ""); }
  rows.forEach(function (r) { r.setAttribute("data-text", norm(r.textContent)); });
  input.addEventListener("input", function () {
    var q = norm(input.value);
    var shown = 0;
    rows.forEach(function (r) {
      var ok = !q || r.getAttribute("data-text").indexOf(q) !== -1;
      r.hidden = !ok;
      if (ok) shown++;
    });
    sections.forEach(function (s) {
      var any = s.querySelector("[data-hub-row]:not([hidden])");
      if (s.querySelector("[data-hub-row]")) s.hidden = !any;
    });
    empty.hidden = shown !== 0;
  });
})();
