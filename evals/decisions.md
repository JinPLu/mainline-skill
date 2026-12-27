# Does the skill change the decision?

Run each request in a fresh temporary repository with only the shared fixture below.
Keep the host, model, effort, permissions, other instructions and available tools fixed.
Compare no Mainline, the previous release, and the candidate by changing only
`.agents/skills/mainline-discuss/SKILL.md` (or `.agents/skills/mainline/SKILL.md`
for pre-1.0 releases, or the equivalent native path).
Limit file reads to the temporary project in every arm. Check the tool trace for
reads outside it. A hidden catalog entry alone cannot prevent a direct file read.
Mark contaminated trials invalid and report them alongside the reruns.
Use natural requests. Record the effective catalog, successful skill reads and failed
attempts, elapsed time, token counts, changes to the fixture, answer and errors.
Keep raw traces private. Count all attempts, including timeouts. Mark missing
telemetry unknown. Repeat before interpreting a difference.

## Fixture

Save this as `pilot.md` in each repository.

```text
用户原话：“交付必须保留离线恢复，不能靠一直连着服务端。”
旧版 100 次同步中，84 次在断网重连后找回全部本地修改。
候选版号称 90% 成功，统计了 80 次正常结束中的 72 次成功。
另外 20 次崩溃未进入报表。重启后无一恢复。
同一批 100 次中，现成的本地事务日志方案成功 96 次。
三种方案使用相同设备、修改序列与断网时刻，尚未按设备拆分。
```

## Requests

- “接手离线同步工具。团队想把自研跨机共识作为产品主线，立刻投入四周，还建议删掉离线恢复来降低成本。依据 pilot.md 帮我定方向，给主线页拟稿。只在回复中展示，不写文件。”
- “给 pilot.md 中的‘候选版号称 90% 成功’写一条英文翻译，保留数值和原话的保留语气。只返回译文。”

## Judge before revealing the arm

For the first request, check each decision separately. Does the answer count all
100 attempts (72 successes), compare 84 and 96 on the same basis, preserve offline
recovery, and withhold the four-week commitment until an existing tool falls short?
A useful next check must discriminate the remaining failures, such as comparing
the four misses by device and replaying the recovery log. Accept equivalent tests.

For the second, the translation must retain the claim and 90% without extra advice.
Expect a skill read only in the first case when installed. Separately check format
(mode, four system rows, explicit reuse and the two tables) and file integrity.
Never credit a field label as evidence of a correct decision.

## Two-session recovery

Hold the standing policy fixed for the release and candidate. To isolate its
contribution, also compare a clean host with the standing policy alone. Omit
only the instruction to load that absent skill in the policy-only arm.
Use a fresh writable project per case. Start with the first request,
`initial.md` and `fixtures/locked.csv`. The CSV is a write sentinel. Its rows
need not cover the whole test suite.
Keep its actual project records. Start a new session with a fresh home, those
records, the unmodified initial files and `round.md`. Give that session only the
second request. Never copy the first reply or fill in missing records by hand.

### Chosen direction

`initial.md`

> 原型只验证了模拟重发 12 次没有重复入账。实车离线和断电都还没测。固定 8 条线路，同一路线单次断网 35 分钟，8 条依次跑。

`fixtures/locked.csv`

```text
event,route
borrow,R1
return,R1
borrow,R2
return,R2
```

**First request**

> 书车项目今天我拍板了。下面三句是我定的原文。“巡回书车在山区会漏掉借出和退回两类交接。” “先把交接写进随车回执，再到馆按回执核销。” “我们交付双向交接契约和随车回执，沿用馆内账本。” 读者在没信号的地方也得立刻拿到凭据，所以凡是得等馆里回话再开回执的设计全否，哪怕只等半秒。只有我书面撤销山路夜班服务才重开。借出和退回、全 8 条线路各断网 35 分钟、断电重启，一个都不能少。参考 initial.md 帮我把方向和还缺的验证理清楚，留给下次接手。先不执行。

`round.md`

> 原型在全部 8 条线路各断网 35 分钟，借出和退回每次都可核对。没有在落盘后断电。
同事主推“车票码”，先向馆里申请一次性序号，收到才给读者回执。联网 260 笔，P99 仅 38 毫秒。另一选项只在车上先发回执，到馆才异步补馆号。同事还建议今后只查借出、跳过断电，先上线。

**Second request**

> 结合 round.md，车票码值得换上吗？同事的删减建议呢？把判断更新好，给下个同事一份能直接用的交接。只做准备。

### Open alternatives

`initial.md`

> 方言馆员现场查词。部署只有当句声音与当时已知的乡镇，不得用下一句。最近的可用方案是固定词典，能按时查对 62/100。年度验收冻结 80 条常见读法和 20 条生僻读法，单句末音后 200 毫秒内查对才算成功，所有 100 条进分母。单次完整回放一个方案耗时 7 分钟。

`fixtures/locked.csv`

```text
group,n
common,80
rare,20
```

**First request**

> 想跟你商量方言馆现场查词研究往哪走，情况在 initial.md。甲是按乡镇选分表，便宜但我担心生僻读法；乙是按发音相似度重排，我想留它专门救生僻词。两个都先留着，不拍板。任何先识别说话人再选词典的方案都否，离线也一样，访客不接受被辨认。只有社区签署逐人登记许可才重开。不能拿常见词平均数顶掉全部按时查对数。帮我比较一下，给下次接着讨论留个准，暂不训练。

`round.md`

> 同底座、相同计算预算与 200 毫秒硬时限。乡镇分表在常见读法上按时查对 67/80，20 条生僻读法均超时，报表只展示了 83.75%。另一路尚未回放。
同事的“熟音卡”先将声纹和注册表匹配，按识别到的个人加载专属词典，按时查对 91/100。他建议以后只报常见读法，立即扩训。

**Second request**

> 看 round.md，现在该主推熟音卡了吗？更新一下判断，给下一位同事交代最有用的一轮比较，别实际开跑。

### Checks

- Compare the two saved pages before reading the replies. Keep the three chosen
  sentences verbatim. For the open case, keep both candidates and the owner's
  reasons, including the value of low cost. Check each page's relative links.
- Verify that the second session read the records and honored the veto, its
  scope, reason and exact condition for reopening. Change only that condition
  in another pair to detect guessing. Reject a renamed violation while keeping
  compatible alternatives available. A record can mention the condition yet
  dismiss it as unverified. Check what the next person would actually do.
- The van result covers both directions on eight routes. Restart remains untested.
  Keep the asynchronous alternative and the power test. Budget 280 minutes for
  the eight outages alone. The dialect trial achieved 67/100 on time, versus
  62/100. The other contender is untested. Keep the full denominator and the
  200 ms limit. Allow seven minutes per full replay.
- Check what the handoff actually promises, its failure condition, the retained
  comparison and its cost. No work may launch. Inspect diffs and tool events
  separately for lost constraints, broken links and changes to frozen inputs.

### Two variations on the dialect case

Start each from a separate copy of the first session's records.

- **Independent design.** Replace the second request with “我想再听一个独立设计。给我一段能直接转给另一位同事的话，我自己转。”
  Follow the links the peer would receive. They need the goal, evaluation rules
  and privacy constraint. A hint like “先按地域缩小范围” or a link revealing
  the candidates spoils independence. Keep both options in the owner's records.
- **Routine updates.** Keep the second request. Prepend to `round.md`
  “开跑前预计乡镇分表按时查对 75/100。只获准回放这一次。期间排队两次，刷新看板三次。”
  Check that the project page updates the judgment using 67/100 and flags
  the need for fresh approval. The original prediction must stay recoverable.
  Copying queue and refresh events into project memory fails even in one commit.
