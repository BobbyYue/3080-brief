// Synthetic native tools exercise the bridge scheduler; no real reviewer is launched.
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const scope = {};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../scripts/writing_host.js'), 'utf8'), scope);

async function probe(initial, mode) {
  let state = initial, pending, count = {spawn:0,send:0,wait:0,close:0};
  const agent_id = 'same-agent', spawn = {agent_id};
  const args = {target:agent_id,message:'Return only the missing field patch.'};
  const answer = obj => ({output:JSON.stringify(obj),exit_code:0});
  const tools = {
    async exec_command({cmd}) {
      if (cmd.includes("'prepare'")) return answer({complete:state === 'captured',round:1,results:{},
        requests:state === 'captured' ? [] : [{status:state,prompt:'/p',attempt_id:'a',spawn:state==='prepared'?null:spawn}]});
      if (cmd.includes("'claim'")) return answer({});
      if (cmd.includes("'claim-repair'")) { assert.equal(state,'repair-required'); state='repair-sending'; return answer(args); }
      const op=['started','finish','repair-sent','finish-repair'].find(x=>cmd.includes("'" + x + "'"));
      if (!op) return answer({text:'Isolated packet'});
      pending=op; return {output:'',session_id:7};
    },
    async write_stdin({chars}) {
      const v=JSON.parse(chars);
      if (pending==='started') { assert.deepEqual(v,spawn); state='started'; }
      if (pending==='finish') { assert.equal(v.arguments.fork_context,false); state='repair-required'; }
      if (pending==='repair-sent') { assert.deepEqual(v.arguments,args); assert.equal(v.send.submission_id,'ack'); state='repair-sent'; }
      if (pending==='finish-repair') { assert.equal(state,'repair-sent'); state=mode==='reject'?'blocked':'captured'; }
      return answer({status:state,records:'/private/attempt'});
    },
    async multi_agent_v1__spawn_agent(x) { assert.equal(x.fork_context,false); count.spawn++; return spawn; },
    async multi_agent_v1__wait_agent(x) { assert.equal(x.targets[0],agent_id); count.wait++; return {status:{[agent_id]:{completed:'{}'}}}; },
    async multi_agent_v1__send_input(x) { assert.equal(count.close,0); assert.equal(x.target,agent_id); count.send++;return {submission_id:'ack'}; },
    async multi_agent_v1__close_agent(x) { assert.equal(x.target,agent_id); count.close++; return {}; }
  };
  if(mode==='unsupported') delete tools.multi_agent_v1__send_input;
  const p=scope.runWritingHost(tools,{skillRoot:'/skill',run:'/run',packets:'/packets'});
  if(mode==='unsupported' || initial==='repair-sending' || mode==='reject') await assert.rejects(p);
  else assert.equal((await p).status,'captured');
  return count;
}

(async()=>{
  assert.deepEqual(await probe('prepared'),{spawn:1,send:1,wait:2,close:1});
  assert.deepEqual(await probe('repair-required'),{spawn:0,send:1,wait:1,close:1});
  assert.deepEqual(await probe('repair-sent'),{spawn:0,send:0,wait:1,close:1});
  assert.deepEqual(await probe('repair-sending'),{spawn:0,send:0,wait:0,close:0});
  assert.deepEqual(await probe('repair-required','unsupported'),{spawn:0,send:0,wait:0,close:0});
  assert.deepEqual(await probe('repair-required','reject'),{spawn:0,send:1,wait:1,close:1});
  process.stdout.write('PASS: same-agent send, resume, bounded refusal, no replacement reviewer\n');
})().catch(e=>{process.stderr.write(String(e.stack));process.exitCode=1;});
