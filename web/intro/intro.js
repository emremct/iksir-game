/*
 * İksir: the opening scene. Emre's desk, one night in 2006.
 * One unit is 10 cm. The desk top is y = 0, the wall is behind at -z, the chair is at +z.
 * create() builds everything and resolves once the shaders are compiled; the shell then calls
 * play(), progress(0..1), ready(), dive(flash) and dispose().
 *
 * vendor/three.min.js is three 0.188 cut down with esbuild to the classes imported here (T.*):
 * to use another one, bundle again from three/build/three.module.js with that name added.
 */
import * as T from './vendor/three.min.js';
import { gsap } from './vendor/gsap.min.js';
import { createCrt } from './crt.js';
import * as P from './paint.js';

const { PI, sin, cos, abs, min, max } = Math;
const breathe = () => new Promise((r) => setTimeout(r, 0));

export async function create({ box, raf, base, onLost }) {
	const renderer = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', stencil: false }); // throws without WebGL
	/* gsap keeps the requestAnimationFrame it finds here: hand it the real one, not the shell's slow gate */
	const gate = window.requestAnimationFrame;
	window.requestAnimationFrame = raf;
	gsap.config({ autoSleep: 0 });
	gsap.ticker.wake();
	gsap.ticker.lagSmoothing(120, 33);
	window.requestAnimationFrame = gate;

	const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
	const bag = []; // everything with a dispose()
	const keep = (x) => { bag.push(x); return x; };
	let dead = false;
	try {
		return await build();
	} catch (e) {
		gsap.ticker.sleep();
		bag.forEach((x) => x.dispose());
		renderer.dispose();
		renderer.forceContextLoss();
		throw e;
	}

	async function build() {
		renderer.toneMapping = T.ACESFilmicToneMapping;
		renderer.toneMappingExposure = 1.12;
		renderer.shadowMap.enabled = true;
		renderer.shadowMap.type = T.PCFShadowMap;
		renderer.shadowMap.autoUpdate = false;
		renderer.setClearColor(0x05080f);
		const scene = new T.Scene();
		const camera = new T.PerspectiveCamera(30, 2, .1, 90);
		const lost = (e) => { e.preventDefault(); if (!dead) { onLost('WebGL context lost'); } };
		renderer.domElement.addEventListener('webglcontextlost', lost);

		/* ============================ textures and materials ============================ */
		const tex = (canvas, { repeat, srgb = true, aniso = 4, mips = true, live = false } = {}) => {
			const t = keep(new T.CanvasTexture(canvas));
			if (srgb) { t.colorSpace = T.SRGBColorSpace; }
			if (repeat) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(repeat, repeat); }
			t.anisotropy = aniso;
			if (!mips) { t.generateMipmaps = false; t.minFilter = T.LinearFilter; }
			if (!live) { t.onUpdate = () => { t.onUpdate = null; canvas.width = canvas.height = 1; }; } // it is on the GPU now: phones are short of canvas memory
			return t;
		};
		const load = async (file) => {
			const img = new Image();
			img.src = base + 'tex/' + file;
			await img.decode();
			const t = keep(new T.Texture(img));
			t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true;
			return t;
		};
		const [oak, posters] = await Promise.all([load('oak.jpg'), load('posters.jpg')]);
		oak.wrapS = oak.wrapT = T.RepeatWrapping;

		const grain = tex(P.grain(), { repeat: 1, srgb: false });
		const fine = tex(P.grain(128, 1), { repeat: 3.2, srgb: false });
		const std = (color, roughness, more = {}) => {
			const { cast = true, receive = true, ...rest } = more;
			const m = keep(new T.MeshStandardMaterial({ color, roughness, ...rest }));
			m.userData = { cast, receive };
			return m;
		};
		const beigeMap = tex(P.blotch('#dbd2b4', 'rgba(150,112,45,.1)', 'rgba(255,250,228,.13)'), { repeat: .14 });
		const M = {
			beige: std(0xffffff, .4, { map: beigeMap }),
			beigeDark: std(0xb9ab88, .6),
			key: std(0xe4dabd, .5),
			keyDark: std(0xb5aa8c, .52),
			slot: std(0x16130f, .8),
			black: std(0x17181b, .45),
			cable: std(0xa89c7e, .55),
			chrome: std(0xdfe2e8, .32, { metalness: 1 }),
			enamel: std(0xa3241c, .3, { side: T.DoubleSide }),
			white: std(0xeeeae0, .38),
			frame: std(0xcfcabd, .42),
			wood: std(0xb98d63, .46, { map: oak }),
			yellow: std(0xe7ad2b, .45),
			pink: std(0xd98a86, .8),
			green: std(0x1f9d55, .4),
			sugar: std(0xffffff, .85),
			terracotta: std(0x9c4f2e, .8),
			plant: std(0x3b6b3d, .75),
			phone: std(0x26365c, .34),
			silver: std(0xaab0b8, .34, { metalness: .65 }),
		};
		await breathe();

		/* ============================ geometry helpers ============================ */
		const mat4 = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => new T.Matrix4().compose(
			new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), typeof s === 'number' ? new T.Vector3(s, s, s) : new T.Vector3(...s));
		const a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3();
		/* uv from the dominant axis: one texture density for every shape */
		function boxUV(g) {
			const p = g.attributes.position, uv = new Float32Array(p.count * 2);
			for (let i = 0; i < p.count; i += 3) {
				a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1); c.fromBufferAttribute(p, i + 2);
				b.sub(a); c.sub(a); b.cross(c);
				const x = abs(b.x), y = abs(b.y), z = abs(b.z);
				for (let k = 0; k < 3; k++) {
					c.fromBufferAttribute(p, i + k);
					const j = (i + k) * 2;
					if (y >= x && y >= z) { uv[j] = c.x; uv[j + 1] = c.z; } else if (x >= z) { uv[j] = c.z; uv[j + 1] = c.y; } else { uv[j] = c.x; uv[j + 1] = c.y; }
				}
			}
			g.setAttribute('uv', new T.BufferAttribute(uv, 2));
			return g;
		}
		/* collect static parts per parent and material; merged into one mesh each at the end */
		const buckets = new Map();
		function put(parent, geo, material, m, ownUV = false) {
			let g = geo.index ? geo.toNonIndexed() : geo.clone();
			geo.dispose();
			if (m) { g.applyMatrix4(m); }
			if (!ownUV) { boxUV(g); }
			for (const k of Object.keys(g.attributes)) { if (!['position', 'normal', 'uv'].includes(k)) { g.deleteAttribute(k); } }
			if (!buckets.has(parent)) { buckets.set(parent, new Map()); }
			const q = buckets.get(parent);
			if (!q.has(material)) { q.set(material, []); }
			q.get(material).push(g);
		}
		function mergeAll() {
			for (const [parent, q] of buckets) {
				for (const [material, list] of q) {
					const g = keep(T.mergeGeometries(list));
					list.forEach((x) => x.dispose());
					const mesh = new T.Mesh(g, material);
					mesh.castShadow = material.userData.cast ?? false;
					mesh.receiveShadow = material.userData.receive ?? false;
					parent.add(mesh);
				}
			}
			buckets.clear();
		}
		const rbox = (w, h, d, r = .04, s = max(w, h, d) < 1.3 ? 1 : 2) => new T.RoundedBoxGeometry(w, h, d, s, min(r, w / 2.01, h / 2.01, d / 2.01));
		const cyl = (r1, r2, h, n = 24, open = false) => new T.CylinderGeometry(r1, r2, h, n, 1, open);
		const lathe = (pts, n = 32) => new T.LatheGeometry(pts.map(([x, y]) => new T.Vector2(x, y)), n);
		const tube = (pts, r, n = 40, k = 7) => new T.TubeGeometry(new T.CatmullRomCurve3(pts.map((p) => new T.Vector3(...p))), n, r, k);
		/* skin over rounded-rectangle sections {w,h,r,z,x,y}; the way real moulded housings are drawn */
		function loft(secs, corner = 4, cap0 = true, cap1 = false) {
			const ring = 4 * (corner + 1), pos = [], idx = [];
			const add = (s) => {
				const r = min(s.r, s.w / 2 - .001, s.h / 2 - .001);
				[[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]].forEach(([sx, sy, q]) => {
					for (let i = 0; i <= corner; i++) {
						const t = (q + i / corner) * PI / 2;
						pos.push((s.x || 0) + sx * (s.w / 2 - r) + cos(t) * r, (s.y || 0) + sy * (s.h / 2 - r) + sin(t) * r, s.z);
					}
				});
			};
			secs.forEach(add);
			for (let k = 0; k < secs.length - 1; k++) {
				for (let i = 0; i < ring; i++) {
					const p = k * ring + i, q = k * ring + (i + 1) % ring;
					idx.push(p, q, q + ring, p, q + ring, p + ring);
				}
			}
			const cap = (s, flip) => {
				const o = pos.length / 3;
				add(s);
				pos.push(s.x || 0, s.y || 0, s.z);
				for (let i = 0; i < ring; i++) { const p = o + i, q = o + (i + 1) % ring; flip ? idx.push(q, p, o + ring) : idx.push(p, q, o + ring); }
			};
			if (cap0) { cap(secs[0], true); }
			if (cap1) { cap(secs[secs.length - 1], false); }
			const g = new T.BufferGeometry();
			g.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
			g.setIndex(idx);
			g.computeVertexNormals();
			return g;
		}
		const shape = (w, h, r) => {
			const s = new T.Shape(), x = -w / 2, y = -h / 2;
			s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
			s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
			return s;
		};
		const decal = (canvasOrTex, w, h, m, parent, more = {}) => { // a printed face just above something
			const map = canvasOrTex.isTexture ? canvasOrTex : tex(canvasOrTex);
			const material = std(0xffffff, .7, { map, polygonOffset: true, polygonOffsetFactor: -1, cast: false, ...more });
			const mesh = new T.Mesh(keep(new T.PlaneGeometry(w, h)), material);
			mesh.applyMatrix4(m); mesh.receiveShadow = true;
			parent.add(mesh);
			return mesh;
		};
		const FLAT = -PI / 2;
		const feet = []; // contact shadows: x, z, width, depth, rotation, blur, strength, round
		const foot = (...f) => feet.push(f);

		/* ============================ room ============================ */
		const WALL = -4.1, DX0 = -9.6, DX1 = 9, DZ0 = -4.05, DZ1 = 4.4;
		const room = new T.Group();
		scene.add(room);
		const WX = -6.25, WY = 3.95, WW = 3.9, WH = 5; // window opening
		{
			const s = new T.Shape();
			s.moveTo(-15, -3); s.lineTo(13, -3); s.lineTo(13, 11); s.lineTo(-15, 11); s.lineTo(-15, -3);
			const hole = new T.Path();
			hole.moveTo(WX - WW / 2, WY - WH / 2); hole.lineTo(WX - WW / 2, WY + WH / 2); hole.lineTo(WX + WW / 2, WY + WH / 2); hole.lineTo(WX + WW / 2, WY - WH / 2);
			s.holes.push(hole);
			const wallMap = tex(P.blotch('#a9b7ae', 'rgba(70,84,80,.12)', 'rgba(225,232,215,.12)', 256, 8), { repeat: .11 });
			const wall = std(0xffffff, .93, { map: wallMap, bumpMap: grain, bumpScale: .4, cast: false });
			put(room, new T.ShapeGeometry(s), wall, mat4(0, 0, WALL));
			// reveal, sill, sashes
			const t = .5;
			put(room, new T.PlaneGeometry(t, WH), wall, mat4(WX - WW / 2, WY, WALL - t / 2, 0, PI / 2));
			put(room, new T.PlaneGeometry(t, WH), wall, mat4(WX + WW / 2, WY, WALL - t / 2, 0, -PI / 2));
			put(room, new T.PlaneGeometry(WW, t), wall, mat4(WX, WY + WH / 2, WALL - t / 2, PI / 2));
			put(room, rbox(WW + .5, .14, .95, .04), M.frame, mat4(WX, WY - WH / 2, WALL - .02));
			const zf = WALL - .32, fw = .19;
			put(room, rbox(WW, fw, .2), M.frame, mat4(WX, WY + WH / 2 - fw / 2, zf));
			put(room, rbox(WW, fw, .2), M.frame, mat4(WX, WY - WH / 2 + fw / 2 + .05, zf));
			put(room, rbox(fw, WH, .2), M.frame, mat4(WX - WW / 2 + fw / 2, WY, zf));
			put(room, rbox(fw, WH, .2), M.frame, mat4(WX + WW / 2 - fw / 2, WY, zf));
			put(room, rbox(.3, WH, .22), M.frame, mat4(WX, WY, zf));
			put(room, rbox(WW, .15, .16), M.frame, mat4(WX, WY + 1.2, zf));
			put(room, rbox(.07, .42, .1, .03), M.chrome, mat4(WX + .06, WY - .5, zf + .16));
			// desk
			oak.repeat.set(.105, .105);
			put(room, rbox(DX1 - DX0, .42, DZ1 - DZ0, .09, 3), M.wood, mat4((DX0 + DX1) / 2, -.21, (DZ0 + DZ1) / 2));
		}
		{ // posters, taped to the wall and a little curled
			const paper = std(0xffffff, .62, { map: posters, cast: false, side: T.DoubleSide });
			const tape = std(0xe9e2c2, .5, { transparent: true, opacity: .55, cast: false });
			const poster = (i, x, y, w, rz, curl) => {
				const h = w * 1.397, g = new T.PlaneGeometry(w, h, 8, 10), p = g.attributes.position, uv = g.attributes.uv;
				for (let k = 0; k < p.count; k++) {
					const u = p.getX(k) / w + .5, v = p.getY(k) / h + .5;
					p.setZ(k, .03 + curl * Math.pow(max(0, abs(u - .5) * 2 - .55), 2) * Math.pow(1 - v, 2) * 2.2 + .012 * sin(v * 9 + i));
					uv.setXY(k, i * .25 + .001 + u * .244, v);
				}
				g.computeVertexNormals();
				put(room, g, paper, mat4(x, y, WALL, 0, 0, rz), true);
				for (const q of [-1, 1]) {
					put(room, new T.PlaneGeometry(.42, .15), tape, mat4(x + q * w * .47 * cos(rz) - h * .485 * sin(rz), y + h * .485 * cos(rz) + q * w * .47 * sin(rz), WALL + .065, 0, 0, rz + q * -.7));
				}
			};
			poster(0, -2.45, 6.2, 2.3, .025, .4);
			poster(3, .15, 6.3, 2.3, -.03, .3);
			poster(1, 2.75, 6.15, 2.2, .015, .4);
			poster(2, 5.6, 5.0, 2.4, -.035, .5);
		}
		await breathe();

		/* ---- the city outside ---- */
		const basic = (o) => keep(new T.MeshBasicMaterial({ toneMapped: true, ...o }));
		const flat = (w, h, material, x, y, z, parent = scene) => {
			const m = new T.Mesh(keep(new T.PlaneGeometry(w, h)), material);
			m.position.set(x, y, z);
			parent.add(m);
			return m;
		};
		const soft = tex(P.soft(), { srgb: false });
		flat(58, 29, basic({ map: tex(P.sky(), { mips: false }), color: 0xb9c6e6 }), -13, 9.5, -46);
		const ship = flat(1.1, .8, basic({ map: soft, color: 0xffd9a0, transparent: true, blending: T.AdditiveBlending, depthWrite: false }), -20, 3.15, -29.5);
		flat(34, 17, basic({ map: tex(P.city(), { aniso: 8 }), transparent: true, color: 0xc8d2ee }), -10.5, 1.5, -30);
		const roofs = new T.Group();
		roofs.position.set(-8.2, .55, -11.5);
		scene.add(roofs);
		{ // the neighbour's roof, close enough to be real geometry
			const conc = std(0x55637e, .95, { cast: false, receive: false, bumpMap: grain, bumpScale: .5 });
			const dish = std(0x9aa8bf, .6, { cast: false, receive: false, side: T.DoubleSide });
			const rust = std(0x5c5a66, .8, { cast: false, receive: false });
			put(roofs, rbox(9, 5, 4, .05), conc, mat4(-1.2, -2.6, 0));
			put(roofs, rbox(9.2, .28, .24, .05), conc, mat4(-1.2, .02, 1.95));
			put(roofs, rbox(1.3, 1.35, 1, .04), conc, mat4(-3.6, .5, -.4));
			put(roofs, cyl(.12, .14, .5, 10), rust, mat4(-3.85, 1.4, -.4));
			put(roofs, cyl(.12, .14, .4, 10), rust, mat4(-3.35, 1.35, -.4));
			put(roofs, cyl(.52, .52, .95, 20), dish, mat4(-1.7, .85, -.6, 0, 0, PI / 2));
			put(roofs, rbox(.9, .5, .7, .03), rust, mat4(-1.7, .2, -.6));
			const bowl = () => { const q = []; for (let i = 0; i <= 8; i++) { const r = i / 8 * .62; q.push([r, r * r * .5]); } return lathe(q, 26); };
			[[.35, 1.0, .9, .95, -.6], [1.55, .72, 1.1, .82, -.75], [2.55, 1.15, .5, 1.1, -.5], [-2.7, .75, 1.3, .7, -.65]].forEach(([x, y, z, s, ry]) => {
				put(roofs, cyl(.035, .035, y, 8), rust, mat4(x, y / 2, z));
				put(roofs, bowl(), dish, mat4(x, y, z, .95, ry, 0, s));
				put(roofs, tube([[0, .1, .55], [0, .5, .4], [0, .62, .08]], .02, 8, 5), rust, mat4(x, y, z, .95, ry, 0, s));
				put(roofs, rbox(.1, .16, .1, .03), dish, mat4(x, y, z, .95, ry, 0, s).multiply(mat4(0, .62, .04)));
			});
			put(roofs, cyl(.025, .025, 2.6, 6), rust, mat4(-.6, 1.3, .2));
			for (let i = 0; i < 6; i++) { put(roofs, cyl(.014, .014, 1.05 - i * .1, 5), rust, mat4(-.6, 2.5 - i * .17, .2, 0, .4, PI / 2)); }
			// one lit window under the roof
			flat(.7, .9, basic({ color: 0xffb765 }), 1.7, -1.25, 2.02, roofs);
			put(roofs, rbox(.05, .9, .04, .01), rust, mat4(1.7, -1.25, 2.04));
		}
		await breathe();

		/* ---- curtains: folds in the geometry, breath in the vertex shader ---- */
		const air = { value: 0 };
		function curtain(x, w, h, material, folds, amp, seed) {
			const g = keep(new T.PlaneGeometry(w, h, 56, 10)), p = g.attributes.position;
			for (let i = 0; i < p.count; i++) {
				const u = p.getX(i) / w + .5, v = p.getY(i) / h + .5;
				p.setZ(i, sin(u * folds * PI * 2 + sin(u * 5 + seed) * 1.4) * (.07 + .05 * (1 - v)) + sin(u * folds * 4.4 + seed) * .035);
				p.setX(i, p.getX(i) * (1 - .1 * (1 - abs(v - .5) * 2)));
			}
			g.computeVertexNormals();
			material.onBeforeCompile = (s) => {
				s.uniforms.air = air;
				s.vertexShader = 'uniform float air;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
					float low = 1. - uv.y;
					transformed.z += low * low * ${amp.toFixed(2)} * (.55 + .45 * sin(air * .7 + ${seed.toFixed(1)})) * (.7 + .5 * sin(air * 1.1 + position.x * 1.7));
					transformed.x += low * .05 * sin(air * .9 + position.x * 2.);`);
			};
			const m = new T.Mesh(g, material);
			m.position.set(x, WY + .15, WALL + .28);
			scene.add(m);
			return m;
		}
		const tulleMap = tex(P.curtain());
		tulleMap.wrapS = tulleMap.wrapT = T.RepeatWrapping; tulleMap.repeat.set(7, 12);
		curtain(WX - 1.02, 2.0, WH + .9, std(0xdfe8ff, .9, { map: tulleMap, transparent: true, opacity: .62, side: T.DoubleSide, depthWrite: false }), 6, .42, 1.3);
		const cloth = std(0x8a4b2c, .92, { bumpMap: fine, bumpScale: .5, side: T.DoubleSide });
		for (const [x, w, k] of [[WX + 2.36, 1.2, 4.2], [WX - 2.4, 1.15, .4]]) { const m = curtain(x, w, 7.5, cloth, 4, .16, k); m.position.y = 3.35; m.position.z = WALL + .56; m.castShadow = true; m.receiveShadow = true; }
		put(room, cyl(.055, .055, WW + 2.6, 10), M.wood, mat4(WX, WY + WH / 2 + .68, WALL + .5, 0, 0, PI / 2));
		{ // a cactus on the sill
			const x = WX + .95, y = WY - WH / 2 + .07, z = WALL + .12;
			put(room, lathe([[0, 0], [.17, 0], [.23, .34], [.26, .34], [.26, .42], [.2, .42], [.19, .36], [0, .36]], 20), M.terracotta, mat4(x, y, z));
			const q = [];
			for (let i = 0; i <= 10; i++) { const t = i / 10; q.push([.15 * Math.sqrt(max(0, 1 - Math.pow(t * 2 - 1, 4))) + .001, t * .75]); }
			const g = lathe(q, 30), p = g.attributes.position;
			for (let i = 0; i < p.count; i++) { const k = 1 + .14 * cos(Math.atan2(p.getZ(i), p.getX(i)) * 9); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); }
			g.computeVertexNormals();
			put(room, g, M.plant, mat4(x, y + .32, z));
			put(room, new T.SphereGeometry(.07, 10, 8), M.pink, mat4(x + .02, y + 1.08, z));
		}

		/* ============================ the monitor ============================ */
		const crtX = 1.45, crtZ = -.15, crtY = 2.42; // front face centre
		const monitor = new T.Group();
		monitor.position.set(crtX, crtY, crtZ);
		scene.add(monitor);
		const HY = .2, SW = 3.34, SH = 2.54; // screen centre above the housing centre, visible size
		put(monitor, loft([
			{ w: 2.1, h: 1.9, r: .2, z: -3.62 }, { w: 2.3, h: 2.1, r: .26, z: -3.55 }, { w: 2.5, h: 2.3, r: .28, z: -3.2 },
			{ w: 3.45, h: 3.15, r: .3, z: -1.5 }, { w: 3.72, h: 3.4, r: .3, z: -1.0 }, { w: 3.76, h: 3.44, r: .3, z: -.86 },
			{ w: 3.8, h: 3.48, r: .28, z: -.84 }, { w: 4.18, h: 3.8, r: .26, z: -.81 }, { w: 4.26, h: 3.88, r: .26, z: -.74 },
			{ w: 4.31, h: 3.92, r: .25, z: -.12 }, { w: 4.29, h: 3.9, r: .25, z: -.05 }, { w: 4.24, h: 3.85, r: .24, z: -.012 }, { w: 4.16, h: 3.77, r: .23, z: 0 },
			{ w: SW + .3, h: SH + .3, r: .24, z: .004, y: HY }, { w: SW + .22, h: SH + .22, r: .22, z: -.012, y: HY }, { w: SW + .15, h: SH + .15, r: .2, z: -.06, y: HY }, { w: SW, h: SH, r: .17, z: -.22, y: HY },
		], 5), M.beige, null);
		for (let i = 0; i < 13; i++) { // vents on top and on the left cheek
			const z = -1.55 - i * .135, k = (z + 1.5) / -1.7, h = 3.15 + (2.3 - 3.15) * k, w = 3.45 + (2.5 - 3.45) * k;
			put(monitor, rbox(w * .62, .03, .06, .01, 1), M.slot, mat4(0, h / 2, z, -.24));
			put(monitor, rbox(.03, h * .5, .06, .01, 1), M.slot, mat4(-w / 2, 0, z, 0, -.27));
			put(monitor, rbox(.03, h * .5, .06, .01, 1), M.slot, mat4(w / 2, 0, z, 0, .27));
		}
		for (let i = 0; i < 4; i++) { put(monitor, rbox(.2, .085, .07, .03), M.beigeDark, mat4(.28 + i * .29, -1.56, .01)); }
		put(monitor, cyl(.135, .145, .07, 24), M.beigeDark, mat4(1.78, -1.55, .02, PI / 2));
		put(monitor, new T.TorusGeometry(.155, .014, 6, 28), M.slot, mat4(1.78, -1.55, .008));
		put(monitor, rbox(.62, .13, .02, .02), M.chrome, mat4(-1.5, -1.56, .006)); // an empty badge: no brand
		// foot
		put(room, loft([{ w: 1.7, h: 1.5, r: .7, z: 0 }, { w: 1.3, h: 1.2, r: .6, z: .2 }, { w: 1.5, h: 1.4, r: .6, z: .4 }], 6), M.beige, mat4(crtX, .12, crtZ - 1.55, FLAT));
		put(room, loft([{ w: 2.7, h: 2.5, r: .5, z: 0 }, { w: 2.74, h: 2.54, r: .5, z: .06 }, { w: 2.6, h: 2.4, r: .46, z: .14 }, { w: 1.6, h: 1.5, r: .5, z: .2 }], 6, false, true), M.beige, mat4(crtX, 0, crtZ - 1.45, FLAT));
		foot(crtX, crtZ - 1.45, 2.7, 2.5, 0, .35, .9);
		foot(crtX, crtZ - 1.3, 4.0, 2.6, 0, 1.1, .75);

		const crt = createCrt({ onKey: pressKey, onNudge: nudge });
		const crtTex = tex(crt.canvas, { aniso: 8, live: true });
		const screenU = { map: { value: crtTex }, t: { value: 0 }, power: { value: 0 }, jit: { value: 0 }, glow: { value: 1 } };
		function bulge(z0, depth, w, h) {
			const g = keep(new T.PlaneGeometry(w, h, 22, 16)), p = g.attributes.position;
			for (let i = 0; i < p.count; i++) {
				const x = p.getX(i) / (w / 2), y = p.getY(i) / (h / 2);
				p.setZ(i, z0 + depth * (1 - (x * x * .55 + y * y * .45)));
			}
			g.computeVertexNormals();
			return g;
		}
		const screenMat = keep(new T.ShaderMaterial({
			uniforms: screenU,
			vertexShader: 'varying vec2 q; void main(){ q = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
			fragmentShader: `
				uniform sampler2D map; uniform float t, power, jit, glow; varying vec2 q;
				void main() {
					vec2 uv = q / vec2(${(SW - .05).toFixed(3)}, ${(SH - .05).toFixed(3)}) + .5;
					uv.x += jit * .006 * sin(uv.y * 34. + t * 70.);
					uv.y = (uv.y - .5) / max(.004, smoothstep(0., .55, power)) + .5; // tube warming up: a line that opens
					vec2 e = min(uv, 1. - uv);
					float inside = smoothstep(0., .006, e.x) * smoothstep(0., .008, e.y);
					vec3 c = texture2D(map, uv).rgb;
					c.r = mix(c.r, texture2D(map, uv + vec2(.0011, 0.)).r, .7);
					c.b = mix(c.b, texture2D(map, uv - vec2(.0011, 0.)).b, .7);
					float line = uv.y * 192., fade = smoothstep(.75, .3, fwidth(line));
					c *= 1. + fade * .13 * sin(line * 6.28318);
					c *= 1. + .035 * smoothstep(.12, 0., abs(fract(uv.y + t * .11) - .5));
					vec2 v = uv - .5;
					c *= 1.06 - .55 * dot(v, v);
					c = c * inside + vec3(.006, .012, .02);
					c += vec3(.7, .9, 1.) * (1. - smoothstep(.2, 1., power)) * power * 1.6 * inside;
					gl_FragColor = vec4(c * glow * min(1., power * 4.), 1.);
					#include <colorspace_fragment>
				}`,
		}));
		const screen = new T.Mesh(bulge(-.26, .2, SW + .1, SH + .1), screenMat);
		screen.position.y = HY;
		monitor.add(screen);
		// the glass: only what it reflects
		const glass = new T.Mesh(bulge(-.245, .2, SW + .1, SH + .1), keep(new T.MeshStandardMaterial({ color: 0, roughness: .1, transparent: true, blending: T.AdditiveBlending, depthWrite: false, envMapIntensity: .55 })));
		glass.position.y = HY;
		monitor.add(glass);
		const led = new T.Mesh(keep(new T.CircleGeometry(.042, 16)), basic({ color: 0x4dff86, toneMapped: false }));
		led.position.set(1.47, -1.555, .016); monitor.add(led);
		const ledGlow = flat(.42, .42, basic({ map: soft, color: 0x2bd060, transparent: true, blending: T.AdditiveBlending, depthWrite: false, opacity: .6 }), 1.46, -1.55, .03, monitor);
		{ // a note nobody has read
			const g = new T.PlaneGeometry(.66, .66, 4, 8), p = g.attributes.position;
			for (let i = 0; i < p.count; i++) { const v = .33 - p.getY(i); p.setZ(i, .02 + v * v * .3); }
			g.computeVertexNormals();
			const note = std(0xffffff, .85, { map: tex(P.sticky()), side: T.DoubleSide });
			put(monitor, g, note, mat4(-1.93, -1.63, .0, 0, 0, .06), true);
		}
		await breathe();

		/* ============================ tower, modem, speakers ============================ */
		{
			const tower = new T.Group();
			tower.position.set(4.98, 0, -2.0); tower.rotation.y = -.05;
			scene.add(tower);
			const w = 1.95, h = 4.2, d = 4.1, f = d / 2;
			put(tower, rbox(w - .06, h - .1, d - .3, .05), M.beige, mat4(0, h / 2, -.12));
			put(tower, loft([{ w, h, r: .1, z: 0 }, { w: w + .02, h: h + .02, r: .12, z: .2 }, { w: w - .1, h: h - .1, r: .14, z: .3 }], 4, false, true), M.beige, mat4(0, h / 2, f - .3));
			const face = f + .005;
			const bay = (y, bh) => { put(tower, rbox(1.62, bh, .04, .025), M.beigeDark, mat4(0, y, face)); put(tower, rbox(1.56, bh - .06, .05, .02), M.key, mat4(0, y, face + .006)); };
			bay(3.72, .42); bay(3.26, .42);
			put(tower, rbox(1.4, .012, .02, .004, 1), M.slot, mat4(0, 3.79, face + .032));
			put(tower, rbox(.2, .07, .03, .02), M.beigeDark, mat4(.62, 3.6, face + .03));
			put(tower, rbox(1.4, .012, .02, .004, 1), M.slot, mat4(0, 3.33, face + .032));
			put(tower, rbox(.2, .07, .03, .02), M.beigeDark, mat4(.62, 3.14, face + .03));
			put(tower, rbox(1.2, .28, .04, .02), M.key, mat4(0, 2.78, face)); // floppy
			put(tower, rbox(.96, .035, .03, .01, 1), M.slot, mat4(0, 2.81, face + .02));
			put(tower, rbox(.16, .06, .04, .02), M.beigeDark, mat4(.44, 2.71, face + .02));
			put(tower, cyl(.17, .18, .07, 26), M.beigeDark, mat4(0, 2.18, face, PI / 2));
			put(tower, new T.TorusGeometry(.2, .015, 6, 30), M.slot, mat4(0, 2.18, face + .002));
			put(tower, cyl(.07, .07, .05, 16), M.beigeDark, mat4(.42, 2.1, face, PI / 2));
			for (let i = 0; i < 9; i++) { put(tower, rbox(1.3, .045, .04, .015, 1), M.slot, mat4(0, .42 + i * .13, face)); }
			foot(4.98, -2.0, w, d, -.05, .5, 1);
			tower.userData.on = flat(.07, .07, basic({ color: 0x53ff8a, toneMapped: false }), -.42, 2.22, face + .03, tower);
			tower.userData.hdd = flat(.07, .07, basic({ color: 0xffa02e, toneMapped: false }), -.42, 2.06, face + .03, tower);
			// ADSL modem on top, blinking along
			put(tower, loft([{ w: 1.35, h: .3, r: .1, z: 0 }, { w: 1.4, h: .34, r: .12, z: .08 }, { w: 1.4, h: .34, r: .12, z: .8 }, { w: 1.34, h: .28, r: .1, z: .86 }], 4, true, true), M.black, mat4(-.1, h + .16, .75, 0, .2));
			tower.userData.net = [];
			for (let i = 0; i < 4; i++) {
				const m = flat(.06, .06, basic({ color: 0x59ff7d, toneMapped: false }), 0, 0, 0, tower);
				m.applyMatrix4(mat4(-.1, h + .17, .75, 0, .2).multiply(mat4(-.45 + i * .17, .02, .866)));
				tower.userData.net.push(m);
			}
			put(tower, tube([[.4, h + .1, .7], [.7, h + .2, -.4], [.8, h - .3, -1.6], [.7, h - 2, -2.4]], .035, 24, 6), M.black);
			scene.userData.tower = tower;
		}
		const cloth2 = std(0xffffff, .95, { map: tex(P.grille(), { repeat: 4.5 }) });
		for (const [x, z, ry] of [[-1.42, -.75, .16], [6.75, -.8, -.16]]) {
			const m = (px, py, pz, rx = 0, rz = 0) => mat4(x, 0, z, 0, ry).multiply(mat4(px, py, pz, rx, 0, rz));
			put(room, loft([{ w: .8, h: 1.95, r: .1, z: -1.0 }, { w: .88, h: 2.05, r: .12, z: -.92 }, { w: .98, h: 2.16, r: .12, z: -.08 }, { w: .96, h: 2.14, r: .13, z: -.02 }, { w: .88, h: 2.06, r: .12, z: 0 }], 4, true, true), M.beige, m(0, 1.12, .5));
			put(room, loft([{ w: .74, h: 1.42, r: .1, z: 0 }, { w: .74, h: 1.42, r: .1, z: .03 }, { w: .66, h: 1.34, r: .1, z: .05 }], 4, false, true), cloth2, m(0, 1.36, .5));
			put(room, new T.TorusGeometry(.24, .025, 6, 28), M.beigeDark, m(0, 1.12, .555));
			put(room, new T.TorusGeometry(.11, .02, 6, 20), M.beigeDark, m(0, 1.75, .555));
			put(room, cyl(.1, .115, .1, 20), M.beigeDark, m(-.12, .4, .53, PI / 2));
			put(room, rbox(.014, .07, .02, .004, 1), M.slot, m(-.12, .43, .585));
			put(room, rbox(.7, .06, .8, .02), M.slot, m(0, .03, 0));
			foot(x, z, .95, 1.05, ry, .28, 1);
		}

		/* ============================ keyboard and mouse ============================ */
		const KW = 4.62, KD = 1.72, kb = new T.Group();
		kb.position.set(1.65, .24, 2.25); kb.rotation.set(.085, .02, 0);
		scene.add(kb);
		foot(1.65, 2.25, KW, KD, .02, .22, 1);
		put(kb, loft([{ w: KW - .06, h: KD - .06, r: .08, z: -.13 }, { w: KW, h: KD, r: .1, z: -.08 }, { w: KW, h: KD, r: .1, z: .02 }, { w: KW - .06, h: KD - .06, r: .09, z: .055 }, { w: KW - .16, h: KD - .16, r: .06, z: .06 }, { w: KW - .19, h: KD - .19, r: .05, z: .02 }], 4, true, true), M.beige, mat4(0, 0, 0, FLAT));
		put(kb, rbox(.5, .2, .1, .03), M.beigeDark, mat4(-1.6, -.14, -.76)); put(kb, rbox(.5, .2, .1, .03), M.beigeDark, mat4(1.6, -.14, -.76));
		const keys = [];
		{
			const U = .2, x0 = -KW / 2 + .15, z0 = -.27;
			const row = (z, x, list) => list.forEach(([label, w = 1, dark = 0]) => { if (label !== null) { keys.push({ x: x + w * U / 2, z, w: w * U, label, dark }); } x += w * U; });
			const L = (s) => s.split(' ').map((k) => [k]);
			row(-.6, x0, [['Esc', 1, 1], [null, 1], ...L('F1 F2 F3 F4'), [null, .5], ...'5678'.split('').map((k) => ['F' + k, 1, 1]), [null, .5], ...L('F9 F10 F11 F12')]);
			row(z0, x0, [...L('" 1 2 3 4 5 6 7 8 9 0 * -'), ['<--', 2, 1]]);
			row(z0 + U, x0, [['Tab', 1.5, 1], ...L('Q W E R T Y U I O P Ğ Ü'), [';', 1.5]]);
			row(z0 + U * 2, x0, [['Caps', 1.75, 1], ...L('A S D F G H J K L Ş İ'), ['Enter', 2.25, 1]]);
			row(z0 + U * 3, x0, [['Shift', 1.25, 1], ...L('< Z X C V B N M Ö Ç .'), ['Shift', 2.75, 1]]);
			row(z0 + U * 4, x0, [['Ctrl', 1.5, 1], ['', 1.25, 1], ['Alt', 1.25, 1], ['', 6], ['AltGr', 1.25, 1], ['', 1.25, 1], ['Ctrl', 2.5, 1]]);
			const n0 = x0 + 15.3 * U;
			[-.6, z0, z0 + U].forEach((z) => row(z, n0, [['', 1, 1], ['', 1, 1], ['', 1, 1]]));
			row(z0 + U * 3, n0, [[null, 1], ['', 1, 1]]); row(z0 + U * 4, n0, [['', 1, 1], ['', 1, 1], ['', 1, 1]]);
			const p0 = n0 + 3.3 * U;
			row(z0, p0, [['Num', 1, 1], ['/', 1, 1], ['x', 1, 1], ['-', 1, 1]]);
			row(z0 + U, p0, [...L('7 8 9'), ['+', 1, 1]]); row(z0 + U * 2, p0, [...L('4 5 6'), ['', 1, 1]]);
			row(z0 + U * 3, p0, [...L('1 2 3'), ['', 1, 1]]); row(z0 + U * 4, p0, [['0', 2], [','], ['', 1, 1]]);
		}
		const keyGeo = keep(loft([{ w: .94, h: .94, r: .08, z: 0 }, { w: .9, h: .9, r: .1, z: .25 }, { w: .75, h: .74, r: .14, z: .93 }, { w: .68, h: .66, r: .16, z: 1 }, { w: .4, h: .4, r: .15, z: .97 }], 2, false, true));
		keyGeo.rotateX(FLAT);
		const keyMesh = new T.InstancedMesh(keyGeo, keep(std(0xffffff, .5)), keys.length);
		keyMesh.receiveShadow = true; keyMesh.castShadow = true;
		keyMesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
		const dummy = new T.Matrix4(), tone = new T.Color();
		const setKey = (i, down) => {
			const k = keys[i];
			dummy.makeScale(k.w, .125, .2).setPosition(k.x, .025 - down * .05, k.z);
			keyMesh.setMatrixAt(i, dummy);
			keyMesh.instanceMatrix.needsUpdate = true;
		};
		keys.forEach((k, i) => { setKey(i, 0); k.down = 0; keyMesh.setColorAt(i, tone.set(k.dark ? 0xb3a88a : 0xe2d8bb)); });
		kb.add(keyMesh);
		keep(keyMesh);
		const legend = decal(P.legends(keys, KW, KD), KW, KD, mat4(0, .153, 0, FLAT), kb, { transparent: true, depthWrite: false, roughness: .6 });
		legend.receiveShadow = false;
		for (let i = 0; i < 3; i++) { flat(.035, .05, basic({ color: i ? 0x31462f : 0x66ff8c, toneMapped: false }), KW / 2 - .72 + i * .2, .07, -.6, kb).rotation.x = FLAT; }

		const upper = { i: 'İ', 'ı': 'I' };
		const live = []; // keys still coming back up
		function pressKey(ch) {
			const want = ch === ' ' ? 6 * .2 : 0;
			const name = ch === '\n' ? 'Enter' : (upper[ch] || ch.toLocaleUpperCase('tr'));
			let i = keys.findIndex((k) => (want ? k.w > 1.1 : k.label === name));
			if (i < 0) { i = 30; }
			keys[i].down = 1;
			if (!live.includes(i)) { live.push(i); }
		}
		put(room, tube([[.9, .2, 1.42], [.6, .06, 1.1], [0, .05, .75], [-.55, .05, .1], [-.62, .05, -1.8], [-.2, .05, -3.6]], .045, 40, 6), M.cable);
		{ // ball mouse
			const x = 5.2, z = 2.35, ry = .14;
			const mat = std(0xffffff, .92, { map: tex(P.pad()), cast: false });
			const g = new T.ExtrudeGeometry(shape(2.3, 2.0, .2), { depth: .035, bevelEnabled: false, curveSegments: 6 });
			const p = g.attributes.position, uv = g.attributes.uv;
			for (let i = 0; i < p.count; i++) { uv.setXY(i, p.getX(i) / 2.3 + .5, p.getY(i) / 2 + .5); }
			put(room, g, mat, mat4(x, .004, z, FLAT, 0, -.06), true);
			foot(x, z, 2.3, 2.0, -.06, .1, .8);
			const body = new T.SphereGeometry(1, 30, 20), q = body.attributes.position;
			for (let i = 0; i < q.count; i++) {
				let px = q.getX(i), py = q.getY(i), pz = q.getZ(i);
				const sq = (v, e) => Math.sign(v) * Math.pow(abs(v), e);
				px = sq(px, .8); pz = sq(pz, .84); py = py < 0 ? -.12 : py;
				q.setXYZ(i, px * (.31 + .03 * pz), py * (.33 + .05 * pz - .06 * pz * pz), pz * .56);
			}
			body.computeVertexNormals();
			const at = mat4(x, .08, z, 0, ry), on = (...m) => at.clone().multiply(mat4(...m));
			put(room, body, M.beige, at);
			put(room, tube([[0, .235, -.5], [0, .312, -.3], [0, .345, -.05]], .009, 8, 4), M.slot, at);
			put(room, tube([[-.3, .16, -.06], [-.19, .285, -.05], [0, .34, -.045], [.19, .285, -.05], [.3, .16, -.06]], .009, 14, 4), M.slot, at);
			put(room, cyl(.07, .07, .055, 18), M.black, on(0, .285, -.26, 0, 0, PI / 2));
			foot(x, z, .66, 1.15, ry, .13, 1);
			put(room, tube([[x - .08, .12, z - .54], [x - .2, .06, z - .9], [x - .1, .05, z - 1.6], [x + .3, .05, z - 2.4], [x - .3, .05, z - 3.6], [x - .2, .05, z - 6]], .03, 40, 6), M.cable);
		}
		await breathe();

		/* ============================ the lamp ============================ */
		const lampAt = new T.Vector3(-3.2, 2.5, -1.15), lampAim = new T.Vector3(-2.75, 0, .2);
		{
			const bx = -3.45, bz = -3.05;
			put(room, lathe([[0, 0], [.72, 0], [.76, .03], [.76, .1], [.7, .17], [.3, .24], [.14, .34], [.11, .5], [0, .5]], 36), M.enamel, mat4(bx, 0, bz));
			put(room, cyl(.06, .07, .1, 16), M.black, mat4(bx + .4, .2, bz + .3));
			foot(bx, bz, 1.5, 1.5, 0, .3, 1, true);
			const dir = lampAim.clone().sub(lampAt).normalize(), back = lampAt.clone().addScaledVector(dir, -.62);
			const path = new T.CatmullRomCurve3([[bx, .45, bz], [bx - .05, 1.3, bz + .02], [bx - .1, 2.4, bz + .1], [bx + .02, 3.3, bz + .5], [back.x - .06, back.y + .24, back.z - .3], [back.x, back.y, back.z]].map((p) => new T.Vector3(...p)));
			const g = new T.TubeGeometry(path, 190, .062, 9), p = g.attributes.position, n = g.attributes.normal;
			for (let i = 0; i < p.count; i++) { const k = (Math.floor(i / 10) % 2 ? .012 : -.006); p.setXYZ(i, p.getX(i) + n.getX(i) * k, p.getY(i) + n.getY(i) * k, p.getZ(i) + n.getZ(i) * k); }
			put(room, g, M.chrome);
			const q = new T.Quaternion().setFromUnitVectors(new T.Vector3(0, -1, 0), dir);
			const head = new T.Matrix4().compose(lampAt, q, new T.Vector3(1, 1, 1));
			put(room, lathe([[.08, .7], [.16, .7], [.19, .62], [.2, .42], [.3, .3], [.52, .08], [.7, -.22], [.76, -.4], [.78, -.41], [.76, -.42], [.68, -.22], [.5, .06], [.28, .27], [.1, .34]], 40), M.enamel, head);
			for (let i = 0; i < 4; i++) { put(room, rbox(.03, .12, .012, .004, 1), M.slot, head.clone().multiply(mat4(sin(i * 1.57) * .197, .53, cos(i * 1.57) * .197, 0, i * 1.57))); }
			const innerMat = keep(new T.ShaderMaterial({ // bright at the bulb, amber at the rim
				side: T.DoubleSide,
				vertexShader: 'varying float y; void main(){ y = position.y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
				fragmentShader: 'varying float y; void main(){ float k = smoothstep(-.42, .22, y); gl_FragColor = vec4(mix(vec3(.95, .36, .09), vec3(3.2, 2., .95), k * k), 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}',
			}));
			const inner = new T.Mesh(keep(lathe([[.1, .3], [.27, .24], [.49, .04], [.665, -.22], [.735, -.39]], 32)), innerMat);
			inner.applyMatrix4(head); scene.add(inner);
			const bulb = new T.Mesh(keep(new T.SphereGeometry(.24, 18, 12)), basic({ color: new T.Color(9, 6.4, 3.6) }));
			bulb.applyMatrix4(head.clone().multiply(mat4(0, -.06, 0))); scene.add(bulb);
			// the visible cone of light
			const L = lampAt.distanceTo(lampAim), cone = new T.Mesh(keep(new T.CylinderGeometry(.68, 2.1, L - .3, 36, 1, true)), keep(new T.ShaderMaterial({
				transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide,
				vertexShader: 'varying float h; varying vec3 n, v; void main(){ h = uv.y; n = normalMatrix * normal; vec4 p = modelViewMatrix * vec4(position, 1.); v = p.xyz; gl_Position = projectionMatrix * p; }',
				fragmentShader: 'varying float h; varying vec3 n, v; void main(){ float f = abs(dot(normalize(n), normalize(v))); gl_FragColor = vec4(vec3(1., .66, .32) * pow(f, 2.2) * h * h * .105, 1.); }',
			})));
			cone.applyMatrix4(head.clone().multiply(mat4(0, -.35 - (L - .3) / 2, 0)));
			scene.add(cone);
		}
		const lampGlow = new T.Mesh(keep(new T.PlaneGeometry(4.6, 4.6)), basic({ map: soft, color: 0xff9a40, transparent: true, opacity: .34, blending: T.AdditiveBlending, depthWrite: false }));
		lampGlow.position.copy(lampAt).y -= .3;
		scene.add(lampGlow);

		/* ============================ things on the desk ============================ */
		const pageSide = std(0xffffff, .9, { map: tex(P.pages(), { repeat: 1 }) });
		const volume = (x, y, z, w, h, d, ry, coverCanvas, spineCanvas, color) => { // lying book: h is its thickness
			const at = mat4(x, y, z, 0, ry), on = (...m) => at.clone().multiply(mat4(...m)), cover = std(color, .5);
			put(room, rbox(w - .1, h - .07, d - .1, .01, 1), pageSide, on(.03, h / 2, 0));
			put(room, rbox(w, .035, d, .015), cover, on(0, h - .018, 0));
			put(room, rbox(w, .035, d, .015), cover, on(0, .018, 0));
			put(room, rbox(.05, h, d, .02), cover, on(-w / 2 + .02, h / 2, 0));
			if (coverCanvas) { decal(coverCanvas, w - .02, d - .02, on(0, h + .004, 0, FLAT), room, { roughness: .42 }); }
			decal(spineCanvas, d - .06, h - .03, on(-w / 2 - .01, h / 2, 0, 0, -PI / 2), room, { roughness: .5 });
		};
		const bookZ = -.95, bookX = -5.35;
		volume(bookX + .1, 0, bookZ - .1, 2.15, .42, 2.9, -.14, null, P.spine('GEOMETRİ  ·  konu anlatımlı', '#1d4b6e', '#f1e6c4'), 0x1d4b6e);
		volume(bookX, .42, bookZ, 1.95, .62, 2.75, .13, P.book(), P.spine('ÖSS SORU BANKASI', '#a11d1b', '#ffe27a'), 0x9c1b1a);
		foot(bookX + .1, bookZ - .1, 2.15, 2.9, -.14, .3, 1);
		{ // squared notebook, spiral bound, with a pencil and an eraser on it
			const x = -3.0, z = 1.6, ry = .2, w = 2.0, d = 2.66, at = mat4(x, 0, z, 0, ry), on = (...m) => at.clone().multiply(mat4(...m));
			put(room, rbox(w, .13, d, .012, 1), pageSide, on(0, .07, 0));
			put(room, rbox(w + .05, .025, d + .05, .01), M.phone, on(0, .012, 0));
			const g = new T.PlaneGeometry(w, d, 10, 10), p = g.attributes.position; // top sheet lifting at one corner
			for (let i = 0; i < p.count; i++) { const u = p.getX(i) / w + .5, v = .5 - p.getY(i) / d; p.setZ(i, .16 * Math.pow(max(0, u + v - 1.35) / .65, 2)); }
			g.computeVertexNormals();
			put(room, g, std(0xffffff, .86, { map: tex(P.notebook(), { aniso: 8 }), side: T.DoubleSide }), on(0, .142, 0, FLAT), true);
			for (let i = 0; i < 22; i++) { put(room, new T.TorusGeometry(.085, .013, 5, 14), M.chrome, on(-w / 2 + .015, .09, -d / 2 + .15 + i * (d - .3) / 21)); }
			foot(x, z, w, d, ry, .16, 1);
			const pen = on(.55, .2, .62, 0, .95, 0), pm = (...m) => pen.clone().multiply(mat4(...m));
			put(room, cyl(.045, .045, 1.25, 6), M.yellow, pm(0, 0, 0, 0, 0, PI / 2));
			put(room, cyl(.012, .045, .16, 6), M.sugar, pm(.7, 0, 0, 0, 0, -PI / 2)); put(room, cyl(.001, .014, .05, 6), M.slot, pm(.795, 0, 0, 0, 0, -PI / 2));
			put(room, cyl(.047, .047, .09, 10), M.chrome, pm(-.66, 0, 0, 0, 0, PI / 2)); put(room, cyl(.044, .044, .1, 10), M.pink, pm(-.75, 0, 0, 0, 0, PI / 2));
			put(room, rbox(.46, .15, .26, .05), M.sugar, on(.62, .22, -.98, 0, .5)); put(room, rbox(.26, .16, .275, .02), M.phone, on(.62, .22, -.98, 0, .5).multiply(mat4(.1, 0, 0)));
		}
		const teaX = -1.22, teaZ = .82;
		{ // tea: tulip glass, saucer, spoon, two lumps of sugar
			put(room, lathe([[0, 0], [.34, 0], [.5, .06], [.59, .13], [.6, .155], [.585, .15], [.5, .09], [.36, .035], [.32, .02], [0, .02]], 40), M.white, mat4(teaX, 0, teaZ));
			const red = std(0xb1262b, .4), gold = std(0xd9a441, .35, { metalness: .25 });
			for (let i = 0; i < 16; i++) { put(room, new T.CircleGeometry(.032, 8), i % 2 ? red : gold, mat4(teaX, .117, teaZ, 0, i / 16 * PI * 2).multiply(mat4(0, 0, .5, FLAT + .32))); }
			const wallPts = [[.19, .05], [.215, .08], [.235, .2], [.2, .38], [.172, .5], [.185, .64], [.235, .84], [.262, .95]];
			const glassMat = std(0xdfeaf2, .04, { transparent: true, opacity: .1, side: T.DoubleSide, depthWrite: false, envMapIntensity: 1.7, cast: false, receive: false });
			const tea = new T.Mesh(keep(lathe([[0, .075], [.18, .08], [.21, .2], [.178, .38], [.15, .5], [.163, .64], [.198, .78], [.2, .785], [0, .785]], 32)), std(0x2c0a02, .06, { emissive: 0x6b2203, emissiveIntensity: .8 }));
			tea.position.set(teaX, .02, teaZ); tea.castShadow = true; scene.add(tea);
			const gl = new T.Mesh(keep(lathe([...wallPts, [.25, .955], [.222, .85], [.17, .64], [.158, .5]], 36)), glassMat);
			gl.position.set(teaX, .02, teaZ); gl.renderOrder = 3; scene.add(gl);
			put(room, new T.TorusGeometry(.257, .008, 6, 36), gold, mat4(teaX, .972, teaZ, FLAT));
			put(room, new T.TorusGeometry(.192, .02, 6, 30), M.white, mat4(teaX, .06, teaZ, FLAT));
			put(room, rbox(.72, .016, .045, .008), M.chrome, mat4(teaX + .22, .17, teaZ + .36, 0, .3, .05)); put(room, new T.SphereGeometry(.09, 12, 8), M.chrome, mat4(teaX + .6, .195, teaZ + .25, 0, .3, 0, [1.3, .25, .8]));
			put(room, rbox(.17, .12, .13, .02), M.sugar, mat4(teaX - .33, .14, teaZ + .2, .1, .5, .15)); put(room, rbox(.17, .12, .13, .02), M.sugar, mat4(teaX - .36, .15, teaZ - .02, 0, 1.2, .2));
			foot(teaX, teaZ, .95, .95, 0, .16, 1, true);
		}
		const steamU = { t: { value: 0 } };
		const steam = flat(.75, 1.7, keep(new T.ShaderMaterial({
			uniforms: steamU, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
			vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
			fragmentShader: `uniform float t; varying vec2 u;
				float wisp(float o, float s) {
					float y = u.y, x = u.x - .5 - (sin(y * 5. - t * s + o) * .11 + sin(y * 11. - t * s * 1.7 + o * 2.) * .05) * y * 1.5;
					float w = .035 + y * .11;
					return exp(-x * x / (w * w)) * (.55 + .45 * sin(y * 9. - t * s * 2.1 + o * 3.));
				}
				void main(){ float a = (wisp(0., 1.1) + wisp(2.4, .8) * .8) * smoothstep(0., .12, u.y) * pow(1. - u.y, 1.5); gl_FragColor = vec4(vec3(1., .86, .7) * a * .27, 1.); }`,
		})), teaX, 1.66, teaZ);
		steam.renderOrder = 5;

		{ // the pile of written discs, one apart in its paper sleeve
			const rim = std(0xb9c0cc, .25, { metalness: .5 });
			const put1 = (x, y, z, ry, face, tilt = 0) => {
				const at = mat4(x, y, z, tilt, 0, 0);
				put(room, cyl(.6, .6, .022, 44), rim, at.clone());
				const m = new T.Mesh(keep(new T.CircleGeometry(.598, 44)), std(0xffffff, .3, { map: tex(face), metalness: .25, cast: false }));
				m.applyMatrix4(at.multiply(mat4(0, .013, 0, FLAT, 0, ry))); m.receiveShadow = true; scene.add(m);
			};
			const x = -4.75, z = 2.2;
			for (let i = 0; i < 6; i++) { put(room, cyl(.6, .6, .022, 44), rim, mat4(x + sin(i * 2.3) * .06, .015 + i * .028, z + cos(i * 1.9) * .06)); }
			put1(x + .03, .19, z - .02, .3, P.disc('karışık 7', 'kimse dokunmasın', '#1a2a80'));
			put1(x - 1.0, .02, z + .28, .55, P.disc('film', '(türkçe altyazılı)', '#111'));
			put1(x + .62, .05, z + .86, -.12, P.disc('ödev', 'SON HALİ 3', '#b3201c'), -.0);
			foot(x, z, 1.25, 1.25, 0, .16, 1, true); foot(x - 1.0, z + .28, 1.2, 1.2, 0, .07, .8, true); foot(x + .62, z + .86, 1.2, 1.2, 0, .1, .85, true);
		}
		{ // cassette
			const at = mat4(-6.3, .06, 1.25, 0, .42), on = (...m) => at.clone().multiply(mat4(...m));
			put(room, rbox(1.02, .115, .65, .03), M.black, at); put(room, rbox(.7, .15, .17, .02), M.black, on(0, 0, .23));
			decal(P.cassette(), 1.0, .635, on(0, .06, 0, FLAT), room, { roughness: .4 });
			foot(-6.3, 1.25, 1.02, .65, .42, .1, 1);
		}
		{ // a plain plastic cup and a green marker. Tomorrow something gets written on it.
			const x = 3.62, z = 1.02;
			const cup = std(0xf2f1ec, .34, { side: T.DoubleSide });
			put(room, lathe([[0, .03], [.255, .03], [.27, 0], [.29, .05], [.305, .22], [.315, .23], [.32, .3], [.31, .31], [.345, .74], [.356, .75], [.36, .8], [.35, .81], [.385, 1.0], [.41, 1.0], [.41, 1.03], [.375, 1.03], [.3, .3], [.27, .06], [0, .05]], 36), cup, mat4(x, 0, z));
			foot(x, z, .62, .62, 0, .14, 1, true);
			const at = mat4(x - .1, .075, z + .62, 0, .32), on = (...m) => at.clone().multiply(mat4(...m));
			put(room, cyl(.075, .075, .85, 16), M.white, on(0, 0, 0, 0, 0, PI / 2)); put(room, cyl(.08, .078, .42, 16), M.green, on(-.52, 0, 0, 0, 0, PI / 2)); put(room, cyl(.076, .076, .12, 16), M.green, on(.45, 0, 0, 0, 0, PI / 2));
			foot(x - .15, z + .62, 1.3, .15, .32, .07, 1);
		}
		/* the phone, free to wander */
		const phone = new T.Group();
		phone.position.set(-1.3, 0, 2.45); phone.rotation.y = .42;
		scene.add(phone);
		put(phone, loft([{ w: .5, h: 1.16, r: .18, z: 0 }, { w: .55, h: 1.22, r: .2, z: .05 }, { w: .55, h: 1.22, r: .2, z: .13 }, { w: .5, h: 1.17, r: .19, z: .19 }, { w: .4, h: 1.05, r: .16, z: .205 }], 5, true, true), M.phone, mat4(0, 0, 0, FLAT));
		put(phone, loft([{ w: .46, h: .5, r: .1, z: .195 }, { w: .44, h: .48, r: .1, z: .215 }], 4, false, true), M.silver, mat4(0, 0, -.27, FLAT));
		put(phone, cyl(.045, .05, .22, 12), M.phone, mat4(.17, .11, -.68, FLAT));
		put(phone, rbox(.15, .05, .08, .03), M.silver, mat4(0, .205, .07)); 
		for (let i = 0; i < 12; i++) { put(phone, rbox(.115, .04, .068, .02), M.white, mat4(-.14 + (i % 3) * .14, .205, .17 + Math.floor(i / 3) * .093)); }
		for (const q of [-1, 1]) { put(phone, rbox(.09, .04, .06, .02), M.white, mat4(q * .15, .205, .08)); }
		put(phone, rbox(.12, .012, .014, .005, 1), M.slot, mat4(0, .207, -.55));
		const lcd = basic({ map: tex(P.phoneScreen()), color: 0x222222 });
		{ const m = flat(.36, .275, lcd, 0, .219, -.27, phone); m.rotation.x = FLAT; }
		const phoneShade = flat(.85, 1.6, basic({ map: soft, color: 0x000000, transparent: true, opacity: .8, depthWrite: false }), 0, .006, 0, phone);
		phoneShade.rotation.x = FLAT;
		const phoneGlow = flat(1.5, 1.4, basic({ map: soft, color: 0x9adf4a, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false }), 0, .24, -.27, phone);
		phoneGlow.rotation.x = FLAT;

		/* ---- shadows under everything, and patches of light ---- */
		const under = flat(DX1 - DX0, DZ1 - DZ0, basic({ map: tex(P.contact(feet, DX0, DZ0, DX1 - DX0, DZ1 - DZ0), { aniso: 8 }), transparent: true, depthWrite: false, toneMapped: false }), (DX0 + DX1) / 2, .003, (DZ0 + DZ1) / 2);
		under.rotation.x = FLAT; under.renderOrder = -1;
		const paneTex = tex(P.pane());
		const moonPatch = flat(5.2, 5.6, basic({ map: paneTex, color: 0x2b4a86, transparent: true, opacity: .34, blending: T.AdditiveBlending, depthWrite: false }), -5.2, .006, -.4);
		moonPatch.rotation.set(FLAT, 0, .32);
		const sweep = flat(4.4, 4.6, basic({ map: paneTex, color: 0xffe3b0, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false }), -4, 5.4, WALL + .16);
		const spill = flat(6, 3.4, basic({ map: soft, color: 0x3f7fc0, transparent: true, opacity: .34, blending: T.AdditiveBlending, depthWrite: false }), crtX, .012, 1.7);
		spill.rotation.x = FLAT;
		const halo = flat(8.2, 6.8, basic({ map: soft, color: 0x2f78b8, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false }), crtX, crtY + HY, crtZ + .32);
		await breathe();

		/* ---- moth and dust ---- */
		const moth = new T.Group(), wings = [];
		{
			const s = new T.Shape();
			s.moveTo(0, -.03); s.bezierCurveTo(.06, .06, .2, .1, .2, .02); s.bezierCurveTo(.2, -.06, .1, -.12, 0, -.05);
			const g = keep(new T.ShapeGeometry(s, 4)), m = std(0xd8c19a, .9, { side: T.DoubleSide, emissive: 0x5a3c1c, cast: false, receive: false });
			for (const q of [1, -1]) { const w = new T.Mesh(g, m); w.rotation.x = FLAT; const h = new T.Group(); h.scale.x = q; h.add(w); moth.add(h); wings.push(h); }
			moth.scale.setScalar(.5);
			scene.add(moth);
		}
		const dust = (() => {
			const n = 70, p = new Float32Array(n * 3), r = P.rng(5);
			for (let i = 0; i < n; i++) { const t = r(), q = r() * PI * 2, d = Math.sqrt(r()) * (.5 + 1.7 * t); p[i * 3] = lampAt.x + (lampAim.x - lampAt.x) * t + cos(q) * d; p[i * 3 + 1] = lampAt.y * (1 - t) + .15; p[i * 3 + 2] = lampAt.z + (lampAim.z - lampAt.z) * t + sin(q) * d; }
			const g = keep(new T.BufferGeometry());
			g.setAttribute('position', new T.BufferAttribute(p, 3));
			const m = keep(new T.PointsMaterial({ map: soft, color: 0xffc98a, size: .055, transparent: true, opacity: .6, blending: T.AdditiveBlending, depthWrite: false }));
			const o = new T.Points(g, m);
			scene.add(o);
			return o;
		})();

		mergeAll();

		/* ============================ light ============================ */
		scene.add(new T.HemisphereLight(0x5d7fb8, 0x6b4526, .5));
		const moon = new T.DirectionalLight(0x7fa6ee, 1.15);
		moon.position.set(-9, 8, -7);
		scene.add(moon);
		const lamp = new T.SpotLight(0xffb870, 74, 22, 1.13, .7, 1.65);
		lamp.position.copy(lampAt).addScaledVector(lampAim.clone().sub(lampAt).normalize(), .12);
		lamp.target.position.copy(lampAim);
		lamp.castShadow = true;
		lamp.shadow.mapSize.set(1024, 1024);
		lamp.shadow.camera.near = .4; lamp.shadow.camera.far = 14;
		lamp.shadow.bias = -.0006; lamp.shadow.normalBias = .025; lamp.shadow.radius = 5;
		scene.add(lamp, lamp.target);
		const tubeLight = new T.SpotLight(0x86b9ff, 0, 9, 1.25, 1, 1.4); // the screen, shining out of itself
		tubeLight.position.set(crtX, crtY + .1, crtZ - .35);
		tubeLight.target.position.set(crtX, .2, 3.2);
		scene.add(tubeLight, tubeLight.target);
		const bounce = new T.SpotLight(0xffc496, 22, 13, 1.35, 1, 1.5); // lamp light coming back off the notebook and the desk
		bounce.position.set(-3.0, 1.1, 3.6); bounce.target.position.set(1.2, 2.2, -.6);
		scene.add(bounce, bounce.target);
		const up = new T.SpotLight(0xffab6a, 30, 11, 1.2, 1, 1.3); // and what it throws up the wall
		up.position.set(-2.6, 1.6, .2); up.target.position.set(-.9, 5.6, -4.1);
		scene.add(up, up.target);
		const wallGlow = flat(11, 9, basic({ map: soft, color: 0xff9c52, transparent: true, opacity: .2, blending: T.AdditiveBlending, depthWrite: false }), -3.1, 2.4, WALL + .14);
		wallGlow.renderOrder = 1;
		{ // what shiny things see: a dark room, one warm lamp, one blue window, one screen
			const env = new T.Scene(), g = new T.PlaneGeometry(1, 1), ms = [];
			const wall = (r, gr, bl, w, h, x, y, z) => { const m = new T.MeshBasicMaterial({ color: new T.Color(r, gr, bl), side: T.DoubleSide }); ms.push(m); const o = new T.Mesh(g, m); o.scale.set(w, h, 1); o.position.set(x, y, z); o.lookAt(0, 0, 0); env.add(o); };
			const shellG = new T.SphereGeometry(20, 16, 10), shellM = new T.MeshBasicMaterial({ color: new T.Color(.045, .05, .07), side: T.BackSide });
			env.add(new T.Mesh(shellG, shellM));
			wall(9, 5.2, 2.2, 3, 3, -5, 6, 2); wall(.8, 1.4, 3, 4, 6, -9, 3, -4); wall(.5, .36, .24, 14, 9, 0, 9, 4); wall(.22, .13, .07, 20, 20, 0, -8, 0); wall(.35, .5, .8, 3, 6, 9, 3, 5);
			const pm = new T.PMREMGenerator(renderer), rt = keep(pm.fromScene(env, .035));
			scene.environment = rt.texture; scene.environmentIntensity = .62;
			pm.dispose(); g.dispose(); shellG.dispose(); shellM.dispose(); ms.forEach((m) => m.dispose());
		}

		/* ============================ camera ============================ */
		const screenAt = new T.Vector3(crtX, crtY + HY, crtZ - .06);
		const v = (x, y, z) => new T.Vector3(x, y, z);
		const cam = { u: 0, ox: 0, oy: 0, fov: 30, creep: 0, dive: 0 };
		let eye, look, aspect = 2;
		const from = v(0, 0, 0), aim = v(0, 0, 0), endEye = v(0, 0, 0), endOx = { x: 0, y: 0 };
		const mouse = { x: 0, y: 0, sx: 0, sy: 0 };
		function layout() {
			const w = box.clientWidth || innerWidth, h = box.clientHeight || innerHeight;
			aspect = w / h;
			renderer.setSize(w, h, false);
			camera.aspect = aspect;
			const tall = aspect < 1, tan = Math.tan(cam.fov / 2 * PI / 180);
			// how much of the picture the glass takes when we arrive: big enough to read the chat
			const d = max(SH / ((tall ? .5 : .6) * 2 * tan), SW / ((tall ? .93 : .5) * 2 * tan * aspect));
			const dir = tall ? v(-.06, .1, 1) : v(-.17, .13, 1);
			endEye.copy(screenAt).addScaledVector(dir.normalize(), d);
			endOx.x = tall ? .0 : min(.175, .5 - .5 * (SW + 1.1) / (2 * tan * aspect * d));
			endOx.y = tall ? -.01 : -.055;
			const k = tall ? 1.35 : 1;
			const eyes = [v(-5.7, 4.0, tall ? 2.2 : .9), v(-4.9, 4.1, 3.4 * k), v(-4.3, 5.0, 5.4 * k), v(-1.9, 4.3, 7.0 * k), endEye];
			const looks = [v(-6.35, 4.35, -9), v(-2.6, 4.95, -4.1), v(-3.6, .4, .75), v(-.6, 1.0, .4), screenAt];
			eye = new T.CatmullRomCurve3(eyes, false, 'centripetal');
			look = new T.CatmullRomCurve3(looks, false, 'centripetal');
		}
		function place(t) {
			eye.getPoint(cam.u, from);
			look.getPoint(cam.u, aim);
			if (cam.creep) { from.lerp(aim, cam.creep); }
			if (!calm) {
				const k = .5 + .5 * (1 - cam.u), m = 1 - cam.dive;
				from.x += (sin(t * .61) * .035 + sin(t * 1.37 + 1) * .014) * k * m; from.y += (sin(t * .53 + 2) * .03 + sin(t * 1.61) * .012) * k * m;
				aim.x += sin(t * .47 + 4) * .025 * k * m; aim.y += sin(t * .71 + 3) * .02 * k * m;
			}
			mouse.sx += (mouse.x - mouse.sx) * .05; mouse.sy += (mouse.y - mouse.sy) * .05;
			from.x += mouse.sx * .75 * (1 - cam.dive); from.y += mouse.sy * -.4 * (1 - cam.dive);
			if (cam.dive) { from.lerp(a.set(screenAt.x, screenAt.y, screenAt.z + .7), cam.dive); aim.lerp(screenAt, min(1, cam.dive * 2)); }
			camera.position.copy(from);
			camera.lookAt(aim);
			const w = 1000 * aspect, h = 1000, s = cam.ox * (1 - cam.dive), q = cam.oy * (1 - cam.dive);
			camera.fov = cam.fov;
			camera.setViewOffset(w, h, -s * w, -q * h, w, h); // shift, not turn: verticals stay straight
		}

		/* ============================ life ============================ */
		const anims = []; // gsap things to kill
		const own = (x) => { anims.push(x); return x; };
		let shaking = 0;
		function nudge() {
			shaking = 1;
			const o = { k: 1 };
			own(gsap.to(o, {
				k: 0, duration: .85, ease: 'power1.in', onUpdate() {
					const e = o.k * .05;
					monitor.position.x = crtX + (Math.random() - .5) * 2 * e; monitor.position.y = crtY + Math.random() * e * .5;
					monitor.rotation.z = (Math.random() - .5) * e * .5; screenU.jit.value = o.k;
				}, onComplete() { monitor.position.set(crtX, crtY, crtZ); monitor.rotation.z = 0; screenU.jit.value = 0; shaking = 0; renderer.shadowMap.needsUpdate = true; },
			}));
		}
		function buzz() {
			const from0 = phone.position.clone(), r0 = phone.rotation.y, o = { k: 0 };
			own(gsap.timeline()
				.to(lcd.color, { r: 1.5, g: 1.5, b: 1.5, duration: .12 })
				.to(phoneGlow.material, { opacity: .5, duration: .12 }, 0)
				.to(o, {
					k: 1, duration: 2.3, ease: 'none', onUpdate() {
						const on = o.k < .42 || o.k > .55, j = on ? .02 : 0;
						phone.userData.d = (phone.userData.d || 0) + (on ? 1 : 0);
						const q = o.k;
						phone.position.set(from0.x + q * .1 + (Math.random() - .5) * j, 0, from0.z + q * .32 + (Math.random() - .5) * j);
						phone.rotation.y = r0 - q * .34 + (Math.random() - .5) * j * 1.6;
						renderer.shadowMap.needsUpdate = true;
					},
				}, .15)
				.to(lcd.color, { r: .13, g: .13, b: .13, duration: .8 }, '+=5')
				.to(phoneGlow.material, { opacity: 0, duration: .8 }, '<'));
		}
		function headlights() {
			const o = sweep.material;
			own(gsap.timeline({ repeat: -1, repeatDelay: 15, delay: 5 })
				.set(sweep.position, { x: -5 })
				.to(sweep.position, { x: 10, duration: 5.2, ease: 'power1.in' }, 0)
				.to(sweep.scale, { x: 1.7, duration: 5.2, ease: 'power1.in' }, 0)
				.fromTo(o, { opacity: 0 }, { opacity: .2, duration: 1.4, ease: 'sine.inOut' }, 0)
				.to(o, { opacity: 0, duration: 1.4, ease: 'sine.in' }, 3.8)
				.set(sweep.scale, { x: 1 }));
		}

		let main = null, clock = 0, last = 0, playing = false, prog = 0, isReady = false;
		let ratio = min(1.5, window.devicePixelRatio || 1), slow = 0, seen = 0;
		renderer.setPixelRatio(ratio);
		layout();

		function frame() {
			if (dead) { return; }
			const now = performance.now();
			let dt = (now - last) / 1000;
			last = now;
			// a slow phone gets fewer pixels; hitches from the engine compiling next door do not count
			if (dt < .12 && clock > 2) { slow += dt; if (++seen === 45) { if (slow / 45 > .0235 && ratio > .8) { ratio = max(.8, ratio * .82); renderer.setPixelRatio(ratio); layout(); } slow = seen = 0; } }
			dt = min(dt, .1);
			clock += dt;
			step(dt);
			renderer.render(scene, camera);
		}
		function step(dt) {
			const t = clock;
			if (crt.update(dt)) { crtTex.needsUpdate = true; }
			screenU.t.value = t % 100;
			const fl = 1 + .018 * sin(t * 47) + .012 * sin(t * 13.3), pw = screenU.power.value;
			if (!cam.dive) { screenU.glow.value = 1.04 * fl; }
			tubeLight.intensity = 34 * pw * fl;
			spill.material.opacity = .3 * pw * fl;
			halo.material.opacity = .15 * pw * fl;
			lamp.intensity = 74 * (1 + .012 * sin(t * 31) + .01 * sin(t * 7.7));
			air.value = t; steamU.t.value = t;
			steam.quaternion.copy(camera.quaternion); steam.rotation.x = steam.rotation.z = 0;
			lampGlow.quaternion.copy(camera.quaternion);
			ship.position.x = -22 + (t * .22) % 24;
			dust.rotation.y = 0; dust.position.set(sin(t * .13) * .22, sin(t * .21) * .12, cos(t * .17) * .16);
			const tw = scene.userData.tower.userData, busy = prog < 1;
			tw.hdd.visible = busy ? sin(t * 23) + sin(t * 37.7) > .2 : sin(t * 1.7) > .97;
			tw.net[2].visible = busy ? sin(t * 31) > -.3 : true; tw.net[3].visible = busy ? sin(t * 19 + 1) + sin(t * 43) > 0 : sin(t * 2.3) > .6;
			ledGlow.material.opacity = .5 + .1 * sin(t * 2);
			// the moth circles, dips into the light, leaves again
			const mt = t * 1.9, R = .78 + .28 * sin(t * .63);
			moth.position.set(lampAt.x + .15 + cos(mt) * R, lampAt.y - .55 + sin(mt * 1.7) * .2 + sin(t * 5.3) * .05, lampAt.z + .5 + sin(mt) * R * .8);
			moth.rotation.y = -mt; moth.rotation.z = .3;
			const flap = sin(t * 55) * .95; wings[0].rotation.z = flap; wings[1].rotation.z = -flap;
			for (let i = live.length - 1; i >= 0; i--) {
				const k = keys[live[i]];
				setKey(live[i], min(1, k.down * 1.6));
				k.down -= dt * 7;
				if (k.down <= 0) { setKey(live[i], 0); live.splice(i, 1); }
			}
			if (shaking) { renderer.shadowMap.needsUpdate = true; }
			place(t);
		}

		const onMove = (e) => { mouse.x = (e.clientX / innerWidth - .5) * 2; mouse.y = (e.clientY / innerHeight - .5) * 2; };
		const onTilt = (e) => { // only where the browser gives it without asking
			if (e.gamma === null) { return; }
			const land = innerWidth > innerHeight;
			mouse.x = max(-1, min(1, (land ? e.beta : e.gamma) / 28)); mouse.y = 0;
		};
		addEventListener('pointermove', onMove, { passive: true });
		addEventListener('deviceorientation', onTilt);
		const onSize = () => { if (!dead) { layout(); } };
		addEventListener('resize', onSize);

		/* compile while the title is still being painted, so that nothing stutters later */
		crt.update(.1); crtTex.needsUpdate = true;
		place(0);
		renderer.shadowMap.needsUpdate = true;
		await renderer.compileAsync(scene, camera);
		if (dead) { return null; }
		renderer.shadowMap.needsUpdate = true;
		renderer.render(scene, camera);

		const api = {
			grain: P.grainUrl(),
			play() {
				if (playing || dead) { return; }
				playing = true;
				last = performance.now();
				gsap.ticker.add(frame);
				main = own(gsap.timeline());
				main.to(cam, { u: 1, duration: 13.5, ease: 'sine.inOut' }, .4)
					.to(cam, { ox: () => endOx.x, oy: () => endOx.y, duration: 6, ease: 'sine.inOut' }, 7.9)
					.to(screenU.power, { value: 1, duration: 1.5, ease: 'power2.out' }, 5.2)
					.call(() => crt.startChat(), null, 8.6)
					.call(buzz, null, 6.6)
					.to(cam, { creep: .05, duration: 60, ease: 'sine.inOut' }, 15);
				headlights();
			},
			progress(p) { prog = p; crt.progress(p); },
			ready() { isReady = true; prog = 1; crt.ready(); },
			/* into the glass; resolves when the picture is white */
			dive(flash) {
				return new Promise((done) => {
					if (main) { main.kill(); }
					own(gsap.timeline({ onComplete: done })
						.to(cam, { dive: 1, duration: 1.05, ease: 'power3.in' }, 0)
						.to(screenU.power, { value: 1, duration: .2 }, 0)
						.to(screenU.glow, { value: 2.6, duration: .8, ease: 'power2.in' }, .3)
						.to(flash, { opacity: 1, duration: .4, ease: 'power2.in' }, .72));
				});
			},
			dispose() {
				if (dead) { return; }
				dead = true;
				gsap.ticker.remove(frame);
				anims.forEach((x) => x.kill());
				gsap.globalTimeline.clear();
				gsap.ticker.sleep();
				removeEventListener('pointermove', onMove); removeEventListener('deviceorientation', onTilt); removeEventListener('resize', onSize);
				renderer.domElement.removeEventListener('webglcontextlost', lost);
				scene.traverse((o) => { if (o.shadow) { o.shadow.dispose(); } });
				bag.forEach((x) => x.dispose());
				bag.length = 0;
				scene.clear();
				crt.dispose();
				renderer.dispose();
				renderer.forceContextLoss();
				renderer.domElement.width = renderer.domElement.height = 1;
				renderer.domElement.remove();
			},
			/* tools only: jump to a moment, read the cost */
			seek(sec) { main.time(sec, true); const s = max(0, sec - 8.6); if (s > 0) { crt.startChat(); crt.skip(s); } clock = sec; },
			get info() { return { tris: renderer.info.render.triangles, calls: renderer.info.render.calls, textures: renderer.info.memory.textures, geometries: renderer.info.memory.geometries, ratio, clock, finished: crt.finished, isReady }; },
		};
		box.appendChild(renderer.domElement);
		return api;
	}
}
