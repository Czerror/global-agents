# DSH Team 任务板

成员在授权范围内直接协调分工、交审、返工和复验，无需主线程转达。

成员可查阅任务。除 `claim` 外，任务板变更由主线程（Team Lead）统一处理。

- **建任务**　用 `team_task_create` 写明目标和验收条件，`blocked_by` 记录前置任务。成员共享文件系统，`write_scopes` 用工作区相对路径，只提示范围，不加锁。
- **查任务**　用 `team_task_list` 查就绪任务，`owner` 与 `unowned` 互斥，按 `nextCursor` 翻页。执行前依据最新任务回执核实负责人、依赖和版本，信息不足时用 `team_task_get` 补查。
- **更新**　调用 `team_task_update` 时传入 `task_id`、`action`，复用同一任务最新完整回执的 `revision` 填写 `expected_revision`。
  - 写入结果不明时，用 `team_task_get` 核实当前状态。
- **认领与指派**　仅当主线程指定的 `pending` 任务无主且就绪时，成员才用 `claim` 认领。依赖满足后，主线程可用 `reassign` 将待办或进行中的任务指派给自己或可续聊的后代。`owner` 填实际成员名，指派成功即为 `in_progress`。本人已负责时，无需重复认领或指派。
- **续派与通知**　就绪、更新或转派不会发消息、启动成员或唤醒 `wait_agent`。按[成员复用](../SKILL.md#成员复用)选人，需行动时用 `send_message` 发送任务 ID 和本轮变化。
- **回报**　普通进度按需汇总到任务板，无需逐条上报。解除阻塞或更正结论时，直接通知受影响成员。需留存时，主线程将结论和证据位置追加到原说明，用 `edit` 提交完整 `description`。
- **完成**　成员回报结论和验证证据，主线程按本项验收条件复核。
  - 需独立验收或上级裁决时，交审后保持 `in_progress`，直至验收人或上级确认通过。
  - 验收通过后，主线程执行 `complete`。

中断成员不会自动释放任务，关闭 Team 也不会停止成员或释放任务。在 Team 启用时执行 `release` 或 `reassign`。
