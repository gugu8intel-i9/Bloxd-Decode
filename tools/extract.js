// Runs bloxd's own block registry and scripting type definitions in an offline
// Chromium page (no network: every request is served from site/ or aborted).
const { chromium } = require('playwright');
const ts = require('typescript');
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const site = path.join(root, 'site');
const data = path.join(root, 'data');
const build = require('./build.json');

function findFile(prefix) {
  const hits = fs.readdirSync(site).filter((f) => f.startsWith(prefix) && f.endsWith('.js'));
  if (hits.length !== 1) throw new Error(`expected one file for ${prefix}, found ${hits.length}`);
  return hits[0];
}

function indexModules() {
  const index = {};
  for (const file of fs.readdirSync(site).filter((f) => f.endsWith('.chunk.js'))) {
    const source = fs.readFileSync(path.join(site, file), 'utf8');
    if (!source.startsWith('export const id')) continue;
    const pattern = /(?:export const modules=\{|\},|\)\},)(\d{1,6}):(?:\(?[A-Za-z_$][\w$]*(?:,[A-Za-z_$][\w$]*){0,2}\)?=>|function\()/g;
    for (const match of source.matchAll(pattern)) (index[match[1]] ||= []).push(file);
  }
  return index;
}

async function runInPage(page) {
  const input = {
    index: indexModules(),
    build,
    blocksFile: findFile(build.chunks.blocks),
    workerFile: findFile(build.chunks.worldgenWorker),
    typesFile: findFile(build.chunks.apiTypes),
    itemsFile: findFile(build.chunks.items),
  };
  return page.evaluate(async ({ index, build, blocksFile, workerFile, typesFile, itemsFile }) => {
    const factories = {};
    const cache = {};
    const loaded = new Set();
    let missing = null;
    const load = async (file) => {
      if (loaded.has(file)) return;
      loaded.add(file);
      Object.assign(factories, (await import('/' + file)).modules);
    };
    const req = (id) => {
      if (cache[id]) return cache[id].exports;
      if (!factories[id]) {
        missing = String(id);
        throw new Error('missing module ' + id);
      }
      const module = (cache[id] = { exports: {} });
      try {
        factories[id](module, module.exports, req);
      } catch (error) {
        delete cache[id];
        throw error;
      }
      return module.exports;
    };
    req.o = (object, key) => Object.prototype.hasOwnProperty.call(object, key);
    req.d = (target, getters) => {
      for (const key in getters) {
        if (!req.o(target, key)) Object.defineProperty(target, key, { enumerable: true, get: getters[key] });
      }
    };
    req.r = (target) => Object.defineProperty(target, '__esModule', { value: true });
    req.n = (module) => {
      const getter = module && module.__esModule ? () => module.default : () => module;
      req.d(getter, { a: getter });
      return getter;
    };
    req.g = globalThis;
    req.j = build.runtimeId;
    req.e = () => Promise.resolve();

    // The world-gen worker is a classic bundle; take only its module table.
    const worker = await (await fetch('/' + workerFile)).text();
    const start = worker.indexOf('var II={');
    const end = worker.indexOf('},LI={};function eI(');
    if (start < 0 || end < 0) throw new Error('worker module table not found');
    const fallback = (0, eval)('(' + worker.slice(start + 7, end + 1) + ')');

    // Own-property lookup the registry imports; its module is in no downloaded file.
    // It only affects the name-to-ID cross-check.
    factories[162] = (module, exports, require) =>
      require.d(exports, { b: () => (object, key) => (require.o(object, key) ? object[key] : undefined) });

    // Require a module, fetching whatever it turns out to depend on.
    const resolve = async (id) => {
      for (let attempt = 0; attempt < 500; attempt++) {
        try {
          return req(id);
        } catch (error) {
          const want = missing;
          missing = null;
          if (!want) throw error;
          if (index[want]) await load(index[want][0]);
          if (!factories[want]) factories[want] = fallback[want];
          if (!factories[want]) throw error;
        }
      }
      throw new Error('module ' + id + ' did not load');
    };

    await load(blocksFile);
    const registry = await resolve(build.modules.blockRegistry);

    const idToName = registry[build.registryExports.idToName];
    const nameToId = registry[build.registryExports.nameToId];
    const blocks = [];
    for (let id = 0; id <= build.maxBlockId; id++) {
      const name = idToName(id);
      if (typeof name !== 'string') throw new Error('no name for block id ' + id);
      if (nameToId(name) !== id) throw new Error('round trip failed for block id ' + id);
      blocks.push(name);
    }

    await load(typesFile);
    const types = req(build.modules.apiTypes).default;
    await load(itemsFile);
    const all = (await resolve(build.modules.itemRegistry))[build.registryExports.allItems];
    const guns = (await resolve(build.modules.guns))[build.registryExports.guns];

    const cell = (value) => (value === undefined ? '' : typeof value === 'string' ? value.replace(/[\t\n\r]/g, ' ') : JSON.stringify(value));
    const table = (rows, fields) =>
      [fields.join('\t'), ...rows.map((row) => fields.map((f) => cell(row[f])).join('\t'))];

    const metadata = registry[build.registryExports.metadata];
    const blockRows = [];
    for (let id = 1; id <= build.maxBlockId; id++) {
      const meta = metadata[id];
      if (!meta || meta.id !== id) throw new Error('no metadata for block id ' + id);
      blockRows.push({ ...meta, name: blocks[id], rootName: meta.meta && meta.meta.rootName });
    }

    // Everything past the block IDs is an item. Drop fields that only drive drawing.
    const drawing = new Set(['meta', 'atlasIdx', 'textureInfo', 'texturePerSide', 'dF', 'Ix', 'HT', 'Kx', 'cS', 'transTex',
      'customModelInfo', 'customPlanesInfo', 'connectedTexture', 'unjoinedTextures', 'rotationsShareMaterials']);
    // The table is keyed by ID and again by name; keep one row per ID.
    const byId = new Map();
    for (const item of Object.values(all)) {
      const seen = byId.get(item.id);
      if (seen && seen.name !== item.name) throw new Error('two names for item id ' + item.id);
      byId.set(item.id, item);
    }
    const itemRows = [...byId.values()]
      .filter((item) => item.id > build.maxBlockId)
      .sort((x, y) => x.id - y.id)
      .map((item) => ({
        ...item,
        rootName: item.meta && item.meta.rootName,
        displayName: item.displayName && item.displayName.translationKey,
        description: item.description && item.description.translationKey,
      }));
    const itemFields = [...new Set(itemRows.flatMap((row) => Object.keys(row)))].filter((f) => !drawing.has(f));
    const first = ['id', 'name', 'rootName', 'type'];
    const gunRows = Object.entries(guns).map(([name, stats]) => ({ name, ...stats }));

    return {
      blocks,
      types,
      properties: table(blockRows, ['id', 'name', 'rootName', 'ttb', 'harvestType', 'harvestLevel', 'drops', 'specialToolDrop',
        'specialToolBonusDrops', 'model', 'solid', 'stackable', 'soundType', 'stoodOnSpeedMultiplier', 'surfaceVelocity',
        'climbableInside', 'onMinedAura', 'damage']),
      items: table(itemRows, [...first, ...itemFields.filter((f) => !first.includes(f)).sort()]),
      guns: table(gunRows, [...new Set(gunRows.flatMap((row) => Object.keys(row)))]),
    };
  }, input);
}

function memberLine(member, source) {
  return member.getText(source).replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/[^\n]*/g, '').replace(/\s+/g, ' ').trim();
}

function writeApi(types) {
  const source = ts.createSourceFile('api.d.ts', types, ts.ScriptTarget.Latest, true);
  if (source.parseDiagnostics.length) throw new Error('type definitions did not parse');
  const find = (name) => source.statements.find((s) => s.name && s.name.text === name);
  const api = find('GameApi');
  const callbacks = find('UserCallbacks');
  if (!api || !callbacks) throw new Error('GameApi or UserCallbacks missing');

  const out = [
    '# World Code scripting API',
    '',
    `Signatures read from bloxd's type definitions, build \`${build.main}\`. Descriptions are not copied; press F8 in a custom world for bloxd's own docs.`,
    '',
    `## GameApi (${api.members.length} members)`,
    '',
    '```ts',
    ...api.members.map((m) => memberLine(m, source)),
    '```',
    '',
    `## Callbacks (${callbacks.type.types.length})`,
    '',
    '```ts',
    ...callbacks.type.types.map((t) => t.getText(source).replace(/"/g, '')),
    '```',
  ];
  const counts = {};
  for (const name of ['ClientOptions', 'OtherEntitySettings', 'MobSettings']) {
    const node = find(name);
    if (!node || !ts.isTypeLiteralNode(node.type)) throw new Error(`type ${name} is not an object type`);
    counts[name] = node.type.members.length;
    out.push('', `## ${name} (${counts[name]})`, '', '```ts', ...node.type.members.map((m) => memberLine(m, source)), '```');
  }
  fs.writeFileSync(path.join(data, 'script-api.md'), out.join('\n') + '\n');
  return { members: api.members.length, callbacks: callbacks.type.types.length, ...counts };
}

async function main() {
  if (!fs.existsSync(path.join(site, build.main))) {
    throw new Error(`site/ is not build ${build.main}. Update tools/build.json for the new build.`);
  }
  fs.mkdirSync(data, { recursive: true });
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.route('**/*', (route) => {
      const name = path.basename(new URL(route.request().url()).pathname);
      if (!name) return route.fulfill({ contentType: 'text/html', body: '<!DOCTYPE html>' });
      const file = path.join(site, name);
      if (!fs.existsSync(file)) return route.abort();
      return route.fulfill({ contentType: 'text/javascript', body: fs.readFileSync(file) });
    });
    await page.goto('https://offline.invalid/');
    const { blocks, types, properties, items, guns } = await runInPage(page);
    fs.writeFileSync(path.join(data, 'items.tsv'), items.join('\n') + '\n');
    fs.writeFileSync(path.join(data, 'guns.tsv'), guns.join('\n') + '\n');
    fs.writeFileSync(path.join(data, 'block-properties.tsv'), properties.join('\n') + '\n');
    fs.writeFileSync(path.join(data, 'block-ids.tsv'), 'id\tname\n' + blocks.map((n, id) => `${id}\t${n}`).join('\n') + '\n');
    const api = writeApi(types);
    console.log(`blocks ${blocks.length}, items ${items.length - 1}, guns ${guns.length - 1}`, api);
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error.message);
  process.exit(1);
});
