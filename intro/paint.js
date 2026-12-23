/* Every texture that is drawn rather than photographed. All plain 2D canvas, no filters (Safari has none). */

const HAND = '"Marker Felt", "Bradley Hand", "Segoe Print", "Comic Sans MS", casual, cursive';
const PRINT = 'Impact, "HelveticaNeue-CondensedBlack", "AvenirNextCondensed-Heavy", "Roboto Condensed", sans-serif-black, "Arial Black", sans-serif';

export function rng(seed) {
	return () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
}
function make(w, h, draw) {
	const c = document.createElement('canvas');
	c.width = w; c.height = h;
	draw(c.getContext('2d'), w, h);
	return c;
}
function rr(c, x, y, w, h, r) {
	c.beginPath();
	c.moveTo(x + r, y);
	c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
	c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r);
	c.closePath();
}
function speckle(c, w, h, n, a, seed = 3) {
	const r = rng(seed);
	for (let i = 0; i < n; i++) {
		c.fillStyle = r() < .5 ? `rgba(0,0,0,${a * r()})` : `rgba(255,255,255,${a * r()})`;
		c.fillRect(r() * w, r() * h, 1 + r() * 1.5, 1 + r() * 1.5);
	}
}

/* fine moulded-plastic / plaster grain, tiles; used as bump map */
export const grain = (size = 128, soft = 2) => make(size, size, (c) => {
	const r = rng(11), n = size, f = new Float32Array(n * n);
	for (let i = 0; i < f.length; i++) { f[i] = r(); }
	for (let k = 0; k < soft; k++) {
		const o = f.slice();
		for (let y = 0; y < n; y++) {
			for (let x = 0; x < n; x++) {
				f[y * n + x] = (o[y * n + x] * 2 + o[y * n + (x + 1) % n] + o[y * n + (x + n - 1) % n] + o[((y + 1) % n) * n + x] + o[((y + n - 1) % n) * n + x]) / 6;
			}
		}
	}
	let lo = 1, hi = 0;
	f.forEach((v) => { lo = Math.min(lo, v); hi = Math.max(hi, v); });
	const d = c.createImageData(n, n);
	f.forEach((v, i) => { const g = (v - lo) / (hi - lo) * 255; d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = g; d.data[i * 4 + 3] = 255; });
	c.putImageData(d, 0, 0);
});

/* big soft blotches so that walls and plastic are not one flat colour; tiles badly on purpose, used at large scale */
export const blotch = (base, dark, light, size = 256, seed = 5) => make(size, size, (c, w, h) => {
	const r = rng(seed);
	c.fillStyle = base; c.fillRect(0, 0, w, h);
	for (let i = 0; i < 60; i++) {
		const x = r() * w, y = r() * h, s = 20 + r() * 70;
		for (const dx of [-w, 0, w]) {
			for (const dy of [-h, 0, h]) {
				const g = c.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, s);
				g.addColorStop(0, i % 2 ? dark : light); g.addColorStop(1, 'rgba(0,0,0,0)');
				c.fillStyle = g; c.fillRect(0, 0, w, h);
			}
		}
	}
	speckle(c, w, h, 1400, .05, seed);
});

export const sky = () => make(1024, 512, (c, w, h) => {
	c.scale(2, 2); w /= 2; h /= 2;
	const g = c.createLinearGradient(0, 0, 0, h);
	g.addColorStop(0, '#0d1a38'); g.addColorStop(.35, '#223a63'); g.addColorStop(.55, '#41587e'); g.addColorStop(.69, '#77707f'); g.addColorStop(1, '#77707f');
	c.fillStyle = g; c.fillRect(0, 0, w, h);
	const r = rng(21);
	for (let i = 0; i < 120; i++) { c.fillStyle = `rgba(230,240,255,${r() * .75})`; c.beginPath(); c.arc(r() * w, r() * h * .55, .2 + r() * r() * .55, 0, 7); c.fill(); }
	const mx = 338, my = 112;
	let m = c.createRadialGradient(mx, my, 0, mx, my, 90);
	m.addColorStop(0, 'rgba(215,230,255,.75)'); m.addColorStop(.18, 'rgba(180,205,250,.32)'); m.addColorStop(1, 'rgba(150,180,240,0)');
	c.fillStyle = m; c.fillRect(0, 0, w, h);
	c.fillStyle = '#f4f3e6'; c.beginPath(); c.arc(mx, my, 13, 0, 7); c.fill();
	c.fillStyle = 'rgba(150,160,180,.4)'; [[-4, -3, 3.4], [4, 3, 2.6], [1, -6, 2]].forEach(([x, y, s]) => { c.beginPath(); c.arc(mx + x, my + y, s, 0, 7); c.fill(); });
	for (let i = 0; i < 26; i++) { // thin cloud
		const x = r() * w, y = 50 + r() * 130, s = 30 + r() * 70;
		c.save(); c.translate(x, y); c.scale(1, .13);
		m = c.createRadialGradient(0, 0, 0, 0, 0, s);
		m.addColorStop(0, 'rgba(190,205,235,.2)'); m.addColorStop(1, 'rgba(190,205,235,0)');
		c.fillStyle = m; c.fillRect(-s, -s, s * 2, s * 2); c.restore();
	}
});

/* Istanbul across the water and the neighbours' roofs; transparent above the skyline */
export const city = () => make(1536, 768, (c, w, h) => {
	c.scale(1.5, 1.5); w = 1024; h = 512;
	const r = rng(77);
	// far shore: domes, minarets, a stone tower
	c.fillStyle = '#263c5f';
	c.beginPath(); c.moveTo(0, 262);
	for (let x = 0; x <= w; x += 8) { c.lineTo(x, 236 - Math.sin(x * .006 + .6) * 26 - (r() * 9)); }
	c.lineTo(w, 300); c.lineTo(0, 300); c.fill();
	const mosque = (x, y, k) => {
		c.save(); c.translate(x, y); c.scale(k, k);
		c.fillRect(-26, -14, 52, 60); c.fillRect(-44, 4, 88, 40);
		c.beginPath(); c.arc(0, -13, 17, Math.PI, 0); c.fill();
		c.beginPath(); c.arc(-20, -10, 8, Math.PI, 0); c.arc(20, -10, 8, Math.PI, 0); c.fill();
		c.fillRect(-.7, -37, 1.4, 9);
		[-34, 34].forEach((m) => { c.fillRect(m - 1.7, -50, 3.4, 66); c.fillRect(m - 2.8, -34, 5.6, 2); c.beginPath(); c.moveTo(m - 2, -50); c.lineTo(m, -63); c.lineTo(m + 2, -50); c.fill(); });
		c.restore();
	};
	mosque(330, 214, 1.15);
	mosque(870, 216, .8);
	c.fillRect(604, 172, 22, 90); c.fillRect(601, 182, 28, 4); c.beginPath(); c.moveTo(602, 173); c.lineTo(615, 146); c.lineTo(628, 173); c.fill();
	for (let i = 0; i < 170; i++) { c.fillStyle = `rgba(255,${190 + r() * 50},${110 + r() * 60},${.3 + r() * .6})`; c.fillRect(r() * w, 222 + r() * 36, 1.8, 1.8); }
	// the water
	const g = c.createLinearGradient(0, 258, 0, 330);
	g.addColorStop(0, '#41608a'); g.addColorStop(1, '#17294a');
	c.fillStyle = g; c.fillRect(0, 258, w, 90);
	for (let i = 0; i < 260; i++) {
		const x = r() * w, d = r();
		c.fillStyle = r() < .3 ? `rgba(255,205,140,${.1 + .26 * r()})` : `rgba(170,200,240,${.05 + .12 * r()})`;
		c.fillRect(x, 260 + d * 66, 5 + r() * 16, 1.1);
	}
	// near: stacked apartment blocks, back to front
	for (let row = 0; row < 3; row++) {
		let x = -20 - r() * 40;
		const base = 296 + row * 56, tone = [0x2b, 0x1e, 0x13][row];
		while (x < w) {
			const bw = 52 + r() * 62, top = base - r() * 42 + row * 4, k = tone + r() * 9;
			c.fillStyle = `rgb(${k * .82},${k * 1.12},${k * 1.75})`;
			c.fillRect(x, top, bw, h);
			c.fillStyle = `rgba(160,195,245,${.34 - row * .05})`; c.fillRect(x, top, bw, 1.8); // moonlit edge
			c.fillStyle = 'rgba(0,0,10,.28)'; c.fillRect(x + bw - 7, top + 2, 7, h);
			const ww = 7 + row * 1.4, wh = 10 + row * 1.6, gx = 15 + row * 2.4, gy = 21 + row * 3;
			for (let wy = top + 11; wy < h; wy += gy) {
				for (let wx = x + 8; wx < x + bw - 13; wx += gx) {
					const p = r();
					if (p < .2) {
						c.fillStyle = 'rgba(255,190,100,.16)'; c.fillRect(wx - 3, wy - 3, ww + 6, wh + 6);
						c.fillStyle = ['#ffc870', '#ffdc9a', '#f5a94e'][Math.floor(r() * 3)];
					} else if (p < .225) { c.fillStyle = '#7fb8f0'; } else { c.fillStyle = 'rgba(8,14,30,.55)'; }
					c.fillRect(wx, wy, ww, wh);
					if (p < .2) { c.fillStyle = 'rgba(70,35,10,.55)'; c.fillRect(wx + ww / 2 - .5, wy, 1, wh); if (r() < .5) { c.fillRect(wx, wy, ww, wh * .3); } }
				}
			}
			const roof = () => x + 8 + r() * (bw - 20);
			c.strokeStyle = c.fillStyle = `rgb(${k * .7 + 34},${k + 44},${k * 1.4 + 62})`;
			for (let d = 0; d < 1 + r() * 2.4; d++) { // satellite dishes
				const dx = roof(), s = 4.2 + row * 1.7;
				c.save(); c.translate(dx, top - s); c.lineWidth = 1.3;
				c.beginPath(); c.moveTo(0, 0); c.lineTo(0, s); c.stroke();
				c.rotate(-.55); c.beginPath(); c.ellipse(0, 0, s, s * .82, 0, 0, 7); c.fill();
				c.strokeStyle = 'rgba(8,16,34,.8)'; c.lineWidth = .9; c.beginPath(); c.moveTo(0, s * .8); c.lineTo(s * .3, -s * .1); c.stroke();
				c.restore();
			}
			if (r() < .55) { const ax = roof(), ah = 16 + r() * 15; c.lineWidth = 1.1; c.beginPath(); c.moveTo(ax, top); c.lineTo(ax, top - ah); for (let k2 = 0; k2 < 5; k2++) { c.moveTo(ax - 7 + k2, top - ah + k2 * 3); c.lineTo(ax + 7 - k2, top - ah + k2 * 3); } c.stroke(); }
			if (r() < .5) { const tx = roof(); c.fillRect(tx, top - 11, 14, 8); c.fillRect(tx + 1, top - 4, 2, 4); c.fillRect(tx + 11, top - 4, 2, 4); }
			if (r() < .45) { const tx = roof(); c.fillRect(tx, top - 13, 7, 13); c.fillRect(tx - 1, top - 14, 9, 2.4); }
			x += bw + (r() < .3 ? 7 : 0);
		}
	}
});

export const curtain = () => make(128, 128, (c, w, h) => { // tulle, tiles
	c.clearRect(0, 0, w, h);
	c.strokeStyle = 'rgba(255,255,255,.34)'; c.lineWidth = 1;
	for (let i = 0; i < w; i += 4) { c.beginPath(); c.moveTo(i + .5, 0); c.lineTo(i + .5, h); c.moveTo(0, i + .5); c.lineTo(w, i + .5); c.stroke(); }
	c.fillStyle = 'rgba(255,255,255,.62)';
	[[32, 32], [96, 96]].forEach(([x, y]) => { for (let k = 0; k < 6; k++) { c.save(); c.translate(x, y); c.rotate(k * Math.PI / 3); c.beginPath(); c.ellipse(0, -12, 4.4, 9, 0, 0, 7); c.fill(); c.restore(); } c.beginPath(); c.arc(x, y, 3, 0, 7); c.fill(); });
});

/* ---- paper ---- */
function paper(c, w, h, tone, seed = 9) {
	c.fillStyle = tone; c.fillRect(0, 0, w, h);
	speckle(c, w, h, w * h / 60, .045, seed);
	const g = c.createLinearGradient(0, 0, w, h);
	g.addColorStop(0, 'rgba(120,80,20,.12)'); g.addColorStop(.4, 'rgba(120,80,20,0)'); g.addColorStop(1, 'rgba(120,80,20,.14)');
	c.fillStyle = g; c.fillRect(0, 0, w, h);
}

export const book = () => make(384, 540, (c, w, h) => {
	const g = c.createLinearGradient(0, 0, w, h);
	g.addColorStop(0, '#c3271f'); g.addColorStop(1, '#8e1518');
	c.fillStyle = g; c.fillRect(0, 0, w, h);
	c.fillStyle = '#f6c62b'; c.beginPath(); c.moveTo(0, 330); c.lineTo(w, 236); c.lineTo(w, 452); c.lineTo(0, 510); c.fill();
	c.fillStyle = '#fff4d8'; c.textAlign = 'center';
	c.font = `150px ${PRINT}`; c.fillText('ÖSS', w / 2, 178, 290);
	c.font = 'bold 27px "Trebuchet MS", "Noto Sans", sans-serif'; c.fillText('SAYISAL · 2006 – 2007', w / 2, 222, 330);
	c.save(); c.translate(w / 2, 372); c.rotate(-.2); c.fillStyle = '#6e0f12';
	c.font = `64px ${PRINT}`; c.fillText('SORU BANKASI', 0, 18, 350);
	c.font = 'bold 24px "Trebuchet MS", "Noto Sans", sans-serif'; c.fillText('4.500 soru  +  çözümler', 0, 56, 310); c.restore();
	c.strokeStyle = 'rgba(255,244,216,.6)'; c.lineWidth = 3; // geometry doodle
	c.beginPath(); c.arc(70, 470, 34, 0, 7); c.moveTo(36, 470); c.lineTo(104, 470); c.lineTo(70, 436); c.closePath(); c.stroke();
	c.save(); c.translate(262, 505); c.rotate(-.06); c.font = `30px ${HAND}`; c.fillStyle = '#141a3a'; c.fillText('eMRe 12-B', 0, 0, 170); c.restore();
	// wear: pale edges and a crease
	c.strokeStyle = 'rgba(255,235,210,.4)'; c.lineWidth = 5; c.strokeRect(1, 1, w - 2, h - 2);
	c.strokeStyle = 'rgba(255,235,210,.3)'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(w - 80, 0); c.quadraticCurveTo(w - 40, 40, w, 66); c.stroke();
	c.strokeStyle = 'rgba(40,0,0,.35)'; c.lineWidth = 3; c.beginPath(); c.moveTo(17, 0); c.lineTo(17, h); c.stroke();
	speckle(c, w, h, 2600, .1);
});
export const spine = (text, bg, fg) => make(512, 64, (c, w, h) => {
	const g = c.createLinearGradient(0, 0, 0, h);
	g.addColorStop(0, 'rgba(255,255,255,.22)'); g.addColorStop(.4, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.35)');
	c.fillStyle = bg; c.fillRect(0, 0, w, h);
	c.fillStyle = fg; c.font = `44px ${PRINT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, w / 2, h / 2 + 3, w - 40);
	c.fillStyle = g; c.fillRect(0, 0, w, h); speckle(c, w, h, 500, .14);
});
export const pages = () => make(64, 128, (c, w, h) => {
	c.fillStyle = '#e6d9b8'; c.fillRect(0, 0, w, h);
	const r = rng(4);
	for (let y = 0; y < h; y += 2) { c.fillStyle = `rgba(90,65,30,${.06 + r() * .32})`; c.fillRect(0, y, w, 1); }
});

export const notebook = () => make(512, 680, (c, w, h) => {
	paper(c, w, h, '#f3ecd6');
	c.strokeStyle = 'rgba(70,120,190,.36)'; c.lineWidth = 1.2;
	for (let x = 20; x < w; x += 22) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
	for (let y = 14; y < h; y += 22) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
	c.strokeStyle = 'rgba(210,60,60,.5)'; c.beginPath(); c.moveTo(64, 0); c.lineTo(64, h); c.stroke();
	const ink = '#1b2c86';
	c.strokeStyle = ink; c.fillStyle = ink; c.lineWidth = 3.4; c.lineJoin = c.lineCap = 'round';
	c.font = `34px ${HAND}`; c.textAlign = 'left'; c.fillText('Mat  -  hacim', 88, 58, 210);
	c.beginPath(); c.moveTo(86, 70); c.quadraticCurveTo(190, 64, 292, 72); c.stroke();
	// the cube
	const X = 118, Y = 218, S = 150, D = 62;
	for (let k = 0; k < 2; k++) {
		const j = k * 1.8;
		c.lineWidth = k ? 1.6 : 3.4;
		c.beginPath();
		c.moveTo(X + j, Y); c.lineTo(X + S, Y + 2 - j); c.lineTo(X + S - j, Y + S); c.lineTo(X, Y + S - 2 + j); c.closePath();
		c.moveTo(X, Y); c.lineTo(X + D, Y - D + j); c.lineTo(X + S + D, Y - D); c.lineTo(X + S, Y);
		c.moveTo(X + S + D, Y - D); c.lineTo(X + S + D - j, Y + S - D); c.lineTo(X + S, Y + S);
		c.stroke();
	}
	c.setLineDash([9, 9]); c.lineWidth = 2.2; c.beginPath(); c.moveTo(X + D, Y - D); c.lineTo(X + D, Y + S - D); c.lineTo(X + S + D, Y + S - D); c.moveTo(X + D, Y + S - D); c.lineTo(X, Y + S); c.stroke(); c.setLineDash([]);
	c.font = `32px ${HAND}`; c.fillText('a', X + S / 2, Y + S + 32); c.fillText('a', X + S + 40, Y + S - 6);
	c.font = `60px ${HAND}`; c.save(); c.translate(96, 494); c.rotate(-.03);
	c.fillText('x²/4 + a', 0, 0, 218); c.lineWidth = 3; c.beginPath(); c.ellipse(108, -18, 142, 46, -.03, .3, 6.7); c.stroke(); c.restore();
	c.font = `27px ${HAND}`; c.fillStyle = '#3a3f4a'; c.fillText('= görünmez kenar ??', 104, 570, 300);
	c.fillStyle = c.strokeStyle = '#b3261e'; c.font = `44px ${HAND}`; c.fillText('?!', 392, 330);
	c.strokeStyle = '#3a3f4a'; c.lineWidth = 2.2; // bored doodles: a flask
	c.beginPath(); c.moveTo(400, 420); c.lineTo(400, 450); c.lineTo(364, 512); c.lineTo(462, 512); c.lineTo(426, 450); c.lineTo(426, 420); c.moveTo(392, 420); c.lineTo(434, 420); c.moveTo(384, 480); c.quadraticCurveTo(412, 470, 443, 480); c.stroke();
	[[404, 496, 4], [420, 490, 3], [414, 402, 5], [424, 384, 3.4]].forEach(([x, y, s]) => { c.beginPath(); c.arc(x, y, s, 0, 7); c.stroke(); });
	c.font = `25px ${HAND}`; c.fillText('uyku...', 340, 632);
});

export const sticky = () => make(192, 192, (c, w, h) => {
	c.fillStyle = '#f7e36b'; c.fillRect(0, 0, w, h);
	const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(120,90,0,.25)'); g.addColorStop(.25, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(255,255,255,.25)');
	c.fillStyle = g; c.fillRect(0, 0, w, h);
	c.save(); c.translate(w / 2, 0); c.rotate(-.06); c.textAlign = 'center'; c.fillStyle = '#1c2a78';
	c.font = `50px ${HAND}`; c.fillText('YARIN', 0, 68, 150); c.fillText('SÖZLÜ', 0, 118, 150);
	c.font = `34px ${HAND}`; c.fillStyle = '#b3261e'; c.fillText('(mat!!)', 0, 162, 140); c.restore();
});

/* a written CD-R seen from its label side */
export const disc = (text, sub, ink) => make(256, 256, (c) => {
	c.translate(128, 128);
	for (let i = 0; i < 180; i++) {
		const a = i / 180 * Math.PI * 2, k = Math.pow(Math.abs(Math.sin(a * 1.5 + .6)), 3);
		c.fillStyle = `hsl(${(a * 115 + 190) % 360},${12 + k * 36}%,${70 + k * 17}%)`;
		c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 127, a, a + .045); c.fill();
	}
	c.strokeStyle = 'rgba(70,80,100,.4)'; c.lineWidth = 1.5;
	[124, 50, 44].forEach((q) => { c.beginPath(); c.arc(0, 0, q, 0, 7); c.stroke(); });
	c.strokeStyle = 'rgba(70,80,100,.22)'; [58, 88].forEach((y) => { c.beginPath(); c.moveTo(-86, y); c.lineTo(86, y); c.stroke(); });
	c.textAlign = 'center'; c.fillStyle = ink; c.rotate(-.05);
	c.font = `bold 46px ${HAND}`; c.fillText(text, 0, -62, 178);
	c.font = `bold 27px ${HAND}`; c.fillText(sub, 0, 82, 172);
	c.rotate(.05); c.fillStyle = '#e9edf2'; c.beginPath(); c.arc(0, 0, 38, 0, 7); c.fill();
	c.strokeStyle = 'rgba(60,70,90,.55)'; c.beginPath(); c.arc(0, 0, 38, 0, 7); c.stroke();
});

export const cassette = () => make(320, 204, (c, w, h) => {
	c.fillStyle = '#23262b'; c.fillRect(0, 0, w, h);
	c.fillStyle = '#efe6cc'; rr(c, 18, 14, w - 36, 132, 8); c.fill();
	c.fillStyle = '#d8582f'; c.fillRect(18, 58, w - 36, 12); c.fillStyle = '#e9a13b'; c.fillRect(18, 70, w - 36, 12); c.fillStyle = '#2d7f86'; c.fillRect(18, 82, w - 36, 12);
	c.fillStyle = '#1a2a70'; c.font = `bold 33px ${HAND}`; c.textAlign = 'left'; c.fillText('A   yaz 98 - slow', 32, 47, 250);
	c.fillStyle = '#17191d'; rr(c, 78, 76, 164, 48, 22); c.fill();
	[112, 208].forEach((x) => { c.fillStyle = '#ece7da'; c.beginPath(); c.arc(x, 100, 17, 0, 7); c.fill(); c.fillStyle = '#17191d'; c.beginPath(); c.arc(x, 100, 10, 0, 7); c.fill(); c.fillStyle = '#ece7da'; for (let k = 0; k < 6; k++) { c.save(); c.translate(x, 100); c.rotate(k * Math.PI / 3); c.fillRect(-1.6, -11, 3.2, 5); c.restore(); } });
	c.fillStyle = '#3a2a22'; c.fillRect(134, 88, 52, 24);
	c.fillStyle = '#333840'; c.beginPath(); c.moveTo(62, h); c.lineTo(76, 158); c.lineTo(w - 76, 158); c.lineTo(w - 62, h); c.fill();
	c.fillStyle = '#0c0d10'; [96, 130, 190, 224].forEach((x) => { c.beginPath(); c.arc(x, 184, 7, 0, 7); c.fill(); });
	c.fillStyle = '#777c86'; [[10, 10], [w - 10, 10], [10, h - 10], [w - 10, h - 10]].forEach(([x, y]) => { c.beginPath(); c.arc(x, y, 5, 0, 7); c.fill(); });
});

/* legends of a Turkish Q keyboard; `keys` comes from the geometry so that both always agree */
export const legends = (keys, bw, bd) => make(1024, Math.round(1024 * bd / bw), (c, w) => {
	const k = w / bw;
	c.clearRect(0, 0, w, 1024);
	c.fillStyle = '#2b2a28'; c.textAlign = 'left'; c.textBaseline = 'alphabetic';
	keys.forEach((e) => {
		if (!e.label) { return; }
		const long = e.label.length > 1;
		c.font = `bold ${long ? 13 : 19}px Arial, "Noto Sans", sans-serif`;
		c.fillText(e.label, (e.x + bw / 2 - e.w / 2) * k + 10, (e.z + bd / 2) * k + (long ? 3 : 4), e.w * k - 14);
	});
});

export const pad = () => make(320, 280, (c, w, h) => {
	c.fillStyle = '#173a56'; c.fillRect(0, 0, w, h);
	for (let i = 0; i < 26; i++) {
		c.strokeStyle = `rgba(${90 + i * 4},${190 - i * 2},205,${.1 + (i % 4 === 0 ? .2 : 0)})`; c.lineWidth = 2.4;
		c.beginPath();
		for (let x = 0; x <= w; x += 8) { const y = i * 15 - 40 + Math.sin(x * .02 + i * .22) * 24 + Math.sin(x * .006) * 34; x ? c.lineTo(x, y) : c.moveTo(x, y); }
		c.stroke();
	}
	const g = c.createRadialGradient(w * .5, h * .45, 10, w * .5, h * .45, 120); // worn where the mouse lives
	g.addColorStop(0, 'rgba(190,205,205,.2)'); g.addColorStop(1, 'rgba(190,205,205,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h);
	speckle(c, w, h, 5000, .12);
});

export const grille = () => make(64, 64, (c, w, h) => { // speaker cloth, tiles
	c.fillStyle = '#6d6350'; c.fillRect(0, 0, w, h);
	for (let y = 0; y < 8; y++) { for (let x = 0; x < 8; x++) { c.fillStyle = '#2a251c'; c.beginPath(); c.arc(x * 8 + (y % 2) * 4 + 2, y * 8 + 4, 2.5, 0, 7); c.fill(); } }
});

export const phoneScreen = () => make(168, 128, (c, w, h) => {
	const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#b9dc62'); g.addColorStop(1, '#93bd45');
	c.fillStyle = g; c.fillRect(0, 0, w, h);
	c.fillStyle = '#1f3310';
	for (let i = 0; i < 4; i++) { c.fillRect(8, 30 - i * 6, 5 + i * 2, 4); c.fillRect(w - 15 - i * 0, 30 - i * 6, 8, 4); }
	c.font = 'bold 19px "Courier New", monospace'; c.textAlign = 'center'; c.fillText('23:47', w / 2, 26);
	c.lineWidth = 4; c.strokeStyle = '#1f3310'; c.strokeRect(62, 40, 44, 28); c.beginPath(); c.moveTo(62, 40); c.lineTo(84, 58); c.lineTo(106, 40); c.stroke();
	c.font = 'bold 21px "Courier New", monospace'; c.fillText('1 yeni mesaj', w / 2, 94, w - 12); c.font = 'bold 17px "Courier New", monospace'; c.fillText('Oku', w / 2, 118);
	c.fillStyle = 'rgba(160,200,80,.35)'; for (let x = 0; x < w; x += 4) { c.fillRect(x, 0, 1, h); } for (let y = 0; y < h; y += 4) { c.fillRect(0, y, w, 1); }
});

/* light through a window: used for the moon patch on the desk and for passing headlights */
export const pane = () => make(256, 256, (c, w, h) => {
	c.fillStyle = '#000'; c.fillRect(0, 0, w, h);
	c.shadowColor = '#fff'; c.shadowBlur = 16; c.shadowOffsetX = 2000; c.fillStyle = '#fff';
	[[40, 34], [134, 34]].forEach(([x, y]) => { c.fillRect(x - 2000, y, 82, 56); c.fillRect(x - 2000, y + 70, 82, 120); });
});

export const soft = () => make(64, 64, (c) => {
	const g = c.createRadialGradient(32, 32, 0, 32, 32, 32);
	g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.25, 'rgba(255,255,255,.42)'); g.addColorStop(.6, 'rgba(255,255,255,.1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
	c.fillStyle = g; c.fillRect(0, 0, 64, 64);
});

/* contact shadows of everything that stands on the desk, painted once from the real footprints */
export const contact = (list, x0, z0, dw, dd) => make(1024, Math.round(1024 * dd / dw), (c, w, h) => {
	const k = w / dw;
	c.clearRect(0, 0, w, h);
	const edge = c.createLinearGradient(0, 0, 0, h); // the corner under the wall
	edge.addColorStop(0, 'rgba(20,14,10,.75)'); edge.addColorStop(.22, 'rgba(20,14,10,0)'); c.fillStyle = edge; c.fillRect(0, 0, w, h);
	list.forEach(([x, z, sx, sz, rot, blur, a, round]) => {
		for (const [b, q] of [[blur, a * .62], [blur * .28, a * .7]]) { // wide and tight
			c.save();
			c.translate((x - x0) * k, (z - z0) * k); c.rotate(-rot);
			c.shadowColor = `rgba(14,8,6,${q})`; c.shadowBlur = b * k; c.shadowOffsetX = 4000; c.fillStyle = '#000';
			// shadowOffset ignores transforms, the shape does not: put the shape 4000 px to the left in screen space
			c.rotate(rot); c.translate(-4000, 0); c.rotate(-rot);
			c.beginPath();
			if (round) { c.ellipse(0, 0, sx * k / 2, sz * k / 2, 0, 0, 7); } else { rr(c, -sx * k / 2, -sz * k / 2, sx * k, sz * k, Math.min(sx, sz) * k * .12); }
			c.fill(); c.restore();
		}
	});
});

export const grainUrl = () => make(160, 160, (c, w, h) => {
	const d = c.createImageData(w, h), r = rng(99);
	for (let i = 0; i < w * h; i++) { const v = r() < .5 ? 0 : 255; d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = r() * 255; }
	c.putImageData(d, 0, 0);
}).toDataURL('image/png');
