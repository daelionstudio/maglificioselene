'use strict';
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const source = fs.readFileSync(require('node:path').join(__dirname, '../transition.js'), 'utf8');

function browser({ reduced = false, arriving = false, url = 'https://example.test/index.html' } = {}) {
  const classes = new Set(arriving ? ['page-arriving'] : []);
  const events = {};
  const timers = new Map();
  const navigations = [];
  let counter = 0;
  class Element {
    constructor(href, target = '') { this.href = href; this.target = target; }
    closest() { return this; }
    hasAttribute() { return false; }
  }
  const current = new URL(url);
  const location = { href: current.href, origin: current.origin, pathname: current.pathname, search: current.search, assign: href => navigations.push(href) };
  vm.runInNewContext(source, {
    URL, Element, location,
    document: {
      documentElement: { classList: { add: (...items) => items.forEach(x => classes.add(x)), remove: (...items) => items.forEach(x => classes.delete(x)), contains: x => classes.has(x) } },
      querySelector: () => ({}),
      addEventListener: (name, fn) => { events[name] = fn; }
    },
    window: {
      matchMedia: () => ({ matches: reduced, addEventListener() {} }),
      addEventListener: (name, fn) => { events[name] = fn; }
    },
    setTimeout: fn => { timers.set(++counter, fn); return counter; },
    clearTimeout: id => timers.delete(id)
  });
  return {
    classes, navigations,
    click(href, options = {}) {
      const event = { button: 0, target: new Element(href), defaultPrevented: false, preventDefault() { this.defaultPrevented = true; }, ...options };
      events.click(event);
      return event.defaultPrevented;
    },
    flush() { const queued = [...timers.values()]; timers.clear(); queued.forEach(fn => fn()); },
    back() { events.pageshow({ persisted: true }); }
  };
}
let b = browser();
assert.equal(b.click('https://example.test/servizi.html'), true);
assert.equal(browser().click('https://example.test/servizi'), true);
assert.equal(b.classes.has('page-leaving'), true);
assert.equal(b.navigations.length, 0, 'Navigation must wait for the cover');
b.flush();
assert.deepEqual(b.navigations, ['https://example.test/servizi.html']);
b.back();
assert.equal(b.classes.has('page-leaving'), false, 'Back must restore an uncovered page');
for (const [url, options] of [
  ['https://example.test/styles.css', {}],
  ['mailto:info@example.test', {}],
  ['tel:+390424848462', {}],
  ['https://other.test/servizi.html', {}],
  ['https://example.test/index.html#contenuto', {}],
  ['https://example.test/servizi.html', { ctrlKey: true }],
  ['https://example.test/servizi.html', { metaKey: true }],
  ['https://example.test/servizi.html', { button: 1 }]
]) assert.equal(browser().click(url, options), false, 'Keep native behaviour: ' + url);
assert.equal(browser({ reduced: true }).click('https://example.test/servizi.html'), false);
b = browser({ arriving: true });
b.flush();
assert.equal(b.classes.has('page-arriving'), false, 'Arrival must reveal the document');
b = browser();
b.click('https://example.test/servizi.html');
b.click('https://example.test/spaccio.html');
b.flush();
assert.equal(b.navigations.length, 1, 'Rapid clicks must not schedule duplicate navigations');
console.log('OK: transition, arrival, back cache, reduced motion, native links and rapid clicks.');

b = browser({url: 'https://example.test/maglificioselene/'});
assert.equal(b.click('servizi'), true);
b.flush();
assert.deepEqual(b.navigations, ['https://example.test/maglificioselene/servizi']);
b = browser({url: 'https://example.test/maglificioselene/servizi'});
assert.equal(b.click('./'), true);
b.flush();
assert.deepEqual(b.navigations, ['https://example.test/maglificioselene/']);
assert.equal(browser({url:'https://example.test/maglificioselene/servizi'}).click('#inizio'), false);
console.log('OK: relative page links and home keep the GitHub Pages repository prefix.');
