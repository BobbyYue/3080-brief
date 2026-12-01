// Run through the host's code tool with the real tools object, not a model-written receipt.
// No Node or network dependency. All model choices inherit the calling host.
async function runWritingHost(tools, options) {
  const required = ['exec_command', 'write_stdin', 'multi_agent_v1__spawn_agent', 'multi_agent_v1__wait_agent', 'multi_agent_v1__close_agent'];
  for (const name of required) if (typeof tools[name] !== 'function') throw new Error('Required native host capability is unavailable: ' + name);
  const quote = value => "'" + String(value).replace(/'/g, "'\\''") + "'";
  const python = options.python || 'python3';
  const script = options.skillRoot + '/scripts/writing_host.py';
  const command = async (args, input) => {
    const parts = [python, '-B', script, ...args];
    let cmd = parts.map(quote).join(' ');
    const budget = args[0] === 'claim-repair' || args[0] === 'finish' ? 30000 : 4000;
    if (input !== undefined) cmd = quote(python) + ' -c ' + quote('import subprocess,sys,termios; a=termios.tcgetattr(0); a[3]&=~(termios.ECHO|termios.ICANON); termios.tcsetattr(0,termios.TCSANOW,a); p=subprocess.run(sys.argv[1:],input=sys.stdin.readline(),text=True,capture_output=True); sys.stdout.write(p.stdout); sys.stderr.write(p.stderr); sys.exit(p.returncode)') + ' ' + cmd;
    let result = await tools.exec_command({cmd, tty: input !== undefined, yield_time_ms: 1000, max_output_tokens: budget});
    let output = result.output || '';
    if (input !== undefined) {
      if (!result.session_id) throw new Error('Native bridge input channel failed');
      result = await tools.write_stdin({session_id: result.session_id, chars: JSON.stringify(input) + '\n', yield_time_ms: 1000, max_output_tokens: budget});
      output += result.output || '';
    }
    while (result.session_id) {
      result = await tools.write_stdin({session_id: result.session_id, chars: '', yield_time_ms: 1000, max_output_tokens: budget});
      output += result.output || '';
    }
    if (result.exit_code !== 0) throw new Error('Managed native bridge rejected the operation; inspect its private records');
    return JSON.parse(output);
  };
  const args = ['prepare', options.run, '--packets', options.packets];
  if (options.nativeRun) args.push('--native-run', options.nativeRun);
  const active = new Map();
  let failure = null;
  const readPrompt = async path => {
    let text = '', offset = 0;
    const reader = 'import pathlib,sys,json; s=pathlib.Path(sys.argv[1]).read_text(); start=int(sys.argv[2]); end=start+3000; print(json.dumps({"text":s[start:end],"more":end<len(s)},ensure_ascii=False))';
    for (;;) {
      const part = await tools.exec_command({cmd: quote(python) + ' -c ' + quote(reader) + ' ' + quote(path) + ' ' + offset, max_output_tokens: 16000});
      if (part.exit_code !== 0) throw new Error('Prepared review input could not be read completely');
      const fragment = JSON.parse(part.output);
      text += fragment.text;
      if (!fragment.more) return text;
      offset += 3000;
    }
  };
  const review = async request => {
      const op = (name, value) => command([name, options.run, '--request', request.attempt_id], value);
      let state = request.status;
      if (state === 'blocked') throw new Error('Review is blocked. Read writing_host.py author RUN for original findings and records; do not replace the reviewer.');
      if (state === 'repair-sending') throw new Error('Repair send is uncertain; inspect the original agent. Do not resend or start another reviewer.');
      let spawn = request.spawn;
      const waitFor = async () => {
        for (let i = 0; i < 3; i++) {
          const reply = await tools.multi_agent_v1__wait_agent({targets: [spawn.agent_id], timeout_ms: 120000});
          if (!reply.timed_out) return reply;
        }
        throw new Error('Review is still running; resume the same stored agent instead of starting another');
      };
      let imported;
      if (!['repair-required', 'repair-sent'].includes(state)) {
        if (state !== 'prepared' && state !== 'started') throw new Error('Uncertain prior launch; do not duplicate a possibly running reviewer');
        const args = {fork_context: false, message: await readPrompt(request.prompt)};
        if (state === 'prepared') {
          await op('claim');
          try { spawn = await tools.multi_agent_v1__spawn_agent(args); }
          catch (error) {
            await op('launch-failed', {name: error.name || 'Error', message: String(error.message || error), code: error.code || null});
            throw new Error('Native launch failed without an agent receipt; inspect the saved error and confirm no agent exists before recover-launch');
          }
          await op('started', spawn);
        }
        imported = await op('finish', {arguments: args, spawn, wait: await waitFor()});
        state = imported.status;
      }
      if (state === 'repair-required') {
        const send = tools.multi_agent_v1__send_input;
        if (typeof send !== 'function') throw new Error('Host lacks same-context send_input; original preserved. Do not launch a replacement reviewer.');
        const args = await op('claim-repair');
        if (args.target !== spawn.agent_id) throw new Error('Repair target differs from the original native reviewer');
        let receipt;
        try { receipt = await send(args); }
        catch (error) {
          await op('repair-sent', {arguments: args, error: String(error.message || error)});
          throw new Error('Same-context send failed. Inspect private records; do not repeat the submission.');
        }
        imported = await op('repair-sent', {arguments: args, send: receipt});
        state = imported.status;
      }
      if (state === 'repair-sent') imported = await op('finish-repair', {wait: await waitFor()});
      await tools.multi_agent_v1__close_agent({target: spawn.agent_id});
      if (imported.status === 'blocked') throw new Error('Review blocked; original findings retained at ' + imported.records + '. No acceptance or replacement reviewer.');
      return imported;
  };
  try {
    for (;;) {
      if (!failure) {
        const batch = await command(args);
        if (batch.complete) {
          const remaining = await Promise.all(active.values());
          const failed = remaining.find(value => value.error);
          if (failed) throw failed.error;
          return {status: 'captured', round: batch.round, results: batch.results};
        }
        for (const request of batch.requests) {
          if (active.has(request.attempt_id)) continue;
          const result = review(request).then(
            value => ({id: request.attempt_id, value}),
            error => ({id: request.attempt_id, error})
          );
          active.set(request.attempt_id, result);
        }
      }
      if (!active.size) throw failure || new Error('No runnable request; native dependency or transport is blocked');
      // Release dependents after each collected return, not after the slowest peer.
      const completed = await Promise.race(active.values());
      active.delete(completed.id);
      if (completed.error) failure = failure || completed.error;
    }
  } catch (error) {
    await Promise.all(active.values());
    throw error;
  }
}
