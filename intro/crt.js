/* What the monitor shows: an invented 2006 desktop with a chat window and the real download progress. */

const W = 512, H = 384, SCALE = 2;
const UI = 'Tahoma, "Trebuchet MS", Roboto, "Noto Sans", Verdana, sans-serif'; // iPhones have the second, Android the third

const NICK = {
	e: { name: 'eMRe', color: '#c2410c' },
	o: { name: '-=OnuR=-', color: '#1d4ed8' },
	m: { name: '~ömer~', color: '#0f7a3d' },
};

const CHAT = [
	['e', 'slm'],
	['o', 'beyler'],
	['o', 'beylerrr'],
	['m', 'ne var'],
	['o', 'yarın ilk ders ne'],
	['m', 'mat'],
	['o', 'offf'],
	['e', 'sözlü var yalnız'],
	['o', '???'],
	['o', 'ne sözlüsü'],
	['e', 'iki haftadır söylüyo adam'],
	['o', 'ben yokum yarın o zaman'],
	['m', 'ne demek yokum'],
	['o', 'hastayım. öhö'],
	['m', 'yazıyla öksürülmüyo onur'],
	['nudge', 'eMRe titreşim gönderdi'],
	['o', 'keşke görünmez olsam ya'],
	['m', '...', 1.1],
	['m', 'bi dk', .7],
	['m', 'aklıma bişey geldi', 1],
	['e', 'yine mi'],
	['m', 'yarın kola getirin'],
	['o', 'ne alaka'],
	['m', 'getirin işte'],
	['m', 'ben çıktım annem fişi çekiyo'],
	['off', '~ömer~ çevrimdışı', .9],
];

export function createCrt({ onKey, onNudge }) {
	const canvas = document.createElement('canvas');
	canvas.width = W * SCALE;
	canvas.height = H * SCALE;
	const g = canvas.getContext('2d', { alpha: false });
	g.scale(SCALE, SCALE);
	const back = document.createElement('canvas');
	back.width = canvas.width;
	back.height = canvas.height;

	const s = {
		dirty: true, clock: 0, last: -1,
		lines: [], typing: null, input: '', caret: true, shake: 0,
		progress: 0, shownPct: -1, eta: '', done: false, ready: false, hop: 0, speed: '56.6',
		started: false, finished: false,
	};

	/* ---- drawing helpers ---- */
	const rr = (c, x, y, w, h, r) => {
		c.beginPath();
		c.moveTo(x + r, y);
		c.arcTo(x + w, y, x + w, y + h, r);
		c.arcTo(x + w, y + h, x, y + h, r);
		c.arcTo(x, y + h, x, y, r);
		c.arcTo(x, y, x + w, y, r);
		c.closePath();
	};
	const grad = (c, y0, y1, ...stops) => {
		const l = c.createLinearGradient(0, y0, 0, y1);
		stops.forEach((k, i) => l.addColorStop(i / (stops.length - 1), k));
		return l;
	};
	const font = (c, px, weight = '') => { c.font = `${weight} ${px}px ${UI}`; };

	/* ---- the still part: wallpaper, icons, taskbar ---- */
	(function wallpaper() {
		const c = back.getContext('2d', { alpha: false });
		c.scale(SCALE, SCALE);
		const sky = c.createLinearGradient(0, 0, W * .4, H);
		sky.addColorStop(0, '#0a2a5e'); sky.addColorStop(.5, '#136a8f'); sky.addColorStop(1, '#2bb08a');
		c.fillStyle = sky;
		c.fillRect(0, 0, W, H);
		for (let i = 0; i < 9; i++) { // ribbons of light
			c.beginPath();
			const y = 90 + i * 24;
			c.moveTo(-10, y + 90);
			c.bezierCurveTo(150, y - 120 + i * 8, 300, y + 170 - i * 14, W + 10, y - 60);
			c.lineTo(W + 10, y - 34 + i * 3);
			c.bezierCurveTo(300, y + 200 - i * 14, 150, y - 96 + i * 8, -10, y + 104);
			c.fillStyle = `rgba(190,255,225,${.035 + i * .009})`;
			c.fill();
		}
		for (let i = 0; i < 16; i++) { // bubbles
			const x = 380 + Math.sin(i * 5.1) * 120, y = 190 + Math.cos(i * 3.7) * 170, r = 3 + (i * 7 % 13);
			c.strokeStyle = 'rgba(225,255,240,.33)'; c.lineWidth = 1;
			c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke();
			c.fillStyle = 'rgba(255,255,255,.4)';
			c.beginPath(); c.arc(x - r * .35, y - r * .35, r * .2, 0, 7); c.fill();
		}
		const icon = (x, y, label, draw) => {
			c.save(); c.translate(x, y); draw(); c.restore();
			font(c, 12.5); c.textAlign = 'center';
			c.fillStyle = 'rgba(0,20,40,.8)'; c.fillText(label, x + 1, y + 32);
			c.fillStyle = '#fff'; c.fillText(label, x, y + 31);
		};
		const folder = (k1, k2) => () => {
			c.fillStyle = k2; rr(c, -15, -13, 14, 8, 2); c.fill();
			c.fillStyle = grad(c, -10, 14, k1, k2); rr(c, -16, -9, 32, 23, 3); c.fill();
			c.fillStyle = 'rgba(255,255,255,.45)'; c.fillRect(-14, -7, 28, 2);
		};
		icon(462, 30, 'Ödevler', folder('#ffe08a', '#e0a32c'));
		icon(462, 92, 'Müzik', () => {
			folder('#9fd4ff', '#3a86d0')();
			c.fillStyle = '#fff'; c.beginPath(); c.arc(-3, 8, 3.4, 0, 7); c.arc(6, 6, 3.4, 0, 7); c.fill();
			c.fillRect(-.8, -4, 1.8, 12); c.fillRect(8, -6, 1.8, 12); c.fillRect(-.8, -6, 10.6, 3);
		});
		icon(462, 154, 'Oyunlar', () => {
			c.fillStyle = grad(c, -10, 14, '#e8ebf5', '#8d96b5'); rr(c, -17, -9, 34, 21, 10); c.fill();
			c.fillStyle = '#39425e'; c.fillRect(-11, -1, 9, 3); c.fillRect(-8, -4, 3, 9);
			c.fillStyle = '#e2483d'; c.beginPath(); c.arc(6, 3, 2.4, 0, 7); c.fill();
			c.fillStyle = '#3ab56a'; c.beginPath(); c.arc(11, -1, 2.4, 0, 7); c.fill();
		});
		// taskbar
		c.fillStyle = grad(c, H - 28, H, '#7fb2ee', '#2f6fc4', '#2660b4', '#1b4a92');
		c.fillRect(0, H - 28, W, 28);
		c.fillStyle = 'rgba(255,255,255,.5)'; c.fillRect(0, H - 28, W, 1);
		c.fillStyle = grad(c, H - 26, H, '#ffd58a', '#f0912c', '#c9641a');
		rr(c, 3, H - 25, 66, 22, 11); c.fill();
		c.strokeStyle = 'rgba(90,40,0,.55)'; c.stroke();
		font(c, 14, 'bold'); c.textAlign = 'center'; c.fillStyle = '#fff';
		c.fillText('menü', 36, H - 9);
		const task = (x, w, label, on) => {
			c.fillStyle = on ? grad(c, H - 25, H - 3, '#17407f', '#2a62b3') : grad(c, H - 25, H - 3, '#6ea4e6', '#3a78cb');
			rr(c, x, H - 25, w, 22, 4); c.fill();
			c.fillStyle = '#fff'; font(c, 12.5); c.textAlign = 'left'; c.fillText(label, x + 9, H - 9.5, w - 16);
		};
		task(78, 144, 'Onur, Ömer', true);
		task(227, 108, 'İksir.exe', false);
		c.fillStyle = grad(c, H - 27, H, '#54b4e8', '#1d7fc4'); c.fillRect(W - 78, H - 27, 78, 27);
		c.fillStyle = 'rgba(0,30,70,.4)'; c.fillRect(W - 79, H - 27, 1, 27);
		c.fillStyle = '#d9f3ff'; // speaker
		c.beginPath(); c.moveTo(W - 70, H - 16); c.lineTo(W - 66, H - 16); c.lineTo(W - 61, H - 21); c.lineTo(W - 61, H - 6); c.lineTo(W - 66, H - 11); c.lineTo(W - 70, H - 11); c.fill();
		font(c, 14); c.textAlign = 'right'; c.fillStyle = '#fff'; c.fillText('23:47', W - 10, H - 9);
	}());

	function frame(x, y, w, h, title, active) {
		g.fillStyle = 'rgba(0,10,30,.28)'; rr(g, x + 3, y + 4, w, h, 7); g.fill();
		g.fillStyle = active ? '#1f8f86' : '#4f8f9c'; rr(g, x, y, w, h, 7); g.fill();
		g.fillStyle = active ? grad(g, y, y + 23, '#8fe6d2', '#2aa694', '#178072') : grad(g, y, y + 23, '#b9dbe0', '#6aa5b1', '#558f9c');
		rr(g, x + 1, y + 1, w - 2, 30, 6); g.fill();
		g.fillStyle = '#ece9dc'; g.fillRect(x + 3, y + 23, w - 6, h - 26);
		font(g, 14, 'bold'); g.textAlign = 'left';
		g.fillStyle = 'rgba(0,50,45,.7)'; g.fillText(title, x + 26, y + 18, w - 90);
		g.fillStyle = '#fff'; g.fillText(title, x + 25, y + 17, w - 90);
		for (let i = 0; i < 3; i++) {
			const bx = x + w - 20 - i * 18;
			g.fillStyle = i ? 'rgba(255,255,255,.35)' : '#e8604c';
			g.beginPath(); g.arc(bx + 7, y + 12, 6.6, 0, 7); g.fill();
			g.strokeStyle = '#fff'; g.lineWidth = 1.5;
			g.beginPath();
			if (i === 0) { g.moveTo(bx + 4.4, y + 9.4); g.lineTo(bx + 9.6, y + 14.6); g.moveTo(bx + 9.6, y + 9.4); g.lineTo(bx + 4.4, y + 14.6); }
			if (i === 1) { g.rect(bx + 4, y + 9.4, 6, 5); }
			if (i === 2) { g.moveTo(bx + 4, y + 14); g.lineTo(bx + 10, y + 14); }
			g.stroke();
		}
	}

	const CW = 398, CX = 8, CY = 6, CH = 290;
	const LINE = 23, AREA_Y = CY + 48, AREA_H = 170, TEXT_X = CX + 14, TEXT_W = CW - 44;

	function wrap(who, text) {
		font(g, 18, 'bold');
		const nick = NICK[who] ? NICK[who].name + ': ' : '';
		const first = nick ? g.measureText(nick).width : 0;
		font(g, 18);
		const rows = [];
		let row = '', x = first;
		text.split(' ').forEach((word) => {
			const w = g.measureText((row ? ' ' : '') + word).width;
			if (x + w > TEXT_W && row) { rows.push(row); row = word; x = g.measureText(word).width; } else { row += (row ? ' ' : '') + word; x += w; }
		});
		rows.push(row);
		return { who, nick, first, rows };
	}

	function chatWindow(ox, oy) {
		g.save();
		g.translate(ox, oy);
		frame(CX, CY, CW, CH, 'Sohbet', true);
		g.fillStyle = '#3ad16f'; g.beginPath(); g.arc(CX + 14, CY + 12, 5, 0, 7); g.fill();
		g.strokeStyle = '#fff'; g.lineWidth = 1.2; g.stroke();
		// who is here
		g.fillStyle = grad(g, CY + 23, CY + 46, '#fdfdf6', '#d8e9e2'); g.fillRect(CX + 3, CY + 23, CW - 6, 23);
		font(g, 13); g.fillStyle = '#41605a'; g.textAlign = 'left';
		g.fillText('Kime:', CX + 12, CY + 39);
		const who = (x, key, off) => {
			font(g, 13, 'bold');
			g.fillStyle = off ? '#9aa39f' : NICK[key].color;
			g.beginPath(); g.arc(x + 4, CY + 34.5, 4, 0, 7); g.fill();
			g.fillText(NICK[key].name, x + 13, CY + 39);
			return x + 13 + g.measureText(NICK[key].name).width;
		};
		who(who(CX + 52, 'o') + 14, 'm', s.finished);
		// messages
		g.fillStyle = '#fff'; g.fillRect(CX + 7, AREA_Y, CW - 14, AREA_H);
		g.strokeStyle = '#9db8b0'; g.lineWidth = 1; g.strokeRect(CX + 7.5, AREA_Y + .5, CW - 15, AREA_H - 1);
		let n = 0;
		const max = Math.floor((AREA_H - 6) / LINE);
		const show = [];
		for (let i = s.lines.length - 1; i >= 0 && n < max; i--) { n += s.lines[i].rows.length; show.unshift(s.lines[i]); }
		let y = AREA_Y + 21 + Math.min(0, max - n) * LINE;
		g.save(); g.beginPath(); g.rect(CX + 8, AREA_Y + 1, CW - 16, AREA_H - 2); g.clip();
		show.forEach((l) => {
			if (!l.nick) {
				g.fillStyle = l.who === 'off' ? '#eef0ee' : '#fff3c9';
				g.fillRect(CX + 8, y - 17, CW - 31, LINE);
				font(g, 17, 'italic'); g.fillStyle = l.who === 'off' ? '#6d7672' : '#9a6a00'; g.textAlign = 'left';
				g.fillText((l.who === 'off' ? '○ ' : '≈ ') + l.rows[0], TEXT_X, y);
				y += LINE;
				return;
			}
			g.textAlign = 'left';
			font(g, 18, 'bold'); g.fillStyle = NICK[l.who].color; g.fillText(l.nick, TEXT_X, y);
			font(g, 18); g.fillStyle = '#15191c';
			l.rows.forEach((r, i) => { g.fillText(r, TEXT_X + (i ? 0 : l.first), y); y += LINE; });
		});
		g.restore();
		// scrollbar
		g.fillStyle = '#e6ece8'; g.fillRect(CX + CW - 22, AREA_Y + 1, 14, AREA_H - 2);
		const total = Math.max(max, s.lines.length), th = Math.max(24, (AREA_H - 8) * max / total);
		g.fillStyle = grad(g, AREA_Y, AREA_Y + AREA_H, '#7cc9bb', '#3d9e90');
		rr(g, CX + CW - 20, AREA_Y + AREA_H - th - 4, 10, th, 4); g.fill();
		// status
		const sy = AREA_Y + AREA_H + 16;
		font(g, 15, 'italic'); g.fillStyle = '#4c6660'; g.textAlign = 'left';
		if (s.typing && s.typing !== 'e') { g.fillText(NICK[s.typing].name + ' yazıyor' + '.'.repeat(1 + (Math.floor(s.clock * 3) % 3)), CX + 11, sy); }
		// input
		const iy = sy + 6, ih = CY + CH - iy - 8;
		g.fillStyle = '#fff'; g.fillRect(CX + 7, iy, CW - 86, ih);
		g.strokeStyle = '#7aa79c'; g.strokeRect(CX + 7.5, iy + .5, CW - 87, ih - 1);
		font(g, 18); g.fillStyle = '#15191c';
		g.fillText(s.input, TEXT_X, iy + 21);
		if (s.caret) { g.fillRect(TEXT_X + 1 + g.measureText(s.input).width, iy + 7, 1.6, 17); }
		g.fillStyle = grad(g, iy, iy + ih, '#fafff9', '#b9ddd0'); rr(g, CX + CW - 73, iy, 66, ih, 5); g.fill();
		g.strokeStyle = '#5e9c8e'; g.stroke();
		font(g, 14); g.fillStyle = '#24514a'; g.textAlign = 'center'; g.fillText('Gönder', CX + CW - 40, iy + ih / 2 + 5);
		g.restore();
	}

	function copyWindow() {
		const w = 268, h = 101, x = W - w - 6, y = H - 28 - h - 4;
		frame(x, y, w, h, s.ready ? 'İksir.exe indirildi' : 'İksir.exe indiriliyor…', s.ready);
		g.fillStyle = '#4be08a'; rr(g, x + 9, y + 6, 11, 12, 2); g.fill();
		g.fillStyle = '#0c5c34'; g.fillRect(x + 12, y + 4, 5, 4);
		// a flask dripping into a folder
		const t = s.hop;
		g.save(); g.translate(x + 28, y + 42);
		g.strokeStyle = '#4a6f8c'; g.lineWidth = 1.6; g.fillStyle = '#eafcff';
		g.beginPath(); g.moveTo(-4, -11); g.lineTo(-4, -4); g.lineTo(-11, 9); g.lineTo(11, 9); g.lineTo(4, -4); g.lineTo(4, -11); g.closePath(); g.fill(); g.stroke();
		g.fillStyle = '#43d07c'; g.beginPath(); g.moveTo(-7, 2); g.lineTo(7, 2); g.lineTo(10, 8); g.lineTo(-10, 8); g.fill();
		g.restore();
		g.fillStyle = '#e0a32c'; rr(g, x + w - 42, y + 32, 12, 7, 2); g.fill();
		g.fillStyle = '#ffd873'; rr(g, x + w - 43, y + 36, 30, 18, 3); g.fill();
		for (let i = 0; i < 3; i++) {
			const k = ((t + i * 3) % 9) / 9, px = x + 46 + k * (w - 100), py = y + 44 - Math.sin(k * Math.PI) * 13;
			g.fillStyle = `rgba(52,190,108,${s.ready ? 0 : .35 + .65 * Math.sin(k * Math.PI)})`;
			g.beginPath(); g.arc(px, py, 3.4, 0, 7); g.fill();
		}
		// blocks
		const bx = x + 10, by = y + 59, bw = w - 20, N = 22;
		g.fillStyle = '#fff'; rr(g, bx, by, bw, 15, 3); g.fill();
		g.strokeStyle = '#7d8f8a'; g.lineWidth = 1; g.stroke();
		const full = Math.floor(s.progress * N + 1e-6), cw = (bw - 6) / N;
		for (let i = 0; i < N; i++) {
			if (i >= full) { break; }
			g.fillStyle = grad(g, by + 2, by + 13, '#a9f0bd', '#38c765', '#8fe8a8');
			g.fillRect(bx + 3 + i * cw, by + 2.5, cw - 2, 10);
		}
		font(g, 15); g.fillStyle = '#26332f'; g.textAlign = 'left';
		g.fillText(s.eta, x + 10, y + h - 10, w - 20);
	}

	function draw() {
		g.setTransform(1, 0, 0, 1, 0, 0);
		g.drawImage(back, 0, 0);
		g.setTransform(SCALE, 0, 0, SCALE, 0, 0);
		const k = s.shake > 0 ? Math.min(1, s.shake * 2) * 9 : 0;
		chatWindow(k ? Math.round((Math.random() - .5) * 2 * k) : 0, k ? Math.round((Math.random() - .5) * 2 * k) : 0);
		copyWindow();
	}

	/* ---- the conversation: a small generator, resumed after the number of seconds it yields ---- */
	function* talk() {
		yield .5;
		for (const [who, text, slow = 1] of CHAT) {
			if (who === 'nudge') {
				yield .9;
				s.lines.push(wrap(who, text));
				s.shake = .75;
				onNudge();
				yield 1.5;
			} else if (who === 'off') {
				yield 1.3;
				s.lines.push(wrap(who, text));
				s.finished = true;
			} else if (who === 'e') {
				yield .45;
				s.typing = 'e';
				for (const ch of text) {
					s.input += ch;
					onKey(ch);
					s.dirty = true;
					yield .075 + Math.random() * .09 + (ch === ' ' ? .06 : 0);
				}
				yield .22;
				onKey('\n');
				s.input = '';
				s.typing = null;
				s.lines.push(wrap(who, text));
				yield .55;
			} else {
				yield (.2 + Math.random() * .35) * slow;
				s.typing = who;
				s.dirty = true;
				yield Math.min(2.1, .5 + text.length * .062) * slow;
				s.typing = null;
				s.lines.push(wrap(who, text));
				yield .3 + Math.min(.6, text.length * .02);
			}
			s.dirty = true;
		}
	}
	let story = null, wait = 0;

	function etaText() {
		if (s.ready) { return 'Tamamlandı. Başlamaya hazır!'; }
		if (s.progress >= .999) { return 'İndirildi, kuruluyor' + '.'.repeat(1 + Math.floor(s.clock * 2) % 3); }
		const p = s.progress, spent = s.clock - (s.t0 || 0);
		let left = '--:--';
		if (p > .02 && spent > 1) {
			const sec = Math.min(5999, Math.ceil(spent / p * (1 - p)));
			left = String(Math.floor(sec / 60)).padStart(2, '0') + ':' + String(sec % 60).padStart(2, '0');
		}
		return `${s.speed} KB/sn · kalan süre ${left}`;
	}

	return {
		canvas,
		startChat() { if (!s.started) { s.started = true; story = talk(); wait = 0; } },
		progress(p) { if (s.t0 === undefined) { s.t0 = s.clock; } s.progress = p; },
		ready() { s.ready = true; s.progress = 1; s.dirty = true; },
		get finished() { return s.finished; },
		/* returns true when the texture must be uploaded; never more than 12 times a second */
		update(dt) {
			s.clock += dt;
			if (story) {
				wait -= dt;
				let guard = 0;
				while (wait <= 0 && guard++ < 400) {
					const r = story.next();
					if (r.done) { story = null; break; }
					wait += r.value;
				}
			}
			if (s.shake > 0) { s.shake -= dt; s.dirty = true; }
			const tick = Math.floor(s.clock * 12);
			if (tick === s.last) { return false; }
			s.last = tick;
			if (tick % 6 === 0) {
				const caret = Math.floor(s.clock * 2) % 2 === 0;
				if (caret !== s.caret) { s.caret = caret; s.dirty = true; }
			}
			if (tick % 3 === 0 && !s.ready) { s.hop = (s.hop + 1) % 9; s.dirty = true; }
			if (tick % 9 === 0 && !s.ready) { s.speed = (56 + Math.random() * .6).toFixed(1); }
			if (tick % 4 === 0 && s.typing) { s.dirty = true; }
			if (tick % 6 === 0) { const e = etaText(); if (e !== s.eta) { s.eta = e; s.dirty = true; } }
			if (!s.dirty) { return false; }
			s.dirty = false;
			draw();
			return true;
		},
		/* tools only */
		skip(sec) { for (let t = 0; t < sec; t += .05) { this.update(.05); } s.shake = 0; s.dirty = true; },
		dispose() { canvas.width = canvas.height = back.width = back.height = 1; story = null; },
	};
}
