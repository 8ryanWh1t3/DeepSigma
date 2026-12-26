// Run from any directory with node path/to/tests/demo_checks.cjs. No packages or browser needed.
'use strict';
const assert = require('node:assert/strict');
const { test } = require('node:test');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const vm = require('node:vm');

const read = name => readFileSync(join(__dirname, '..', name), 'utf8');
const workbench = read('public_demo/edge/workbench.html');
const simulator = read('public_demo/edge/nat-lab.html');

function section(source, start, end) {
  const from = source.indexOf(start);
  const to = source.indexOf(end, from + start.length);
  assert.ok(from !== -1 && to > from, 'Missing source markers ' + start + ' … ' + end);
  return source.slice(from, to);
}

test('Every inline script parses', () => {
  for (const html of [workbench, simulator]) {
    const scripts = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)];
    assert.ok(scripts.length);
    for (const [, script] of scripts) new vm.Script(script);
  }
});

const sem = vm.runInNewContext(section(workbench, 'const DSSEM =', '</script>') + '\nDSSEM',
  { URL, TextEncoder, TextDecoder }, { timeout: 3000 });
const graph = sem.parseGraph('<urn:case:1> <urn:status> "open" . <urn:case:2> <urn:status> "closed" .');
const shapes = body => sem.parseGraph('@prefix sh: <http://www.w3.org/ns/shacl#> . ' + body);

test('JSON-LD preserves false, integers, zero, fractional numbers and wrapped native literals', () => {
  const input = { '@id': 'urn:case:1', 'urn:name': 'A', 'urn:count': 2, 'urn:approved': false,
    'urn:other': [0, 1.25, { '@value': true }] };
  const g = sem.parseGraph(JSON.stringify(input), 'jsonld');
  assert.equal(g.triples.length, 6);
  for (const [p, value, type] of [['count', '2', 'integer'], ['approved', 'false', 'boolean'],
    ['other', '0', 'integer'], ['other', '1.25', 'double'], ['other', 'true', 'boolean']]) {
    assert.ok(g.has(sem.U('urn:case:1'), sem.U('urn:' + p), sem.L(value, sem.NS.XSD + type)));
  }
  const roundTrip = sem.parseGraph(sem.serialize(g, 'json-ld'), 'jsonld');
  assert.equal(sem.serialize(roundTrip, 'nt'), sem.serialize(g, 'nt'));
  assert.throws(() => sem.parseGraph('{"urn:x":9007199254740993}', 'jsonld'), /safe range/);
});

for (const [kind, rule] of [
  ['standalone', '<urn:required> a sh:PropertyShape ; sh:targetNode <urn:case:1> ; sh:path <urn:owner> ; sh:minCount 1 .'],
  ['nested', '<urn:target> a sh:NodeShape ; sh:targetNode <urn:case:1> ; sh:property [ sh:path <urn:owner> ; sh:minCount 1 ] .']
]) {
  test('SHACL detects missing owner for ' + kind + ' property shapes', () => {
    const validation = sem.shaclValidate(graph, shapes(rule));
    assert.equal(validation.conforms, false);
    assert.equal(validation.checks, 1);
    assert.equal(validation.results[0].code, 'SHACL_MIN_COUNT');
    const good = sem.parseGraph('<urn:case:1> <urn:owner> "Somebody" .');
    assert.equal(sem.shaclValidate(good, shapes(rule)).conforms, true);
  });
}

test('SHACL rejects unsupported or unevaluated rules instead of reporting conformance', () => {
  const property = '<urn:required> a sh:PropertyShape ; sh:targetNode <urn:case:1> ; sh:path <urn:status> ; ';
  for (const condition of ['sh:nodeKind sh:IRI', 'sh:minCount 1 ; sh:hasValue "closed"', 'sh:pattern "["']) {
    assert.throws(() => sem.shaclValidate(graph, shapes(property + condition + ' .')), /Unsupported SHACL/);
  }
  assert.throws(() => sem.shaclValidate(graph, shapes(
    '<urn:rule> a sh:PropertyShape ; sh:targetClass <urn:Missing> ; sh:path <urn:owner> ; sh:minCount 1 .'
  )), /No focus nodes/);
});

test('SPARQL filters by literal, variable and BOUND', () => {
  const query = filter => sem.query(graph, 'SELECT ?s WHERE { ?s <urn:status> ?v . FILTER(' + filter + ') }');
  assert.deepEqual(Array.from(query('?v = "open"').rows, row => row.s.value), ['urn:case:1']);
  assert.deepEqual(Array.from(query('?v != "open"').rows, row => row.s.value), ['urn:case:2']);
  assert.equal(query('?s = ?v').count, 0);
  assert.equal(query('BOUND(?v)').count, 2);
  assert.equal(query('BOUND(?other)').count, 0);
});

test('Unsupported FILTER fails even when there are no matching rows', () => {
  for (const input of [graph, new sem.Graph()]) {
    assert.throws(() => sem.query(input,
      'SELECT ?s WHERE { ?s <urn:status> ?v . FILTER(regex(?v, "open")) }'), /Unsupported SPARQL FILTER/);
  }
});

test('Bundled rule sets and queries stay usable', () => {
  const bundled = JSON.parse(section(workbench, 'const EMBEDDED_SAMPLES=Object.freeze(', ');')
    .slice('const EMBEDDED_SAMPLES=Object.freeze('.length));
  const parse = name => Buffer.from(bundled[name].b64, 'base64').toString('utf8');
  const ontology = sem.parseGraph(parse('coherence_ops_v2.ttl'));
  let shapeSets = 0, queries = 0;
  for (const name of Object.keys(bundled)) {
    if (name.endsWith('.shacl.ttl')) {
      const rules = sem.parseGraph(parse(name));
      const sample = new sem.Graph();
      for (const type of rules.objects(null, sem.U(sem.NS.SH + 'targetClass'))) {
        sample.add(sem.U('urn:sample'), sem.U(sem.NS.RDF + 'type'), type);
      }
      assert.ok(sem.shaclValidate(sample, rules).checks > 0);
      shapeSets++;
    } else if (name.endsWith('.rq')) {
      assert.equal(sem.query(ontology, parse(name)).type, 'SELECT');
      queries++;
    }
  }
  assert.ok(shapeSets >= 4 && queries >= 2);
});

// Load scenario data, state initialization and reducers. Substitute only presentation callbacks.
const engine = [
  section(simulator, 'const SCENARIOS =', 'function applyEffect('),
  section(simulator, 'function buildReflection(', 'function openReflection('),
  section(simulator, 'function applyPatchBundle(', 'function renderAll('),
  section(simulator, 'function buildAAR(', 'function renderAAR('),
  section(simulator, 'function aarToText(', 'function download(')
].join('\n');
function runSimulation(selected, correct = false) {
  return vm.runInNewContext(engine + '\n' + [
    'function finishSim(){buildAAR()}',
    'STATE.coherence=40; STATE.eventIndex=12; STATE._outcomeBranch={correct};',
    'STATE.decisionChoice=correct?"discriminate":"proceed";',
    'O().decisions.push({name:STATE.decisionChoice});',
    'O().models.push({id:"M0",state:"dominant"},{id:"MC",state:"candidate",retention:"preserved"});',
    'O().altcogs.push({id:"AC-1",stage:"preserve",stageHistory:["preserve"]});',
    'O().contradictions.push({id:"CON-1",status:"open"});',
    'buildReflection(); STATE._selectedPatches=selected; applyPatchBundle();',
    '({state:STATE,report:aarToText()})'
  ].join('\n'), {
    selected, correct, clamp: (x, a, b) => Math.max(a, Math.min(x, b)), hide() {}
  }, {timeout:3000});
}

test('Reopening keeps Model C a candidate and leaves the contradiction open', () => {
  const {state, report} = runSimulation(['PX-REOPEN']);
  assert.equal(state.objects.models[0].state, 'dominant');
  assert.equal(state.objects.models[1].state, 'candidate');
  assert.equal(state.objects.models[1].retention, 'active');
  assert.equal(state.objects.contradictions[0].status, 'open');
  assert.equal(state.aar.contradictionsOpen.length, 1);
  assert.match(state.aar.missionRisk, /OUTSTANDING/);
  assert.match(report, /POST-APPLY VERIFICATION: PENDING/);
  assert.equal(state.metrics.loopClosure, 0);
});

test('The failed branch requires reopening before promotion', () => {
  assert.equal(runSimulation(['PX-PROMOTE']).state.patchApplied, null);
});

test('Explicit promotion resolves CON-1 but Apply never verifies closure', () => {
  for (const correct of [true, false]) {
    const selected = correct ? ['PX-PROMOTE', 'PX-ASMP', 'PX-FRAN'] : ['PX-REOPEN', 'PX-PROMOTE'];
    const {state, report} = runSimulation(selected, correct);
    assert.equal(state.objects.models[0].state, 'superseded');
    assert.equal(state.objects.models[1].state, 'promoted');
    assert.equal(state.objects.contradictions[0].status, 'resolved');
    assert.equal(state.aar.verification, 'PENDING');
    assert.match(report, /POST-APPLY VERIFICATION: PENDING/);
    assert.equal(state.metrics.loopClosure, 0);
    assert.doesNotMatch(report, /closed at Apply/i);
  }
});
