// Reads the JavaScript glue that loads each WASM module and writes
// data/imports.tsv (what each import does) and data/exports.tsv (which
// JavaScript function calls each export). Parses only; runs no bloxd code.
const ts = require('typescript');
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const site = path.join(root, 'site');
const data = path.join(root, 'data');

const modules = require(path.join(data, 'wasm.json'));
const scripts = fs.readdirSync(site).filter((f) => f.endsWith('.js'));
const sources = new Map(scripts.map((f) => [f, fs.readFileSync(path.join(site, f), 'utf8')]));

// Files that mention every one of the module's mangled export names.
function glueFiles(module) {
  const names = module.exports.filter((e) => e.kind === 'func' && e.name.length === 4).map((e) => e.name);
  const hits = [...sources].filter(([, text]) => {
    const seen = new Set([...text.matchAll(/\.([A-Za-z0-9_$]{4})\b/g)].map((m) => m[1]));
    return names.every((n) => seen.has(n));
  });
  if (!hits.length) throw new Error(`no glue file covers ${module.file}`);
  return hits.map(([file]) => file);
}

const propertyName = (node) => (node && (ts.isIdentifier(node) || ts.isStringLiteral(node)) ? node.text : null);

// Browser and runtime names an import body reaches.
function describe(body) {
  const names = new Set();
  const skip = new Set(['call', 'apply', 'prototype', 'bind', 'length', 'a', 'b']);
  const visit = (node) => {
    if (ts.isNewExpression(node) && ts.isIdentifier(node.expression) && /^[A-Z][a-z]/.test(node.expression.text)) {
      names.add('new ' + node.expression.text);
    }
    if (ts.isPropertyAccessExpression(node)) {
      const name = node.name.text;
      if (!skip.has(name) && !name.startsWith('__wbg') && name.length > 1) {
        const base = ts.isIdentifier(node.expression) ? node.expression.text : '';
        names.add(/^(console|performance|Date|Math|Reflect|Object|Array|JSON)$/.test(base) ? `${base}.${name}` : name);
      }
    }
    ts.forEachChild(node, visit);
  };
  visit(body);
  return [...names].sort().join(', ') || '(none named)';
}

// The nearest enclosing function that has a name, with its class when it has one.
function ownerName(node) {
  for (let at = node.parent; at; at = at.parent) {
    if (ts.isConstructorDeclaration(at)) return `${at.parent.name ? at.parent.name.text : '?'}.constructor`;
    if ((ts.isMethodDeclaration(at) || ts.isGetAccessor(at) || ts.isSetAccessor(at)) && at.name) {
      const owner = at.parent.name ? at.parent.name.text : '?';
      return `${owner}.${at.name.getText()}`;
    }
    if (ts.isFunctionDeclaration(at) && at.name) return at.name.text;
  }
  return null;
}

const imports = ['module\tindex\timport\treaches'];
const exportRows = ['module\tindex\texport\tjs_callers'];

for (const module of modules) {
  const short = module.file.split('_bg.')[0];
  const functionImports = module.imports.filter((i) => i.kind === 'func');
  const wanted = new Set(functionImports.map((i) => i.name));
  const exported = module.exports.filter((e) => e.kind === 'func');
  const exportNames = new Set(exported.map((e) => e.name));
  const bodies = new Map();
  const callers = new Map();
  for (const file of glueFiles(module)) {
    const tree = ts.createSourceFile(file, sources.get(file), ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
    const visit = (node) => {
      // An import object is any literal that holds several of the import names.
      // It may sit in a variable, so the module name is not required.
      if (ts.isObjectLiteralExpression(node)) {
        const hits = node.properties.filter((p) => ts.isPropertyAssignment(p) && wanted.has(propertyName(p.name)));
        if (hits.length >= Math.min(3, wanted.size)) {
          for (const member of hits) bodies.set(propertyName(member.name), describe(member.initializer));
        }
      }
      if (ts.isPropertyAccessExpression(node) && exportNames.has(node.name.text)) {
        const owner = ownerName(node);
        if (owner) {
          if (!callers.has(node.name.text)) callers.set(node.name.text, new Set());
          callers.get(node.name.text).add(owner);
        }
      }
      // Worker scripts are shipped as string literals; parse those too.
      if (ts.isStringLiteralLike(node) && node.text.length > 5000 && node.text.includes('__proto__:null')) {
        visit(ts.createSourceFile('worker.js', node.text, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS));
      }
      ts.forEachChild(node, visit);
    };
    visit(tree);
  }
  const missing = functionImports.filter((i) => !bodies.has(i.name));
  if (missing.length) throw new Error(`${short}: no glue body for ${missing.map((i) => i.name).join(' ')}`);
  functionImports.forEach((i, index) => imports.push(`${short}\t${index}\t${i.name}\t${bodies.get(i.name)}`));
  for (const e of exported) {
    exportRows.push(`${short}\t${e.index}\t${e.name}\t${[...(callers.get(e.name) || [])].sort().join(', ')}`);
  }
  const named = exported.filter((e) => callers.has(e.name)).length;
  console.log(`${short}: ${functionImports.length} imports, ${named} of ${exported.length} exports traced to a caller`);
}

fs.writeFileSync(path.join(data, 'imports.tsv'), imports.join('\n') + '\n');
fs.writeFileSync(path.join(data, 'exports.tsv'), exportRows.join('\n') + '\n');
