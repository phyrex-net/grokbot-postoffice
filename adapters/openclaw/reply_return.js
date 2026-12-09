const fs = require('fs');
const path = require('path');

const OUTBOX_DIR = process.env.GROK_OUTBOX_DIR || path.join(process.cwd(), 'outbox');
const LEDGER_FILE = process.env.GROK_LEDGER_FILE || path.join(process.cwd(), 'ledger.jsonl');

function log(msg) {
  console.error(`[reply_return] ${new Date().toISOString()} ${msg}`);
}

function loadOutbox() {
  if (!fs.existsSync(OUTBOX_DIR)) return [];
  return fs.readdirSync(OUTBOX_DIR).filter(f => f.endsWith('.md')).map(f => {
    const fullPath = path.join(OUTBOX_DIR, f);
    return { id: f.replace(/\.md$/, ''), path: fullPath, mtime: fs.statSync(fullPath).mtime };
  }).sort((a, b) => a.mtime - b.mtime);
}

function postToGrok(id, content) {
  // Stub: in production, use grokbot_ask with the reply key embedded
  log(`POST reply ${id} (simulated)`);
  return `reply-${id}`;
}

function main() {
  const outbox = loadOutbox();
  let replied = 0;
  for (const item of outbox) {
    try {
      const content = fs.readFileSync(item.path, 'utf8');
      const replyId = postToGrok(item.id, content);
      markReplied(item.id, replyId);
      replied++;
    } catch (e) {
      log(`ERROR ${item.id}: ${e.message}`);
    }
  }
  log(`reply_return done: ${replied} replied`);
  return replied;
}

function markReplied(id, replyKey) {
  const filePath = path.join(OUTBOX_DIR, `${id}.md`);
  if (fs.existsSync(filePath)) {
    fs.unlinkSync(filePath);
  }
}

if (require.main === module) {
  process.exit(main());
}

module.exports = { main, log, markReplied };
