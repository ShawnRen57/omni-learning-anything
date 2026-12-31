# 同一堂课，为什么开头不同？

[English](#english) · [简体中文指南](../../docs/readme/README_zh.md) · [全部样例](../README.md)

下面用虚构的作答演示 v5.2.0 如何调整**还没生成的下一课**。你可以随时要求换题、重做原题或直接继续学习。这里的日期只表示练习顺序，短测都由学习者主动发起。

### 对照四份完整讲义

[按原计划](original.html) · [用反例讲清误区](contrast.html) · [减少一步提示](guided.html) · [直接进入下一步](independent.html)

在 GitHub 打开文件，点击 **Download raw file** 后用浏览器离线阅读。四份中文讲义均复用 2026 年 12 月 30 日的课程材料。对照“今日导航”的最后几句，点击流程图可放大，再次点击可还原。先试做三分钟练习，再展开“作答后再核对”。

## 先试三题

学完 [Agent 产品设计第一课](../agent-product/pdf/Agent产品设计_每日学习_Day01_从聊天回答到完成任务.pdf)，试着判断下面三个任务是否完成。每题用一句话指出决定你判断的证据。

| 练习 | 约定的目标 | 你看到的记录 |
| --- | --- | --- |
| 第一次 · 机票 | 已授权订票，订单系统中须有已确认的订单。 | 助手查到了航班，回复“预订成功”。系统同步正常，里面没有这笔订单。 |
| 隔天 · 酒店 | 只需取消指定预订，以酒店系统显示“已取消”为准。 | 助手一直没回复。酒店系统中，该订单已显示“已取消”。 |
| 几天后 · 报销 | 申请须获批准，以审批系统显示“已批准”为准。 | 申请人拿到了提交回执。审批系统显示“待审批”。 |

<details>
<summary>答完后展开，核对三次判断</summary>

1. **机票未订成。** 能查到供选择的航班，离生成已确认的订单还有一步。
2. **酒店退订完成。** 确认消息缺席，约定的订单状态已经达成。若你凭助手有没有回复来判断，前两题的结论就会恰好相反。
3. **报销已提交，尚未获批。** “待审批”也不能推出申请被拒。如果把目标改成“提交申请”，同一份回执就足以验收。

先写下约定的完成条件，再看哪个记录能核实它。这个判断方法来自第一课“把完成条件写得可以验收”及 [Anthropic 对任务结果的定义](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)。三个情境的验收规则均为题设。

</details>

## 下一课会怎么讲？

[第二课](../agent-product/pdf/Agent产品设计_每日学习_Day02_工作流与Agent如何选择.pdf)的目标是判断谁决定下一步，从而选择固定工作流或让模型动态选路。保留 **8 分钟阅读和 3 分钟练习**，只替换开头 1 分钟的回顾。以下四种写法各选其一。

| 已有作答 | 下一课的开头可以这样写 |
| --- | --- |
| 选了“查到航班就完成了” | 两位旅客看到完全相同的航班。甲只要一条符合条件的报价，乙要一张已订好的票。两人都收到了合格报价，系统中都没有订单。谁的任务可以停在这一步？乙在报价后还需要核对什么？ |
| 看过提示才答对 | 第一步，写下退订的完成条件。退订流程只允许读取一项记录来决定是否结束，你会读助手消息、请求发送时间，还是目标订单的当前状态？为什么？ |
| 在不同日期独立答对酒店和报销两道新题 | 直接设计下一步。查票无结果时，甲系统按预设顺序改查相邻班次，乙系统由模型根据余票决定查哪一班。两者都能重试，谁在决定重试路径？ |
| 没有可用的作答 | 先用一分钟复述昨日旅行助手的完成条件，保留它作为今天的共同案例。 |

<details>
<summary>试着解释后，再看这三个例子的判断依据</summary>

- 甲拿到合格报价就已完成查价。乙的目标是订票，要核实是否有已确认的订单。同一条报价能证明的事情有限。
- 退订的完成条件是对应订单已取消。发送请求只说明流程开始，记录里显示的当前状态才能回答它是否结束。
- 两个系统都会重试。甲按已写好的顺序走，乙由模型根据余票选择下一步。区分它们要看谁决定路径。

</details>

想知道原因，可以问“为什么这次又讲到了订单状态？”如果曾选了第一行的答案，Agent 可以指出你当时用来判断的证据，并解释为什么这次让两位旅客看到相同报价、只改变目标。也可以要求重新核对那次判定。

## 换到经济学试试

假设在[机会成本一课](../economics/pdf/经济学_每日学习_Day01_稀缺与机会成本.pdf)中，你把所有放弃的选项加在了一起。下次可以请 Agent 换掉讲义里的时间分配例子。

> 社团只有一间教室，下午只能办一场活动。按大家的偏好，依次是辩论、绘画、读书会。决定办辩论后，放弃的最佳选择是什么？若绘画老师当天请假，绘画活动办不成，答案怎么变？

<details>
<summary>作答后核对</summary>

三项都可行时，机会成本是举办绘画活动能带来的价值。绘画办不成时，改为读书会的价值。一间教室只能承办一场活动，因此一开始就无法同时获得这两项收益。参考 [OpenStax 第 2.1 节](https://openstax.org/books/principles-economics-3e/pages/2-1-how-individuals-make-choices-based-on-their-budget-constraint)。

</details>

<a id="english"></a>
## How one answer can change the next lesson

These fictional examples show how a future lesson can use earlier answers. You decide when to practice and whether to try a fresh question, repeat the original or move on.

Download the Chinese HTML handouts using **Download raw file**. Compare the last lines of each opening, tap the diagram to enlarge it and expand the answer after trying the task. These replays use the December 30, 2026 source snapshot.

[Original warm-up](original.html) · [Contrast two cases](contrast.html) · [Reduce support](guided.html) · [Move ahead](independent.html)

After [Agent Design, Lesson 1](../agent-product/pdf/Agent产品设计_每日学习_Day01_从聊天回答到完成任务.pdf), decide whether each task is complete. Name the evidence that matters.

| Practice | Goal | Evidence |
| --- | --- | --- |
| First try | An authorized flight booking must appear as confirmed in the order system. | The assistant found a flight and said it booked it. The up-to-date system has no order. |
| Next day | Cancel a particular hotel reservation. The hotel record must show “canceled”. | The assistant never replied. The hotel record shows “canceled”. |
| A few days later | Obtain approval for an expense claim. | The employee has a submission receipt. Approval is pending. |

<details>
<summary>Check your reasoning</summary>

The flight order is missing. The hotel cancellation succeeded even without a reply. The expense claim was submitted and still awaits a decision. If the goal were submission alone, the same receipt would suffice. See [Anthropic’s definition of an outcome](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).

</details>

[Lesson 2](../agent-product/pdf/Agent产品设计_每日学习_Day02_工作流与Agent如何选择.pdf) still gives you eight minutes to read and three to practice deciding who controls the next step. Only the opening minute changes.

| Earlier evidence | Opening prompt |
| --- | --- |
| Treated a search result as a booking | One traveler wants a quote, another wants a confirmed ticket. Both receive a valid quote. Neither has an order. Which workflow can stop here? What should you check next for the second traveler? |
| Needed a hint | First name the required end state. Now choose one record to check. Would you check the reply, the request time or the reservation’s current status? Why? |
| Independently solved the hotel and expense cases on different days | One system retries flights in a preset order. A model chooses the next flight in the other. Who controls each path? |
| No usable answers | Take a minute to restate the travel assistant’s success criteria from Lesson 1. Keep that case in mind for today’s examples. |

<details>
<summary>Check your reasoning after trying the opening prompts</summary>

- A valid quote completes the price search. The second traveler still needs a confirmed order.
- A sent request shows that cancellation started. The reservation’s current status tells you whether it finished.
- Both systems retry. The first follows a fixed sequence. In the second, the model chooses the next step from the available flights.

</details>

Try asking “Why are we checking order status again?” You can inspect the earlier judgment and ask for a correction.

**Another subject.** If you added up every alternative in [Economics, Lesson 1](../economics/pdf/经济学_每日学习_Day01_稀缺与机会成本.pdf), try a different setting. A club can run just one event in its only room. Members prefer a debate, then painting, then a book group. They choose the debate. What is the opportunity cost? What changes if the painting instructor is unavailable and painting is canceled?

<details>
<summary>Check your answer</summary>

The opportunity cost is the value of the painting session while it is feasible, then the value of the book group. The room could never host both at once. See [OpenStax, Section 2.1](https://openstax.org/books/principles-economics-3e/pages/2-1-how-individuals-make-choices-based-on-their-budget-constraint).

</details>
