// Opens the staff pages as an editor, a reviewer and a manager, in a real browser, and fails when
//   - a page has a script error, or the server answers one of its calls with an error;
//   - script that somebody typed into a product runs;
//   - a script or style file comes uncompressed, or a built one without a year of caching;
//   - our own shared files have grown past OWN_LIMIT on the wire.
//
//   PAGE_BASE=http://<address>:8080 PAGE_PASSWORD=... node check.js <product code from prepare.py>
//
// Prints page names, counts and the first words of an error. No source lines: the log is public.

const { chromium } = require("playwright-core");

const BASE = process.env.PAGE_BASE;
const PASSWORD = process.env.PAGE_PASSWORD;
const PRODUCT = process.argv[2];
const OWN_LIMIT = 60 * 1024; // compressed; it was 41 KB on 25 Dec 2026
const BUILT = /\/assets\/.+\.bundle\.[A-Z0-9]{8}\.(js|css)$/;
const OWN = /\/assets\/(cetech_pim|cetech_commerce_bridge)\/.+\.(js|css)$/;
const NO_LIVE_UPDATES = /socket\.io|WebSocket/; // the check starts no live-update server

const product = `/desk/pim-home/product/${PRODUCT}`;
const PAGES = {
	editor: ["/desk/pim-home", "/desk/pim-home/add", "/desk/pim-home/products", product, `/desk/pim-product-model/${PRODUCT}`],
	reviewer: ["/desk/pim-home", product, "/desk/pim-product-model"],
	manager: ["/desk/pim-home", product, "/desk/store-home", "/desk/query-report/PIM What Is Used"],
};

const faults = [];
const files = new Map();

function fault(where, what) {
	const line = `${where}: ${String(what).replace(/\s+/g, " ").slice(0, 200)}`;
	if (!faults.includes(line)) faults.push(line);
}

async function look(browser, role) {
	const context = await browser.newContext({ baseURL: BASE, viewport: { width: 1366, height: 850 } });
	const login = await context.request.post("/api/method/login", {
		form: { usr: `page.${role}@example.com`, pwd: PASSWORD },
	});
	if (!login.ok()) return fault(role, `could not sign in (${login.status()})`);
	const page = await context.newPage();
	let where = role;
	page.on("pageerror", (error) => fault(where, error));
	page.on("response", async (answer) => {
		const url = new URL(answer.url());
		if (NO_LIVE_UPDATES.test(url.pathname)) return;
		if (answer.status() >= 400) {
			// The picture named x in the typed script is meant to be missing.
			if (!/\/x$/.test(url.pathname)) fault(where, `${answer.status()} from ${url.pathname}`);
		} else if (/^\/assets\/.+\.(js|css)$/.test(url.pathname) && !files.has(url.pathname)) {
			files.set(url.pathname, { headers: answer.headers(), size: 0 });
			const sizes = await answer.request().sizes().catch(() => null);
			if (sizes) files.get(url.pathname).size = sizes.responseBodySize;
		}
	});
	for (const path of PAGES[role]) {
		where = `${role} ${path.replace(PRODUCT, "<product>")}`;
		await page.goto(path);
		await page.waitForLoadState("networkidle", { timeout: 30000 }).catch(() => {});
		await page.waitForTimeout(1500);
		const seen = await page.evaluate(() => ({
			ran: window.ranScript || [],
			at: location.pathname,
			words: document.body.innerText.trim().length,
			wrong: /Page .* not found|Not permitted|Setup your/i.test(document.body.innerText),
		}));
		if (seen.ran.length) fault(where, `ran the script typed in: ${[...new Set(seen.ran)].join(", ")}`);
		if (seen.wrong || seen.words < 40 || !seen.at.startsWith("/desk")) fault(where, `did not open (${seen.at})`);
		console.log(`opened ${where}`);
	}
	await context.close();
}

function weigh() {
	let own = 0;
	let all = 0;
	for (const [path, { headers, size }] of files) {
		all += size;
		if (OWN.test(path)) own += size;
		if (!headers["content-encoding"] && size > 1024) fault(path, "is not compressed");
		if (BUILT.test(path) && !/immutable/.test(headers["cache-control"] || "")) fault(path, "is not kept for a year");
	}
	if (![...files.keys()].some((path) => BUILT.test(path))) fault("files", "no built file was seen");
	if (!own) fault("files", "none of our own files was seen");
	console.log(`${files.size} script and style files, ${Math.round(all / 1024)} KB on the wire, ${Math.round(own / 1024)} KB of it ours`);
	if (own > OWN_LIMIT) fault("our own files", `${Math.round(own / 1024)} KB, more than ${OWN_LIMIT / 1024} KB`);
}

(async () => {
	if (!BASE || !PASSWORD || !PRODUCT) throw new Error("Give PAGE_BASE, PAGE_PASSWORD and the product code.");
	const browser = await chromium.launch(process.env.PAGE_BROWSER ? { executablePath: process.env.PAGE_BROWSER } : { channel: "chrome" });
	// One after the other: several logins opening the Desk in the same instant can give a false error.
	for (const role of Object.keys(PAGES)) await look(browser, role);
	await browser.close();
	weigh();
	for (const line of faults) console.log(`FAULT ${line}`);
	console.log(faults.length ? `FAILED: ${faults.length}` : "passed");
	process.exit(faults.length ? 1 : 0);
})().catch((error) => {
	console.log(`FAILED: ${String(error).split("\n")[0].slice(0, 200)}`);
	process.exit(1);
});
