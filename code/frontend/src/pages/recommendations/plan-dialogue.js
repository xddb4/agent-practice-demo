function dialogueDefaultDeadline(today = new Date()) {
  const next = new Date(today.getFullYear(), today.getMonth() + 2, 0);
  next.setDate(Math.min(today.getDate(), next.getDate()));
  return [
    next.getFullYear(),
    String(next.getMonth() + 1).padStart(2, '0'),
    String(next.getDate()).padStart(2, '0'),
  ].join('-');
}

function dialogueShortTitle(title) {
  return Array.from(String(title || '新对话').trim())
    .slice(0, 10)
    .join('');
}

function conversationRowHTML(kind, id, title, selected = false, status = '') {
  const target = kind === 'job' ? 'data-open-job' : 'data-history-id';
  return (
    '<div class="conversation-row" data-record-kind="' +
    kind +
    '" data-record-id="' +
    esc(id) +
    '" data-record-title="' +
    esc(title) +
    '" data-record-status="' +
    esc(status) +
    '"><button type="button" class="dialogue-history-item" ' +
    target +
    '="' +
    esc(id) +
    '" title="' +
    esc(title) +
    '"' +
    (selected ? ' aria-current="true"' : '') +
    '><span class="conversation-title">' +
    esc(title + (status ? ' · ' + status : '')) +
    '</span></button><details class="conversation-menu"><summary aria-label="对话操作" title="对话操作">⋯</summary><div><button type="button" data-conversation-action="rename">重命名</button><button type="button" data-conversation-action="delete">删除</button></div></details></div>'
  );
}

function conversationDialog(mode, title, preview = { total: 0 }) {
  return new Promise((resolve) => {
    const dialog = document.createElement('dialog');
    dialog.className = 'study-alert';
    const rename = mode === 'rename';
    dialog.innerHTML =
      '<form method="dialog"><h2>' +
      (rename ? '重命名对话' : '删除对话？') +
      '</h2><p></p>' +
      (rename
        ? '<label>对话名称<input name="title" required maxlength="100"></label>'
        : '<label class="conversation-delete-tasks"><input name="deleteTasks" type="checkbox" style="width:auto">同时删除此对话关联的日程任务</label>') +
      '<div class="modal-footer"><button value="cancel" formnovalidate>取消</button><button value="confirm">确认</button></div></form>';
    dialog.querySelector('p').textContent = rename
      ? '为这段对话取一个方便查找的名称。'
      : '删除「' +
        title +
        '」及其聊天内容？' +
        (preview.total
          ? '关联 ' +
            preview.total +
            ' 项日程任务：已完成 ' +
            preview.completed +
            ' 项，未完成 ' +
            preview.pending +
            ' 项。' +
            (preview.pending
              ? '仍有任务未完成，请核对是否一并删除。'
              : '关联任务均已完成，可选择是否一并删除。')
          : '没有关联的日程任务。');
    if (rename) dialog.querySelector('input').value = title;
    else dialog.querySelector('.conversation-delete-tasks').hidden = !preview.total;
    dialog.addEventListener(
      'close',
      () => {
        const result =
          dialog.returnValue === 'confirm'
            ? rename
              ? { title: dialog.querySelector('input').value.trim() }
              : { deleteTasks: dialog.querySelector('input').checked }
            : null;
        dialog.remove();
        resolve(result);
      },
      { once: true },
    );
    document.body.append(dialog);
    dialog.showModal();
    if (rename) dialog.querySelector('input').focus();
  });
}

function dialogueReplyHTML(text) {
  const blocks = String(text || '')
    .replace(/\r\n?/g, '\n')
    .split(/\n\s*\n/)
    .filter((block) => block.trim());
  return (
    '<div class="dialogue-reply">' +
    blocks
      .map((block) => {
        const lines = block.split('\n').filter((line) => line.trim());
        if (lines.length > 1 && lines.every((line) => /^\s*(?:[-*•]|\d+[.、)])\s+/.test(line))) {
          return (
            '<ul>' +
            lines
              .map((line) => '<li>' + esc(line.replace(/^\s*(?:[-*•]|\d+[.、)])\s+/, '')) + '</li>')
              .join('') +
            '</ul>'
          );
        }
        // Older replies may have no paragraph breaks. Group complete sentences without rewriting their meaning.
        const paragraphs = [];
        let paragraph = '';
        for (const sentence of block.split(/(?<=[。！？])/u)) {
          if (paragraph && paragraph.length + sentence.length > 130) {
            paragraphs.push(paragraph);
            paragraph = '';
          }
          paragraph += sentence;
        }
        if (paragraph) paragraphs.push(paragraph);
        return paragraphs
          .map((value) => '<p>' + esc(value).replaceAll('\n', '<br>') + '</p>')
          .join('');
      })
      .join('') +
    '</div>'
  );
}

function dialoguePlanButtonHTML() {
  return '<button type="button" class="dialogue-plan-cta" data-record-plan><span>查看准备方案</span><span aria-hidden="true">→</span></button>';
}

function dialogueIcon(name) {
  const paths = {
    upload:
      '<path d="M21.4 11.6 12 21a6 6 0 0 1-8.5-8.5L14 2a4 4 0 0 1 5.7 5.7L9.1 18.3a2 2 0 0 1-2.8-2.8L16.2 5.6"/>',
    mail: '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
    copy: '<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
    check: '<path d="m5 12 4 4L19 6"/>',
  };
  return (
    '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    paths[name] +
    '</svg>'
  );
}

function dialogueErrorHTML(error) {
  const detail = error.diagnostic;
  return (
    '<section class="dialogue-error notice" role="alert"><b>' +
    esc(detail?.title || '回复失败') +
    '</b>' +
    '<p>原因：' +
    esc(detail?.reason || error.message || '暂时无法确定失败原因。') +
    '</p>' +
    (detail?.problems?.length
      ? '<ul>' +
        detail.problems.map((problem) => '<li>' + esc(problem) + '</li>').join('') +
        '</ul>'
      : '') +
    (detail?.action ? '<p>建议：' + esc(detail.action) + '</p>' : '') +
    '<small>' +
    (['backend_connection', 'backend_response'].includes(error.code)
      ? '请求结果待核对。'
      : '本次未保存回复或应用任务调整。') +
    (error.requestId ? ' 错误编号：' + esc(error.requestId) : '') +
    '</small></section>'
  );
}

function dialoguePreviewHTML(change) {
  const action = { add: '新增', modify: '修改', cancel: '取消' }[change.action];
  const before = change.before,
    after = change.after;
  const label = {
    title: '任务名称',
    description: '执行说明',
    date: '计划日期',
    start: '开始时间',
    end: '结束时间',
    duration: '时长（分钟）',
    ddl: '截止日期',
  };
  const fields = after
    ? Object.keys(label).filter((key) => (before[key] || '') !== (after[key] || ''))
    : [];
  return (
    '<li class="preview-item"><b>' +
    action +
    ' · ' +
    esc(before.title || after.title) +
    '</b>' +
    '<small> · ' +
    (change.official ? '同步影响正式日程' : '准备方案') +
    '</small>' +
    (fields.length
      ? '<ul>' +
        fields
          .map(
            (key) =>
              '<li>' +
              label[key] +
              ' ' +
              (before.title ? esc(before[key] ?? '未设置') + ' → ' : '') +
              esc(after[key] || '未设置') +
              '</li>',
          )
          .join('') +
        '</ul>'
      : '') +
    '</li>'
  );
}

function dialogueWorkspaceState() {
  const owner = activeAccount?.id;
  dialogueWorkspaceState.accounts ||= new Map();
  if (!dialogueWorkspaceState.accounts.has(owner))
    dialogueWorkspaceState.accounts.set(owner, { sessions: new Map(), last: null });
  return dialogueWorkspaceState.accounts.get(owner);
}

async function openDialogueJob(requestId) {
  const workspace = dialogueWorkspaceState();
  const cached = [...workspace.sessions.entries()].find(
    ([, session]) => session.requestId === requestId && !session.disposed,
  );
  if (cached) {
    if (cached[1].completedId) return openPlanDialogue(cached[1].completedId);
    workspace.last = cached[0];
    if (resumeModal(cached[1].key)) return;
  }
  try {
    const job = await dialogueRequest('agent-jobs/' + requestId);
    if (job.status === 'completed') return openPlanDialogue(job.plan_id);
    openPlanDialogue(job.plan_id || null, null, { job, newConversation: true });
  } catch (error) {
    showStudyAlert(error.message);
  }
}

function monitorDialogueActivity() {
  if (monitorDialogueActivity.started) return;
  monitorDialogueActivity.started = true;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'dialogue-job-status';
  button.hidden = true;
  button.onclick = () => {
    openPlanDialogue();
    document.querySelector('#plan-dialogue [data-dialogue-switch]')?.click();
  };
  document.body.append(button);
  let loading = false;
  const update = async () => {
    if (loading || !activeAccount) {
      button.hidden = true;
      return;
    }
    const owner = activeAccount.id;
    loading = true;
    try {
      const jobs = await dialogueRequest('agent-jobs');
      if (activeAccount?.id !== owner) return;
      const count = jobs.filter((job) => job.status === 'running').length;
      button.hidden = !count;
      button.textContent = '对话正在后台生成（' + count + '）';
    } catch {
    } finally {
      loading = false;
    }
  };
  update();
  setInterval(update, 3000);
}

function openPlanDialogue(id = null, reference = null, view = {}) {
  monitorDialogueActivity();
  const workspace = dialogueWorkspaceState();
  let key = view.job ? 'job:' + view.job.request_id : id ? 'plan:' + id : null;
  if (!key && !reference && !view.newConversation) key = workspace.last;
  let session = key && workspace.sessions.get(key);
  if (session && !session.disposed && typeof resumeModal === 'function' && resumeModal(session.key))
    return;
  if (!id && key?.startsWith('plan:')) id = key.slice(5);
  key ||= 'new:' + crypto.randomUUID();
  session = { key: 'dialogue:' + key, id, disposed: false, scrollTop: view.scrollTop || 0 };
  workspace.sessions.set(key, session);
  workspace.last = key;
  const creating = !id;
  const planPath = 'plans/' + encodeURIComponent(id);
  const path = planPath + '/dialogue';
  const owner = activeAccount?.id;
  modal(
    '<div class="plan-dialogue" id="plan-dialogue"><div class="modal-head"><h2 class="dialogue-heading">Talk to <span class="brand-wordmark">Study<em>Pilot</em></span></h2>' +
      '<button type="button" onclick="closeModal()" aria-label="关闭方案对话">✕</button></div>' +
      '<nav class="dialogue-switch" aria-label="方案对话切换"><button type="button" class="secondary" data-dialogue-switch aria-expanded="false" aria-controls="dialogue-history">☰ 切换对话</button>' +
      '<button type="button" class="dialogue-new" data-dialogue-new aria-label="新对话" title="新对话">' +
      uiSymbol('plus') +
      '</button></nav>' +
      '<aside class="dialogue-history" id="dialogue-history" aria-label="历史对话" hidden><div class="dialogue-history-head"><strong>对话记录</strong><button type="button" data-history-close aria-label="收起对话记录">✕</button></div><div data-history-list><p class="tiny">正在读取对话…</p></div><div data-job-list></div></aside>' +
      '<div class="dialogue-workspace">' +
      '<section class="dialogue-chat" aria-label="与 Agent 对话"><div class="dialogue-messages" role="log" aria-label="对话记录"></div>' +
      '<p class="tiny" role="status" data-dialogue-status>正在读取对话…</p>' +
      '<form id="dialogue-form"><label class="dialogue-input"><textarea name="message" rows="3" maxlength="3000" placeholder=" " aria-label="简述你的目标以及基本概况"></textarea><span>简述你的目标以及基本概况·······</span></label>' +
      '<div class="dialogue-attachments" aria-label="待发送附件"></div>' +
      '<div class="dialogue-actions"><input name="attachments" type="file" hidden multiple accept=".png,.jpg,.jpeg,.webp,.pdf,.txt,.md">' +
      '<button type="button" class="secondary dialogue-add" aria-label="添加图片或文件" title="添加图片或文件">' +
      dialogueIcon('upload') +
      '</button><button type="button" class="secondary" data-stop-stream hidden>停止生成</button><button type="submit" class="primary dialogue-send" aria-label="发送" title="发送">' +
      dialogueIcon('mail') +
      '</button></div></form></section>' +
      '<aside class="dialogue-sidebar" aria-label="方案和对话设置"><div class="dialogue-sidebar-tools">' +
      '<label class="tiny">辅导方向 <select name="skill" form="dialogue-form"><option value="auto">自动判断</option><option value="time-management">时间管理</option>' +
      '<option value="english-prep">英语备考</option><option value="research-growth">科研成长</option></select></label>' +
      '<label class="tiny">目标截止日期<input name="deadline" type="date" form="dialogue-form" ' +
      (creating ? 'value="' + dialogueDefaultDeadline() + '"' : 'readonly') +
      '></label>' +
      '<label class="tiny">每周可投入（小时）<input name="hours" type="number" min="1" max="80" value="' +
      (creating ? '3' : '') +
      '" form="dialogue-form" ' +
      (creating ? '' : 'readonly') +
      '></label>' +
      (creating
        ? ''
        : '<button type="button" class="secondary" data-dialogue-plan>选择任务／执行安排</button>') +
      '</div>' +
      '<div data-dialogue-proposal></div><details class="dialogue-plan-summary"><summary>当前任务 <span data-dialogue-count></span></summary>' +
      '<div data-dialogue-tasks>正在读取方案…</div></details></aside></div></div>',
    { key: session.key, retainNode: true, fresh: true },
  );
  const root = document.getElementById('plan-dialogue');
  session.root = root;
  const form = root.querySelector('form');
  const input = form.elements.message;
  const skill = form.elements.skill;
  const deadline = form.elements.deadline;
  const hours = form.elements.hours;
  const status = root.querySelector('[data-dialogue-status]');
  const history = root.querySelector('.dialogue-messages');
  const proposal = root.querySelector('[data-dialogue-proposal]');
  const taskList = root.querySelector('[data-dialogue-tasks]');
  const send = form.querySelector('[type=submit]');
  const picker = form.elements.attachments;
  const addButton = form.querySelector('.dialogue-add');
  const attachmentList = form.querySelector('.dialogue-attachments');
  const attachments = [];
  let current = null,
    busy = true,
    failed = null,
    visibleMessages = [],
    flight = null;
  const active = () => !session.disposed && activeAccount?.id === owner;
  const visible = () => root.isConnected && root.closest('#modal-root');
  if (typeof currentModalDraft !== 'undefined' && currentModalDraft) {
    currentModalDraft.onHide = () => {
      session.scrollTop = history.scrollTop;
    };
    currentModalDraft.onShow = () => {
      history.scrollTop = session.scrollTop;
      if (!creating) refreshPlanSummary();
    };
  }
  history.addEventListener(
    'scroll',
    () => {
      if (visible()) session.scrollTop = history.scrollTop;
    },
    { passive: true },
  );
  const jobList = root.querySelector('[data-job-list]');
  async function refreshBackgroundJobs() {
    try {
      const jobs = (await dialogueRequest('agent-jobs')).filter(
        (job) => job.status !== 'completed',
      );
      if (!active()) return;
      const statusLabel = {
        running: '生成中',
        completed: '已完成',
        failed: '失败，可查看原因',
        cancelled: '已停止',
        interrupted: '已中断，可重新发送',
      };
      jobList.innerHTML = jobs.length
        ? jobs
            .slice(0, 8)
            .map((job) =>
              conversationRowHTML(
                'job',
                job.request_id,
                job.conversation_title || job.text || '对话',
                false,
                statusLabel[job.status] || job.status,
              ),
            )
            .join('')
        : '';
    } catch (error) {
      if (active()) jobList.textContent = error.message;
    }
  }
  jobList.addEventListener('click', (event) => {
    const button = event.target.closest('[data-open-job]');
    if (button) openDialogueJob(button.dataset.openJob);
  });
  refreshBackgroundJobs();
  function setBusy(value, message = '') {
    busy = value;
    const stop = root.querySelector('[data-stop-stream]');
    stop.hidden = !busy || !flight;
    stop.disabled = Boolean(flight?.stopping);
    status.textContent = message;
    input.disabled = skill.disabled = send.disabled = busy || !current || Boolean(current.pending);
    if (creating) deadline.disabled = hours.disabled = busy;
    addButton.disabled = picker.disabled = input.disabled;
    attachmentList.querySelectorAll('button').forEach((button) => {
      button.disabled = input.disabled;
    });
    root.querySelectorAll('[data-dialogue-plan]').forEach((control) => {
      control.disabled = busy;
    });
    history.querySelectorAll('[data-record-plan]').forEach((button) => {
      button.disabled = busy;
    });
    history.querySelectorAll('[data-record-more]').forEach((button) => {
      button.disabled = input.disabled;
    });
    proposal.querySelectorAll('button').forEach((button) => {
      button.disabled = busy;
    });
  }
  function showAttachments() {
    attachmentList.innerHTML = attachments
      .map(
        (file, index) =>
          '<span class="dialogue-attachment">' +
          '<span>' +
          esc(file.name) +
          '</span><button type="button" data-remove-file="' +
          index +
          '" aria-label="移除附件 ' +
          esc(file.name) +
          '">×</button></span>',
      )
      .join('');
  }
  const isImage = (file) => ['image/png', 'image/jpeg', 'image/webp'].includes(file.type);
  function addAttachments(files) {
    if (input.disabled || !files.length) return;
    const issues = [];
    for (const file of files) {
      if (!isImage(file) && !/\.(pdf|txt|md)$/i.test(file.name)) {
        issues.push('支持 PNG、JPEG、WebP、PDF、TXT 和 Markdown。');
        continue;
      }
      if (!file.size || file.size > 10 * 1024 * 1024) {
        issues.push('附件须有内容且每个不超过 10 MB。');
        continue;
      }
      if (attachments.length >= 3) {
        issues.push('每条消息最多添加 3 个附件。');
        break;
      }
      attachments.push(file);
    }
    showAttachments();
    status.textContent = [...new Set(issues)].join(' ');
  }
  addButton.addEventListener('click', () => picker.click());
  picker.addEventListener('change', () => {
    addAttachments(Array.from(picker.files));
    picker.value = '';
    input.focus();
  });
  attachmentList.addEventListener('click', (event) => {
    const button = event.target.closest('[data-remove-file]');
    if (button && !input.disabled) {
      attachments.splice(Number(button.dataset.removeFile), 1);
      showAttachments();
    }
  });
  root.addEventListener('paste', (event) => {
    const clipboard = event.clipboardData;
    if (!clipboard || input.disabled) return;
    const files = Array.from(clipboard.files);
    if (!files.length)
      files.push(
        ...Array.from(clipboard.items || [])
          .filter((item) => item.kind === 'file')
          .map((item) => item.getAsFile())
          .filter(Boolean),
      );
    if (files.length) {
      event.preventDefault();
      event.stopPropagation();
      addAttachments(files);
    }
  });
  function showMessages(messages, follow = true) {
    const previousScroll = history.scrollTop;
    visibleMessages = messages;
    const names = { user: '你', assistant: 'StudyPilot', system: '方案记录' };
    history.innerHTML = messages.length
      ? messages
          .map(
            (turn, index) =>
              '<article class="dialogue-turn" data-role="' +
              esc(turn.role) +
              '"' +
              (turn.streaming ? ' data-streaming="true"' : '') +
              '><b>' +
              esc(names[turn.role]) +
              '</b>' +
              (turn.role === 'assistant'
                ? dialogueReplyHTML(turn.text)
                : '<p>' + esc(turn.text) + '</p>') +
              (turn.skills?.length
                ? '<small>辅导方式 · ' + esc(turn.skills.join('、')) + '</small>'
                : '') +
              (turn.sources?.length ||
              turn.search_status?.status === 'failed' ||
              turn.material_retrieval?.length
                ? referenceStatusHTML(turn)
                : '') +
              (turn.role !== 'system'
                ? '<div class="dialogue-message-actions"><button type="button" class="tiny" data-copy="' +
                  index +
                  '" aria-label="复制消息" title="复制消息">' +
                  dialogueIcon('copy') +
                  '</button>' +
                  (turn.waiting
                    ? '<button type="button" class="secondary" data-cancel-send>停止生成</button>'
                    : turn.failed
                      ? '<button type="button" class="tiny" data-retry>重试</button><button type="button" class="tiny" data-edit-failed>撤回编辑</button>'
                      : !turn.waiting &&
                          messages === current?.messages &&
                          current.withdraw_token &&
                          index === messages.length - 2
                        ? '<button type="button" class="tiny" data-withdraw>撤回编辑</button>'
                        : '') +
                  '</div>'
                : '') +
              (turn.role === 'system' && turn.text === '准备方案已保存，可以继续对话。' && !creating
                ? '<div class="dialogue-record-actions">' +
                  dialoguePlanButtonHTML() +
                  '<button type="button" data-record-more>继续补充信息</button></div>'
                : '') +
              (turn.role === 'assistant' &&
              !turn.streaming &&
              !turn.interrupted &&
              index === messages.length - 1
                ? '<div class="dialogue-record-actions">' + dialoguePlanButtonHTML() + '</div>'
                : '') +
              (turn.streaming
                ? '<small>正在生成，内容尚未保存…</small>'
                : turn.interrupted
                  ? '<small>本段回复未完成，请重新打开对话核对保存状态。</small>'
                  : '') +
              (turn.evidence_candidates?.length
                ? '<section class="dialogue-evidence-candidates"><b>可归档的学习记录</b><p class="tiny">仅为候选，核对后可保存到证据收件箱；接受前不计入能力报告。</p>' +
                  turn.evidence_candidates
                    .map(
                      (item) =>
                        '<div class="preview-item"><b>' +
                        esc(item.title) +
                        '</b><p>' +
                        esc(item.quote) +
                        '</p><small>' +
                        esc(
                          item.kind === 'self_report'
                            ? '用户自述，尚未独立验证'
                            : '用户报告的过程或成果，尚待核对',
                        ) +
                        '</small>' +
                        (item.status === 'submitted'
                          ? '<p class="tiny">已保存到证据收件箱</p>'
                          : '<button type="button" class="secondary" data-review-evidence="' +
                            esc(item.id) +
                            '">核对并保存</button>') +
                        '</div>',
                    )
                    .join('') +
                  '</section>'
                : '') +
              (turn.failed ? dialogueErrorHTML(turn.failed) : '') +
              '</article>',
          )
          .join('')
      : '<div class="dialogue-start">在下方输入你的问题</div>';
    history.scrollTop = follow ? history.scrollHeight : previousScroll;
  }
  async function reviewDialogueEvidence(candidateId) {
    if (busy) return;
    const candidate = current.messages
      .flatMap((turn) => turn.evidence_candidates || [])
      .find((item) => item.id === candidateId);
    if (!candidate || candidate.status === 'submitted') return;
    const dialog = document.createElement('dialog');
    dialog.className = 'study-alert dialogue-evidence-review';
    dialog.innerHTML =
      '<form><h3>核对学习记录</h3><p class="tiny">保存后进入待确认收件箱，不直接更新能力结论。</p>' +
      '<label>标题<input name="title" required maxlength="150" value="' +
      esc(candidate.title) +
      '"></label>' +
      '<label>内容<textarea name="body" required maxlength="3000">' +
      esc(candidate.quote) +
      '</textarea></label>' +
      '<label>说明<textarea name="desc" maxlength="1500">' +
      esc(candidate.rationale) +
      '</textarea></label>' +
      '<label>关联能力<select name="dim">' +
      abilities
        .map(
          (name, index) =>
            '<option value="' +
            index +
            '" ' +
            (name === candidate.dimension ? 'selected' : '') +
            '>' +
            esc(name) +
            '</option>',
        )
        .join('') +
      '</select></label>' +
      '<p role="alert" data-error></p><div class="modal-footer"><button type="button" data-cancel>取消</button><button type="submit" class="primary">保存到证据收件箱</button></div></form>';
    document.body.append(dialog);
    dialog.showModal();
    let saving = false;
    dialog.addEventListener('close', () => dialog.remove());
    dialog.addEventListener('cancel', (event) => {
      if (saving) event.preventDefault();
    });
    dialog.querySelector('[data-cancel]').onclick = () => {
      if (!saving) dialog.close();
    };
    dialog.querySelector('form').onsubmit = async (event) => {
      event.preventDefault();
      if (saving || !active()) return;
      saving = true;
      const form = event.target,
        submit = form.querySelector('[type=submit]');
      submit.disabled = true;
      try {
        await saveQueue;
        const result = await dialogueRequest(
          path + '/evidence/' + encodeURIComponent(candidateId),
          {
            title: form.elements.title.value,
            body: form.elements.body.value,
            desc: form.elements.desc.value,
            dim: Number(form.elements.dim.value),
          },
        );
        if (activeAccount?.id === owner) evidence = result.evidence;
        if (active()) {
          display(result);
          status.textContent = '已保存为待确认证据，可在能力报告的证据收件箱中核对。';
        }
        dialog.close();
      } catch (error) {
        dialog.querySelector('[data-error]').textContent = error.message;
      } finally {
        saving = false;
        submit.disabled = false;
      }
    };
  }
  function display(result, follow = true) {
    current = result;
    skill.value = result.skill_profile;
    showMessages(result.messages, follow);
    const pending = result.pending;
    proposal.innerHTML = pending
      ? '<section class="dialogue-proposal"><b>待确认的调整（' +
        pending.preview.length +
        '）</b><p class="tiny">请从回答末尾查看任务与调整，确认后才会更新。</p><button type="button" class="secondary" data-apply="no">放弃建议，继续聊</button></section>'
      : '';
    proposal
      .querySelectorAll('[data-apply]')
      .forEach((button) =>
        button.addEventListener('click', () => decide(button.dataset.apply === 'yes')),
      );
  }
  async function viewCurrentPlan() {
    if (busy) return;
    try {
      const plan = await dialogueRequest(planPath);
      if (active())
        handleAgentResult({
          ...plan,
          dialogueReview: { reply: current.messages.at(-1)?.text, pending: current.pending },
        });
    } catch (error) {
      if (active()) status.textContent = error.message;
    }
  }
  async function refreshPlanSummary() {
    try {
      const plan = await dialogueRequest(planPath);
      if (!active()) return;
      let constraints = {};
      try {
        constraints = JSON.parse(plan.input_source) || {};
      } catch {}
      deadline.value = constraints['截止日期'] || '';
      hours.value = constraints['每周小时'] || '';
      const adopted = new Set(plan.adopted_indices);
      const expired = new Set(plan.expired_indices || []);
      const visibleItems = plan.items
        .map((item, index) => ({ item, key: plan.proposal_indices[index] }))
        .filter(({ key }) => !expired.has(key));
      root.querySelector('[data-dialogue-count]').textContent = '（' + visibleItems.length + '）';
      taskList.innerHTML = visibleItems.length
        ? '<ul>' +
          visibleItems
            .map(({ item, key }) => {
              const calendar = plan.calendar_items?.[key];
              const time = (
                calendar
                  ? [calendar.date, calendar.start, calendar.end]
                  : [item.date, localMoment(item.start).time, localMoment(item.end).time]
              )
                .filter(Boolean)
                .join(' ');
              return (
                '<li><b>' +
                esc(calendar?.title || item.title) +
                '</b><small>' +
                esc(time || '日期待定') +
                (adopted.has(key)
                  ? ' · 已加入日程' + (calendar?.done ? ' · 已完成' : ' · 待完成')
                  : '') +
                '</small></li>'
              );
            })
            .join('') +
          '</ul>'
        : '暂无任务';
    } catch (error) {
      if (active()) taskList.textContent = error.message;
    }
  }
  async function decide(apply) {
    if (busy || !current?.pending) return;
    setBusy(true, '正在保存…');
    try {
      await saveQueue;
      const result = await dialogueRequest(path + '/decision', {
        proposal_id: current.pending.id,
        apply,
      });
      if (activeAccount?.id === owner && result.tasks) {
        tasks = result.tasks;
        if (Array.isArray(result.expired_tasks)) expiredTaskRecords = result.expired_tasks;
        render();
      }
      if (active()) {
        display(result);
        setBusy(false);
        if (apply) refreshPlanSummary();
      }
    } catch (error) {
      if (active()) setBusy(false, error.message);
    }
  }
  async function sendMessage(message, profile = skill.value, recovery = null) {
    if (!message || busy || current?.pending) return;
    if (creating && !recovery && !form.reportValidity()) return;
    failed = null;
    const request = {
      id: recovery?.request_id || crypto.randomUUID(),
      controller: new AbortController(),
      message,
      started: Boolean(recovery),
    };
    flight = request;
    session.requestId = request.id;
    showMessages([
      ...current.messages,
      { role: 'user', text: message, waiting: true },
      { role: 'assistant', text: '', streaming: true },
    ]);
    if (input.value.trim() === message) input.value = '';
    setBusy(true);
    const onStreamEvent = (event) => {
      if (!active() || flight !== request || request.stopping) return;
      if (event.type === 'status') {
        status.textContent = event.message;
        return;
      }
      if (event.type !== 'reply') return;
      const follow =
        visible() && history.scrollHeight - history.scrollTop - history.clientHeight < 60;
      request.partialText = event.text;
      visibleMessages[visibleMessages.length - 1].text = event.text;
      const reply = history.querySelector('[data-streaming] .dialogue-reply');
      if (reply)
        reply.innerHTML = dialogueReplyHTML(event.text).replace(
          /^<div class="dialogue-reply">|<\/div>$/g,
          '',
        );
      status.textContent = '正在回复…';
      if (follow) history.scrollTop = history.scrollHeight;
    };
    try {
      await saveQueue;
      const materialIds = recovery
        ? []
        : await uploadPlanMaterials(
            attachments.filter((file) => !isImage(file)),
            owner,
          );
      const images = await Promise.all(
        attachments.filter(isImage).map(
          (file) =>
            new Promise((resolve, reject) => {
              const reader = new FileReader();
              reader.onload = () => resolve(reader.result);
              reader.onerror = () => reject(Error('读取图片失败，请重新添加。'));
              reader.readAsDataURL(file);
            }),
        ),
      );
      if (!active() || flight !== request) return;
      request.started = true;
      const filesPayload = {
        material_ids: materialIds,
        attachment_images: images,
        request_id: request.id,
      };
      if (creating) {
        const result = recovery
          ? await waitForDialogueJob(request.id, request.controller.signal, onStreamEvent)
          : await dialogueStreamRequest(
              'agent',
              {
                route: 'recommend',
                dialogue_message: message,
                text: JSON.stringify({
                  目标: reference?.title || message,
                  截止日期: deadline.value || dialogueDefaultDeadline(),
                  每周小时: hours.value || '3',
                  情况备注: reference ? message : '',
                }),
                skill_profile: profile,
                ...filesPayload,
                base_plan_id: reference?.id,
              },
              request.controller.signal,
              onStreamEvent,
            );
        if (active() && flight === request) {
          flight = null;
          if (workspace.last === key) workspace.last = 'plan:' + result.id;
          session.completedId = result.id;
          if (visible())
            openPlanDialogue(result.id, null, {
              follow: history.scrollHeight - history.scrollTop - history.clientHeight < 60,
              scrollTop: history.scrollTop,
            });
          else {
            setBusy(false, '准备方案已完成，再次打开即可查看。');
            toast('后台准备方案已完成');
          }
        }
        return;
      }
      const result = recovery
        ? await waitForDialogueJob(request.id, request.controller.signal, onStreamEvent)
        : await dialogueStreamRequest(
            path,
            { text: message, skill_profile: profile, ...filesPayload },
            request.controller.signal,
            onStreamEvent,
          );
      if (active() && flight === request) {
        const follow =
          visible() && history.scrollHeight - history.scrollTop - history.clientHeight < 60;
        flight = null;
        attachments.length = 0;
        showAttachments();
        display(result, follow);
        setBusy(false);
        refreshPlanSummary();
        if (!visible()) toast('后台对话已完成，返回个性化推荐可查看。');
      }
    } catch (error) {
      if (!active() || flight !== request) return;
      if (request.stopping) {
        request.streamEnded = true;
        return;
      }
      flight = null;
      if (error.code === 'safety_refusal' || error.diagnostic?.code === 'safety_refusal') {
        failed = null;
        const detail = error.diagnostic || {};
        current.messages = [
          ...current.messages,
          { role: 'user', text: message },
          {
            role: 'assistant',
            text:
              (detail.reply || detail.reason || '此类请求无法处理。') +
              '\n\n' +
              (detail.action || '请改为学习与时间管理相关的问题。'),
          },
        ];
        attachments.length = 0;
        showAttachments();
        showMessages(current.messages);
        setBusy(false, '本次请求已拒绝，未生成或修改任务。');
        return;
      }
      failed = { message, profile, error };
      showMessages(
        [
          ...current.messages,
          { role: 'user', text: message, failed: error },
          ...(request.partialText
            ? [{ role: 'assistant', text: request.partialText, interrupted: true }]
            : []),
        ],
        history.scrollHeight - history.scrollTop - history.clientHeight < 60,
      );
      setBusy(false, '回复未完成，请查看消息下方的原因与建议。');
      if (error.code === 'model_not_configured') {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'secondary';
        button.textContent = '打开模型 API 设置';
        button.addEventListener('click', openModelSettings);
        status.append(' ', button);
      }
    }
  }
  async function stopGeneration(button) {
    const request = flight;
    if (!request || request.stopping) return;
    request.stopping = true;
    button.disabled = true;
    try {
      if (request.started) await dialogueRequest('dialogue-requests/' + request.id + '/cancel', {});
      if (active() && flight === request) {
        flight = null;
        request.controller.abort();
        input.value = request.message;
        showMessages(
          [
            ...current.messages,
            ...(request.partialText
              ? [
                  { role: 'user', text: request.message },
                  { role: 'assistant', text: request.partialText, interrupted: true },
                ]
              : []),
          ],
          history.scrollHeight - history.scrollTop - history.clientHeight < 60,
        );
        setBusy(false, '已停止生成，可以修改后重发。');
        input.focus();
      }
    } catch (error) {
      request.stopping = false;
      if (active() && flight === request) {
        if (request.streamEnded) {
          flight = null;
          request.controller.abort();
          input.value = request.message;
          setBusy(false, error.message);
        } else {
          button.disabled = false;
          status.textContent = error.message;
        }
      }
    }
  }
  root
    .querySelector('[data-stop-stream]')
    .addEventListener('click', (event) => stopGeneration(event.currentTarget));
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    sendMessage(
      input.value.trim() ||
        (attachments.length
          ? creating
            ? '请根据附件帮我制定准备方案。'
            : '请结合当前方案分析这些附件。'
          : ''),
    );
  });
  input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey && !event.isComposing && event.keyCode !== 229) {
      event.preventDefault();
      form.requestSubmit();
    }
  });
  history.addEventListener('click', async (event) => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.hasAttribute('data-copy')) {
      try {
        await navigator.clipboard.writeText(visibleMessages[Number(button.dataset.copy)].text);
        button.innerHTML = dialogueIcon('check');
        button.setAttribute('aria-label', '已复制');
        button.title = '已复制';
      } catch {
        if (active()) status.textContent = '浏览器未允许访问剪贴板，可以选中文字后复制。';
      }
      return;
    }
    if (button.hasAttribute('data-cancel-send') && flight) {
      return stopGeneration(button);
    }
    if (busy) return;
    if (button.hasAttribute('data-review-evidence'))
      return reviewDialogueEvidence(button.dataset.reviewEvidence);
    if (button.hasAttribute('data-record-plan')) return viewCurrentPlan();
    if (button.hasAttribute('data-record-more')) {
      if (!input.disabled) input.focus();
      return;
    }
    if (button.hasAttribute('data-retry') && failed)
      return sendMessage(failed.message, failed.profile);
    if (button.hasAttribute('data-edit-failed') && failed) {
      input.value = failed.message;
      failed = null;
      showMessages(current.messages);
      setBusy(false);
      input.focus();
    }
    if (button.hasAttribute('data-withdraw') && current?.withdraw_token) {
      setBusy(true, '正在撤回…');
      try {
        const result = await dialogueRequest(path + '/withdraw', { token: current.withdraw_token });
        if (active()) {
          display(result);
          input.value = result.restored;
          setBusy(false);
          input.focus();
        }
      } catch (error) {
        if (active()) setBusy(false, error.message);
      }
    }
  });
  root.querySelector('[data-dialogue-plan]')?.addEventListener('click', viewCurrentPlan);
  root
    .querySelector('[data-dialogue-new]')
    .addEventListener('click', () => openPlanDialogue(null, null, { newConversation: true }));
  const switcher = root.querySelector('[data-dialogue-switch]');
  const historySidebar = root.querySelector('.dialogue-history');
  const historyList = root.querySelector('[data-history-list]');
  const settingsSidebar = root.querySelector('.dialogue-sidebar');
  let conversationActionBusy = false;
  historySidebar.addEventListener('pointerover', (event) => {
    const button = event.target.closest('.dialogue-history-item');
    const text = button?.querySelector('.conversation-title');
    if (!text) return;
    const overflow = Math.max(0, text.scrollWidth - button.clientWidth + 24);
    button.style.setProperty('--title-travel', -overflow + 'px');
    button.style.setProperty('--title-duration', Math.max(3, overflow / 28) + 's');
  });
  historySidebar.addEventListener('click', async (event) => {
    const actionButton = event.target.closest('[data-conversation-action]');
    if (!actionButton || conversationActionBusy) return;
    const row = actionButton.closest('[data-record-id]');
    const kind = row.dataset.recordKind,
      recordId = row.dataset.recordId;
    const resource =
      (kind === 'job' ? 'agent-jobs/' : 'plans/') + encodeURIComponent(recordId) + '/conversation';
    row.querySelector('details').open = false;
    conversationActionBusy = true;
    try {
      await saveQueue;
      if (!active()) return;
      const action = actionButton.dataset.conversationAction;
      const preview =
        action === 'delete' && kind === 'plan'
          ? await dialogueRequest(resource + '/deletion-preview')
          : { total: 0 };
      if (!active()) return;
      const choice = await conversationDialog(action, row.dataset.recordTitle, preview);
      if (!choice || !active()) return;
      if (action === 'rename') {
        if (!choice.title) return showStudyAlert('对话名称不能为空');
        await api(resource, { title: choice.title }, 'PATCH');
        if (!active()) return;
        for (const cached of workspace.sessions.values()) {
          cached.root?.querySelectorAll('[data-record-id]').forEach((entry) => {
            if (entry.dataset.recordId !== recordId || entry.dataset.recordKind !== kind) return;
            entry.dataset.recordTitle = choice.title;
            entry.querySelector('.dialogue-history-item').title = choice.title;
            entry.querySelector('.conversation-title').textContent =
              choice.title + (entry.dataset.recordStatus ? ' · ' + entry.dataset.recordStatus : '');
          });
        }
      } else {
        await saveQueue;
        if (!active()) return;
        const suffix =
          kind === 'plan' && choice.deleteTasks
            ? '?delete_tasks=true&task_version=' + encodeURIComponent(preview.version)
            : '';
        const result = await api(resource + suffix, undefined, 'DELETE');
        if (!active()) return;
        if (result.deleted_tasks) {
          tasks = result.tasks;
          evidence = result.evidence;
          taskTrashRecords = result.task_trash || [];
          expiredTaskRecords = result.expired_tasks || [];
          render();
        }
        await animateConversationDeletion(row);
        if (activeAccount?.id !== owner) return;
        let deletedCurrent = false;
        for (const [cacheKey, cached] of workspace.sessions) {
          cached.root?.querySelectorAll('[data-record-id]').forEach((entry) => {
            if (entry.dataset.recordId === recordId && entry.dataset.recordKind === kind)
              entry.remove();
          });
          if (
            kind === 'plan'
              ? cached.id === recordId || cached.completedId === recordId
              : cached.requestId === recordId
          ) {
            deletedCurrent ||= cached === session;
            cached.disposed = true;
            discardModalDraft(cached.key);
            workspace.sessions.delete(cacheKey);
            if (workspace.last === cacheKey) workspace.last = null;
          }
        }
        if (deletedCurrent) openPlanDialogue(null, null, { newConversation: true });
      }
    } catch (error) {
      if (active()) showStudyAlert(error.message, '对话操作未完成');
    } finally {
      conversationActionBusy = false;
    }
  });
  const setHistoryOpen = (open) => {
    if (open) {
      const header = root.querySelector('.modal-head');
      root.style.setProperty(
        '--dialogue-history-top',
        header.getBoundingClientRect().bottom - root.getBoundingClientRect().top + 12 + 'px',
      );
      refreshBackgroundJobs();
    }
    root.classList.toggle('is-history-open', open);
    historySidebar.hidden = !open;
    settingsSidebar.hidden = open;
    switcher.setAttribute('aria-expanded', String(open));
    if (open) historySidebar.querySelector('button')?.focus();
    else switcher.focus();
  };
  root.addEventListener('pointerdown', (event) => {
    if (
      switcher.getAttribute('aria-expanded') === 'true' &&
      !historySidebar.contains(event.target) &&
      !switcher.contains(event.target)
    )
      setHistoryOpen(false);
  });
  const backdrop = root.closest('.modal-backdrop');
  backdrop?.addEventListener(
    'click',
    (event) => {
      if (event.target === backdrop && switcher.getAttribute('aria-expanded') === 'true') {
        event.preventDefault();
        event.stopImmediatePropagation();
        setHistoryOpen(false);
      }
    },
    true,
  );
  switcher.addEventListener('click', () =>
    setHistoryOpen(switcher.getAttribute('aria-expanded') !== 'true'),
  );
  root.querySelector('[data-history-close]').addEventListener('click', () => setHistoryOpen(false));
  const renderHistory = (plans) => {
    historyList.innerHTML =
      '<button type="button" class="dialogue-history-item" data-history-id=""' +
      (!id ? ' aria-current="true"' : '') +
      '>新对话</button>' +
      plans
        .map((plan) =>
          conversationRowHTML(
            'plan',
            plan.id,
            plan.dialogue_title || plan.title || '未命名对话',
            plan.id === id,
          ),
        )
        .join('');
  };
  historyList.addEventListener('click', (event) => {
    const button = event.target.closest('[data-history-id]');
    if (!button) return;
    const nextId = button.dataset.historyId || null;
    if (nextId === id) return setHistoryOpen(false);
    openPlanDialogue(nextId, null, { newConversation: !nextId });
  });
  dialogueRequest('plans')
    .then((plans) => {
      if (!active()) return;
      renderHistory(plans);
    })
    .catch(() => {
      if (active())
        historyList.innerHTML =
          '<p class="tiny" role="status">暂时无法读取对话记录，请重新打开个性化推荐。</p>';
    });
  if (creating) {
    root.querySelector('.dialogue-plan-summary').hidden = true;

    if (reference?.hours) hours.value = reference.hours;
    display({
      title: reference ? '参考「' + reference.title + '」开始新对话' : '新对话',
      skill_profile: 'auto',
      messages: [],
      pending: null,
    });
    setBusy(false);
    input.focus();
    if (view.job) {
      try {
        const constraints = JSON.parse(view.job.constraints || '{}');
        deadline.value = constraints['截止日期'] || dialogueDefaultDeadline();
        hours.value = constraints['每周小时'] || '3';
      } catch {}
      sendMessage(view.job.text || '继续生成', 'auto', view.job);
    }
  } else {
    setBusy(true, '正在读取对话…');
    refreshPlanSummary();
    dialogueRequest(path)
      .then((result) => {
        if (active()) {
          display(result, view.follow !== false);
          if (view.follow === false) history.scrollTop = view.scrollTop || 0;
          setBusy(false);
          if (view.job)
            sendMessage(view.job.text || '继续生成', result.skill_profile || 'auto', view.job);
        }
      })
      .catch((error) => {
        if (active()) setBusy(false, error.message);
      });
  }
}
