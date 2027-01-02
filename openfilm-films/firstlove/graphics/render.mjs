// Renders the video 32 graphics from g.html, frame by frame, to <out>/<id>.mp4 (1920x1080, 30 fps, no audio).
//   node render.mjs OUT_DIR [id ...] [--still]     (--still: one PNG at t=3 s for a quick look)
import { createRequire } from "module"; const { chromium } = createRequire(import.meta.url)("playwright");
import http from "http"; import fs from "fs"; import path from "path"; import { spawn } from "child_process";
const HERE = path.dirname(new URL(import.meta.url).pathname);
const args = process.argv.slice(2), OUT = args[0], still = args.includes("--still");
const LEN = {fisher: 9.5, brain: 11, bump: 6, recon: 6, phone: 6, journal: 8, neruda: 10};
const ids = args.slice(1).filter(a => !a.startsWith("--")); const todo = ids.length ? ids : Object.keys(LEN);
fs.mkdirSync(OUT, {recursive: true});
const srv = http.createServer((q, r) => { const f = path.join(HERE, decodeURIComponent(q.url.split("?")[0]));
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); }
    r.writeHead(200, {"content-type": f.endsWith(".js") ? "text/javascript" : f.endsWith(".html") ? "text/html" : f.endsWith(".otf") ? "font/otf" : f.endsWith(".ttf") ? "font/ttf" : "application/octet-stream"}); r.end(d); }); });
await new Promise(ok => srv.listen(0, ok)); const port = srv.address().port;
const b = await chromium.launch({args: ["--use-gl=angle", "--use-angle=swiftshader", "--allow-file-access-from-files"]});
for (const id of todo) {
  const p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  p.on("console", m => m.type() === "error" && console.log(id, m.text()));
  await p.goto(`http://localhost:${port}/g.html?g=${id}`); await p.waitForFunction(() => window.ready);
  await p.evaluate(() => document.fonts.ready);
  if (still) { await p.evaluate(() => window.setT(3)); await p.screenshot({path: `${OUT}/${id}.png`}); console.log(id, "still"); await p.close(); continue; }
  const n = Math.round(LEN[id] * 30);
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", "30", "-i", "-", "-c:v", "libx264", "-crf", "16",
                              "-pix_fmt", "yuv420p", "-preset", "medium", `${OUT}/${id}.mp4`], {stdio: ["pipe", "inherit", "inherit"]});
  for (let i = 0; i < n; i++) { await p.evaluate(t => window.setT(t), i / 30); ff.stdin.write(await p.screenshot({type: "png"})); }
  ff.stdin.end(); await new Promise(ok => ff.on("close", ok)); console.log(id, n, "frames"); await p.close();
}
await b.close(); srv.close();
