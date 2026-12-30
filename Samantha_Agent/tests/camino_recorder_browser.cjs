// Optional real-browser integration. Start only a private ephemeral receiver with generated data.
const { chromium } = require("playwright-core");
const { spawn, execFileSync } = require("node:child_process");
const { once } = require("node:events");
const { randomBytes } = require("node:crypto");
const { mkdtempSync, readFileSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join } = require("node:path");
const assert = require("node:assert/strict");
const dir = process.env.CAMINO_TEST_DIR || mkdtempSync(join(tmpdir(), "camino-recorder-qa-"));
const code = randomBytes(32).toString("hex");
const script = [
  "from camino.recorder.lab import *",
  "import uvicorn, socket, sys",
  "sock=socket.socket()",
  "sock.bind(('127.0.0.1',0))",
  "url='http://127.0.0.1:'+str(sock.getsockname()[1])",
  "with tempfile.TemporaryDirectory() as d:",
  " app=create_lab(Receiver(Path(d)),url,sys.stdin.readline().strip())",
  " print(url+BASE,flush=True)",
  " uvicorn.Server(uvicorn.Config(app,access_log=False,log_level='error',proxy_headers=False)).run(sockets=[sock])",
].join("\n");
async function main() {
  const py = spawn(process.env.PYTHON || ".venv/bin/python", ["-c", script], {
    stdio: ["pipe", "pipe", "inherit"],
  });
  py.stdin.end(code + "\n");
  let browser;
  try {
    const url = (await once(py.stdout, "data"))[0].toString().trim();
    const config = {
      executablePath: process.env.BROWSER || "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
      headless: true,
      args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"],
    };
    if (process.argv.includes("--large")) {
      browser = await chromium.launchPersistentContext("", config);
      return await large(browser, url);
    }
    browser = await chromium.launch(config);
    const context = await browser.newContext({
      viewport: { width: 390, height: 844 },
      isMobile: true,
      hasTouch: true,
      acceptDownloads: true,
    });
    const page = await context.newPage();
    page.setDefaultTimeout(12000);
    page.on("pageerror", (e) => console.error(e.message));
    page.on("console", (msg) => {
      if (msg.type() === "error") console.error(msg.text());
    });
    const wait = (word) =>
      page.waitForFunction((t) => document.querySelector("#notice").textContent.includes(t), word);
    const saved = () => page.waitForFunction(() => !document.querySelector("#actions").disabled);
    const click = (key) => page.locator("#" + key).click();
    const text = async (key, content) => {
      await click(key);
      await page.fill("#note", content);
      await click("save");
      await saved();
    };
    const transfer = async (key) => {
      await click(key);
      await page.fill("#token", code);
      await click("go");
    };
    try {
      await page.goto(url);
      await saved();
      await page.waitForFunction(() => document.querySelector("#offline").textContent.includes("připravené"));
      const peer = await context.newPage();
      await peer.goto(url);
      await peer.getByText(/otevřené v jiné kartě/).waitFor();
      assert(await peer.isDisabled("#photo"));
      await peer.close();
      for (const width of [320, 390, 430]) {
        await page.setViewportSize({ width, height: 844 });
        assert(
          await page.evaluate(
            () =>
              document.documentElement.scrollWidth <= innerWidth &&
              [...document.querySelectorAll(".grid button,footer button")].every(
                (el) => el.offsetHeight >= 44,
              ),
          ),
        );
        if (width === 390) await page.screenshot({ path: join(dir, "start.png") });
      }
      console.log("Mobile widths and offline shell OK");
      await context.setOffline(true);
      await page.reload();
      await saved();
      const fixture = (args) =>
        execFileSync("ffmpeg", [
          "-loglevel",
          "error",
          "-f",
          "lavfi",
          "-i",
          "testsrc2=s=320x240:r=24",
          ...args,
          "pipe:1",
        ]);
      const photo = fixture(["-frames:v", "1", "-c:v", "mjpeg", "-f", "image2pipe"]);
      const movie = fixture([
        "-t",
        "2",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "frag_keyframe+empty_moov",
        "-f",
        "mov",
      ]);
      await page.setInputFiles("#imageFile", { name: "photo.jpg", mimeType: "image/jpeg", buffer: photo });
      await saved();
      await page.locator("article img").waitFor();
      await text("timeline article button:last-child", "První komentář");
      await text("timeline article button:last-child", "Druhý komentář");
      await page.setInputFiles("#videoFile", {
        name: "clip.mov",
        mimeType: "video/quicktime",
        buffer: movie,
      });
      await saved();
      await page.locator("video").waitFor();
      await page.evaluate(async () => {
        const v = document.querySelector("video");
        await v.play();
        v.pause();
      });
      await click("audio");
      await page.locator("#mic[open]").waitFor();
      await page.waitForTimeout(3300);
      await page.reload();
      await saved();
      await wait("Přerušená");
      await page.getByText("Obnovit přerušenou nahrávku").click();
      await saved();
      await page.getByText("Obnovená část", { exact: false }).first().waitFor();
      await page.screenshot({ path: join(dir, "day.png") });
      console.log("Offline media, comments, playback and mic interruption OK");
      await click("export");
      await page.getByText("Připravit část", { exact: false }).first().click();
      const [download] = await Promise.all([
        page.waitForEvent("download"),
        page.locator("#parts a").first().click(),
      ]);
      const data = readFileSync(await download.path());
      await click("exporter [data-close]");
      await context.setOffline(false);
      const fresh = await browser.newPage({ viewport: { width: 375, height: 812 } });
      await fresh.goto(url);
      await fresh.waitForFunction(() => !document.querySelector("#actions").disabled);
      for (const bytes of [
        Buffer.concat([data.subarray(0, -1), Buffer.from([data.at(-1) ^ 1])]),
        data,
        data,
      ]) {
        await fresh.click("#options");
        await fresh.setInputFiles("#packages", {
          name: "day.camino",
          mimeType: "application/octet-stream",
          buffer: bytes,
        });
        await fresh.waitForFunction(() => !document.querySelector("#actions").disabled);
        assert.equal(await fresh.locator("article").count(), bytes === data ? 3 : 0);
      }
      await fresh.close();
      console.log("Corruption refused, empty and repeat restore OK");
      await transfer("send");
      await wait("Ověřeno na Macu");
      assert(await page.isDisabled("#film"));
      page.once("dialog", (d) => d.accept("Druhá cesta"));
      await click("newTrip");
      await saved();
      await page.setInputFiles("#gallery", [
        { name: "image.jpg", mimeType: "image/jpeg", buffer: photo },
        { name: "movie.mov", mimeType: "video/quicktime", buffer: movie },
      ]);
      await saved();
      await click("text");
      await page.fill("#note", "Obnovený koncept");
      await page.waitForTimeout(300);
      await page.reload();
      await saved();
      await page.getByText("Dopsat uložený koncept").click();
      assert.equal(await page.inputValue("#note"), "Obnovený koncept");
      await click("save");
      await saved();
      await context.setOffline(true);
      await transfer("send");
      await wait("Pozastaveno");
      await page.reload();
      await saved();
      await text("text", "Po potvrzení původní dávky");
      await context.setOffline(false);
      await transfer("send");
      await wait("Ověřeno na Macu");
      await page.getByText(/Doplněno po odeslání/).waitFor();
      await transfer("send");
      await page.locator("#film:enabled").waitFor();
      await transfer("film");
      await wait("Den uzavřen");
      assert(await page.isHidden("#film"));
      console.log("Restart, frozen batch, later additions and explicit film closure OK");
      const fallback = await browser.newPage();
      await fallback.addInitScript(() => {
        Object.defineProperty(navigator.storage, "getDirectory", { value: undefined });
        navigator.mediaDevices.getUserMedia = async () => {
          throw new DOMException("Test", "NotAllowedError");
        };
      });
      await fallback.goto(url);
      await fallback.click("#audio");
      await fallback.getByText(/Přístup nebyl povolen/).waitFor();
      await fallback.setInputFiles("#gallery", { name: "photo.jpg", mimeType: "image/jpeg", buffer: photo });
      await fallback.locator("article img").waitFor();
      await fallback.reload();
      await fallback.locator("article img").waitFor();
      await fallback.evaluate(() => {
        navigator.storage.estimate = async () => ({ quota: 50, usage: 49 });
      });
      await fallback.setInputFiles("#gallery", {
        name: "another.jpg",
        mimeType: "image/jpeg",
        buffer: photo,
      });
      await fallback.waitForFunction(() =>
        document.querySelector("#notice").textContent.includes("Málo místa"),
      );
      assert.equal(await fallback.locator("article").count(), 1);
      await fallback.close();
      console.log("Denied microphone, IndexedDB fallback and low quota OK");
    } catch (e) {
      console.error(await page.locator("body").innerText());
      throw e;
    }
  } finally {
    if (browser) await browser.close();
    py.kill("SIGTERM");
  }
}
async function large(browser, url) {
  const page = await browser.newPage();
  page.on("console", (m) => console.log(m.text()));
  await page.route(url, (route) =>
    route.fulfill({ contentType: "text/html", body: "<title>Synthetic lab</title>" }),
  );
  await page.goto(url);
  const result = await page.evaluate(async (token) => {
    const { CHUNK, stamp, wall, uuid, digest, check, pack, unpack } = await import("./day.js");
    const { Journal } = await import("./store.js");
    const { transmit } = await import("./transfer.js");
    let store = await new Journal().open();
    check(store.opfs);
    console.log("Estimated quota", (await navigator.storage.estimate()).quota);
    const trip = store.book.trips[0];
    // A disk-backed input and bounded slices keep the source outside the JS heap.
    const src = await store.root.getFileHandle("load-source", { create: true });
    const stream = await src.createWritable();
    const block = new Uint8Array(CHUNK);
    for (let i = 0; i < 128; i++) {
      block[0] = i;
      await stream.write(block);
    }
    await stream.close();
    console.log("Disk fixture ready");
    const file = await src.getFile(),
      sha256 = await digest(file);
    check(file.size === 2 ** 30);
    for (let i = 0; i < 3; i++) {
      const time = stamp(new Date(Date.UTC(2026, 11, 20 + i, 12)));
      const d = structuredClone(store.snapshot(trip, wall(time).slice(0, 10)));
      const id = uuid();
      d.items.push({
        id,
        order: 1,
        kind: "video",
        parent: null,
        origin: "camera",
        mime: "video/quicktime",
        bytes: file.size,
        duration: 5000,
        sha256,
        location: null,
        partial: false,
        text: null,
        ...time,
      });
      await store.publish(d, new Map([[id, file]]));
      console.log("Stored day", i + 1, file.size);
    }
    const day = store.book.days[0];
    const chunks = [];
    let dropFinal = true;
    const network = window.fetch.bind(window);
    window.fetch = async (target, init) => {
      const response = await network(target, init);
      if (init.method === "PUT" && /\/\d+$/.test(target)) {
        chunks.push(Number(target.split("/").at(-1)));
        if (chunks.length === 64) throw new TypeError("disconnected");
      }
      if (target.endsWith("/verify") && dropFinal) {
        check(response.ok);
        dropFinal = false;
        throw new TypeError("lost confirmation");
      }
      return response;
    };
    for (const trigger of ["disconnected", "lost confirmation", null]) {
      try {
        await transmit(store, day, token, false, new AbortController().signal, () => {});
        check(trigger === null);
      } catch (e) {
        check(trigger && e.message === trigger, e.message);
        store.db.close();
        store = await new Journal().open();
        check(store.book.job && !store.book.receipts[day.day.id]);
        console.log("Reopened after", trigger);
      }
    }
    check(store.book.receipts[day.day.id].bytes === file.size && !store.book.job);
    check(chunks.length === 128 && new Set(chunks).size === 128);
    const files = [];
    for (let i = 0; i < 16; i++) files.push(await pack(day, i, store.read.bind(store)));
    const recovered = await unpack(files.reverse());
    check(recovered.day.items[0].sha256 === sha256);
    return {
      days: store.book.days.length,
      parts: files.length,
      chunks: chunks.length,
      receipts: Object.keys(store.book.receipts).length,
    };
  }, code);
  console.log("Synthetic load OK", result);
}
main().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
