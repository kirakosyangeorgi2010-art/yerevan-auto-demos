(function () {
  var g = /*CFG*/, $ = function (id) { return document.getElementById(id) };
  // дальний свет по нажатию на машину
  var ride = $("ride"), hero = $("hero");
  ride.onclick = function () { ride.setAttribute("aria-pressed", hero.classList.toggle("high")) };
  // лампы на приборной панели
  var btns = [].slice.call(document.querySelectorAll(".light")), screen = $("screen");
  btns.forEach(function (b, i) {
    b.onclick = function () {
      var l = g.lamps[i];
      btns.forEach(function (x) { x.setAttribute("aria-pressed", x === b) });
      screen.style.setProperty("--tone", l[0]);
      screen.querySelector("h3").textContent = l[1];
      screen.querySelector("p").textContent = l[2];
      document.querySelector("[data-g=rpm]").style.setProperty("--a", l[3] + "deg");
      document.querySelector("[data-g=volt]").style.setProperty("--a", l[4] + "deg");
    };
  });
  // открыто или закрыто сейчас, по времени Еревана
  var e = $("state"); if (!e) return;
  var v = {};
  new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Yerevan", weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" })
    .formatToParts(new Date()).forEach(function (x) { v[x.type] = x.value });
  var i = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].indexOf(v.weekday);
  if (!g.k[i]) return;
  var now = v.hour + ":" + v.minute, h = g.h[i], end = "";
  for (var k = 0; h && k < h.length; k += 2) if (now >= h[k] && now < h[k + 1]) end = h[k + 1];
  var on = !!end;
  e.textContent = on ? g.o + " " + end : g.c; e.classList.toggle("on", on); e.hidden = false;
})();
