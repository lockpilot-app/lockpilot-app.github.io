/* T2 "Plan your night lock". Plain JavaScript, no libraries.
   Runs fully in the browser; nothing you pick is sent anywhere. */
(function () {
  var root = document.getElementById('night-planner');
  if (!root) return;
  var store = root.getAttribute('data-store') || '#';
  var startSel = document.getElementById('t2-start');
  var endSel = document.getElementById('t2-end');
  var grid = document.getElementById('t2-grid');
  var out = document.getElementById('t2-result');
  var boxes = root.querySelectorAll('.t2-days input');
  var NAMES = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  var SHORT = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  var ORDER = [1, 2, 3, 4, 5, 6, 0]; // grid rows Monday first

  function label(min) {
    var h = Math.floor(min / 60), m = min % 60;
    var ap = h < 12 ? 'AM' : 'PM';
    var h12 = h % 12 === 0 ? 12 : h % 12;
    if (min === 0) return '12:00 AM (midnight)';
    if (min === 720) return '12:00 PM (noon)';
    return h12 + ':' + (m < 10 ? '0' : '') + m + ' ' + ap;
  }
  function toMin(v) { var p = v.split(':'); return (+p[0]) * 60 + (+p[1]); }
  function fill(sel) {
    for (var t = 0; t < 1440; t += 30) {
      var o = document.createElement('option');
      var hh = Math.floor(t / 60), mm = t % 60;
      o.value = (hh < 10 ? '0' : '') + hh + ':' + (mm ? '30' : '00');
      o.textContent = label(t);
      sel.appendChild(o);
    }
  }
  fill(startSel); fill(endSel);

  function set(days, s, e) {
    for (var i = 0; i < boxes.length; i++) boxes[i].checked = days.indexOf(+boxes[i].value) > -1;
    startSel.value = s; endSel.value = e;
    draw();
  }
  function plural(n, w) { return n + ' ' + w + (n === 1 ? '' : 's'); }
  function fmt(n) { return Math.round(n * 10) / 10; }
  function list(days) {
    var names = days.map(function (d) { return NAMES[d]; });
    if (days.length === 7) return 'every day';
    if (days.join() === '0,1,2,3,4') return 'Sunday to Thursday (school nights)';
    if (days.join() === '1,2,3,4,5') return 'Monday to Friday';
    if (names.length === 1) return 'on ' + names[0];
    return 'on ' + names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1];
  }

  function draw() {
    var days = [];
    for (var i = 0; i < boxes.length; i++) if (boxes[i].checked) days.push(+boxes[i].value);
    days.sort();
    var s = toMin(startSel.value), e = toMin(endSel.value);
    var len = e > s ? e - s : e + 1440 - s; // crossing midnight
    // 48 half-hour cells per weekday
    var cells = {};
    for (var d = 0; d < 7; d++) cells[d] = new Array(48).fill(false);
    if (s !== e) days.forEach(function (d) {
      for (var t = s; t < s + len; t += 30) {
        var day = (d + Math.floor(t / 1440)) % 7;
        cells[day][(t % 1440) / 30] = true;
      }
    });
    var html = '<div class="t2-scale"><span></span><div><span>12a</span><span>6a</span><span>12p</span><span>6p</span></div></div>';
    ORDER.forEach(function (d) {
      html += '<div class="t2-row"><span>' + SHORT[d] + '</span><div class="t2-bar">';
      for (var c = 0; c < 48; c++) html += '<i' + (cells[d][c] ? ' class="on"' : '') + '></i>';
      html += '</div></div>';
    });
    grid.innerHTML = html;

    if (!days.length) { out.innerHTML = '<p class="mt0">Pick at least one night to see the plan.</p>'; return; }
    if (s === e) { out.innerHTML = '<p class="mt0">The lock and open times are the same. Pick a different opening time.</p>'; return; }
    var perNight = len / 60, week = perNight * days.length, year = week * 52;
    var sentence = 'Lock ' + list(days) + ' from ' + label(s) + ' to ' + label(e) + (e <= s ? ' the next morning' : '') + '.';
    out.innerHTML =
      '<span class="pick">Your night lock</span>' +
      '<h3>' + plural(fmt(week), 'hour') + ' a week without scrolling</h3>' +
      '<p class="mt0">' + sentence + ' That is ' + plural(fmt(perNight), 'hour') + (e <= s ? ' a night' : ' each time') + ', about ' +
      Math.round(year).toLocaleString('en-US') + ' hours a year (' + Math.round(year / 24) + ' full days).</p>' +
      '<p><strong>Set it in LockPilot:</strong> Add group, pick Instagram, TikTok and any other apps, choose <strong>Schedule</strong> and set it to ' +
      days.map(function (d) { return SHORT[d]; }).join(', ') + ', ' + label(s) + ' to ' + label(e) + '.</p>' +
      '<a class="btn btn-primary" href="' + store + '">Set this schedule in LockPilot</a>' +
      '<p class="also">Prefer the free built-in way? The <a href="#screen-time">Screen Time steps</a> above use the same hours.</p>';
  }

  var presets = root.querySelectorAll('.t2-presets button');
  for (var p = 0; p < presets.length; p++) presets[p].addEventListener('click', function () {
    set(this.getAttribute('data-days').split(',').map(Number), this.getAttribute('data-start'), this.getAttribute('data-end'));
  });
  root.addEventListener('change', draw);
  set([0, 1, 2, 3, 4], '21:00', '07:00');
})();
