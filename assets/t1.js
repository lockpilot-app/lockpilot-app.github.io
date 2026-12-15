/* T1 "Which way to lock apps fits you?"  Plain JavaScript, no libraries.
   Runs fully in the browser; answers are never sent anywhere. */
(function () {
  var form = document.getElementById('t1');
  if (!form) return;
  var box = document.getElementById('t1-result');
  var bar = document.querySelector('#which-method .progress i');
  var store = (document.getElementById('which-method').getAttribute('data-store')) || '#';
  var A1 = '/guides/how-to-lock-apps-on-iphone/';
  var A2 = '/guides/lock-apps-with-different-passcode-iphone/';

  var M = {
    faceid: {
      name: "iPhone's built-in app lock",
      steps: ['Touch and hold the app icon on the Home Screen.',
              'Tap Require Face ID (or Touch ID or Passcode).',
              'To also hide it, choose Hide and Require Face ID instead.'],
      link: A1 + '#built-in-lock', free: true
    },
    guided: {
      name: 'Guided Access',
      steps: ['Settings > Accessibility > Guided Access, turn it on and set a passcode.',
              'Open the one app they may use, then triple-click the side (or Home) button.',
              'Tap Start. They stay in that app until you end it with your code.'],
      link: A1 + '#guided-access', free: true
    },
    screentime: {
      name: 'Screen Time with a Screen Time passcode',
      steps: ['Settings > Screen Time, then set a Screen Time passcode that is not your iPhone passcode.',
              'On iOS 27: use Screen Time Schedule for set hours and Time Allowances for daily limits.',
              'On iOS 26 or earlier: use Downtime for set hours and App Limits for daily limits.'],
      link: A1 + '#screen-time', free: true
    },
    lockpilot: {
      name: 'LockPilot (an app lock with its own PIN)',
      steps: ['Install LockPilot and allow Screen Time access when asked.',
              'Create a 4 to 6 digit PIN that is not your iPhone passcode.',
              'Make a lock group and choose always, a schedule, or a daily limit.',
              'Set a Screen Time passcode too, so the locks can\'t be switched off in Settings.'],
      link: A2, free: false
    }
  };

  function val(n) { var e = form.querySelector('input[name="' + n + '"]:checked'); return e ? e.value : null; }

  function pick(a) {
    var r = { main: null, why: '', also: [] };
    var old = a.ios === '17';
    if (a.pin === 'yes' || a.who === 'knows') {
      r.main = 'lockpilot';
      r.why = a.who === 'knows'
        ? "The built-in lock accepts your iPhone passcode, so anyone who knows it can open the app. You need a second code."
        : "iPhone's own app lock always uses Face ID, Touch ID or your iPhone passcode. A different code needs Screen Time or an app lock.";
      if (a.time === 'schedule' || a.time === 'limit') r.also.push(['screentime', 'If time limits are all you need, the Screen Time passcode is a separate code too, and it is built in.']);
      return r;
    }
    if (a.time === 'focus') {
      r.main = 'lockpilot';
      r.why = 'Locking every app at once for a set time is not something iPhone does on its own. LockPilot calls it Hard lock.';
      r.also.push(['screentime', 'For a softer version, a Screen Time schedule blocks app categories at set hours.']);
      return r;
    }
    if (a.time === 'schedule' || a.time === 'limit') {
      r.main = 'screentime';
      r.why = a.time === 'schedule'
        ? 'Screen Time can block apps at set hours, and it is already on your iPhone.'
        : 'Screen Time can stop apps after a daily allowance, and it is already on your iPhone.';
      r.also.push(['lockpilot', 'Choose LockPilot if you want separate lock groups with their own schedules, or a quick unlock with your PIN that locks again by itself.']);
      return r;
    }
    if (a.who === 'child') {
      r.main = 'guided';
      r.why = 'When you hand your phone to a child for one game or video, Guided Access keeps them in that app.';
      if (!old) r.also.push(['faceid', 'To keep them out of a few apps for good, lock those apps with Face ID, as long as they don\'t know your passcode.']);
      return r;
    }
    if (old && a.who === 'self') {
      r.main = 'screentime';
      r.why = 'The built-in app lock needs iOS 18. On older iOS, a Screen Time limit is the built-in way to slow yourself down.';
      return r;
    }
    if (old) {
      r.main = 'guided';
      r.why = 'The built-in app lock needs iOS 18. On older iOS, Guided Access is the built-in way to keep someone inside one app.';
      r.also.push(['screentime', 'A Screen Time passcode with a 1-minute limit is a common workaround to lock a few apps.']);
      return r;
    }
    r.main = 'faceid';
    r.why = a.who === 'self'
      ? 'A Face ID prompt adds a small pause before you open the app. If that is not enough, set a daily limit in Screen Time.'
      : 'For someone who borrows your phone and doesn\'t know your passcode, the built-in lock is enough and costs nothing.';
    return r;
  }

  function li(s) { return '<li>' + s + '</li>'; }

  function render() {
    var a = { who: val('who'), ios: val('ios'), time: val('time'), pin: val('pin') };
    var n = ['who', 'ios', 'time', 'pin'].filter(function (k) { return a[k]; }).length;
    if (bar) bar.style.width = (n * 25) + '%';
    if (n < 4) { box.hidden = true; return; }
    var r = pick(a), m = M[r.main];
    var h = '<span class="pick">Our pick for you</span><h3>' + m.name + '</h3><p>' + r.why + '</p>';
    h += '<ul>' + m.steps.map(li).join('') + '</ul>';
    if (a.ios === 'unknown') h += '<p class="fine">To check your iOS: Settings > General > About > iOS Version.</p>';
    if (r.main === 'lockpilot') {
      if (a.ios === '17') h += '<p class="fine">Check that the App Store page lists your iPhone as compatible before you install.</p>';
      h += '<p><a class="btn btn-primary" href="' + store + '">Get LockPilot on the App Store</a></p>';
    }
    h += '<p><a href="' + m.link + '">Full steps</a></p>';
    if (r.also.length) {
      h += '<div class="also"><strong>Also consider:</strong> ' + r.also.map(function (x) {
        return '<a href="' + M[x[0]].link + '">' + M[x[0]].name + '</a>. ' + x[1];
      }).join(' ') + '</div>';
    }
    box.innerHTML = h;
    box.hidden = false;
  }

  form.addEventListener('change', render);
  render();
})();
