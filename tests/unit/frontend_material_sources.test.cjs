const { test } = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const { readSource, namedFunction } = require('./frontend-source.cjs');

test('材料引用展示文件与页码，外部脚本和HTML无法通过引用进入页面', () => {
  const state = {};
  vm.createContext(state);
  vm.runInContext(namedFunction(readSource('components/ui/primitives.js'), 'esc'), state);
  vm.runInContext(namedFunction(readSource('api/client.js'), 'materialCitationsHTML'), state);
  const html = state.materialCitationsHTML([{ id: 'M1-4', file_name: 'paper.pdf', page: 3,
    paragraph: 1, quote: '<img src=x onerror=alert(1)>', url: 'javascript:alert(1)' }]);
  assert.ok(html.includes('paper.pdf') && html.includes('第3页'));
  assert.ok(html.includes('&lt;img'));
  assert.ok(!html.includes('javascript:') && !html.includes('<img'));
  assert.ok(html.includes('不代表你的个人成果'));
});

test('材料生成的证据保留未知能力维度和个人补充标记', () => {
  const state = { evidence: [], abilities: ['问题发现与研究设计'], save() {}, closeModal() {}, render() {} };
  vm.createContext(state);
  vm.runInContext(namedFunction(readSource('features/agent/candidate-review.js'), 'handleAgentResult'), state);
  state.handleAgentResult({ route: 'evidence', material_citations: [{ id: 'M1-4', page: 3 }], items: [{
    title: '阅读记录', source: '我读了论文', rationale: '待补充个人过程', dimension: null,
    source_type: 'material_reading', kind: 'self_report', personal_details_confirmed: false,
  }] });
  assert.equal(state.evidence[0].dim, -1);
  assert.equal(state.evidence[0].source_type, 'material_reading');
  assert.equal(state.evidence[0].personal_details_confirmed, false);
  assert.equal(state.evidence[0].body, '我读了论文');
  assert.equal(state.evidence[0].material_citations[0].page, 3);
});
