/** Build a static site for either host, without modifying the source HTML. */
import * as fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const config = JSON.parse(await fs.readFile(path.join(projectRoot, 'site.config.json'), 'utf8'));

export function validateSiteUrl(value) {
  if (typeof value !== 'string' || /[\s<>"'\\]/.test(value)) throw new Error('SITE_URL non valido.');
  const url = new URL(value);
  if (!['https:', 'http:'].includes(url.protocol) || !url.hostname || url.username || url.password || url.search || url.hash) {
    throw new Error('SITE_URL deve essere un URL pubblico senza credenziali, query o frammenti.');
  }
  if (!url.pathname.endsWith('/')) url.pathname += '/';
  return url.href;
}

export async function buildSite({ target = config.defaultTarget, siteUrl, outputDir = path.join(projectRoot, 'dist') } = {}) {
  if (!config.targets[target]) throw new Error('Destinazione sconosciuta: ' + target);
  const sourceUrl = validateSiteUrl(config.targets[config.sourceTarget].url);
  const url = validateSiteUrl(siteUrl ?? process.env.SITE_URL ?? config.targets[target].url);
  const sourcePrefix = new URL(sourceUrl).pathname;
  const prefix = new URL(url).pathname;
  const output = path.resolve(outputDir);
  if (output === projectRoot || output === path.parse(output).root || projectRoot.startsWith(output + path.sep)) {
    throw new Error('La cartella di output deve essere distinta dai sorgenti.');
  }
  await fs.rm(output, { recursive: true, force: true });
  await fs.mkdir(output, { recursive: true });
  for (const name of await fs.readdir(projectRoot)) {
    if (!/\.(html|css|js)$/.test(name) && !['robots.txt', 'sitemap.xml'].includes(name)) continue;
    let content = await fs.readFile(path.join(projectRoot, name), 'utf8');
    if (name.endsWith('.html')) {
      const split = content.indexOf('</head>');
      if (split === -1) throw new Error('Head mancante: ' + name);
      // Only metadata changes origin; historical source links in body content stay intact.
      content = content.slice(0, split).replaceAll(sourceUrl, () => url) + content.slice(split);
      if (name === '404.html') {
        content = content.replace(/(href|src|data-image)="([^\"]*)"/g, (match, attribute, value) => {
          return value.startsWith(sourcePrefix)
            ? `${attribute}="${prefix}${value.slice(sourcePrefix.length)}"`
            : match;
        });
      }
    } else if (['robots.txt', 'sitemap.xml'].includes(name)) {
      content = content.replaceAll(sourceUrl, () => url);
    }
    await fs.writeFile(path.join(output, name), content);
  }
  await fs.cp(path.join(projectRoot, 'assets'), path.join(output, 'assets'), { recursive: true });
  if (target === 'github') await fs.writeFile(path.join(output, '.nojekyll'), '');
  return { target, url, output };
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const args = process.argv.slice(2);
  const options = {};
  for (let index = 0; index < args.length; index++) {
    if (args[index] === '--target' && args[index + 1]) options.target = args[++index];
    else if (args[index] === '--site-url' && args[index + 1]) options.siteUrl = args[++index];
    else throw new Error('Argomento non riconosciuto: ' + args[index]);
  }
  const result = await buildSite(options);
  console.log(`Sito statico pronto in dist/ — ${result.target} — ${result.url}`);
}
