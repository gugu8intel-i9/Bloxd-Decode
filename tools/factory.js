// Reads the factory machine and recipe tables from the Factory game mode's
// bundle. The tables are plain object and array literals, so they are read
// with the TypeScript parser and evaluated with no bloxd code run.
// Writes data/factory-machines.tsv and data/factory-recipes.tsv.
const ts = require('typescript');
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const site = path.join(root, 'site');
const data = path.join(root, 'data');
const build = require('./build.json');

const file = fs.readdirSync(site).find((f) => f.startsWith(build.chunks.factory) && f.endsWith('.js'));
if (!file) throw new Error('factory chunk not found; update tools/build.json');
const source = fs.readFileSync(path.join(site, file), 'utf8');
const tree = ts.createSourceFile(file, source, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);

// The statement declaring the machine table is the one that also declares the recipe helpers.
let statement = null;
(function find(node) {
  if (ts.isVariableStatement(node) && node.getText(tree).includes(`"${build.factory.firstMachine}":{kind`)) statement = node;
  ts.forEachChild(node, find);
})(tree);
if (!statement) throw new Error('machine table not found');
const siblings = statement.parent.statements;
const at = siblings.indexOf(statement);

// Evaluate only the declarations the tables need: the three before the machine table
// and the table itself. Anything from another module is passed in as empty and reported.
const scopeNodes = siblings.slice(at - 3, at + 1);
const scope = scopeNodes.map((node) => node.getText(tree)).join('\n');
if (/\beI\b/.test(scope)) throw new Error('scope reads the module loader; narrow the statements');
const imports = build.factory.imports;
const unresolved = [];
for (const [object, members] of Object.entries(imports)) {
  for (const member of Object.keys(members)) {
    if (new RegExp(`\\b${object}\\.${member}\\b`).test(scope)) unresolved.push(`${object}.${member}`);
  }
}
const names = build.factory.exports.concat(['BL']);
const evaluated = new Function(...Object.keys(imports), `${scope}\nreturn { ${names.join(', ')} };`)(
  ...Object.values(imports));
if (unresolved.length) console.log('not in this bundle, left empty: ' + unresolved.join(', '));

const machines = evaluated.wL;
const recipes = evaluated.mL;
const machineRows = ['machine\tkind\top_ms\tinput_slot\tfuel_slot\toutput_slots\tpower_per_op\tfluid_made\trecipe_count\tother'];
for (const [name, m] of Object.entries(machines)) {
  const { kind, opMs, inputSlot, fuelSlot, outputSlots, recipes: own, powerPerOp, ...rest } = m;
  machineRows.push([name, kind, opMs, inputSlot ?? '', fuelSlot ?? '', (outputSlots || []).join(' '),
    powerPerOp ?? '', rest.fluidMade ?? '', (own || []).length, JSON.stringify(rest)].join('\t'));
}
const recipeRows = ['machine\tsource\tinput\tinput_amount\toutput\toutput_amount\tbonus\textra'];
const addRecipe = (machine, source, r) => {
  const { input, inputAmount, output, outputAmount, bonus, ...extra } = r;
  recipeRows.push([machine, source, input, inputAmount, output, outputAmount, bonus ? JSON.stringify(bonus) : '',
    Object.keys(extra).length ? JSON.stringify(extra) : ''].join('\t'));
};
for (const [name, m] of Object.entries(machines)) for (const r of m.recipes || []) addRecipe(name, 'machine', r);
for (const [machine, list] of Object.entries(recipes)) for (const r of list) addRecipe(machine, 'machine_table', r);
const listed = new Set(Object.keys(machines));
const expected = evaluated.BL || [];
const missing = expected.filter((n) => !listed.has(n));
if (missing.length) console.log('machines named in the list but not defined here: ' + missing.join(', '));
fs.writeFileSync(path.join(data, 'factory-machines.tsv'), machineRows.join('\n') + '\n');
fs.writeFileSync(path.join(data, 'factory-recipes.tsv'), recipeRows.join('\n') + '\n');
console.log(`machines ${machineRows.length - 1}, recipes ${recipeRows.length - 1}`);
