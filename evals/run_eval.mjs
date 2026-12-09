#!/usr/bin/env node
/**
 * Reproducible apple-craft Eval Harness
 * Runs both static apple_lint.py and live headless-Chrome apple_audit.mjs across
 * paired Baseline vs apple-craft fixtures, writes evals/results.json, and prints
 * an objective comparison table.
 */

import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, '..');
const FIXTURES_DIR = path.join(__dirname, 'fixtures');
const LINT_SCRIPT = path.join(REPO_ROOT, 'scripts', 'apple_lint.py');
const AUDIT_SCRIPT = path.join(REPO_ROOT, 'scripts', 'apple_audit.mjs');

const CASES = [
  { id: '01-landing', name: 'SaaS Landing Hero & Feature Strip', base: '01-landing-baseline.html', craft: '01-landing-apple-craft.html' },
  { id: '02-settings', name: 'Account Settings & Preferences', base: '02-settings-baseline.html', craft: '02-settings-apple-craft.html' },
  { id: '03-product', name: 'Product Detail (Swatches & Stepper)', base: '03-product-baseline.html', craft: '03-product-apple-craft.html' },
];

function evaluateFile(filePath) {
  const lintRun = spawnSync('python3', [LINT_SCRIPT, filePath, '--format', 'json', '--fail-on', 'none'], {
    encoding: 'utf8',
  });
  const lintData = JSON.parse(lintRun.stdout || '{"findings_count":0,"findings":[]}');

  const auditRun = spawnSync(process.execPath, [AUDIT_SCRIPT, filePath, '--format', 'json'], {
    encoding: 'utf8',
  });
  if (auditRun.status !== 0) {
    throw new Error(`apple_audit failed for ${filePath}: ${auditRun.stderr}`);
  }
  const auditData = JSON.parse(auditRun.stdout);

  return {
    static_lint_findings: lintData.findings_count,
    live_dom_findings: auditData.findings.length,
    live_score: auditData.score,
    rules_triggered: [...new Set([
      ...lintData.findings.map((f) => f.rule),
      ...auditData.findings.map((f) => f.rule),
    ])].sort(),
  };
}

function main() {
  const rows = [];
  for (const item of CASES) {
    const baseline = evaluateFile(path.join(FIXTURES_DIR, item.base));
    const craft = evaluateFile(path.join(FIXTURES_DIR, item.craft));
    rows.push({ id: item.id, name: item.name, baseline, apple_craft: craft });
  }

  const outPath = path.join(__dirname, 'results.json');
  fs.writeFileSync(outPath, `${JSON.stringify({ generated_at: new Date().toISOString().slice(0, 10), cases: rows }, null, 2)}\n`);

  console.log('| Benchmark | Baseline Score | Baseline Issues (Lint + Live) | `apple-craft` Score | `apple-craft` Issues |');
  console.log('| --- | :---: | :---: | :---: | :---: |');
  for (const r of rows) {
    const bIssues = `${r.baseline.static_lint_findings} + ${r.baseline.live_dom_findings}`;
    const cIssues = `${r.apple_craft.static_lint_findings} + ${r.apple_craft.live_dom_findings}`;
    console.log(`| ${r.name} | **${r.baseline.live_score}/100** | ${bIssues} | **${r.apple_craft.live_score}/100** | ${cIssues} |`);
  }
}

main();
