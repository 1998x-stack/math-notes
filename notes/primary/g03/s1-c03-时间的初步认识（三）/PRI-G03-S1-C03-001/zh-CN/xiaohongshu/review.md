# Editorial revision: PRI-G03-S1-C03-001

Cover both century branches explicitly: 1900 is common and 2000 is leap; 2023 is common.

Edition: zh-CN/xiaohongshu

- Content SHA-256: 8e04f965b89e034546c0063d9a74b1cdb643b6f757d631b56e1464f2597d0f22
- HTML SHA-256: 439040a93b81d8c258a543c3acd5f1392221fffea8e1d36b72998f9b0eb55847
- PNG manifest SHA-256: ea399ff8f3ec96da46b7745fcee7b0963a4d2d01185ececedb64ebae337fd011
- Prior review SHA-256: 0fe0a578a7bd001abea7b7ae5e53c933ea233a2b275189854491bdd44412f6b3 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G03-S1-C03-001 · xhs-zh-cn

- 改动　第4页英文 lead 的“check century years”漏掉“先判断是否为整百年”，容易读成直接查整百年；同页 takeaway 的“centuries”也不是“整百年”的准确说法。第6页中文标题“两种平年与闰年”与页面实际只对比2023、2000两个年份不符，英文“Other calendar cases”过于泛化。因此仅修改 en.4.lead、en.4.takeaway、zh-CN.6.title 和 en.6.title。第1页中文警告属于阅读稿排版溢出，未归咎源稿，源稿第1页未改。
- 演算　2024÷4=506，2024不是整百年，所以是闰年，二月有29天；2023÷4=505余3，2023不是整百年且不能被4整除，所以是平年；2000÷400=5，2000是整百年且能被400整除，所以是闰年，二月有29天；1900÷4=475虽能被4整除，但1900是整百年，1900=400×4+300，余300，所以是平年，二月有28天。例题、练习与答案结论均正确，公式不需修改。
- 另一次模型复核　已逐页复算中英文卡片：一年月份数7+4+1=12；31天月份为1、3、5、7、8、10、12月，30天月份为4、6、9、11月，二月28或29天，均正确。平年31×7+30×4+28=365天，闰年代入二月29天得366天，正确。2024不是整百年且2024÷4=506，故为闰年、二月29天；2023不是整百年且不能被4整除（余3），故为平年；2000是整百年且2000÷400=5，故为闰年、二月29天；均与中英文及MathML一致。练习1900仅在练习页提问并给“整百年看400”的提示，前页只讲2023与2000，未原样解答1900；答案页用1900=400×4+300核验余数300，得1900为平年、二月28天，推导和结论正确，学生可由规则与余数式读到关键推理。答案页与练习通过question_id/answer_to对应，中文“两个对比例子”对应英文“Two contrasting years”，阅读稿中的公历、先分类再判断、整百年看400等条件均未遗失。gallery_alt中的月份与天数说明也与正文一致；未据此推断图形像素。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
