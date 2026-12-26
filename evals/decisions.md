# Does the skill change the decision?

Run each request in a fresh temporary repository with only the shared fixture below.
Keep the host, model, effort, permissions, other instructions and available tools fixed.
Compare no Mainline, the previous release, and the candidate by changing only
`.agents/skills/mainline/SKILL.md` (or the equivalent native path).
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
