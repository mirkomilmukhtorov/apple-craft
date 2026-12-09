#!/usr/bin/env node
/**
 * apple-craft zero-dependency installer CLI
 * Supports:
 *   npx github:mirkomilmukhtorov/apple-craft [options]
 *   npx apple-craft [options]
 */

import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PKG_ROOT = path.resolve(__dirname, '..');
const PKG_JSON = JSON.parse(fs.readFileSync(path.join(PKG_ROOT, 'package.json'), 'utf8'));
const RUNTIME_ENTRIES = ['SKILL.md', 'references', 'templates', 'scripts'];

function printHelp() {
  console.log(`apple-craft v${PKG_JSON.version} — Install the Apple Craft agent skill, templates & edit hooks

Usage:
  npx github:mirkomilmukhtorov/apple-craft [options]

Options:
  --agent <name>      Target agent: auto (default), all, codex, claude,
                      antigravity, gemini, cursor
  --project           Install into ./.agents/skills/apple-craft in cwd
  --dest <dir>        Install skill directly into a custom directory
  --templates <dir>   Copy drop-in starter templates (CSS, TS, Swift, Kotlin, JSON) to <dir>
  --with-hook         Wire post-edit lint hook (.claude/settings.local.json) in current project
  --dry-run           Show planned operations without writing files
  -v, --version       Print version
  -h, --help          Show this help message

Examples:
  npx github:mirkomilmukhtorov/apple-craft
  npx github:mirkomilmukhtorov/apple-craft --agent claude --with-hook
  npx github:mirkomilmukhtorov/apple-craft --agent cursor
  npx github:mirkomilmukhtorov/apple-craft --project --with-hook
  npx github:mirkomilmukhtorov/apple-craft --templates ./src/design
`);
}

function parseArgs(argv) {
  const opts = {
    agent: 'auto',
    project: false,
    dest: null,
    templatesDir: null,
    withHook: false,
    dryRun: false,
    help: false,
    version: false,
  };

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '-h' || arg === '--help') opts.help = true;
    else if (arg === '-v' || arg === '--version') opts.version = true;
    else if (arg === '--project') opts.project = true;
    else if (arg === '--with-hook') opts.withHook = true;
    else if (arg === '--dry-run') opts.dryRun = true;
    else if (arg === '--agent' && argv[i + 1]) opts.agent = argv[++i].toLowerCase();
    else if (arg.startsWith('--agent=')) opts.agent = arg.slice('--agent='.length).toLowerCase();
    else if (arg === '--dest' && argv[i + 1]) opts.dest = argv[++i];
    else if (arg.startsWith('--dest=')) opts.dest = arg.slice('--dest='.length);
    else if (arg === '--templates' && argv[i + 1]) opts.templatesDir = argv[++i];
    else if (arg.startsWith('--templates=')) opts.templatesDir = arg.slice('--templates='.length);
    else {
      console.error(`Unknown option: ${arg}`);
      process.exit(2);
    }
  }
  return opts;
}

function copyEntry(src, dest, dryRun) {
  if (dryRun) {
    console.log(`[dry-run] copy ${path.relative(PKG_ROOT, src)} -> ${dest}`);
    return;
  }
  const stat = fs.statSync(src);
  if (stat.isDirectory()) {
    fs.mkdirSync(dest, { recursive: true });
    for (const child of fs.readdirSync(src)) {
      if (child === '__pycache__' || child === '.DS_Store') continue;
      copyEntry(path.join(src, child), path.join(dest, child), dryRun);
    }
  } else {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.copyFileSync(src, dest);
    if (src.endsWith('.py') || src.endsWith('.mjs')) {
      try {
        fs.chmodSync(dest, 0o755);
      } catch {
        // Ignore chmod on platforms that do not support POSIX modes.
      }
    }
  }
}

function installSkillTo(targetDir, dryRun) {
  for (const entry of RUNTIME_ENTRIES) {
    const src = path.join(PKG_ROOT, entry);
    if (!fs.existsSync(src)) continue;
    copyEntry(src, path.join(targetDir, entry), dryRun);
  }
  console.log(`${dryRun ? '[dry-run] ' : ''}Installed apple-craft -> ${targetDir}`);
}

function installPostEditHook(cwd, skillDir, dryRun) {
  const hookScript = path.join(skillDir, 'scripts', 'post_edit_hook.py');
  const command = `python3 "${hookScript}"`;
  const settingsPath = path.join(cwd, '.claude', 'settings.local.json');

  let existing = {};
  if (fs.existsSync(settingsPath)) {
    try {
      existing = JSON.parse(fs.readFileSync(settingsPath, 'utf8'));
    } catch {
      existing = {};
    }
  }

  existing.hooks = existing.hooks || {};
  const postToolUse = Array.isArray(existing.hooks.PostToolUse) ? existing.hooks.PostToolUse : [];
  const alreadyPresent = postToolUse.some((entry) =>
    JSON.stringify(entry).includes('post_edit_hook.py'),
  );

  if (!alreadyPresent) {
    postToolUse.push({
      matcher: 'Edit|Write',
      hooks: [{ type: 'command', command }],
    });
  }
  existing.hooks.PostToolUse = postToolUse;

  if (dryRun) {
    console.log(`[dry-run] register PostToolUse hook -> ${settingsPath}`);
    return;
  }
  fs.mkdirSync(path.dirname(settingsPath), { recursive: true });
  fs.writeFileSync(settingsPath, `${JSON.stringify(existing, null, 2)}\n`, 'utf8');
  console.log(`Registered PostToolUse lint hook -> ${settingsPath}`);
}

function installCursorRule(cwd, dryRun) {
  const skillDest = path.join(cwd, '.agents', 'skills', 'apple-craft');
  installSkillTo(skillDest, dryRun);

  const skillText = fs.readFileSync(path.join(PKG_ROOT, 'SKILL.md'), 'utf8');
  const body = skillText.replace(/^---[\s\S]*?---\s*/, '');
  const mdc = [
    '---',
    'description: Apple-grade UI design and engineering rules (curves, WWDC springs, HIG, Liquid Glass, anti-slop)',
    'globs: ["**/*.css", "**/*.scss", "**/*.tsx", "**/*.jsx", "**/*.html", "**/*.swift"]',
    'alwaysApply: false',
    '---',
    '',
    '<!-- Reference files and scripts installed at .agents/skills/apple-craft/ -->',
    '',
    body.trim(),
    '',
  ].join('\n');

  const rulePath = path.join(cwd, '.cursor', 'rules', 'apple-craft.mdc');
  if (dryRun) {
    console.log(`[dry-run] write Cursor rule -> ${rulePath}`);
  } else {
    fs.mkdirSync(path.dirname(rulePath), { recursive: true });
    fs.writeFileSync(rulePath, mdc, 'utf8');
    console.log(`Installed Cursor rule -> ${rulePath}`);
  }
  return skillDest;
}

function resolveAgentTargets(agent, home) {
  const map = {
    codex: path.join(home, '.agents', 'skills', 'apple-craft'),
    claude: path.join(home, '.claude', 'skills', 'apple-craft'),
    antigravity: path.join(home, '.gemini', 'config', 'skills', 'apple-craft'),
    gemini: path.join(home, '.gemini', 'skills', 'apple-craft'),
  };

  if (agent === 'all') return Object.values(map);

  if (agent === 'auto') {
    const detected = [];
    if (fs.existsSync(path.join(home, '.agents'))) detected.push(map.codex);
    if (fs.existsSync(path.join(home, '.claude'))) detected.push(map.claude);
    if (fs.existsSync(path.join(home, '.gemini', 'config'))) detected.push(map.antigravity);
    else if (fs.existsSync(path.join(home, '.gemini'))) detected.push(map.gemini);
    return detected.length > 0 ? detected : [map.codex];
  }

  if (map[agent]) return [map[agent]];

  console.error(`Unsupported --agent "${agent}". Choose: auto, all, codex, claude, antigravity, gemini, cursor.`);
  process.exit(2);
}

function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help) {
    printHelp();
    return;
  }
  if (opts.version) {
    console.log(PKG_JSON.version);
    return;
  }

  const cwd = process.cwd();
  const home = os.homedir();

  if (opts.templatesDir) {
    const target = path.resolve(cwd, opts.templatesDir);
    copyEntry(path.join(PKG_ROOT, 'templates'), target, opts.dryRun);
    console.log(`${opts.dryRun ? '[dry-run] ' : ''}Copied starter templates -> ${target}`);
    if (!opts.project && !opts.dest && !opts.withHook && opts.agent === 'auto') return;
  }

  let primaryInstalledDir = null;

  if (opts.dest) {
    primaryInstalledDir = path.resolve(cwd, opts.dest);
    installSkillTo(primaryInstalledDir, opts.dryRun);
  } else if (opts.agent === 'cursor') {
    primaryInstalledDir = installCursorRule(cwd, opts.dryRun);
  } else if (opts.project) {
    primaryInstalledDir = path.join(cwd, '.agents', 'skills', 'apple-craft');
    installSkillTo(primaryInstalledDir, opts.dryRun);
  } else {
    const targets = resolveAgentTargets(opts.agent, home);
    primaryInstalledDir = targets[0];
    for (const target of targets) {
      installSkillTo(target, opts.dryRun);
    }
  }

  if (opts.withHook && primaryInstalledDir) {
    installPostEditHook(cwd, primaryInstalledDir, opts.dryRun);
  }

  const agySkillsJson = path.join(home, '.gemini', 'config', 'skills.json');
  if (!opts.project && !opts.dest && fs.existsSync(agySkillsJson)) {
    try {
      const text = fs.readFileSync(agySkillsJson, 'utf8');
      if (text.includes('"include_only"') && !text.includes('"apple-craft"')) {
        console.log('Note: ~/.gemini/config/skills.json uses include_only — add "apple-craft" to enable it in Antigravity.');
      }
    } catch {
      // Ignore unreadable optional config.
    }
  }
}

main();
