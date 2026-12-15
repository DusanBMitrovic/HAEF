const solc = require(process.argv[2] + '/node_modules/solc');
const fs = require('fs'); const path = require('path');
const dir = path.join(__dirname, 'contracts'); const sources = {};
for (const f of fs.readdirSync(dir)) sources[f] = { content: fs.readFileSync(path.join(dir, f), 'utf8') };
const input = { language: 'Solidity', sources, settings: { optimizer: { enabled: true, runs: 200 }, evmVersion: 'cancun', outputSelection: { '*': { '*': ['abi', 'evm.bytecode.object'] } } } };
const out = JSON.parse(solc.compile(JSON.stringify(input)));
if (out.errors) for (const e of out.errors) console.error(e.formattedMessage);
const res = {}; for (const f in out.contracts) for (const c in out.contracts[f]) res[c] = { abi: out.contracts[f][c].abi, bin: out.contracts[f][c].evm.bytecode.object };
fs.writeFileSync(path.join(__dirname, 'build.json'), JSON.stringify(res)); console.log('compiled', Object.keys(res), solc.version());
