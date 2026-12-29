const byId = id => document.getElementById(id);
const seek = byId('seek'), play = byId('play'), tomorrow = byId('tomorrow');
const timers = [...document.querySelectorAll('[data-time]')];
const duration = Number(seek.max);
const pct = n => 100 * n / duration + '%';
const clock = n => [Math.floor(n / 60), n % 60].map(v => String(v).padStart(2,'0')).join(':');
let position, start, stop, minutes, remaining, playing, morning, tick;

const dial = byId('face'), tides = byId('tides');
if (dial) {
  for (let n = 0; n < 120; n++) {
    const y = n % 10 === 0 ? 36 : n % 2 === 0 ? 27 : 21;
    const w = n % 10 === 0 ? 3.1 : 1.5;
    dial.insertAdjacentHTML('beforeend', `<path d="M160 9V${y}" stroke-width="${w}" transform="rotate(${n*3},160,160)"/>`);
  }
  for (const [x,y,label] of [[160,55,'60'],[267,165,'15'],[160,275,'30'],[53,165,'45']]) {
    dial.insertAdjacentHTML('beforeend', `<text x="${x}" y="${y}" font-size="12" text-anchor="middle">${label}</text>`);
  }
  dial.insertAdjacentHTML('beforeend','<circle id="dialHand" cx="160" cy="23" r="7.5"/>');
}

if (tides) {
  // Generative contour artwork. The two boundary markers represent times, not sound amplitude.
  for (let row = 0; row < 49; row++) {
    const t = row / 48;
    let line = '';
    for (let x = -2; x <= 392; x+=2) {
      const peak = (a, b) => Math.exp(-(((x-a) / b)**2));
      const y = 114 + t*83 - (93*peak(104+116*t,66) + 54*peak(248+84*t,54))*(1-t**1.5)
        + (16-6*t)*Math.sin(x/58-3*t) + 6*Math.sin(x/22-7*t);
      line += (line ? 'L' : 'M') + x + ' ' + y.toFixed(1);
    }
    tides.insertAdjacentHTML('beforeend', `<path d="${line}" opacity="${.94-t*.74}"/>`);
  }
}

function paintInstruments() {
  const forecast = Math.min(duration,position+remaining);
  if (dial) {
    const seconds = morning ? position : remaining;
    byId('counter').textContent = clock(seconds);
    byId('dialLabel').textContent = morning ? '播放位置' : '定时停止';
    byId('unit').textContent = morning ? '昨 晚' : '分　/　秒';
    const value = seconds / 3600;
    dial.querySelectorAll('path').forEach((node, n) => node.classList.toggle('on', n < value * 120));
    byId('dialHand').setAttribute('transform', 'rotate('+value*360+',160,160)');
  }
  if (tides) {
    const a = start ?? position, b = morning ? stop : forecast;
    byId('pointA').textContent = start === null ? '从这里听' : '睡前标记';
    byId('pointB').textContent = morning ? '昨晚停止' : '预计停止';
    byId('from').textContent = clock(a);
    byId('to').textContent = clock(b);
    byId('range').hidden = false;
    const rail = document.querySelector('.rail');
    rail.style.setProperty('--start', pct(Math.min(a,b)));
    rail.style.setProperty('--span', pct(Math.abs(a-b)));
  }
  if (byId('verb')) byId('verb').textContent = playing ? '暂停' : (morning ? '继续播放' : tides ? '从此处播放' : '开始播放');
}
function paint() {
  seek.value = position;
  seek.setAttribute('aria-valuetext', clock(position));
  byId('elapsed').textContent = clock(position);
  document.body.classList.toggle('playing', playing);
  play.setAttribute('aria-label', playing ? '暂停' : '播放');
  const rail = document.querySelector('.rail');
  rail.style.setProperty('--pos', pct(position));
  rail.style.setProperty('--start', pct(Math.min(start, stop)));
  rail.style.setProperty('--span', pct(Math.abs(stop - start)));
  byId('range').hidden = start === null;
  byId('morning').hidden = !morning;
  byId('night').hidden = morning;
  tomorrow.hidden = morning;
  byId('restore').textContent = '回到睡前 ' + clock(start || 0) + ' 试听';
  timers.forEach(b => b.setAttribute('aria-pressed', Number(b.dataset.time) === minutes));
  paintInstruments();
  let message;
  if (morning) message = '昨晚 ' + clock(start) + ' → ' + clock(stop) + '　可拖动回找';
  else if (position === duration) message = '本集已结束，再次播放从头开始';
  else if (start === null) message = minutes * 60 >= duration - position ? '本集结束时停止' : '自动标记起点，' + minutes + ' 分钟后停止';
  else message = (playing ? '睡前标记 ' : '暂停于 ')+ clock(playing ? start : position) + '　余 ' + clock(Math.min(remaining, duration-position));
  // Keep changing seconds out of the live region while playing.
  byId('status').setAttribute('aria-live', playing ? 'off' : 'polite');
  byId('status').textContent = message;
}

function pause() {
  clearInterval(tick);
  playing = false;
}

function showMorning() {
  pause();
  if (start === null) start = position === duration ? 0 : position;
  if (!morning) stop = Math.min(duration, position + remaining);
  morning = true;
  position = stop;
  paint();
  byId('restore').focus({preventScroll:true});
}

function move(value) {
  position = Math.min(duration, Math.max(0, value));
  if (!morning && start !== null) stop = position;
  if (position === duration) pause();
  paint();
}

function toggle() {
  if (playing) {
    pause();
  } else {
    if (position === duration) {
      position = 0;
      if (!morning) { start = null; remaining = minutes * 60; }
    }
    if (!morning && start === null) start = stop = position;
    playing = true;
    tick = setInterval(() => {
      if (!morning) remaining--;
      move(position + 1);
      if (!morning && (remaining <= 0 || position === duration)) showMorning();
    }, 1000);
  }
  paint();
}

function reset() {
  pause();
  position = 728;
  minutes = 30;
  remaining = minutes * 60;
  start = stop = null;
  morning = false;
  paint();
}

timers.forEach(b => b.onclick = () => {
  minutes = Number(b.dataset.time);
  remaining = minutes * 60;
  paint();
});
byId('restore').onclick = () => {
  pause();
  move(start);
  toggle();
  play.focus({preventScroll:true});
};
byId('back').onclick = () => move(position - 15);
byId('forward').onclick = () => move(position + 30);
seek.oninput = () => move(Number(seek.value));
play.onclick = toggle;
tomorrow.onclick = showMorning;
byId('reset').onclick = reset;
reset();
