import { test } from "node:test";
import assert from "node:assert/strict";
import * as fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { buildSite, config, projectRoot, validateSiteUrl } from "./build.mjs";

const read = (root, name) => fs.readFile(path.join(root, name), "utf8");
const escapeRegExp = (value) => value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

async function verify(target, override, t) {
  const temp = await fs.mkdtemp(path.join(os.tmpdir(), "selene-build-"));
  t.after(() => fs.rm(temp, { recursive: true, force: true }));
  const before = await Promise.all(
    ["index.html", "404.html", "sitemap.xml", "robots.txt"].map((name) =>
      read(projectRoot, name),
    ),
  );
  const result = await buildSite({
    target,
    siteUrl: override,
    outputDir: path.join(temp, "output"),
  });
  const url = override ?? config.targets[target].url;
  const prefix = new URL(url).pathname;
  const home = await read(result.output, "index.html");
  assert.match(
    home,
    new RegExp(`rel="canonical"[\\s\\S]*?href="${escapeRegExp(url)}"`),
  );
  assert.ok(
    home.includes(`content="${url}assets/images/social-preview-selene.png"`),
  );
  assert.ok(home.includes('href="styles.css"'), "CSS must remain relative");
  assert.ok(home.includes('href="servizi"'), "Navigation must remain relative");
  const services = await read(result.output, "servizi.html");
  assert.match(
    services,
    new RegExp(`rel="canonical"[\\s\\S]*?href="${escapeRegExp(url)}servizi"`),
  );
  const schema = JSON.parse(
    home.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1],
  );
  assert.ok(
    schema["@graph"].some(
      (item) => item["@type"] === "WebSite" && item.url === url,
    ),
  );
  const errorPage = await read(result.output, "404.html");
  assert.ok(errorPage.includes(`href="${prefix}styles.css"`));
  assert.ok(errorPage.includes(`href="${prefix}servizi"`));
  assert.ok(errorPage.includes("noindex, follow"));
  assert.ok(!errorPage.includes('rel="canonical"'));
  const sitemap = await read(result.output, "sitemap.xml");
  assert.ok(sitemap.includes(`<loc>${url}servizi</loc>`));
  assert.ok(!sitemap.includes(".html"));
  assert.ok(
    (await read(result.output, "robots.txt")).includes(
      `Sitemap: ${url}sitemap.xml`,
    ),
  );
  assert.ok(
    (await fs.stat(path.join(result.output, "assets/images/maglia.jpg"))).size >
      0,
  );
  assert.ok(
    (
      await fs.stat(
        path.join(result.output, "assets/images/social-preview-selene.png"),
      )
    ).size > 0,
  );
  assert.equal(
    await fs.access(path.join(result.output, ".nojekyll")).then(
      () => true,
      () => false,
    ),
    target === "github",
  );
  assert.equal(
    await fs.access(path.join(result.output, ".htaccess")).then(
      () => true,
      () => false,
    ),
    false,
  );
  if (target === "cloudflare") {
    assert.ok(!home.includes(config.targets.github.url));
    assert.ok(!errorPage.includes("/maglificioselene/"));
  }
  const after = await Promise.all(
    ["index.html", "404.html", "sitemap.xml", "robots.txt"].map((name) =>
      read(projectRoot, name),
    ),
  );
  assert.deepEqual(
    after,
    before,
    "Building one host must never modify the GitHub source files",
  );
}

test("GitHub Pages artifact keeps repository prefix and relative resources", (t) =>
  verify("github", config.targets.github.url, t));
test("Cloudflare artifact uses the production domain and root 404 resources", (t) =>
  verify("cloudflare", config.targets.cloudflare.url, t));
test("An alternate Cloudflare domain updates all generated references", (t) =>
  verify("cloudflare", "https://selene-preview.pages.dev/", t));
test("Site URLs are normalized and invalid configuration is rejected", () => {
  assert.equal(
    validateSiteUrl("https://example.test/selene"),
    "https://example.test/selene/",
  );
  for (const value of [
    "javascript:alert(1)",
    "https://user:password@example.test/",
    "https://example.test/?x=1",
    "https://example.test/#x",
    'https://example.test/"',
  ]) {
    assert.throws(() => validateSiteUrl(value));
  }
});
