const fs = require('fs');
const path = require('path');

const QUEUE_DIR = process.env.GROK_DISPATCH_DIR || path.join(process.cwd(), 'dispatch');
const LEDGER_FILE = process.env.GROK_LEDGER_FILE || path.join(process.cwd(), 'ledger.jsonl');
const OUTBOX_DIR = process.env.GROK_OUTBOX_DIR || path.join(process.cwd(), 'outbox');
const AGENT_ALLOWLIST = new Set(['main']);

function log(msg) {
  console.error(`[dispatcher] ${new Date().toISOString()} ${msg}`);
}

function loadQueue() {
  if (!fs.existsSync(QUEUE_DIR)) return [];
  return fs.readdirSync(QUEUE_DIR).filter(f => f.endsWith('.json')).map(f => {
    const fullPath = path.join(QUEUE_DIR, f);
    return { id: f.replace('.json', ''), path: fullPath, mtime: fs.statSync(fullPath).mtime };
  }).sort((a, b) => a.mtime - b.mtime);
}

function markDispatched(id) {
  const filePath = path.join(QUEUE_DIR, `${id}.json`);
  if (fs.existsSync(filePath)) {
    fs.unlinkSync(filePath);
  }
}

function markReplied(id, replyId) {
  const filePath = path.join(QUEUE_DIR, `${id}.json`);
  if (fs.existsSync(filePath)) {
    fs.unlinkSync(filePath);
  }
  const replyPath = path.join(OUTBOX_DIR, `${id}-${replyId}.md`);
  fs.writeFileSync(replyPath, `Dispatched: ${id}\nReplied: ${replyId}\n`, 'utf8');
}

function main() {
  const queue = loadQueue();
  let dispatched = 0;
  for (const item of queue) {
    try {
      const data = JSON.parse(fs.readFileSync(item.path, 'utf8'));
      if (!AGENT_ALLOWLIST.has(data.agent)) {
        log(`SKIP ${item.id}: agent not allowlisted`);
        markDispatched(item.id);
        continue;
      }
      // Stub: in production, send via sessions_send here
      log(`DISPATCH ${item.id} -> ${data.agent} (simulated)`);
      markDispatched(item.id);
      dispatched++;
    } catch (e) {
      log(`ERROR ${item.id}: ${e.message}`);
    }
  }
  log(`dispatcher done: ${dispatched} dispatched`);
  return dispatched;
}

if (require.main === module) {
  main();
  process.exit(0);
}

module.exports = { main, log };
