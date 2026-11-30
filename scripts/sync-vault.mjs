import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const profile = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'profile.json'), 'utf8'));
const source = path.resolve(process.env.VAULT_SOURCE || profile.vault);
const target = path.resolve(process.env.VAULT_TARGET || path.join(ROOT, '.vault'));

if (!fs.existsSync(source)) {
  console.error(`知识库源目录不存在：${source}`);
  console.error('设置 VAULT_SOURCE，或修正 data/profile.json 的 vault。');
  process.exit(1);
}
if (source === target) {
  console.error('源目录与目标目录相同，已停止，避免误删知识库。');
  process.exit(1);
}

fs.rmSync(target, { recursive: true, force: true });
fs.cpSync(source, target, { recursive: true });
console.log(`已同步知识库到 ${path.relative(ROOT, target)}（该目录已被 gitignore，不会提交）`);
console.log(`构建时使用：SITE_VAULT=${path.relative(ROOT, target)} npm run build`);